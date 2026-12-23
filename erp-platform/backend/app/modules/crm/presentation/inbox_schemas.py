from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class InboxBase(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ConversationCreateRequest(InboxBase):
    channel_account_id: UUID
    external_contact_id: UUID
    customer_id: UUID | None = None
    subject: str | None = Field(default=None, max_length=180)
    priority: str = Field(default="NORMAL", max_length=16)


class ConversationResponse(InboxBase):
    id: UUID
    tenant_id: UUID
    channel_account_id: UUID
    external_contact_id: UUID
    customer_id: UUID | None
    assigned_to_user_id: UUID | None
    subject: str | None
    status: str
    priority: str
    last_message_at: datetime | None


class MessageCreateRequest(InboxBase):
    body: str = Field(min_length=1, max_length=10000)
    external_message_id: str | None = Field(default=None, max_length=180)
    direction: str = Field(default="OUTBOUND", max_length=12)
    message_type: str = Field(default="TEXT", max_length=24)


class MessageResponse(InboxBase):
    id: UUID
    conversation_id: UUID
    external_message_id: str | None
    direction: str
    message_type: str
    body: str
    status: str
    is_internal_note: bool
    author_user_id: UUID | None
    created_at: datetime


class AssignConversationRequest(InboxBase):
    assigned_to_user_id: UUID | None = None


class ConversationUpdateRequest(InboxBase):
    status: str | None = Field(default=None, max_length=20)
    priority: str | None = Field(default=None, max_length=16)
    customer_id: UUID | None = None


class ExternalContactCreateRequest(InboxBase):
    channel_account_id: UUID
    external_contact_id: str = Field(min_length=1, max_length=180)
    display_name: str | None = Field(default=None, max_length=180)
    address: str | None = Field(default=None, max_length=320)
