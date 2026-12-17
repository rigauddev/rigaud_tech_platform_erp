from __future__ import annotations

from datetime import UTC, datetime, time, timedelta
from decimal import Decimal
from uuid import UUID
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import status
from sqlalchemy import case, func

from app.core.config import settings
from app.modules.auth.application.mfa_services import (
    DevelopmentEmailOtpSender,
    OtpService,
)
from app.modules.auth.application.passwords import PasswordService
from app.modules.auth.domain.exceptions import MfaProviderUnavailableError
from app.modules.auth.domain.repositories import EmailOtpSender
from app.modules.auth.infrastructure.models import AuthUserModel
from app.modules.companies.infrastructure.models import CompanyModel
from app.modules.support.domain.business_hours import (
    BusinessWindow,
    active_business_minutes,
    add_business_minutes,
)
from app.modules.support.domain.errors import SupportHTTPException as HTTPException
from app.modules.support.domain.permissions import (
    ACTIVE_STATUSES,
    BUSINESS_ADMIN,
    BUSINESS_APPROVER,
    BUSINESS_MANAGER,
    BUSINESS_REQUESTER,
    INDIVIDUAL,
    STATUS_TRANSITIONS,
    SUPPORT_AGENT,
    SUPPORT_BOOTSTRAP_ROLE,
    SUPPORT_LEAD,
    SupportActor,
)
from app.modules.support.infrastructure.models import (
    SupportAccountMembershipModel,
    SupportAgentSkillModel,
    SupportAttachmentModel,
    SupportAuditEventModel,
    SupportBusinessHoursModel,
    SupportCategoryModel,
    SupportCustomerAccountModel,
    SupportEquipmentModel,
    SupportEstimateDecisionModel,
    SupportEstimateModel,
    SupportIndividualIdentityModel,
    SupportMessageModel,
    SupportRepairUpdateModel,
    SupportResponseTargetModel,
    SupportStaffRoleModel,
    SupportTicketAssignmentModel,
    SupportTicketModel,
)
from app.modules.support.infrastructure.repository import SQLAlchemySupportRepository
from app.shared.api.exceptions import AuthenticationAppError

MAX_ATTACHMENT_BYTES = 10 * 1024 * 1024
ALLOWED_ATTACHMENT_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "application/pdf",
    "text/plain",
}


class SupportService:
    def __init__(
        self,
        repository: SQLAlchemySupportRepository,
        tenant_id: UUID,
        *,
        email_sender: EmailOtpSender | None = None,
        otp_service: OtpService | None = None,
    ) -> None:
        self.repo = repository
        self.tenant_id = tenant_id
        self.passwords = PasswordService()
        self.email_sender = email_sender or DevelopmentEmailOtpSender()
        self.otp_service = otp_service or OtpService()

    def _deny(self, message: str = "Permissão negada.") -> None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=message)

    def _not_found(self) -> None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Recurso de suporte não encontrado."
        )

    async def authenticate_individual(
        self, email: str, password: str
    ) -> SupportIndividualIdentityModel:
        identity = await self.repo.first(
            SupportIndividualIdentityModel,
            self.tenant_id,
            where=(
                func.lower(SupportIndividualIdentityModel.email) == email.strip().lower(),
                SupportIndividualIdentityModel.is_active.is_(True),
            ),
        )
        if identity is None or not self.passwords.verify(password, identity.password_hash):
            raise AuthenticationAppError("AUTH_INVALID_CREDENTIALS")
        if identity.email_verified_at is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Confirme seu email antes de entrar no suporte.",
            )
        account = await self.repo.first(
            SupportCustomerAccountModel,
            self.tenant_id,
            entity_id=identity.customer_account_id,
            where=(SupportCustomerAccountModel.is_active.is_(True),),
        )
        if account is None or account.account_type != "INDIVIDUAL":
            raise AuthenticationAppError("AUTH_INVALID_CREDENTIALS")
        identity.last_login_at = datetime.now(UTC)
        actor = SupportActor(
            kind="support_individual",
            actor_id=identity.id,
            role=INDIVIDUAL,
            customer_account_id=identity.customer_account_id,
            email=identity.email,
        )
        await self._audit(
            actor, identity.customer_account_id, "support.identity.login", "identity", identity.id
        )
        await self._save(identity)
        return identity

    async def register_individual(self, email: str, display_name: str, password: str) -> None:
        normalized_email = email.strip().lower()
        normalized_name = display_name.strip()
        if not normalized_name:
            raise HTTPException(status_code=422, detail="Nome inválido.")
        identity = await self.repo.first(
            SupportIndividualIdentityModel,
            self.tenant_id,
            where=(func.lower(SupportIndividualIdentityModel.email) == normalized_email,),
        )
        now = datetime.now(UTC)

        if identity is not None:
            if (
                not identity.is_active
                or identity.email_verified_at is not None
                or not self.passwords.verify(password, identity.password_hash)
            ):
                return
            account = await self.repo.first(
                SupportCustomerAccountModel,
                self.tenant_id,
                entity_id=identity.customer_account_id,
                where=(
                    SupportCustomerAccountModel.is_active.is_(True),
                    SupportCustomerAccountModel.account_type == "INDIVIDUAL",
                ),
            )
            if account is None:
                return
            last_sent_at = identity.email_verification_last_sent_at
            if last_sent_at is not None:
                if last_sent_at.tzinfo is None:
                    last_sent_at = last_sent_at.replace(tzinfo=UTC)
                if now - last_sent_at < timedelta(seconds=60):
                    return
        else:
            try:
                password_hash = self.passwords.hash(password)
            except (TypeError, ValueError) as exc:
                raise HTTPException(status_code=422, detail="Senha inválida.") from exc
            account = SupportCustomerAccountModel(
                tenant_id=self.tenant_id,
                account_type="INDIVIDUAL",
                display_name=normalized_name,
            )
            self.repo.session.add(account)
            await self.repo.session.flush()
            identity = SupportIndividualIdentityModel(
                tenant_id=self.tenant_id,
                customer_account_id=account.id,
                email=normalized_email,
                password_hash=password_hash,
                display_name=normalized_name,
            )

        code = self.otp_service.generate()
        identity.email_verification_code_hash = self.otp_service.hash_code(
            code, salt=str(identity.id)
        )
        identity.email_verification_expires_at = now + timedelta(
            seconds=settings.mfa_otp_expire_seconds
        )
        identity.email_verification_attempts = 0
        self.repo.session.add(identity)
        actor = SupportActor(
            kind="support_individual",
            actor_id=identity.id,
            role=INDIVIDUAL,
            customer_account_id=identity.customer_account_id,
            email=identity.email,
        )
        await self._audit(
            actor,
            identity.customer_account_id,
            "support.identity.registration_requested",
            "identity",
            identity.id,
        )
        await self._save(account, identity)

        try:
            await self.email_sender.send_code(normalized_email, code)
        except MfaProviderUnavailableError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="O envio de email de verificação está indisponível.",
            ) from exc
        identity.email_verification_last_sent_at = datetime.now(UTC)
        await self._save(identity)

    async def verify_individual_email(self, email: str, code: str) -> None:
        normalized_email = email.strip().lower()
        identity = await self.repo.first(
            SupportIndividualIdentityModel,
            self.tenant_id,
            where=(
                func.lower(SupportIndividualIdentityModel.email) == normalized_email,
                SupportIndividualIdentityModel.is_active.is_(True),
            ),
        )
        now = datetime.now(UTC)
        expires_at = identity.email_verification_expires_at if identity is not None else None
        if expires_at is not None and expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=UTC)
        if identity is None or identity.email_verified_at is not None:
            raise HTTPException(status_code=422, detail="Código inválido ou expirado.")
        if (
            identity.email_verification_code_hash is None
            or expires_at is None
            or expires_at <= now
            or identity.email_verification_attempts >= settings.mfa_otp_max_attempts
        ):
            raise HTTPException(status_code=422, detail="Código inválido ou expirado.")
        if not self.otp_service.verify(
            code,
            salt=str(identity.id),
            expected_hash=identity.email_verification_code_hash,
        ):
            identity.email_verification_attempts += 1
            if identity.email_verification_attempts >= settings.mfa_otp_max_attempts:
                identity.email_verification_code_hash = None
                identity.email_verification_expires_at = None
            await self._save(identity)
            raise HTTPException(status_code=422, detail="Código inválido ou expirado.")

        identity.email_verified_at = now
        identity.email_verification_code_hash = None
        identity.email_verification_expires_at = None
        identity.email_verification_last_sent_at = None
        identity.email_verification_attempts = 0
        actor = SupportActor(
            kind="support_individual",
            actor_id=identity.id,
            role=INDIVIDUAL,
            customer_account_id=identity.customer_account_id,
            email=identity.email,
        )
        await self._audit(
            actor,
            identity.customer_account_id,
            "support.identity.email_verified",
            "identity",
            identity.id,
        )
        await self._save(identity)

    async def _account(self, account_id: UUID) -> SupportCustomerAccountModel:
        account = await self.repo.first(
            SupportCustomerAccountModel,
            self.tenant_id,
            entity_id=account_id,
        )
        if account is None or not account.is_active:
            self._not_found()
        return account

    async def _category(self, category_id: UUID) -> SupportCategoryModel:
        category = await self.repo.first(
            SupportCategoryModel,
            self.tenant_id,
            entity_id=category_id,
            where=(SupportCategoryModel.is_active.is_(True),),
        )
        if category is None:
            raise HTTPException(status_code=422, detail="Categoria de suporte inválida.")
        return category

    async def _ticket(
        self,
        actor: SupportActor,
        ticket_id: UUID,
        *,
        estimate_context: bool = False,
        for_update: bool = False,
    ) -> SupportTicketModel:
        account_id = actor.customer_account_id if not actor.is_staff else None
        ticket = await self.repo.first(
            SupportTicketModel,
            self.tenant_id,
            customer_account_id=account_id,
            entity_id=ticket_id,
            for_update=for_update,
        )
        if ticket is None:
            self._not_found()
        if actor.is_staff:
            if actor.role == SUPPORT_AGENT and ticket.assigned_to_user_id != actor.actor_id:
                self._deny()
            return ticket
        if actor.customer_account_id != ticket.customer_account_id:
            self._not_found()
        if actor.role == INDIVIDUAL:
            if ticket.requester_identity_id != actor.actor_id:
                self._not_found()
        elif (
            actor.role in {BUSINESS_REQUESTER, BUSINESS_MANAGER}
            and not actor.account_history_granted
        ):
            if ticket.requester_erp_user_id != actor.actor_id:
                self._not_found()
        elif (
            actor.role == BUSINESS_ADMIN
            or actor.account_history_granted
            or actor.role in {BUSINESS_APPROVER, BUSINESS_MANAGER}
            and estimate_context
        ):
            pass
        else:
            self._deny()
        return ticket

    async def _audit(
        self,
        actor: SupportActor,
        account_id: UUID | None,
        event_name: str,
        entity_type: str,
        entity_id: UUID | None,
        event_data: dict[str, object] | None = None,
    ) -> SupportAuditEventModel:
        event = SupportAuditEventModel(
            tenant_id=self.tenant_id,
            customer_account_id=account_id,
            actor_id=actor.actor_id,
            actor_kind=actor.kind,
            event_name=event_name,
            entity_type=entity_type,
            entity_id=entity_id,
            event_data=event_data or {},
        )
        self.repo.session.add(event)
        return event

    async def _change_status(
        self, actor: SupportActor, ticket: SupportTicketModel, new_status: str
    ) -> None:
        previous = ticket.status
        if previous == new_status:
            return
        now = datetime.now(UTC)
        ticket.status = new_status
        if new_status == "RESOLVED":
            ticket.resolved_at = now
        elif new_status == "CLOSED":
            ticket.closed_at = now
        elif previous == "RESOLVED" and new_status == "IN_PROGRESS":
            ticket.resolved_at = None
        elif previous == "CLOSED" and new_status == "IN_PROGRESS":
            ticket.closed_at = None
        ticket.updated_by = actor.actor_id
        await self._audit(
            actor,
            ticket.customer_account_id,
            "support.ticket.status_changed",
            "ticket",
            ticket.id,
            {"from": previous, "to": new_status},
        )

    async def _save(self, *entities: object) -> None:
        self.repo.session.add_all(entities)
        await self.repo.commit()

    async def _windows(self) -> list[BusinessWindow]:
        windows = await self.repo.list(
            SupportBusinessHoursModel,
            self.tenant_id,
            order_by=(SupportBusinessHoursModel.weekday, SupportBusinessHoursModel.window_index),
        )
        return [(item.weekday, item.opens_at, item.closes_at) for item in windows]

    async def _first_response_due(
        self,
        priority: str,
        category_id: UUID,
        created_at: datetime,
    ) -> datetime | None:
        targets = await self.repo.list(
            SupportResponseTargetModel,
            self.tenant_id,
            where=(
                SupportResponseTargetModel.priority == priority,
                (SupportResponseTargetModel.category_id == category_id)
                | (SupportResponseTargetModel.category_id.is_(None)),
            ),
            limit=10,
        )
        targets.sort(key=lambda item: item.category_id == category_id, reverse=True)
        if not targets:
            return None
        windows = await self._windows()
        try:
            ZoneInfo(settings.support_business_timezone)
        except ZoneInfoNotFoundError as exc:
            raise HTTPException(status_code=503, detail="Calendário do suporte inválido.") from exc
        return add_business_minutes(
            created_at,
            targets[0].target_minutes,
            windows,
            settings.support_business_timezone,
        )

    async def _eligible_agents(self, category_id: UUID) -> list[UUID]:
        skills = await self.repo.list(
            SupportAgentSkillModel,
            self.tenant_id,
            where=(SupportAgentSkillModel.category_id == category_id,),
        )
        eligible: list[UUID] = []
        for skill in skills:
            staff = await self.repo.first(
                SupportStaffRoleModel,
                self.tenant_id,
                where=(
                    SupportStaffRoleModel.erp_user_id == skill.erp_user_id,
                    SupportStaffRoleModel.is_active.is_(True),
                ),
            )
            erp_user = None
            if staff is not None:
                erp_user = await self.repo.first(
                    AuthUserModel,
                    staff.erp_tenant_id,
                    entity_id=skill.erp_user_id,
                    where=(AuthUserModel.is_active.is_(True), AuthUserModel.deleted_at.is_(None)),
                )
            if staff is not None and erp_user is not None:
                eligible.append(skill.erp_user_id)
        return eligible

    async def _choose_assignee(self, category_id: UUID) -> UUID | None:
        eligible = await self._eligible_agents(category_id)
        if not eligible:
            return None
        eligible_rows = await self.repo.list(
            SupportStaffRoleModel,
            self.tenant_id,
            where=(
                SupportStaffRoleModel.erp_user_id.in_(eligible),
                SupportStaffRoleModel.is_active.is_(True),
            ),
            order_by=(SupportStaffRoleModel.erp_user_id,),
            limit=None,
            for_update=True,
        )
        eligible = [staff.erp_user_id for staff in eligible_rows]
        if not eligible:
            return None
        tickets = await self.repo.list(
            SupportTicketModel,
            self.tenant_id,
            where=(
                SupportTicketModel.assigned_to_user_id.in_(eligible),
                SupportTicketModel.status.in_(ACTIVE_STATUSES),
            ),
            limit=None,
        )
        workloads = {user_id: 0 for user_id in eligible}
        for ticket in tickets:
            if ticket.assigned_to_user_id in workloads:
                workloads[ticket.assigned_to_user_id] += 1
        return min(eligible, key=lambda user_id: (workloads[user_id], str(user_id)))

    def _requester(self, actor: SupportActor) -> tuple[UUID | None, UUID | None]:
        if actor.role == INDIVIDUAL:
            return actor.actor_id, None
        if actor.role in {BUSINESS_REQUESTER, BUSINESS_ADMIN, BUSINESS_MANAGER}:
            return None, actor.actor_id
        self._deny()

    async def list_categories(self, actor: SupportActor) -> list[SupportCategoryModel]:
        if actor.is_staff:
            return await self.repo.list(
                SupportCategoryModel,
                self.tenant_id,
                where=(SupportCategoryModel.is_active.is_(True),),
                order_by=(SupportCategoryModel.name,),
            )
        if actor.customer_account_id is None:
            self._deny()
        return await self.repo.list(
            SupportCategoryModel,
            self.tenant_id,
            where=(SupportCategoryModel.is_active.is_(True),),
            order_by=(SupportCategoryModel.name,),
        )

    async def list_public_services(self) -> list[SupportCategoryModel]:
        return await self.repo.list(
            SupportCategoryModel,
            self.tenant_id,
            where=(
                SupportCategoryModel.is_active.is_(True),
                SupportCategoryModel.description.is_not(None),
            ),
            order_by=(SupportCategoryModel.name,),
        )

    async def create_category(
        self, actor: SupportActor, code: str, name: str, description: str | None = None
    ) -> SupportCategoryModel:
        self._require_lead(actor)
        category = SupportCategoryModel(
            tenant_id=self.tenant_id,
            code=code.strip(),
            name=name.strip(),
            description=description.strip() if description else None,
        )
        await self._audit(actor, None, "support.category.created", "category", category.id)
        return await self._save_and_return(category)

    async def provision_account(
        self,
        actor: SupportActor,
        account_type: str,
        display_name: str,
        erp_tenant_id: UUID | None,
    ) -> SupportCustomerAccountModel:
        self._require_lead(actor)
        if account_type == "BUSINESS":
            if erp_tenant_id is None or erp_tenant_id == self.tenant_id:
                raise HTTPException(status_code=422, detail="Empresa ERP vinculada inválida.")
            if not await self.repo.company_exists(erp_tenant_id):
                raise HTTPException(status_code=422, detail="Empresa ERP vinculada não encontrada.")
        elif erp_tenant_id is not None:
            raise HTTPException(status_code=422, detail="Conta individual não possui tenant ERP.")
        account = SupportCustomerAccountModel(
            tenant_id=self.tenant_id,
            account_type=account_type,
            display_name=display_name.strip(),
            erp_tenant_id=erp_tenant_id,
        )
        await self._audit(actor, account.id, "support.account.provisioned", "account", account.id)
        return await self._save_and_return(account)

    async def list_accounts(
        self, actor: SupportActor, *, page: int = 1, page_size: int = 50
    ) -> tuple[list[SupportCustomerAccountModel], int]:
        self._require_lead(actor)
        active = (SupportCustomerAccountModel.is_active.is_(True),)
        total = await self.repo.count(
            SupportCustomerAccountModel,
            self.tenant_id,
            where=active,
        )
        accounts = await self.repo.list(
            SupportCustomerAccountModel,
            self.tenant_id,
            where=active,
            order_by=(SupportCustomerAccountModel.display_name,),
            limit=page_size,
            offset=(page - 1) * page_size,
        )
        await self._audit(actor, None, "support.accounts.viewed", "accounts", None)
        await self.repo.commit()
        return accounts, total

    async def list_account_members(
        self, actor: SupportActor, account_id: UUID
    ) -> list[dict[str, object]]:
        self._require_lead(actor)
        account = await self._account(account_id)
        members = await self.repo.list(
            SupportAccountMembershipModel,
            self.tenant_id,
            customer_account_id=account.id,
            where=(SupportAccountMembershipModel.is_active.is_(True),),
            order_by=(
                SupportAccountMembershipModel.role,
                SupportAccountMembershipModel.erp_user_id,
            ),
        )
        results: list[dict[str, object]] = []
        for member in members:
            user = await self.repo.first(
                AuthUserModel,
                member.erp_tenant_id,
                entity_id=member.erp_user_id,
                where=(AuthUserModel.is_active.is_(True), AuthUserModel.deleted_at.is_(None)),
            )
            if user is not None:
                results.append(
                    {
                        "id": member.id,
                        "customer_account_id": member.customer_account_id,
                        "erp_user_id": member.erp_user_id,
                        "erp_tenant_id": member.erp_tenant_id,
                        "role": member.role,
                        "can_view_account_history": member.can_view_account_history,
                        "is_active": member.is_active,
                        "created_at": member.created_at,
                        "email": user.email,
                        "display_name": user.display_name or user.email,
                    }
                )
        await self._audit(
            actor, account.id, "support.account_members.viewed", "account", account.id
        )
        await self.repo.commit()
        return results

    async def list_individual_identities(
        self, actor: SupportActor, account_id: UUID
    ) -> list[SupportIndividualIdentityModel]:
        self._require_lead(actor)
        account = await self._account(account_id)
        if account.account_type != "INDIVIDUAL":
            raise HTTPException(status_code=422, detail="A conta não é individual.")
        identities = await self.repo.list(
            SupportIndividualIdentityModel,
            self.tenant_id,
            customer_account_id=account.id,
            where=(SupportIndividualIdentityModel.is_active.is_(True),),
            order_by=(SupportIndividualIdentityModel.email,),
        )
        await self._audit(actor, account.id, "support.identities.viewed", "account", account.id)
        await self.repo.commit()
        return identities

    async def search_company_candidates(
        self, actor: SupportActor, search: str
    ) -> list[CompanyModel]:
        self._require_lead(actor)
        term = search.strip().lower()
        if len(term) < 3:
            raise HTTPException(status_code=422, detail="Informe ao menos 3 caracteres.")
        companies = await self.repo.search_company_candidates(self.tenant_id, term)
        await self._audit(actor, None, "support.company_candidates.searched", "companies", None)
        await self.repo.commit()
        return companies

    async def search_account_erp_users(
        self, actor: SupportActor, account_id: UUID, search: str
    ) -> list[dict[str, object]]:
        self._require_lead(actor)
        account = await self._account(account_id)
        if account.account_type != "BUSINESS" or account.erp_tenant_id is None:
            raise HTTPException(status_code=422, detail="A conta não possui usuários ERP.")
        term = search.strip().lower()
        if len(term) < 3:
            raise HTTPException(status_code=422, detail="Informe ao menos 3 caracteres.")
        users = await self.repo.list(
            AuthUserModel,
            account.erp_tenant_id,
            where=(
                AuthUserModel.is_active.is_(True),
                AuthUserModel.deleted_at.is_(None),
                func.lower(AuthUserModel.email).contains(term),
            ),
            order_by=(AuthUserModel.email,),
            limit=50,
        )
        await self._audit(
            actor,
            account.id,
            "support.account_erp_users.searched",
            "account",
            account.id,
        )
        await self.repo.commit()
        return [
            {
                "id": user.id,
                "email": user.email,
                "display_name": user.display_name or user.email,
            }
            for user in users
        ]

    async def provision_individual(
        self,
        actor: SupportActor,
        account_id: UUID,
        email: str,
        display_name: str,
        temporary_password: str,
    ) -> SupportIndividualIdentityModel:
        self._require_lead(actor)
        account = await self._account(account_id)
        if account.account_type != "INDIVIDUAL":
            raise HTTPException(status_code=422, detail="Conta não é individual.")
        normalized_email = email.strip().lower()
        existing = await self.repo.first(
            SupportIndividualIdentityModel,
            self.tenant_id,
            where=(func.lower(SupportIndividualIdentityModel.email) == normalized_email,),
        )
        if existing:
            raise HTTPException(status_code=409, detail="Identidade de suporte já existe.")
        try:
            password_hash = self.passwords.hash(temporary_password)
        except (TypeError, ValueError) as exc:
            raise HTTPException(status_code=422, detail="Senha temporária inválida.") from exc
        identity = SupportIndividualIdentityModel(
            tenant_id=self.tenant_id,
            customer_account_id=account.id,
            email=normalized_email,
            password_hash=password_hash,
            display_name=display_name.strip(),
            email_verified_at=datetime.now(UTC),
        )
        await self._audit(
            actor, account.id, "support.identity.provisioned", "identity", identity.id
        )
        return await self._save_and_return(identity)

    async def link_business_member(
        self,
        actor: SupportActor,
        account_id: UUID,
        erp_user_id: UUID,
        erp_tenant_id: UUID,
        role: str,
        can_view_account_history: bool,
    ) -> dict[str, object]:
        self._require_lead(actor)
        account = await self._account(account_id)
        if account.account_type != "BUSINESS" or account.erp_tenant_id != erp_tenant_id:
            self._not_found()
        user = await self.repo.first(
            AuthUserModel,
            erp_tenant_id,
            entity_id=erp_user_id,
            where=(AuthUserModel.is_active.is_(True), AuthUserModel.deleted_at.is_(None)),
        )
        if user is None:
            raise HTTPException(status_code=422, detail="Usuário ERP não encontrado.")
        return await self._save_business_member(
            actor,
            account,
            user,
            role=role,
            can_view_account_history=can_view_account_history,
            event_name="support.account_member.linked",
        )

    async def invite_business_member(
        self, actor: SupportActor, account_id: UUID, email: str
    ) -> dict[str, object]:
        if actor.role != BUSINESS_ADMIN or actor.customer_account_id != account_id:
            self._not_found()
        account = await self._account(account_id)
        if (
            account.account_type != "BUSINESS"
            or account.erp_tenant_id is None
            or actor.erp_tenant_id != account.erp_tenant_id
        ):
            self._not_found()
        user = await self.repo.first(
            AuthUserModel,
            account.erp_tenant_id,
            where=(
                func.lower(AuthUserModel.email) == email.strip().lower(),
                AuthUserModel.is_active.is_(True),
                AuthUserModel.deleted_at.is_(None),
            ),
        )
        if user is None:
            raise HTTPException(
                status_code=404,
                detail="Não foi encontrado um usuário ativo desta empresa com esse email.",
            )
        return await self._save_business_member(
            actor,
            account,
            user,
            role=BUSINESS_REQUESTER,
            can_view_account_history=False,
            event_name="support.account_member.invited",
        )

    async def _save_business_member(
        self,
        actor: SupportActor,
        account: SupportCustomerAccountModel,
        user: AuthUserModel,
        *,
        role: str,
        can_view_account_history: bool,
        event_name: str,
    ) -> dict[str, object]:
        if account.erp_tenant_id is None:
            self._not_found()
        existing = await self.repo.first(
            SupportAccountMembershipModel,
            self.tenant_id,
            where=(SupportAccountMembershipModel.erp_user_id == user.id,),
        )
        if existing is not None and existing.customer_account_id != account.id:
            raise HTTPException(
                status_code=409,
                detail="Este usuário já está vinculado a outra conta de suporte.",
            )
        if existing is None:
            membership = SupportAccountMembershipModel(
                tenant_id=self.tenant_id,
                customer_account_id=account.id,
                erp_user_id=user.id,
                erp_tenant_id=account.erp_tenant_id,
                role=role,
                can_view_account_history=can_view_account_history,
            )
        else:
            existing.role = role
            existing.can_view_account_history = can_view_account_history
            existing.is_active = True
            membership = existing
        await self._audit(actor, account.id, event_name, "membership", membership.id)
        await self._save_and_return(membership)
        return {
            "id": membership.id,
            "customer_account_id": membership.customer_account_id,
            "erp_user_id": membership.erp_user_id,
            "erp_tenant_id": membership.erp_tenant_id,
            "role": membership.role,
            "can_view_account_history": membership.can_view_account_history,
            "is_active": membership.is_active,
            "created_at": membership.created_at,
            "email": user.email,
            "display_name": user.display_name or user.email,
        }

    async def assign_staff_role(
        self, actor: SupportActor, erp_user_id: UUID, erp_tenant_id: UUID, role: str
    ) -> SupportStaffRoleModel:
        if actor.role == SUPPORT_BOOTSTRAP_ROLE:
            if (
                actor.erp_tenant_id != self.tenant_id
                or actor.actor_id != erp_user_id
                or role != SUPPORT_LEAD
            ):
                self._deny()
        elif actor.role != SUPPORT_LEAD:
            self._deny()
        if erp_tenant_id != self.tenant_id:
            raise HTTPException(
                status_code=422,
                detail="A equipe de suporte deve pertencer ao tenant de serviço.",
            )
        user = await self.repo.first(
            AuthUserModel,
            erp_tenant_id,
            entity_id=erp_user_id,
            where=(AuthUserModel.is_active.is_(True), AuthUserModel.deleted_at.is_(None)),
        )
        if user is None:
            raise HTTPException(status_code=422, detail="Usuário ERP não encontrado.")
        existing = await self.repo.first(
            SupportStaffRoleModel,
            self.tenant_id,
            where=(SupportStaffRoleModel.erp_user_id == erp_user_id,),
        )
        if existing is None:
            existing = SupportStaffRoleModel(
                tenant_id=self.tenant_id,
                erp_user_id=erp_user_id,
                erp_tenant_id=erp_tenant_id,
                role=role,
            )
        else:
            existing.role = role
            existing.erp_tenant_id = erp_tenant_id
            existing.is_active = True
        await self._audit(actor, None, "support.staff_role.assigned", "staff_role", existing.id)
        return await self._save_and_return(existing)

    async def list_staff(self, actor: SupportActor) -> list[dict[str, object]]:
        self._require_lead(actor)
        roles = await self.repo.list(
            SupportStaffRoleModel,
            self.tenant_id,
            where=(SupportStaffRoleModel.is_active.is_(True),),
            order_by=(SupportStaffRoleModel.role, SupportStaffRoleModel.erp_user_id),
        )
        staff: list[dict[str, object]] = []
        for role in roles:
            user = await self.repo.first(
                AuthUserModel,
                role.erp_tenant_id,
                entity_id=role.erp_user_id,
                where=(AuthUserModel.is_active.is_(True), AuthUserModel.deleted_at.is_(None)),
            )
            if user is not None:
                staff.append(
                    {
                        "user_id": role.erp_user_id,
                        "email": user.email,
                        "role": role.role,
                        "is_active": role.is_active,
                    }
                )
        await self._audit(actor, None, "support.staff_directory.viewed", "staff_directory", None)
        await self.repo.commit()
        return staff

    async def search_staff_candidates(
        self, actor: SupportActor, search: str
    ) -> list[dict[str, object]]:
        self._require_lead(actor)
        term = search.strip().lower()
        if len(term) < 3:
            raise HTTPException(status_code=422, detail="Informe ao menos 3 caracteres.")
        users = await self.repo.list(
            AuthUserModel,
            self.tenant_id,
            where=(
                AuthUserModel.is_active.is_(True),
                AuthUserModel.deleted_at.is_(None),
                func.lower(AuthUserModel.email).contains(term),
            ),
            order_by=(AuthUserModel.email,),
            limit=50,
        )
        await self._audit(actor, None, "support.staff_candidates.searched", "staff_directory", None)
        await self.repo.commit()
        return [
            {
                "id": user.id,
                "email": user.email,
                "display_name": user.display_name or user.email,
            }
            for user in users
        ]

    async def add_skill(
        self, actor: SupportActor, erp_user_id: UUID, category_id: UUID
    ) -> SupportAgentSkillModel:
        self._require_lead(actor)
        await self._category(category_id)
        staff = await self.repo.first(
            SupportStaffRoleModel,
            self.tenant_id,
            where=(
                SupportStaffRoleModel.erp_user_id == erp_user_id,
                SupportStaffRoleModel.is_active.is_(True),
            ),
        )
        if staff is None:
            raise HTTPException(status_code=422, detail="Atendente não configurado.")
        existing = await self.repo.first(
            SupportAgentSkillModel,
            self.tenant_id,
            where=(
                SupportAgentSkillModel.erp_user_id == erp_user_id,
                SupportAgentSkillModel.category_id == category_id,
            ),
        )
        if existing is not None:
            return existing
        skill = SupportAgentSkillModel(
            tenant_id=self.tenant_id,
            erp_user_id=erp_user_id,
            category_id=category_id,
        )
        await self._audit(actor, None, "support.agent_skill.assigned", "agent_skill", skill.id)
        return await self._save_and_return(skill)

    async def create_equipment(
        self, actor: SupportActor, description: str, serial_number: str | None
    ) -> SupportEquipmentModel:
        if actor.is_staff or actor.customer_account_id is None:
            self._deny()
        account = await self._account(actor.customer_account_id)
        if account.account_type == "BUSINESS" and actor.role not in {
            BUSINESS_REQUESTER,
            BUSINESS_ADMIN,
            BUSINESS_MANAGER,
        }:
            self._deny()
        equipment = SupportEquipmentModel(
            tenant_id=self.tenant_id,
            customer_account_id=account.id,
            description=description.strip(),
            serial_number=serial_number.strip() if serial_number else None,
            created_by=actor.actor_id,
        )
        await self._audit(actor, account.id, "support.equipment.created", "equipment", equipment.id)
        return await self._save_and_return(equipment)

    async def create_ticket(
        self, actor: SupportActor, data: dict[str, object]
    ) -> SupportTicketModel:
        if actor.is_staff or actor.customer_account_id is None:
            self._deny()
        account = await self._account(actor.customer_account_id)
        category_id = data["category_id"]
        if not isinstance(category_id, UUID):
            raise HTTPException(status_code=422, detail="Categoria inválida.")
        await self._category(category_id)
        equipment_id = data.get("equipment_id")
        if equipment_id is not None:
            equipment = await self.repo.first(
                SupportEquipmentModel,
                self.tenant_id,
                customer_account_id=account.id,
                entity_id=equipment_id,
            )
            if equipment is None:
                self._not_found()
        requester_identity_id, requester_erp_user_id = self._requester(actor)
        now = datetime.now(UTC)
        assigned_to = await self._choose_assignee(category_id)
        ticket = SupportTicketModel(
            tenant_id=self.tenant_id,
            customer_account_id=account.id,
            category_id=category_id,
            requester_identity_id=requester_identity_id,
            requester_erp_user_id=requester_erp_user_id,
            assigned_to_user_id=assigned_to,
            title=str(data["title"]).strip(),
            description=str(data["description"]).strip(),
            priority=str(data["priority"]),
            impact=data.get("impact"),
            system_area=data.get("system_area"),
            equipment_id=equipment_id,
            first_response_due_at=await self._first_response_due(
                str(data["priority"]), category_id, now
            ),
            created_by=actor.actor_id,
        )
        self.repo.session.add(ticket)
        await self._audit(actor, account.id, "support.ticket.created", "ticket", ticket.id)
        if assigned_to:
            self.repo.session.add(
                SupportTicketAssignmentModel(
                    tenant_id=self.tenant_id,
                    customer_account_id=account.id,
                    ticket_id=ticket.id,
                    assigned_to_user_id=assigned_to,
                    changed_by_user_id=None,
                    reason="automatic_skill_and_workload_routing",
                )
            )
            await self._audit(
                actor,
                account.id,
                "support.ticket.assigned",
                "ticket",
                ticket.id,
                {"assigned_to": str(assigned_to)},
            )
        await self.repo.commit()
        await self.repo.session.refresh(ticket)
        return ticket

    async def list_tickets(
        self, actor: SupportActor, *, page: int = 1, page_size: int = 50
    ) -> tuple[list[SupportTicketModel], int]:
        where = []
        if actor.is_staff:
            if actor.role == SUPPORT_AGENT:
                categories = await self.repo.list(
                    SupportAgentSkillModel,
                    self.tenant_id,
                    where=(SupportAgentSkillModel.erp_user_id == actor.actor_id,),
                )
                category_ids = [item.category_id for item in categories]
                where.append(
                    (SupportTicketModel.assigned_to_user_id == actor.actor_id)
                    | (
                        SupportTicketModel.assigned_to_user_id.is_(None)
                        & SupportTicketModel.category_id.in_(category_ids)
                    )
                )
        else:
            if actor.customer_account_id is None or actor.role == BUSINESS_APPROVER:
                self._deny()
            if (
                actor.role in {BUSINESS_REQUESTER, BUSINESS_MANAGER}
                and not actor.account_history_granted
            ):
                where.append(SupportTicketModel.requester_erp_user_id == actor.actor_id)
            elif actor.role == INDIVIDUAL:
                where.append(SupportTicketModel.requester_identity_id == actor.actor_id)
            elif actor.role != BUSINESS_ADMIN and not actor.account_history_granted:
                self._deny()
        account_id = actor.customer_account_id if not actor.is_staff else None
        total = await self.repo.count(
            SupportTicketModel,
            self.tenant_id,
            customer_account_id=account_id,
            where=tuple(where),
        )
        results = await self.repo.list(
            SupportTicketModel,
            self.tenant_id,
            customer_account_id=account_id,
            where=tuple(where),
            order_by=(SupportTicketModel.created_at.desc(),),
            limit=page_size,
            offset=(page - 1) * page_size,
        )
        return results, total

    async def get_ticket(self, actor: SupportActor, ticket_id: UUID) -> SupportTicketModel:
        ticket = await self._ticket(actor, ticket_id)
        await self._audit(
            actor, ticket.customer_account_id, "support.ticket.viewed", "ticket", ticket.id
        )
        await self.repo.commit()
        return ticket

    async def claim_ticket(self, actor: SupportActor, ticket_id: UUID) -> SupportTicketModel:
        if not actor.is_staff:
            self._deny()
        ticket = await self._ticket_for_claim(actor, ticket_id)
        if ticket.assigned_to_user_id is not None:
            raise HTTPException(status_code=409, detail="Chamado já possui responsável.")
        if actor.role == SUPPORT_AGENT:
            skill = await self.repo.first(
                SupportAgentSkillModel,
                self.tenant_id,
                where=(
                    SupportAgentSkillModel.erp_user_id == actor.actor_id,
                    SupportAgentSkillModel.category_id == ticket.category_id,
                ),
            )
            if skill is None:
                self._deny("Atendente não possui competência para esta categoria.")
        ticket.assigned_to_user_id = actor.actor_id
        assignment = SupportTicketAssignmentModel(
            tenant_id=self.tenant_id,
            customer_account_id=ticket.customer_account_id,
            ticket_id=ticket.id,
            assigned_to_user_id=actor.actor_id,
            changed_by_user_id=actor.actor_id,
            reason="claimed",
        )
        await self._audit(
            actor, ticket.customer_account_id, "support.ticket.claimed", "ticket", ticket.id
        )
        await self._save(ticket, assignment)
        return ticket

    async def assign_ticket(
        self,
        actor: SupportActor,
        ticket_id: UUID,
        assignee_id: UUID | None,
        reason: str,
    ) -> SupportTicketModel:
        self._require_lead(actor)
        ticket = await self._ticket(actor, ticket_id, for_update=True)
        if assignee_id is not None:
            staff = await self.repo.first(
                SupportStaffRoleModel,
                self.tenant_id,
                where=(
                    SupportStaffRoleModel.erp_user_id == assignee_id,
                    SupportStaffRoleModel.is_active.is_(True),
                ),
            )
            if staff is None:
                raise HTTPException(status_code=422, detail="Atendente não configurado.")
            active_user = await self.repo.first(
                AuthUserModel,
                staff.erp_tenant_id,
                entity_id=assignee_id,
                where=(AuthUserModel.is_active.is_(True), AuthUserModel.deleted_at.is_(None)),
            )
            if active_user is None:
                raise HTTPException(status_code=422, detail="Atendente inativo ou inexistente.")
            has_skill = await self.repo.first(
                SupportAgentSkillModel,
                self.tenant_id,
                where=(
                    SupportAgentSkillModel.erp_user_id == assignee_id,
                    SupportAgentSkillModel.category_id == ticket.category_id,
                ),
            )
            if has_skill is None:
                raise HTTPException(
                    status_code=422,
                    detail="Atendente não possui competência para esta categoria.",
                )
        previous = ticket.assigned_to_user_id
        ticket.assigned_to_user_id = assignee_id
        assignment = SupportTicketAssignmentModel(
            tenant_id=self.tenant_id,
            customer_account_id=ticket.customer_account_id,
            ticket_id=ticket.id,
            assigned_from_user_id=previous,
            assigned_to_user_id=assignee_id,
            changed_by_user_id=actor.actor_id,
            reason=reason,
        )
        await self._audit(
            actor,
            ticket.customer_account_id,
            "support.ticket.reassigned",
            "ticket",
            ticket.id,
            {
                "from": str(previous) if previous else None,
                "to": str(assignee_id) if assignee_id else None,
            },
        )
        await self._save(ticket, assignment)
        return ticket

    async def _ticket_for_claim(self, actor: SupportActor, ticket_id: UUID) -> SupportTicketModel:
        ticket = await self.repo.first(
            SupportTicketModel,
            self.tenant_id,
            entity_id=ticket_id,
            where=(SupportTicketModel.assigned_to_user_id.is_(None),),
            for_update=True,
        )
        if ticket is None:
            self._not_found()
        if ticket.status not in ACTIVE_STATUSES:
            raise HTTPException(status_code=409, detail="Chamado não está disponível na fila.")
        return ticket

    async def update_status(
        self, actor: SupportActor, ticket_id: UUID, new_status: str
    ) -> SupportTicketModel:
        if not actor.is_staff:
            self._deny()
        ticket = await self._ticket(actor, ticket_id, for_update=True)
        if new_status not in STATUS_TRANSITIONS[ticket.status]:
            raise HTTPException(status_code=409, detail="Transição de status não permitida.")
        await self._change_status(actor, ticket, new_status)
        await self._save(ticket)
        return ticket

    async def list_messages(
        self, actor: SupportActor, ticket_id: UUID
    ) -> list[SupportMessageModel]:
        ticket = await self._ticket(actor, ticket_id)
        messages = await self.repo.list(
            SupportMessageModel,
            self.tenant_id,
            customer_account_id=ticket.customer_account_id,
            where=(
                SupportMessageModel.ticket_id == ticket.id,
                SupportMessageModel.is_internal.is_(False)
                if not actor.is_staff
                else SupportMessageModel.ticket_id == ticket.id,
            ),
            order_by=(SupportMessageModel.created_at,),
        )
        await self._audit(
            actor,
            ticket.customer_account_id,
            "support.messages.viewed",
            "ticket",
            ticket.id,
        )
        await self.repo.commit()
        return messages

    async def create_message(
        self, actor: SupportActor, ticket_id: UUID, data: dict[str, object]
    ) -> SupportMessageModel:
        ticket = await self._ticket(actor, ticket_id, for_update=True)
        is_internal = bool(data.get("internal", False))
        if is_internal and not actor.is_staff:
            self._deny()
        if (
            actor.is_staff
            and actor.role == SUPPORT_AGENT
            and ticket.assigned_to_user_id != actor.actor_id
        ):
            self._deny()
        attachment_ids = data.get("attachment_ids", [])
        if not isinstance(attachment_ids, list):
            raise HTTPException(status_code=422, detail="Anexos inválidos.")
        attachments = []
        for attachment_id in attachment_ids:
            attachment = await self.repo.first(
                SupportAttachmentModel,
                self.tenant_id,
                customer_account_id=ticket.customer_account_id,
                entity_id=attachment_id,
            )
            if attachment is None or (
                attachment.ticket_id not in {None, ticket.id}
                or attachment.uploaded_by_id != actor.actor_id
                and attachment.ticket_id is None
            ):
                self._not_found()
            attachment.ticket_id = ticket.id
            attachments.append(attachment)
        message = SupportMessageModel(
            tenant_id=self.tenant_id,
            customer_account_id=ticket.customer_account_id,
            ticket_id=ticket.id,
            actor_id=actor.actor_id,
            actor_kind=actor.kind,
            body=str(data["body"]).strip(),
            is_internal=is_internal,
            created_by=actor.actor_id,
        )
        if actor.is_staff and not is_internal and ticket.first_response_at is None:
            ticket.first_response_at = datetime.now(UTC)
        event_name = "support.message.internal" if is_internal else "support.message.public"
        await self._audit(actor, ticket.customer_account_id, event_name, "message", message.id)
        await self._save(ticket, message, *attachments)
        return message

    async def create_attachment(
        self,
        actor: SupportActor,
        *,
        file_name: str,
        content_type: str,
        content: bytes,
        ticket_id: UUID | None,
    ) -> SupportAttachmentModel:
        if not actor.is_staff and actor.role not in {
            INDIVIDUAL,
            BUSINESS_REQUESTER,
            BUSINESS_ADMIN,
            BUSINESS_MANAGER,
        }:
            self._deny()
        if not content or len(content) > MAX_ATTACHMENT_BYTES:
            raise HTTPException(status_code=413, detail="Anexo vazio ou acima de 10 MB.")
        media_type = content_type.split(";", 1)[0].strip().lower()
        if media_type not in ALLOWED_ATTACHMENT_TYPES:
            raise HTTPException(status_code=415, detail="Tipo de anexo não permitido.")
        clean_name = file_name.replace("\\", "/").split("/")[-1].strip()
        if (
            not clean_name
            or len(clean_name) > 180
            or any(ord(char) < 32 for char in clean_name)
            or any(char in clean_name for char in ('"', "\\"))
        ):
            raise HTTPException(status_code=422, detail="Nome de arquivo inválido.")
        signatures = {
            "image/jpeg": content.startswith(b"\xff\xd8\xff"),
            "image/png": content.startswith(b"\x89PNG\r\n\x1a\n"),
            "image/webp": content.startswith(b"RIFF") and content[8:12] == b"WEBP",
            "application/pdf": content.startswith(b"%PDF-"),
        }
        if media_type in signatures and not signatures[media_type]:
            raise HTTPException(
                status_code=415, detail="Conteúdo do anexo não corresponde ao tipo informado."
            )
        if media_type == "text/plain":
            try:
                content.decode("utf-8")
            except UnicodeDecodeError as exc:
                raise HTTPException(
                    status_code=415, detail="Conteúdo do anexo não corresponde ao tipo informado."
                ) from exc
        if actor.is_staff:
            if ticket_id is None:
                self._deny()
            ticket = await self._ticket(actor, ticket_id)
            account_id = ticket.customer_account_id
        else:
            if ticket_id is not None:
                ticket = await self._ticket(actor, ticket_id)
                account_id = ticket.customer_account_id
            elif actor.customer_account_id is not None:
                account_id = actor.customer_account_id
            else:
                self._deny()
        attachment = SupportAttachmentModel(
            tenant_id=self.tenant_id,
            customer_account_id=account_id,
            ticket_id=ticket_id,
            uploaded_by_id=actor.actor_id,
            file_name=clean_name,
            content_type=media_type,
            size_bytes=len(content),
            content=content,
            created_by=actor.actor_id,
        )
        await self._audit(
            actor, account_id, "support.attachment.uploaded", "attachment", attachment.id
        )
        return await self._save_and_return(attachment)

    async def get_attachment(
        self, actor: SupportActor, attachment_id: UUID
    ) -> SupportAttachmentModel:
        account_id = actor.customer_account_id if not actor.is_staff else None
        attachment = await self.repo.first(
            SupportAttachmentModel,
            self.tenant_id,
            customer_account_id=account_id,
            entity_id=attachment_id,
        )
        if attachment is None:
            self._not_found()
        if attachment.ticket_id:
            await self._ticket(actor, attachment.ticket_id)
        elif (
            actor.is_staff
            or attachment.uploaded_by_id != actor.actor_id
            and actor.role != BUSINESS_ADMIN
        ):
            self._deny()
        await self._audit(
            actor,
            attachment.customer_account_id,
            "support.attachment.accessed",
            "attachment",
            attachment.id,
        )
        await self.repo.commit()
        return attachment

    async def list_equipment(self, actor: SupportActor) -> list[SupportEquipmentModel]:
        if actor.is_staff or actor.customer_account_id is None:
            self._deny()
        if actor.role not in {
            INDIVIDUAL,
            BUSINESS_REQUESTER,
            BUSINESS_ADMIN,
            BUSINESS_MANAGER,
        }:
            self._deny()
        return await self.repo.list(
            SupportEquipmentModel,
            self.tenant_id,
            customer_account_id=actor.customer_account_id,
            order_by=(SupportEquipmentModel.created_at.desc(),),
        )

    async def list_attachments(
        self, actor: SupportActor, ticket_id: UUID
    ) -> list[SupportAttachmentModel]:
        ticket = await self._ticket(actor, ticket_id)
        attachments = await self.repo.list(
            SupportAttachmentModel,
            self.tenant_id,
            customer_account_id=ticket.customer_account_id,
            where=(SupportAttachmentModel.ticket_id == ticket.id,),
            order_by=(SupportAttachmentModel.created_at,),
        )
        await self._audit(
            actor,
            ticket.customer_account_id,
            "support.attachments.viewed",
            "ticket",
            ticket.id,
        )
        await self.repo.commit()
        return attachments

    async def list_repairs(
        self, actor: SupportActor, ticket_id: UUID
    ) -> list[SupportRepairUpdateModel]:
        ticket = await self._ticket(actor, ticket_id)
        return await self.repo.list(
            SupportRepairUpdateModel,
            self.tenant_id,
            customer_account_id=ticket.customer_account_id,
            where=(SupportRepairUpdateModel.ticket_id == ticket.id,),
            order_by=(SupportRepairUpdateModel.created_at,),
        )

    async def create_repair(
        self, actor: SupportActor, ticket_id: UUID, data: dict[str, object]
    ) -> SupportRepairUpdateModel:
        if not actor.is_staff:
            self._deny()
        ticket = await self._ticket(actor, ticket_id, for_update=True)
        equipment = await self.repo.first(
            SupportEquipmentModel,
            self.tenant_id,
            customer_account_id=ticket.customer_account_id,
            entity_id=data["equipment_id"],
        )
        if equipment is None or ticket.equipment_id != equipment.id:
            self._not_found()
        equipment.status = str(data["stage"])
        repair = SupportRepairUpdateModel(
            tenant_id=self.tenant_id,
            customer_account_id=ticket.customer_account_id,
            ticket_id=ticket.id,
            equipment_id=equipment.id,
            stage=str(data["stage"]),
            description=str(data["description"]).strip(),
            parts_note=data.get("parts_note"),
            created_by_id=actor.actor_id,
            created_by=actor.actor_id,
        )
        await self._audit(
            actor, ticket.customer_account_id, "support.repair.updated", "repair", repair.id
        )
        return await self._save_and_return(repair, equipment)

    async def list_estimates(
        self, actor: SupportActor, ticket_id: UUID
    ) -> list[SupportEstimateModel]:
        ticket = await self._ticket(actor, ticket_id, estimate_context=True)
        if actor.role == BUSINESS_APPROVER and not actor.can_view_financial_context:
            self._deny()
        estimates = await self.repo.list(
            SupportEstimateModel,
            self.tenant_id,
            customer_account_id=ticket.customer_account_id,
            where=(SupportEstimateModel.ticket_id == ticket.id,),
            order_by=(SupportEstimateModel.version,),
        )
        await self._audit(
            actor,
            ticket.customer_account_id,
            "support.estimates.viewed",
            "ticket",
            ticket.id,
        )
        await self.repo.commit()
        return estimates

    async def create_estimate(
        self, actor: SupportActor, ticket_id: UUID, data: dict[str, object]
    ) -> SupportEstimateModel:
        if not actor.is_staff:
            self._deny()
        ticket = await self._ticket(actor, ticket_id, for_update=True)
        if ticket.status == "CLOSED":
            raise HTTPException(status_code=409, detail="Chamado encerrado.")
        if ticket.status not in {"IN_PROGRESS", "AWAITING_ESTIMATE_APPROVAL"}:
            raise HTTPException(
                status_code=409,
                detail="O orçamento só pode ser criado durante o atendimento ativo.",
            )
        estimates = await self.repo.list(
            SupportEstimateModel,
            self.tenant_id,
            customer_account_id=ticket.customer_account_id,
            where=(SupportEstimateModel.ticket_id == ticket.id,),
            order_by=(SupportEstimateModel.version.desc(),),
            limit=1,
        )
        estimate = SupportEstimateModel(
            tenant_id=self.tenant_id,
            customer_account_id=ticket.customer_account_id,
            ticket_id=ticket.id,
            version=(estimates[0].version + 1) if estimates else 1,
            description=str(data["description"]).strip(),
            amount=Decimal(str(data["amount"])),
            currency=str(data["currency"]),
            created_by_id=actor.actor_id,
            created_by=actor.actor_id,
        )
        await self._change_status(actor, ticket, "AWAITING_ESTIMATE_APPROVAL")
        self.repo.session.add(ticket)
        await self._audit(
            actor,
            ticket.customer_account_id,
            "support.estimate.version_created",
            "estimate",
            estimate.id,
            {"version": estimate.version},
        )
        return await self._save_and_return(estimate)

    async def decide_estimate(
        self, actor: SupportActor, estimate_id: UUID, decision: str, note: str | None
    ) -> SupportEstimateDecisionModel:
        if not actor.can_approve_estimates or actor.customer_account_id is None:
            self._deny()
        estimate = await self.repo.first(
            SupportEstimateModel,
            self.tenant_id,
            customer_account_id=actor.customer_account_id,
            entity_id=estimate_id,
            for_update=True,
        )
        if estimate is None:
            self._not_found()
        ticket = await self.repo.first(
            SupportTicketModel,
            self.tenant_id,
            customer_account_id=estimate.customer_account_id,
            entity_id=estimate.ticket_id,
            for_update=True,
        )
        if ticket is None:
            self._not_found()
        newest_estimate = await self.repo.first(
            SupportEstimateModel,
            self.tenant_id,
            customer_account_id=estimate.customer_account_id,
            where=(SupportEstimateModel.ticket_id == estimate.ticket_id,),
            order_by=(SupportEstimateModel.version.desc(),),
        )
        if newest_estimate is None or newest_estimate.id != estimate.id:
            raise HTTPException(
                status_code=409, detail="Orçamento substituído por versão mais recente."
            )
        if actor.role == INDIVIDUAL and ticket.requester_identity_id != actor.actor_id:
            self._not_found()
        if actor.role in {BUSINESS_APPROVER, BUSINESS_MANAGER}:
            membership = await self.repo.first(
                SupportAccountMembershipModel,
                self.tenant_id,
                customer_account_id=estimate.customer_account_id,
                where=(SupportAccountMembershipModel.erp_user_id == actor.actor_id,),
            )
            if membership is None or membership.role != actor.role:
                self._deny()
        elif (
            actor.role == BUSINESS_ADMIN and ticket.customer_account_id != actor.customer_account_id
        ):
            self._not_found()
        elif actor.role not in {
            INDIVIDUAL,
            BUSINESS_ADMIN,
            BUSINESS_APPROVER,
            BUSINESS_MANAGER,
        }:
            self._deny()
        prior = await self.repo.first(
            SupportEstimateDecisionModel,
            self.tenant_id,
            customer_account_id=estimate.customer_account_id,
            where=(SupportEstimateDecisionModel.estimate_id == estimate.id,),
        )
        if prior is not None:
            raise HTTPException(status_code=409, detail="Esta versão do orçamento já foi decidida.")
        decision_model = SupportEstimateDecisionModel(
            tenant_id=self.tenant_id,
            customer_account_id=estimate.customer_account_id,
            estimate_id=estimate.id,
            decision=decision,
            decided_by_id=actor.actor_id,
            note=note,
        )
        await self._change_status(actor, ticket, "IN_PROGRESS")
        self.repo.session.add(ticket)
        await self._audit(
            actor,
            estimate.customer_account_id,
            "support.estimate.decided",
            "estimate",
            estimate.id,
            {"decision": decision, "version": estimate.version},
        )
        return await self._save_and_return(decision_model)

    async def queue(self, actor: SupportActor) -> list[SupportTicketModel]:
        if not actor.is_staff:
            self._deny()
        where: list[object] = [SupportTicketModel.status.in_(ACTIVE_STATUSES)]
        if actor.role == SUPPORT_AGENT:
            skills = await self.repo.list(
                SupportAgentSkillModel,
                self.tenant_id,
                where=(SupportAgentSkillModel.erp_user_id == actor.actor_id,),
            )
            category_ids = [skill.category_id for skill in skills]
            where.append(
                (SupportTicketModel.assigned_to_user_id == actor.actor_id)
                | (
                    SupportTicketModel.assigned_to_user_id.is_(None)
                    & SupportTicketModel.category_id.in_(category_ids)
                )
            )
        tickets = await self.repo.list(
            SupportTicketModel,
            self.tenant_id,
            where=tuple(where),
            order_by=(
                case(
                    (SupportTicketModel.priority == "URGENT", 0),
                    (SupportTicketModel.priority == "HIGH", 1),
                    (SupportTicketModel.priority == "NORMAL", 2),
                    else_=3,
                ),
                SupportTicketModel.first_response_due_at.asc().nulls_last(),
                SupportTicketModel.created_at,
            ),
            limit=200,
        )
        await self._audit(actor, None, "support.queue.viewed", "queue", None)
        await self.repo.commit()
        return tickets

    async def pending_estimate_approvals(self, actor: SupportActor) -> list[dict[str, object]]:
        if not actor.can_approve_estimates or actor.customer_account_id is None:
            self._deny()
        where: list[object] = [SupportTicketModel.status == "AWAITING_ESTIMATE_APPROVAL"]
        if actor.role == INDIVIDUAL:
            where.append(SupportTicketModel.requester_identity_id == actor.actor_id)
        elif actor.role not in {
            BUSINESS_ADMIN,
            BUSINESS_APPROVER,
            BUSINESS_MANAGER,
        }:
            self._deny()
        tickets = await self.repo.list(
            SupportTicketModel,
            self.tenant_id,
            customer_account_id=actor.customer_account_id,
            where=tuple(where),
            order_by=(SupportTicketModel.created_at.desc(),),
            limit=100,
        )
        pending: list[dict[str, object]] = []
        for ticket in tickets:
            estimates = await self.repo.list(
                SupportEstimateModel,
                self.tenant_id,
                customer_account_id=ticket.customer_account_id,
                where=(SupportEstimateModel.ticket_id == ticket.id,),
                order_by=(SupportEstimateModel.version.desc(),),
                limit=1,
            )
            if not estimates:
                continue
            estimate = estimates[0]
            pending.append(
                {
                    "ticket_id": ticket.id,
                    "title": ticket.title,
                    "status": ticket.status,
                    "estimate_id": estimate.id,
                    "version": estimate.version,
                    "description": estimate.description,
                    "amount": estimate.amount,
                    "currency": estimate.currency,
                    "created_at": estimate.created_at,
                }
            )
        await self._audit(
            actor,
            actor.customer_account_id,
            "support.estimate_approvals.viewed",
            "estimate_approval_queue",
            None,
        )
        await self.repo.commit()
        return pending

    async def set_response_target(
        self,
        actor: SupportActor,
        priority: str,
        category_id: UUID | None,
        target_minutes: int,
    ) -> SupportResponseTargetModel:
        self._require_lead(actor)
        if category_id is not None:
            await self._category(category_id)
        target = await self.repo.first(
            SupportResponseTargetModel,
            self.tenant_id,
            where=(
                SupportResponseTargetModel.priority == priority,
                SupportResponseTargetModel.category_id == category_id
                if category_id is not None
                else SupportResponseTargetModel.category_id.is_(None),
            ),
        )
        if target is None:
            target = SupportResponseTargetModel(
                tenant_id=self.tenant_id,
                priority=priority,
                category_id=category_id,
                target_minutes=target_minutes,
                created_by=actor.actor_id,
            )
        else:
            target.target_minutes = target_minutes
            target.updated_by = actor.actor_id
        await self._audit(
            actor, None, "support.response_target.updated", "response_target", target.id
        )
        return await self._save_and_return(target)

    async def get_response_targets(self, actor: SupportActor) -> list[SupportResponseTargetModel]:
        self._require_lead(actor)
        return await self.repo.list(
            SupportResponseTargetModel,
            self.tenant_id,
            order_by=(SupportResponseTargetModel.priority, SupportResponseTargetModel.category_id),
        )

    async def set_business_hours(
        self, actor: SupportActor, rows: list[dict[str, object]]
    ) -> list[SupportBusinessHoursModel]:
        self._require_lead(actor)
        parsed: list[tuple[int, int, time, time]] = []
        seen: set[tuple[int, int]] = set()
        for row in rows:
            try:
                opening = time.fromisoformat(str(row["opens_at"]))
                closing = time.fromisoformat(str(row["closes_at"]))
            except ValueError as exc:
                raise HTTPException(status_code=422, detail="Horário comercial inválido.") from exc
            weekday, window_index = int(row["weekday"]), int(row["window_index"])
            if opening >= closing or (weekday, window_index) in seen:
                raise HTTPException(status_code=422, detail="Janela de horário comercial inválida.")
            seen.add((weekday, window_index))
            parsed.append((weekday, window_index, opening, closing))
        for weekday in range(7):
            intervals = sorted(
                (opening, closing) for day, _, opening, closing in parsed if day == weekday
            )
            if any(
                intervals[index - 1][1] > intervals[index][0] for index in range(1, len(intervals))
            ):
                raise HTTPException(
                    status_code=422, detail="Janelas comerciais não podem se sobrepor."
                )
        existing = await self.repo.list(SupportBusinessHoursModel, self.tenant_id)
        for item in existing:
            await self.repo.session.delete(item)
        created = [
            SupportBusinessHoursModel(
                tenant_id=self.tenant_id,
                weekday=weekday,
                window_index=index,
                opens_at=opening,
                closes_at=closing,
                created_by=actor.actor_id,
            )
            for weekday, index, opening, closing in parsed
        ]
        self.repo.session.add_all(created)
        await self._audit(actor, None, "support.business_hours.updated", "business_hours", None)
        await self.repo.commit()
        return created

    async def get_business_hours(self, actor: SupportActor) -> list[SupportBusinessHoursModel]:
        self._require_lead(actor)
        return await self.repo.list(
            SupportBusinessHoursModel,
            self.tenant_id,
            order_by=(SupportBusinessHoursModel.weekday, SupportBusinessHoursModel.window_index),
        )

    async def reports(self, actor: SupportActor) -> dict[str, object]:
        if not actor.is_staff and (
            actor.role not in {INDIVIDUAL, BUSINESS_ADMIN, BUSINESS_REQUESTER}
            and not actor.account_history_granted
        ):
            self._deny()
        account_id = actor.customer_account_id if not actor.is_staff else None
        where: list[object] = []
        if actor.is_staff and actor.role == SUPPORT_AGENT:
            where.append(SupportTicketModel.assigned_to_user_id == actor.actor_id)
        elif actor.role == BUSINESS_REQUESTER and not actor.account_history_granted:
            where.append(SupportTicketModel.requester_erp_user_id == actor.actor_id)
        elif actor.role == INDIVIDUAL:
            where.append(SupportTicketModel.requester_identity_id == actor.actor_id)
        tickets = await self.repo.list(
            SupportTicketModel,
            self.tenant_id,
            customer_account_id=account_id,
            where=tuple(where),
            limit=None,
        )
        await self._audit(actor, account_id, "support.reports.viewed", "report", None)
        await self.repo.commit()
        status_counts: dict[str, int] = {}
        priority_counts: dict[str, int] = {}
        category_counts: dict[str, int] = {}
        response_minutes: list[int] = []
        resolution_minutes: list[int] = []
        open_age_minutes: list[int] = []
        met_response_targets = 0
        breached_response_targets = 0
        windows = await self._windows()
        try:
            ZoneInfo(settings.support_business_timezone)
        except ZoneInfoNotFoundError as exc:
            raise HTTPException(status_code=503, detail="Calendário do suporte inválido.") from exc
        now = datetime.now(UTC)
        status_history = await self.repo.list(
            SupportAuditEventModel,
            self.tenant_id,
            customer_account_id=account_id,
            where=(
                SupportAuditEventModel.event_name == "support.ticket.status_changed",
                SupportAuditEventModel.entity_type == "ticket",
            ),
            order_by=(SupportAuditEventModel.created_at,),
            limit=None,
        )
        events_by_ticket: dict[UUID, list[tuple[datetime, str, str]]] = {}
        for event in status_history:
            if event.entity_id is None:
                continue
            previous = event.event_data.get("from")
            current = event.event_data.get("to")
            if isinstance(previous, str) and isinstance(current, str):
                events_by_ticket.setdefault(event.entity_id, []).append(
                    (event.created_at, previous, current)
                )
        targets = await self.repo.list(SupportResponseTargetModel, self.tenant_id, limit=None)
        targets_by_key = {(target.category_id, target.priority): target for target in targets}
        configured_targets = {
            f"{target.category_id or 'default'}:{target.priority}": target.target_minutes
            for target in targets
        }
        for ticket in tickets:
            events = events_by_ticket.get(ticket.id, [])
            status_counts[ticket.status] = status_counts.get(ticket.status, 0) + 1
            priority_counts[ticket.priority] = priority_counts.get(ticket.priority, 0) + 1
            category_counts[str(ticket.category_id)] = (
                category_counts.get(str(ticket.category_id), 0) + 1
            )
            if ticket.first_response_at and windows:
                elapsed = active_business_minutes(
                    ticket.created_at,
                    ticket.first_response_at,
                    events,
                    windows,
                    settings.support_business_timezone,
                )
                response_minutes.append(elapsed)
                target = targets_by_key.get(
                    (ticket.category_id, ticket.priority)
                ) or targets_by_key.get((None, ticket.priority))
                if target:
                    if elapsed <= target.target_minutes:
                        met_response_targets += 1
                    else:
                        breached_response_targets += 1
            elif windows:
                target = targets_by_key.get(
                    (ticket.category_id, ticket.priority)
                ) or targets_by_key.get((None, ticket.priority))
                if (
                    target
                    and active_business_minutes(
                        ticket.created_at,
                        now,
                        events,
                        windows,
                        settings.support_business_timezone,
                    )
                    > target.target_minutes
                ):
                    breached_response_targets += 1
            if windows:
                cycle_started = ticket.created_at
                cycle_events: list[tuple[datetime, str, str]] = []
                for event in events:
                    changed_at, previous, current = event
                    if current == "RESOLVED":
                        cycle_events.append(event)
                        resolution_minutes.append(
                            active_business_minutes(
                                cycle_started,
                                changed_at,
                                cycle_events,
                                windows,
                                settings.support_business_timezone,
                            )
                        )
                    elif previous == "RESOLVED" and current == "IN_PROGRESS":
                        cycle_started = changed_at
                        cycle_events = [event]
                    else:
                        cycle_events.append(event)
            if windows and ticket.status not in {"CLOSED", "RESOLVED"}:
                open_age_minutes.append(
                    active_business_minutes(
                        ticket.created_at,
                        now,
                        events,
                        windows,
                        settings.support_business_timezone,
                    )
                )
        decisions = await self.repo.list(
            SupportEstimateDecisionModel,
            self.tenant_id,
            customer_account_id=account_id,
            limit=None,
        )
        decision_counts: dict[str, int] = {}
        for decision in decisions:
            decision_counts[decision.decision] = decision_counts.get(decision.decision, 0) + 1
        return {
            "total_tickets": len(tickets),
            "by_status": status_counts,
            "by_priority": priority_counts,
            "by_category": category_counts,
            "average_first_response_business_minutes": (
                sum(response_minutes) / len(response_minutes) if response_minutes else None
            ),
            "average_resolution_business_minutes": (
                sum(resolution_minutes) / len(resolution_minutes) if resolution_minutes else None
            ),
            "average_open_age_business_minutes": (
                sum(open_age_minutes) / len(open_age_minutes) if open_age_minutes else None
            ),
            "first_response_target_met": met_response_targets,
            "first_response_target_breached": breached_response_targets,
            "first_response_targets_minutes": configured_targets,
            "estimate_decisions": decision_counts,
        }

    def _require_lead(self, actor: SupportActor) -> None:
        if actor.role != SUPPORT_LEAD:
            self._deny()

    async def _save_and_return(self, *entities: object) -> object:
        await self._save(*entities)
        return entities[0]
