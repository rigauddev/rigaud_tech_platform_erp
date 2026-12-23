from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_async_session
from app.modules.audit.application.service import AuditEventInput, AuditService
from app.modules.audit.infrastructure.repositories import SQLAlchemyAuditEventRepository
from app.modules.auth.domain.entities import AuthenticatedUser
from app.modules.auth.presentation.dependencies import get_current_user
from app.modules.crm.application.inbox_service import CRMInboxService
from app.modules.crm.application.sales_service import CRMSalesService
from app.modules.crm.application.service import CRMSettingsService, CRMSettingsUpdate
from app.modules.crm.domain.permissions import can_admin_crm, can_view_crm
from app.modules.crm.infrastructure.repository import SQLAlchemyCRMSettingsRepository
from app.modules.crm.presentation.inbox_schemas import (
    AssignConversationRequest,
    ConversationCreateRequest,
    ConversationResponse,
    ConversationUpdateRequest,
    ExternalContactCreateRequest,
    MessageCreateRequest,
    MessageResponse,
)
from app.modules.crm.presentation.sales_schemas import (
    ActivityCreateRequest,
    LeadCreateRequest,
    LeadResponse,
    LeadUpdateRequest,
    OpportunityCreateRequest,
    OpportunityResponse,
    OpportunityStageRequest,
    PipelineCreateRequest,
    PipelineResponse,
    SourceCreateRequest,
    SourceResponse,
)
from app.modules.crm.presentation.schemas import CRMSettingsResponse, CRMSettingsUpdateRequest
from app.shared.api.responses import PaginationMeta, error_response, success_response

router = APIRouter(prefix="/crm", tags=["CRM"])
SessionDependency = Annotated[AsyncSession, Depends(get_async_session)]
CurrentUserDependency = Annotated[AuthenticatedUser, Depends(get_current_user)]
PageQuery = Annotated[int, Query(ge=1)]
PageSizeQuery = Annotated[int, Query(ge=1, le=100)]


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


def _sales(session: AsyncSession, user: AuthenticatedUser) -> CRMSalesService:
    return CRMSalesService(session, user.tenant_id)


def _lead(item) -> dict:
    return LeadResponse.model_validate(item, from_attributes=True).model_dump(mode="json")


def _opportunity(item) -> dict:
    return OpportunityResponse.model_validate(item, from_attributes=True).model_dump(mode="json")


def _conversation(item) -> dict:
    return ConversationResponse.model_validate(item, from_attributes=True).model_dump(mode="json")


def _message(item) -> dict:
    return MessageResponse.model_validate(item, from_attributes=True).model_dump(mode="json")


def _inbox(session: AsyncSession, user: AuthenticatedUser) -> CRMInboxService:
    return CRMInboxService(session, user.tenant_id)


@router.post("/channel-accounts", status_code=status.HTTP_201_CREATED)
async def create_channel_account(
    payload: dict, session: SessionDependency, current_user: CurrentUserDependency
):
    if not can_admin_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    required = {"provider", "display_name", "external_account_id"}
    if not required.issubset(payload):
        return error_response("CRM_CHANNEL_INVALID_DATA")
    channel = await _inbox(session, current_user).create_channel(
        provider=payload["provider"],
        display_name=payload["display_name"],
        external_account_id=payload["external_account_id"],
        actor_id=current_user.id,
    )
    await session.commit()
    return success_response(
        "CRM_CHANNEL_CREATED",
        data={
            "id": str(channel.id),
            "provider": channel.provider,
            "display_name": channel.display_name,
            "status": channel.status,
            "is_active": channel.is_active,
        },
    )


@router.post("/external-contacts", status_code=status.HTTP_201_CREATED)
async def create_external_contact(
    payload: ExternalContactCreateRequest,
    session: SessionDependency,
    current_user: CurrentUserDependency,
):
    if not can_admin_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    contact = await _inbox(session, current_user).create_contact(data=payload.model_dump())
    await session.commit()
    return success_response(
        "CRM_EXTERNAL_CONTACT_CREATED",
        data={
            "id": str(contact.id),
            "external_contact_id": contact.external_contact_id,
            "display_name": contact.display_name,
        },
    )


@router.post(
    "/conversations", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED
)
async def create_conversation(
    payload: ConversationCreateRequest,
    session: SessionDependency,
    current_user: CurrentUserDependency,
):
    if not can_admin_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    conversation = await _inbox(session, current_user).create_conversation(
        data=payload.model_dump(), actor_id=current_user.id
    )
    await session.commit()
    return success_response("CRM_CONVERSATION_CREATED", data=_conversation(conversation))


@router.get("/conversations", response_model=list[ConversationResponse])
async def list_conversations(
    session: SessionDependency,
    current_user: CurrentUserDependency,
    page: PageQuery = 1,
    page_size: PageSizeQuery = 20,
    conversation_status: str | None = Query(default=None, alias="status"),
):
    if not can_view_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    items = await _inbox(session, current_user).list_conversations(
        page=page, page_size=page_size, status=conversation_status
    )
    return success_response(
        "CRM_CONVERSATION_LIST_RETRIEVED",
        data=[_conversation(item) for item in items],
        meta=PaginationMeta.from_total(page=page, page_size=page_size, total=len(items)),
    )


@router.get("/conversations/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: UUID, session: SessionDependency, current_user: CurrentUserDependency
):
    if not can_view_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    conversation = await _inbox(session, current_user).get_conversation(conversation_id)
    if conversation is None:
        return error_response("CRM_CONVERSATION_NOT_FOUND")
    return success_response("CRM_CONVERSATION_RETRIEVED", data=_conversation(conversation))


@router.get("/conversations/{conversation_id}/messages", response_model=list[MessageResponse])
async def list_messages(
    conversation_id: UUID,
    session: SessionDependency,
    current_user: CurrentUserDependency,
    page: PageQuery = 1,
    page_size: PageSizeQuery = 50,
):
    if not can_view_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    service = _inbox(session, current_user)
    if await service.get_conversation(conversation_id) is None:
        return error_response("CRM_CONVERSATION_NOT_FOUND")
    items = await service.list_messages(conversation_id, page=page, page_size=page_size)
    return success_response(
        "CRM_MESSAGE_LIST_RETRIEVED",
        data=[_message(item) for item in items],
        meta=PaginationMeta.from_total(page=page, page_size=page_size, total=len(items)),
    )


@router.post(
    "/conversations/{conversation_id}/messages",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_message(
    conversation_id: UUID,
    payload: MessageCreateRequest,
    session: SessionDependency,
    current_user: CurrentUserDependency,
):
    if not can_admin_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    service = _inbox(session, current_user)
    conversation = await service.get_conversation(conversation_id)
    if conversation is None:
        return error_response("CRM_CONVERSATION_NOT_FOUND")
    message, created = await service.add_message(
        conversation, data=payload.model_dump(), author_user_id=current_user.id, internal=False
    )
    await session.commit()
    return success_response(
        "CRM_MESSAGE_CREATED" if created else "CRM_MESSAGE_DUPLICATE",
        data=_message(message),
        status_code=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
    )


@router.post(
    "/conversations/{conversation_id}/notes",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_note(
    conversation_id: UUID,
    payload: MessageCreateRequest,
    session: SessionDependency,
    current_user: CurrentUserDependency,
):
    if not can_admin_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    service = _inbox(session, current_user)
    conversation = await service.get_conversation(conversation_id)
    if conversation is None:
        return error_response("CRM_CONVERSATION_NOT_FOUND")
    message, _ = await service.add_message(
        conversation,
        data={
            "body": payload.body,
            "message_type": "NOTE",
            "direction": "INTERNAL",
            "status": "INTERNAL",
            "external_message_id": None,
        },
        author_user_id=current_user.id,
        internal=True,
    )
    await session.commit()
    return success_response("CRM_NOTE_CREATED", data=_message(message))


@router.post("/conversations/{conversation_id}/assign", response_model=ConversationResponse)
async def assign_conversation(
    conversation_id: UUID,
    payload: AssignConversationRequest,
    session: SessionDependency,
    current_user: CurrentUserDependency,
):
    if not can_admin_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    service = _inbox(session, current_user)
    conversation = await service.get_conversation(conversation_id)
    if conversation is None:
        return error_response("CRM_CONVERSATION_NOT_FOUND")
    await service.assign(
        conversation, user_id=payload.assigned_to_user_id, actor_id=current_user.id
    )
    await session.commit()
    return success_response("CRM_CONVERSATION_ASSIGNED", data=_conversation(conversation))


@router.patch("/conversations/{conversation_id}", response_model=ConversationResponse)
async def update_conversation(
    conversation_id: UUID,
    payload: ConversationUpdateRequest,
    session: SessionDependency,
    current_user: CurrentUserDependency,
):
    if not can_admin_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    service = _inbox(session, current_user)
    conversation = await service.get_conversation(conversation_id)
    if conversation is None:
        return error_response("CRM_CONVERSATION_NOT_FOUND")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(conversation, field, value)
    conversation.updated_by = current_user.id
    await session.commit()
    return success_response("CRM_CONVERSATION_UPDATED", data=_conversation(conversation))


@router.post("/sources", response_model=SourceResponse, status_code=status.HTTP_201_CREATED)
async def create_source(
    payload: SourceCreateRequest, session: SessionDependency, current_user: CurrentUserDependency
):
    if not can_admin_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    source = await _sales(session, current_user).add_source(
        code=payload.code, name=payload.name, actor_id=current_user.id
    )
    await session.commit()
    return success_response(
        "CRM_SOURCE_CREATED",
        data=SourceResponse.model_validate(source, from_attributes=True).model_dump(mode="json"),
    )


@router.get("/sources", response_model=list[SourceResponse])
async def list_sources(session: SessionDependency, current_user: CurrentUserDependency):
    if not can_view_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    items = await _sales(session, current_user).list_sources()
    return success_response(
        "CRM_SOURCE_LIST_RETRIEVED",
        data=[
            SourceResponse.model_validate(item, from_attributes=True).model_dump(mode="json")
            for item in items
        ],
    )


@router.post("/pipelines", response_model=PipelineResponse, status_code=status.HTTP_201_CREATED)
async def create_pipeline(
    payload: PipelineCreateRequest, session: SessionDependency, current_user: CurrentUserDependency
):
    if not can_admin_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    pipeline = await _sales(session, current_user).add_pipeline(
        name=payload.name, stages=payload.stages, actor_id=current_user.id
    )
    await session.commit()
    stages = await _sales(session, current_user).list_pipelines()
    _, pipeline_stages = next(item for item in stages if item[0].id == pipeline.id)
    data = PipelineResponse(
        id=pipeline.id,
        tenant_id=pipeline.tenant_id,
        name=pipeline.name,
        is_active=pipeline.is_active,
        stages=[
            {
                "id": stage.id,
                "name": stage.name,
                "position": stage.position,
                "probability": stage.probability,
                "is_closed": stage.is_closed,
            }
            for stage in pipeline_stages
        ],
    ).model_dump(mode="json")
    return success_response("CRM_PIPELINE_CREATED", data=data)


@router.get("/pipelines", response_model=list[PipelineResponse])
async def list_pipelines(session: SessionDependency, current_user: CurrentUserDependency):
    if not can_view_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    items = await _sales(session, current_user).list_pipelines()
    data = [
        PipelineResponse(
            id=pipeline.id,
            tenant_id=pipeline.tenant_id,
            name=pipeline.name,
            is_active=pipeline.is_active,
            stages=[
                {
                    "id": stage.id,
                    "name": stage.name,
                    "position": stage.position,
                    "probability": stage.probability,
                    "is_closed": stage.is_closed,
                }
                for stage in stages
            ],
        ).model_dump(mode="json")
        for pipeline, stages in items
    ]
    return success_response("CRM_PIPELINE_LIST_RETRIEVED", data=data)


@router.post("/leads", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
async def create_lead(
    payload: LeadCreateRequest, session: SessionDependency, current_user: CurrentUserDependency
):
    if not can_admin_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    lead = await _sales(session, current_user).create_lead(
        data=payload.model_dump(), actor_id=current_user.id
    )
    await session.commit()
    return success_response("CRM_LEAD_CREATED", data=_lead(lead))


@router.get("/leads", response_model=list[LeadResponse])
async def list_leads(
    session: SessionDependency,
    current_user: CurrentUserDependency,
    page: PageQuery = 1,
    page_size: PageSizeQuery = 20,
    search: str | None = Query(default=None, max_length=120),
    lead_status: str | None = Query(default=None, alias="status"),
):
    if not can_view_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    items = await _sales(session, current_user).list_leads(
        page=page, page_size=page_size, search=search, status=lead_status
    )
    return success_response(
        "CRM_LEAD_LIST_RETRIEVED",
        data=[_lead(item) for item in items],
        meta=PaginationMeta.from_total(page=page, page_size=page_size, total=len(items)),
    )


@router.patch("/leads/{lead_id}", response_model=LeadResponse)
async def update_lead(
    lead_id: UUID,
    payload: LeadUpdateRequest,
    session: SessionDependency,
    current_user: CurrentUserDependency,
):
    if not can_admin_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    service = _sales(session, current_user)
    lead = await service.get_lead(lead_id)
    if lead is None:
        return error_response("CRM_LEAD_NOT_FOUND")
    await service.update_lead(lead, payload.model_dump(exclude_unset=True), current_user.id)
    await session.commit()
    return success_response("CRM_LEAD_UPDATED", data=_lead(lead))


@router.post(
    "/opportunities", response_model=OpportunityResponse, status_code=status.HTTP_201_CREATED
)
async def create_opportunity(
    payload: OpportunityCreateRequest,
    session: SessionDependency,
    current_user: CurrentUserDependency,
):
    if not can_admin_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    opportunity = await _sales(session, current_user).create_opportunity(
        data=payload.model_dump(), actor_id=current_user.id
    )
    await session.commit()
    return success_response("CRM_OPPORTUNITY_CREATED", data=_opportunity(opportunity))


@router.get("/opportunities", response_model=list[OpportunityResponse])
async def list_opportunities(
    session: SessionDependency,
    current_user: CurrentUserDependency,
    page: PageQuery = 1,
    page_size: PageSizeQuery = 20,
    opportunity_status: str | None = Query(default=None, alias="status"),
):
    if not can_view_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    items = await _sales(session, current_user).list_opportunities(
        page=page, page_size=page_size, status=opportunity_status
    )
    return success_response(
        "CRM_OPPORTUNITY_LIST_RETRIEVED",
        data=[_opportunity(item) for item in items],
        meta=PaginationMeta.from_total(page=page, page_size=page_size, total=len(items)),
    )


@router.patch("/opportunities/{opportunity_id}/stage", response_model=OpportunityResponse)
async def move_opportunity(
    opportunity_id: UUID,
    payload: OpportunityStageRequest,
    session: SessionDependency,
    current_user: CurrentUserDependency,
):
    if not can_admin_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    opportunity = await _sales(session, current_user).move_opportunity(
        opportunity_id,
        stage_id=payload.stage_id,
        status=payload.status,
        lost_reason=payload.lost_reason,
        actor_id=current_user.id,
    )
    if opportunity is None:
        return error_response("CRM_OPPORTUNITY_NOT_FOUND")
    await session.commit()
    return success_response("CRM_OPPORTUNITY_STAGE_UPDATED", data=_opportunity(opportunity))


@router.post("/activities", status_code=status.HTTP_201_CREATED)
async def create_activity(
    payload: ActivityCreateRequest, session: SessionDependency, current_user: CurrentUserDependency
):
    if not can_admin_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    if payload.lead_id is None and payload.opportunity_id is None:
        return error_response("CRM_ACTIVITY_TARGET_REQUIRED")
    activity = await _sales(session, current_user).create_activity(
        data=payload.model_dump(), actor_id=current_user.id
    )
    await session.commit()
    return success_response(
        "CRM_ACTIVITY_CREATED",
        data={
            "id": str(activity.id),
            "tenant_id": str(activity.tenant_id),
            "title": activity.title,
            "activity_type": activity.activity_type,
        },
    )
