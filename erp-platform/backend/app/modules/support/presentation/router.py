from typing import Annotated
from urllib.parse import quote
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query, Request, Response
from fastapi.encoders import jsonable_encoder
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.database import get_async_session
from app.modules.support.application.service import MAX_ATTACHMENT_BYTES, SupportService
from app.modules.support.domain.errors import SupportHTTPException
from app.modules.support.infrastructure.repository import SQLAlchemySupportRepository
from app.modules.support.presentation.dependencies import (
    ServiceTenantDependency,
    SupportActorDependency,
    create_support_access_token,
)
from app.modules.support.presentation.schemas import (
    AccountCreateInput,
    AccountMemberInput,
    AssignmentInput,
    BusinessHoursWindowInput,
    BusinessMemberInvitationInput,
    CategoryInput,
    EquipmentCreateInput,
    EstimateCreateInput,
    EstimateDecisionInput,
    IndividualEmailVerificationInput,
    IndividualLoginInput,
    IndividualProvisionInput,
    IndividualRegistrationInput,
    IndividualRegistrationOutput,
    MessageCreateInput,
    RepairCreateInput,
    ResponseTargetInput,
    SkillInput,
    StaffRoleInput,
    SupportAccountOutput,
    SupportActorOutput,
    SupportApiResponse,
    SupportAttachmentOutput,
    SupportBusinessHoursOutput,
    SupportCategoryOutput,
    SupportCompanyCandidateOutput,
    SupportEquipmentOutput,
    SupportErpUserOutput,
    SupportEstimateDecisionOutput,
    SupportEstimateOutput,
    SupportIdentityOutput,
    SupportMembershipOutput,
    SupportMessageOutput,
    SupportPendingEstimateOutput,
    SupportRepairOutput,
    SupportReportsOutput,
    SupportResponseTargetOutput,
    SupportSkillOutput,
    SupportStaffOutput,
    SupportStaffRoleOutput,
    SupportTicketOutput,
    SupportTokenOutput,
    TicketCreateInput,
    TicketStatusInput,
)
from app.shared.api.responses import PaginationMeta, success_response

router = APIRouter(prefix="/support", tags=["Technical Support"])
SessionDependency = Annotated[AsyncSession, Depends(get_async_session)]
REGISTRATION_MESSAGE = "Se o cadastro puder ser concluído, enviaremos um código de verificação."
VERIFICATION_MESSAGE = "Email verificado com sucesso."


def _service(session: AsyncSession, tenant_id: UUID) -> SupportService:
    return SupportService(SQLAlchemySupportRepository(session), tenant_id)


def _encoded(value: object, *, exclude: set[str] | None = None) -> object:
    return jsonable_encoder(value, exclude=exclude or {"password_hash", "content"})


def _ok(value: object, *, exclude: set[str] | None = None, meta: object | None = None):
    return success_response(
        "API_SUCCESS",
        data=_encoded(value, exclude=exclude),
        meta=_encoded(meta) if meta is not None else None,
    )


@router.post(
    "/auth/individual/login",
    response_model=SupportApiResponse[SupportTokenOutput],
)
async def individual_login(
    payload: IndividualLoginInput,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
):
    service = _service(session, tenant_id)
    identity = await service.authenticate_individual(payload.email, payload.password)
    token = create_support_access_token(identity, tenant_id)
    return _ok(
        {
            "access_token": token,
            "token_type": "bearer",
            "expires_in": settings.jwt_access_token_expire_minutes * 60,
        }
    )


@router.post(
    "/auth/individual/register",
    response_model=SupportApiResponse[IndividualRegistrationOutput],
    status_code=202,
)
async def register_individual(
    payload: IndividualRegistrationInput,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
):
    await _service(session, tenant_id).register_individual(
        payload.email, payload.display_name, payload.password
    )
    return _ok({"accepted": True, "message": REGISTRATION_MESSAGE})


@router.post(
    "/auth/individual/verify-email",
    response_model=SupportApiResponse[IndividualRegistrationOutput],
)
async def verify_individual_email(
    payload: IndividualEmailVerificationInput,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
):
    await _service(session, tenant_id).verify_individual_email(payload.email, payload.code)
    return _ok({"accepted": True, "message": VERIFICATION_MESSAGE})


@router.get(
    "/services",
    response_model=SupportApiResponse[list[SupportCategoryOutput]],
)
async def list_public_services(session: SessionDependency, tenant_id: ServiceTenantDependency):
    return _ok(await _service(session, tenant_id).list_public_services())


@router.get(
    "/me",
    response_model=SupportApiResponse[SupportActorOutput],
)
async def support_me(actor: SupportActorDependency):
    return _ok(
        {
            "actor_id": actor.actor_id,
            "actor_kind": actor.kind,
            "role": actor.role,
            "customer_account_id": actor.customer_account_id,
            "is_staff": actor.is_staff,
            "can_view_account": actor.can_view_account,
            "can_approve_estimates": actor.can_approve_estimates,
            "account_history_granted": actor.account_history_granted,
        }
    )


@router.get(
    "/categories",
    response_model=SupportApiResponse[list[SupportCategoryOutput]],
)
async def list_categories(
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    return _ok(await _service(session, tenant_id).list_categories(actor))


@router.post(
    "/categories",
    response_model=SupportApiResponse[SupportCategoryOutput],
)
async def create_category(
    payload: CategoryInput,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    category = await _service(session, tenant_id).create_category(
        actor, payload.code, payload.name, payload.description
    )
    return _ok(category)


@router.post(
    "/accounts",
    response_model=SupportApiResponse[SupportAccountOutput],
)
async def provision_account(
    payload: AccountCreateInput,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    account = await _service(session, tenant_id).provision_account(
        actor, payload.account_type, payload.display_name, payload.erp_tenant_id
    )
    return _ok(account)


@router.get(
    "/accounts",
    response_model=SupportApiResponse[list[SupportAccountOutput]],
)
async def list_support_accounts(
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 50,
):
    accounts, total = await _service(session, tenant_id).list_accounts(
        actor, page=page, page_size=page_size
    )
    return _ok(
        accounts,
        meta=PaginationMeta.from_total(page=page, page_size=page_size, total=total),
    )


@router.get(
    "/accounts/{account_id}/members",
    response_model=SupportApiResponse[list[SupportMembershipOutput]],
)
async def list_account_members(
    account_id: UUID,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    return _ok(await _service(session, tenant_id).list_account_members(actor, account_id))


@router.get(
    "/accounts/{account_id}/identities/individual",
    response_model=SupportApiResponse[list[SupportIdentityOutput]],
)
async def list_individual_identities(
    account_id: UUID,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    return _ok(await _service(session, tenant_id).list_individual_identities(actor, account_id))


@router.get(
    "/accounts/{account_id}/erp-users",
    response_model=SupportApiResponse[list[SupportErpUserOutput]],
)
async def search_account_erp_users(
    account_id: UUID,
    search: Annotated[str, Query(min_length=3, max_length=320)],
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    return _ok(
        await _service(session, tenant_id).search_account_erp_users(actor, account_id, search)
    )


@router.get(
    "/company-candidates",
    response_model=SupportApiResponse[list[SupportCompanyCandidateOutput]],
)
async def search_company_candidates(
    search: Annotated[str, Query(min_length=3, max_length=320)],
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    return _ok(await _service(session, tenant_id).search_company_candidates(actor, search))


@router.post(
    "/accounts/{account_id}/identities/individual",
    response_model=SupportApiResponse[SupportIdentityOutput],
)
async def provision_individual(
    account_id: UUID,
    payload: IndividualProvisionInput,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    identity = await _service(session, tenant_id).provision_individual(
        actor,
        account_id,
        payload.email,
        payload.display_name,
        payload.temporary_password,
    )
    return _ok(identity, exclude={"password_hash", "content"})


@router.post(
    "/accounts/{account_id}/members",
    response_model=SupportApiResponse[SupportMembershipOutput],
)
async def link_business_member(
    account_id: UUID,
    payload: AccountMemberInput,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    member = await _service(session, tenant_id).link_business_member(
        actor,
        account_id,
        payload.erp_user_id,
        payload.erp_tenant_id,
        payload.role,
        payload.can_view_account_history,
    )
    return _ok(member)


@router.post(
    "/accounts/{account_id}/members/invite",
    response_model=SupportApiResponse[SupportMembershipOutput],
)
async def invite_business_member(
    account_id: UUID,
    payload: BusinessMemberInvitationInput,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    member = await _service(session, tenant_id).invite_business_member(
        actor, account_id, payload.email
    )
    return _ok(member)


@router.get(
    "/staff",
    response_model=SupportApiResponse[list[SupportStaffOutput]],
)
async def list_support_staff(
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    return _ok(await _service(session, tenant_id).list_staff(actor))


@router.get(
    "/staff/candidates",
    response_model=SupportApiResponse[list[SupportErpUserOutput]],
)
async def search_support_staff_candidates(
    search: Annotated[str, Query(min_length=3, max_length=320)],
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    return _ok(await _service(session, tenant_id).search_staff_candidates(actor, search))


@router.put(
    "/staff/roles",
    response_model=SupportApiResponse[SupportStaffRoleOutput],
)
async def assign_staff_role(
    payload: StaffRoleInput,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    role = await _service(session, tenant_id).assign_staff_role(
        actor, payload.erp_user_id, payload.erp_tenant_id, payload.role
    )
    return _ok(role)


@router.post(
    "/staff/skills",
    response_model=SupportApiResponse[SupportSkillOutput],
)
async def add_skill(
    payload: SkillInput,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    skill = await _service(session, tenant_id).add_skill(
        actor, payload.erp_user_id, payload.category_id
    )
    return _ok(skill)


@router.post(
    "/equipment",
    response_model=SupportApiResponse[SupportEquipmentOutput],
)
async def create_equipment(
    payload: EquipmentCreateInput,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    equipment = await _service(session, tenant_id).create_equipment(
        actor, payload.description, payload.serial_number
    )
    return _ok(equipment)


@router.get(
    "/equipment",
    response_model=SupportApiResponse[list[SupportEquipmentOutput]],
)
async def list_equipment(
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    return _ok(await _service(session, tenant_id).list_equipment(actor))


@router.get(
    "/tickets",
    response_model=SupportApiResponse[list[SupportTicketOutput]],
)
async def list_tickets(
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 50,
):
    tickets, total = await _service(session, tenant_id).list_tickets(
        actor, page=page, page_size=page_size
    )
    return _ok(
        tickets,
        meta=PaginationMeta.from_total(page=page, page_size=page_size, total=total),
    )


@router.post(
    "/tickets",
    response_model=SupportApiResponse[SupportTicketOutput],
)
async def create_ticket(
    payload: TicketCreateInput,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    ticket = await _service(session, tenant_id).create_ticket(actor, payload.model_dump())
    return _ok(ticket)


@router.get(
    "/tickets/{ticket_id}",
    response_model=SupportApiResponse[SupportTicketOutput],
)
async def get_ticket(
    ticket_id: UUID,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    return _ok(await _service(session, tenant_id).get_ticket(actor, ticket_id))


@router.post(
    "/tickets/{ticket_id}/claim",
    response_model=SupportApiResponse[SupportTicketOutput],
)
async def claim_ticket(
    ticket_id: UUID,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    return _ok(await _service(session, tenant_id).claim_ticket(actor, ticket_id))


@router.put(
    "/tickets/{ticket_id}/assignment",
    response_model=SupportApiResponse[SupportTicketOutput],
)
async def assign_ticket(
    ticket_id: UUID,
    payload: AssignmentInput,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    ticket = await _service(session, tenant_id).assign_ticket(
        actor, ticket_id, payload.erp_user_id, payload.reason
    )
    return _ok(ticket)


@router.patch(
    "/tickets/{ticket_id}/status",
    response_model=SupportApiResponse[SupportTicketOutput],
)
async def update_ticket_status(
    ticket_id: UUID,
    payload: TicketStatusInput,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    ticket = await _service(session, tenant_id).update_status(actor, ticket_id, payload.status)
    return _ok(ticket)


@router.get(
    "/tickets/{ticket_id}/messages",
    response_model=SupportApiResponse[list[SupportMessageOutput]],
)
async def list_messages(
    ticket_id: UUID,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    return _ok(await _service(session, tenant_id).list_messages(actor, ticket_id))


@router.post(
    "/tickets/{ticket_id}/messages",
    response_model=SupportApiResponse[SupportMessageOutput],
)
async def create_message(
    ticket_id: UUID,
    payload: MessageCreateInput,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    message = await _service(session, tenant_id).create_message(
        actor, ticket_id, payload.model_dump()
    )
    return _ok(message)


@router.post(
    "/attachments",
    response_model=SupportApiResponse[SupportAttachmentOutput],
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {
                media_type: {"schema": {"type": "string", "format": "binary"}}
                for media_type in (
                    "image/jpeg",
                    "image/png",
                    "image/webp",
                    "application/pdf",
                    "text/plain",
                )
            },
        }
    },
)
async def upload_attachment(
    request: Request,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
    file_name: Annotated[str, Header(alias="X-File-Name", min_length=1, max_length=180)],
    ticket_id: UUID | None = None,
):
    content_length = request.headers.get("content-length")
    if content_length and content_length.isdigit() and int(content_length) > MAX_ATTACHMENT_BYTES:
        raise SupportHTTPException(status_code=413, detail="Anexo acima de 10 MB.")
    content = bytearray()
    async for chunk in request.stream():
        content.extend(chunk)
        if len(content) > MAX_ATTACHMENT_BYTES:
            raise SupportHTTPException(status_code=413, detail="Anexo acima de 10 MB.")
    attachment = await _service(session, tenant_id).create_attachment(
        actor,
        file_name=file_name,
        content_type=request.headers.get("content-type", ""),
        content=bytes(content),
        ticket_id=ticket_id,
    )
    return _ok(attachment, exclude={"password_hash", "content"})


@router.get(
    "/attachments/{attachment_id}",
    responses={
        200: {
            "content": {
                "application/octet-stream": {"schema": {"type": "string", "format": "binary"}}
            }
        }
    },
)
async def download_attachment(
    attachment_id: UUID,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    attachment = await _service(session, tenant_id).get_attachment(actor, attachment_id)
    file_name = quote(attachment.file_name, safe="")
    return Response(
        content=attachment.content,
        media_type=attachment.content_type,
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{file_name}",
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "private, no-store",
        },
    )


@router.get(
    "/tickets/{ticket_id}/attachments",
    response_model=SupportApiResponse[list[SupportAttachmentOutput]],
)
async def list_attachments(
    ticket_id: UUID,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    return _ok(await _service(session, tenant_id).list_attachments(actor, ticket_id))


@router.get(
    "/tickets/{ticket_id}/repairs",
    response_model=SupportApiResponse[list[SupportRepairOutput]],
)
async def list_repairs(
    ticket_id: UUID,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    return _ok(await _service(session, tenant_id).list_repairs(actor, ticket_id))


@router.post(
    "/tickets/{ticket_id}/repairs",
    response_model=SupportApiResponse[SupportRepairOutput],
)
async def create_repair(
    ticket_id: UUID,
    payload: RepairCreateInput,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    repair = await _service(session, tenant_id).create_repair(
        actor, ticket_id, payload.model_dump()
    )
    return _ok(repair)


@router.get(
    "/tickets/{ticket_id}/estimates",
    response_model=SupportApiResponse[list[SupportEstimateOutput]],
)
async def list_estimates(
    ticket_id: UUID,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    estimates = await _service(session, tenant_id).list_estimates(actor, ticket_id)
    return _ok(estimates)


@router.post(
    "/tickets/{ticket_id}/estimates",
    response_model=SupportApiResponse[SupportEstimateOutput],
)
async def create_estimate(
    ticket_id: UUID,
    payload: EstimateCreateInput,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    estimate = await _service(session, tenant_id).create_estimate(
        actor, ticket_id, payload.model_dump()
    )
    return _ok(estimate)


@router.post(
    "/estimates/{estimate_id}/decision",
    response_model=SupportApiResponse[SupportEstimateDecisionOutput],
)
async def decide_estimate(
    estimate_id: UUID,
    payload: EstimateDecisionInput,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    decision = await _service(session, tenant_id).decide_estimate(
        actor, estimate_id, payload.decision, payload.note
    )
    return _ok(decision)


@router.get(
    "/queue",
    response_model=SupportApiResponse[list[SupportTicketOutput]],
)
async def support_queue(
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    return _ok(await _service(session, tenant_id).queue(actor))


@router.get(
    "/estimates/pending",
    response_model=SupportApiResponse[list[SupportPendingEstimateOutput]],
)
async def pending_estimate_approvals(
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    return _ok(await _service(session, tenant_id).pending_estimate_approvals(actor))


@router.get(
    "/reports",
    response_model=SupportApiResponse[SupportReportsOutput],
)
async def support_reports(
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    return _ok(await _service(session, tenant_id).reports(actor))


@router.put(
    "/response-targets",
    response_model=SupportApiResponse[SupportResponseTargetOutput],
)
async def configure_response_target(
    payload: ResponseTargetInput,
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    target = await _service(session, tenant_id).set_response_target(
        actor, payload.priority, payload.category_id, payload.target_minutes
    )
    return _ok(target)


@router.get(
    "/response-targets",
    response_model=SupportApiResponse[list[SupportResponseTargetOutput]],
)
async def list_response_targets(
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    return _ok(await _service(session, tenant_id).get_response_targets(actor))


@router.put(
    "/business-hours",
    response_model=SupportApiResponse[list[SupportBusinessHoursOutput]],
)
async def configure_business_hours(
    payload: list[BusinessHoursWindowInput],
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    rows = [item.model_dump() for item in payload]
    return _ok(await _service(session, tenant_id).set_business_hours(actor, rows))


@router.get(
    "/business-hours",
    response_model=SupportApiResponse[list[SupportBusinessHoursOutput]],
)
async def list_business_hours(
    session: SessionDependency,
    tenant_id: ServiceTenantDependency,
    actor: SupportActorDependency,
):
    return _ok(await _service(session, tenant_id).get_business_hours(actor))
