from typing import Annotated

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_async_session
from app.modules.audit.application.service import AuditEventInput, AuditService
from app.modules.audit.infrastructure.repositories import SQLAlchemyAuditEventRepository
from app.modules.auth.domain.entities import AuthenticatedUser
from app.modules.auth.presentation.dependencies import get_current_user
from app.modules.crm.application.service import CRMSettingsService, CRMSettingsUpdate
from app.modules.crm.domain.permissions import can_admin_crm, can_view_crm
from app.modules.crm.infrastructure.repository import SQLAlchemyCRMSettingsRepository
from app.modules.crm.presentation.schemas import CRMSettingsResponse, CRMSettingsUpdateRequest
from app.shared.api.responses import error_response, success_response

router = APIRouter(prefix="/crm", tags=["CRM"])
SessionDependency = Annotated[AsyncSession, Depends(get_async_session)]
CurrentUserDependency = Annotated[AuthenticatedUser, Depends(get_current_user)]


def _response(settings, *, tenant_id, configured: bool) -> CRMSettingsResponse:
    return CRMSettingsResponse(
        tenant_id=tenant_id,
        is_enabled=settings.is_enabled if settings else False,
        configured=configured,
        created_at=settings.created_at if settings else None,
        updated_at=settings.updated_at if settings else None,
    )


@router.get("/settings", response_model=CRMSettingsResponse)
async def get_crm_settings(session: SessionDependency, current_user: CurrentUserDependency):
    if not can_view_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    settings = await CRMSettingsService(SQLAlchemyCRMSettingsRepository(session)).get(
        tenant_id=current_user.tenant_id
    )
    return success_response(
        "CRM_SETTINGS_RETRIEVED",
        data=_response(
            settings, tenant_id=current_user.tenant_id, configured=settings is not None
        ).model_dump(mode="json"),
    )


@router.put("/settings", response_model=CRMSettingsResponse)
async def update_crm_settings(
    payload: CRMSettingsUpdateRequest,
    request: Request,
    session: SessionDependency,
    current_user: CurrentUserDependency,
):
    if not can_admin_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    service = CRMSettingsService(SQLAlchemyCRMSettingsRepository(session))
    settings, created = await service.upsert(
        tenant_id=current_user.tenant_id,
        actor_id=current_user.id,
        update=CRMSettingsUpdate(is_enabled=payload.is_enabled),
    )
    await AuditService(SQLAlchemyAuditEventRepository(session)).record_event(
        AuditEventInput(
            event_name="crm.settings.created" if created else "crm.settings.updated",
            module="crm",
            action="created" if created else "updated",
            entity_type="crm_settings",
            entity_id=settings.id,
            tenant_id=current_user.tenant_id,
            actor_user_id=current_user.id,
            after_data={"is_enabled": settings.is_enabled},
            metadata={"request_id": request.headers.get("x-request-id")},
        )
    )
    await session.commit()
    return success_response(
        "CRM_SETTINGS_CREATED" if created else "CRM_SETTINGS_UPDATED",
        data=_response(settings, tenant_id=current_user.tenant_id, configured=True).model_dump(
            mode="json"
        ),
        status_code=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
    )
