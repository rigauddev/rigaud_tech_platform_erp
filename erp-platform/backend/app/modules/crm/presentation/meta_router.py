from typing import Annotated

from fastapi import APIRouter, Depends, Request, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_async_session
from app.modules.auth.domain.entities import AuthenticatedUser
from app.modules.auth.presentation.dependencies import get_current_user
from app.modules.crm.application.meta_channels import MetaChannelsService
from app.modules.crm.domain.permissions import can_admin_crm, can_view_crm
from app.shared.api.responses import error_response, success_response

router = APIRouter(prefix="/crm/meta", tags=["CRM Meta Channels"])
SessionDependency = Annotated[AsyncSession, Depends(get_async_session)]
CurrentUserDependency = Annotated[AuthenticatedUser, Depends(get_current_user)]


class MetaChannelRequest(BaseModel):
    provider: str
    display_name: str = Field(min_length=1, max_length=120)
    external_account_id: str = Field(min_length=1, max_length=180)
    access_token: str = Field(min_length=1)
    app_secret: str = Field(min_length=1)
    verify_token: str = Field(min_length=1)
    graph_api_version: str = Field(default="v27.0", pattern=r"^v\d+\.\d+$")


@router.post("/channels", status_code=status.HTTP_201_CREATED)
async def configure_meta_channel(
    payload: MetaChannelRequest, session: SessionDependency, current_user: CurrentUserDependency
):
    if not can_admin_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    try:
        channel, _ = await MetaChannelsService(session).configure(
            tenant_id=current_user.tenant_id,
            actor_id=current_user.id,
            data=payload.model_dump(),
        )
        await session.commit()
    except ValueError:
        return error_response("CRM_META_PROVIDER_INVALID")
    return success_response(
        "CRM_META_CHANNEL_CONFIGURED",
        data={
            "id": str(channel.id),
            "provider": channel.provider,
            "status": channel.status,
            "is_active": False,
        },
        status_code=status.HTTP_201_CREATED,
    )


@router.get("/channels")
async def list_meta_channels(session: SessionDependency, current_user: CurrentUserDependency):
    if not can_view_crm(current_user):
        return error_response("AUTH_FORBIDDEN")
    items = await MetaChannelsService(session).list_channels(current_user.tenant_id)
    return success_response(
        "CRM_META_CHANNELS_RETRIEVED",
        data=[
            {
                "id": str(channel.id),
                "provider": channel.provider,
                "display_name": channel.display_name,
                "external_account_id": channel.external_account_id,
                "status": channel.status,
                "is_active": channel.is_active,
                "graph_api_version": credential.graph_api_version,
                "last_webhook_at": credential.last_webhook_at,
            }
            for channel, credential in items
        ],
    )


@router.get("/webhooks/{provider}")
async def verify_meta_webhook(provider: str, request: Request, session: SessionDependency):
    params = request.query_params
    if params.get("hub.mode") != "subscribe" or not params.get("hub.challenge"):
        return error_response("CRM_META_WEBHOOK_INVALID", status_code=status.HTTP_400_BAD_REQUEST)
    if not await MetaChannelsService(session).verify_subscription(
        provider, params.get("hub.verify_token", "")
    ):
        return error_response("CRM_META_WEBHOOK_INVALID", status_code=status.HTTP_403_FORBIDDEN)
    return int(params["hub.challenge"])


@router.post("/webhooks/{provider}")
async def receive_meta_webhook(provider: str, request: Request, session: SessionDependency):
    accepted, reason = await MetaChannelsService(session).receive_webhook(
        provider, await request.body(), request.headers.get("x-hub-signature-256")
    )
    if accepted:
        await session.commit()
        return success_response("CRM_META_WEBHOOK_RECEIVED", data={"status": reason})
    return error_response("CRM_META_WEBHOOK_INVALID", status_code=status.HTTP_403_FORBIDDEN)
