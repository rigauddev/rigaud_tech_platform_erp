from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.crm.infrastructure.inbox_models import (
    CRMChannelAccountModel,
    CRMConversationAssignmentHistoryModel,
    CRMConversationMessageModel,
    CRMConversationModel,
    CRMExternalContactModel,
)


class CRMInboxService:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self.session = session
        self.tenant_id = tenant_id

    async def create_channel(
        self, *, provider: str, display_name: str, external_account_id: str, actor_id: UUID
    ):
        channel = CRMChannelAccountModel(
            tenant_id=self.tenant_id,
            provider=provider.upper(),
            display_name=display_name,
            external_account_id=external_account_id,
            created_by=actor_id,
            updated_by=actor_id,
        )
        self.session.add(channel)
        await self.session.flush()
        return channel

    async def create_contact(self, *, data: dict):
        contact = CRMExternalContactModel(tenant_id=self.tenant_id, **data)
        self.session.add(contact)
        await self.session.flush()
        return contact

    async def create_conversation(self, *, data: dict, actor_id: UUID):
        conversation = CRMConversationModel(
            tenant_id=self.tenant_id, created_by=actor_id, updated_by=actor_id, **data
        )
        self.session.add(conversation)
        await self.session.flush()
        return conversation

    async def get_conversation(self, conversation_id: UUID):
        return (
            await self.session.execute(
                select(CRMConversationModel).where(
                    CRMConversationModel.id == conversation_id,
                    CRMConversationModel.tenant_id == self.tenant_id,
                    CRMConversationModel.deleted_at.is_(None),
                )
            )
        ).scalar_one_or_none()

    async def list_conversations(self, *, page: int, page_size: int, status: str | None):
        query = select(CRMConversationModel).where(
            CRMConversationModel.tenant_id == self.tenant_id,
            CRMConversationModel.deleted_at.is_(None),
        )
        if status:
            query = query.where(CRMConversationModel.status == status)
        return list(
            (
                await self.session.execute(
                    query.order_by(
                        CRMConversationModel.last_message_at.desc().nullslast(),
                        CRMConversationModel.created_at.desc(),
                    )
                    .offset((page - 1) * page_size)
                    .limit(page_size)
                )
            )
            .scalars()
            .all()
        )

    async def add_message(
        self, conversation, *, data: dict, author_user_id: UUID | None, internal: bool
    ):
        if data.get("external_message_id"):
            duplicate = (
                await self.session.execute(
                    select(CRMConversationMessageModel).where(
                        CRMConversationMessageModel.tenant_id == self.tenant_id,
                        CRMConversationMessageModel.external_message_id
                        == data["external_message_id"],
                    )
                )
            ).scalar_one_or_none()
            if duplicate:
                return duplicate, False
        message = CRMConversationMessageModel(
            tenant_id=self.tenant_id,
            conversation_id=conversation.id,
            author_user_id=author_user_id,
            is_internal_note=internal,
            status="INTERNAL" if internal else data.get("direction", "OUTBOUND"),
            **data,
        )
        self.session.add(message)
        conversation.last_message_at = datetime.now(UTC)
        conversation.updated_by = author_user_id
        await self.session.flush()
        return message, True

    async def list_messages(self, conversation_id: UUID, *, page: int, page_size: int):
        return list(
            (
                await self.session.execute(
                    select(CRMConversationMessageModel)
                    .where(
                        CRMConversationMessageModel.tenant_id == self.tenant_id,
                        CRMConversationMessageModel.conversation_id == conversation_id,
                    )
                    .order_by(CRMConversationMessageModel.created_at)
                    .offset((page - 1) * page_size)
                    .limit(page_size)
                )
            )
            .scalars()
            .all()
        )

    async def assign(self, conversation, *, user_id: UUID | None, actor_id: UUID):
        conversation.assigned_to_user_id = user_id
        conversation.updated_by = actor_id
        self.session.add(
            CRMConversationAssignmentHistoryModel(
                tenant_id=self.tenant_id,
                conversation_id=conversation.id,
                assigned_to_user_id=user_id,
                actor_user_id=actor_id,
            )
        )
        return conversation
