from datetime import UTC, datetime, timedelta
from typing import Annotated
from uuid import UUID, uuid4

from fastapi import Depends, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.database import get_async_session
from app.modules.auth.infrastructure.models import AuthUserModel
from app.modules.companies.infrastructure.models import CompanyModel
from app.modules.support.domain.errors import SupportHTTPException as HTTPException
from app.modules.support.domain.permissions import (
    INDIVIDUAL,
    SUPPORT_BOOTSTRAP_ROLE,
    SupportActor,
)
from app.modules.support.infrastructure.models import (
    SupportAccountMembershipModel,
    SupportCustomerAccountModel,
    SupportIndividualIdentityModel,
    SupportStaffRoleModel,
)
from app.modules.support.infrastructure.repository import SQLAlchemySupportRepository

_bearer = HTTPBearer(auto_error=False)
SessionDependency = Annotated[AsyncSession, Depends(get_async_session)]


async def require_support_service_tenant(session: SessionDependency) -> UUID:
    tenant_id = settings.support_service_tenant_id
    if tenant_id is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Suporte indisponível: tenant de serviço não configurado.",
        )
    company_id = await session.scalar(
        select(CompanyModel.id).where(
            CompanyModel.id == tenant_id, CompanyModel.is_active.is_(True)
        )
    )
    if company_id is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Suporte indisponível: tenant de serviço inválido.",
        )
    return tenant_id


ServiceTenantDependency = Annotated[UUID, Depends(require_support_service_tenant)]


async def get_support_actor(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
) -> SupportActor:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Autenticação necessária."
        )

    token = credentials.credentials
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
            issuer=settings.jwt_issuer or None,
            audience=settings.jwt_audience or None,
            options={"verify_aud": settings.jwt_audience is not None},
        )
    except JWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido."
        ) from exc

    token_type = payload.get("token_type")
    repository = SQLAlchemySupportRepository(session)
    if token_type == "support_access":
        required_support_claims = {"sub", "tenant_id", "token_type", "iat", "exp", "jti"}
        if not required_support_claims.issubset(payload):
            raise HTTPException(status_code=401, detail="Token inválido.")
        if payload.get("tenant_id") != str(tenant_id):
            raise HTTPException(status_code=401, detail="Token inválido.")
        try:
            identity_id = UUID(str(payload["sub"]))
        except (KeyError, ValueError) as exc:
            raise HTTPException(status_code=401, detail="Token inválido.") from exc
        identity = await repository.first(
            SupportIndividualIdentityModel,
            tenant_id,
            entity_id=identity_id,
            where=(SupportIndividualIdentityModel.is_active.is_(True),),
        )
        if identity is None:
            raise HTTPException(status_code=401, detail="Token inválido.")
        if identity.email_verified_at is None:
            raise HTTPException(status_code=401, detail="Email de suporte não verificado.")
        account = await repository.first(
            SupportCustomerAccountModel,
            tenant_id,
            entity_id=identity.customer_account_id,
            where=(SupportCustomerAccountModel.is_active.is_(True),),
        )
        if account is None or account.account_type != "INDIVIDUAL":
            raise HTTPException(status_code=401, detail="Token inválido.")
        return SupportActor(
            kind="support_individual",
            actor_id=identity.id,
            role=INDIVIDUAL,
            customer_account_id=account.id,
            email=identity.email,
        )

    required_access_claims = {"sub", "tenant_id", "token_type", "iat", "exp", "jti"}
    if token_type != "access" or not required_access_claims.issubset(payload):
        raise HTTPException(status_code=401, detail="Token inválido.")
    try:
        user_id = UUID(str(payload["sub"]))
        erp_tenant_id = UUID(str(payload["tenant_id"]))
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=401, detail="Token inválido.") from exc

    user = await repository.first(
        AuthUserModel,
        erp_tenant_id,
        entity_id=user_id,
        where=(AuthUserModel.is_active.is_(True), AuthUserModel.deleted_at.is_(None)),
    )
    if user is None:
        raise HTTPException(status_code=401, detail="Token inválido.")

    staff = await repository.first(
        SupportStaffRoleModel,
        tenant_id,
        where=(
            SupportStaffRoleModel.erp_user_id == user_id,
            SupportStaffRoleModel.erp_tenant_id == erp_tenant_id,
            SupportStaffRoleModel.is_active.is_(True),
        ),
    )
    if staff is not None:
        return SupportActor(
            kind="erp",
            actor_id=user.id,
            role=staff.role,
            erp_tenant_id=erp_tenant_id,
            email=user.email,
        )
    if user.is_superuser and erp_tenant_id == tenant_id:
        return SupportActor(
            kind="erp_superuser",
            actor_id=user.id,
            role=SUPPORT_BOOTSTRAP_ROLE,
            erp_tenant_id=erp_tenant_id,
            email=user.email,
        )
    memberships = await repository.list(
        SupportAccountMembershipModel,
        tenant_id,
        where=(
            SupportAccountMembershipModel.erp_user_id == user_id,
            SupportAccountMembershipModel.erp_tenant_id == erp_tenant_id,
            SupportAccountMembershipModel.is_active.is_(True),
        ),
        limit=10,
    )
    if len(memberships) != 1:
        raise HTTPException(status_code=403, detail="Acesso ao suporte não autorizado.")
    membership = memberships[0]
    account = await repository.first(
        SupportCustomerAccountModel,
        tenant_id,
        entity_id=membership.customer_account_id,
        where=(
            SupportCustomerAccountModel.is_active.is_(True),
            SupportCustomerAccountModel.erp_tenant_id == erp_tenant_id,
            SupportCustomerAccountModel.account_type == "BUSINESS",
        ),
    )
    if account is None:
        raise HTTPException(status_code=403, detail="Acesso ao suporte não autorizado.")
    return SupportActor(
        kind="erp",
        actor_id=user.id,
        role=membership.role,
        customer_account_id=account.id,
        erp_tenant_id=erp_tenant_id,
        email=user.email,
        account_history_granted=membership.can_view_account_history,
    )


SupportActorDependency = Annotated[SupportActor, Depends(get_support_actor)]


def create_support_access_token(identity: SupportIndividualIdentityModel, tenant_id: UUID) -> str:
    issued_at = datetime.now(UTC)
    payload: dict[str, object] = {
        "sub": str(identity.id),
        "tenant_id": str(tenant_id),
        "customer_account_id": str(identity.customer_account_id),
        "token_type": "support_access",
        "iat": int(issued_at.timestamp()),
        "exp": issued_at + timedelta(minutes=settings.jwt_access_token_expire_minutes),
        "jti": str(uuid4()),
    }
    if settings.jwt_issuer:
        payload["iss"] = settings.jwt_issuer
    if settings.jwt_audience:
        payload["aud"] = settings.jwt_audience
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
