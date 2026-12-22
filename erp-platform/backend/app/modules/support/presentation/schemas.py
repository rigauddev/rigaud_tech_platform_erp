from datetime import datetime, time
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class SupportApiResponse[ResponseData](BaseModel):
    success: bool = True
    code: str
    message: str
    data: ResponseData
    meta: dict[str, object] | None = None
    request_id: str | None = None
    correlation_id: str | None = None
    timestamp: str


class SupportBaseSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")


class IndividualLoginInput(SupportBaseSchema):
    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=1, max_length=72)


class IndividualRegistrationInput(SupportBaseSchema):
    email: str = Field(
        min_length=3,
        max_length=320,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    )
    display_name: str = Field(min_length=1, max_length=160)
    password: str = Field(min_length=8, max_length=72)


class IndividualEmailVerificationInput(SupportBaseSchema):
    email: str = Field(
        min_length=3,
        max_length=320,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    )
    code: str = Field(pattern=r"^\d{6}$")


class IndividualRegistrationOutput(BaseModel):
    accepted: bool = True
    message: str


class SupportTokenOutput(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class AccountCreateInput(SupportBaseSchema):
    account_type: Literal["INDIVIDUAL", "BUSINESS"]
    display_name: str = Field(min_length=1, max_length=180)
    erp_tenant_id: UUID | None = None


class IndividualProvisionInput(SupportBaseSchema):
    email: str = Field(min_length=3, max_length=320)
    display_name: str = Field(min_length=1, max_length=160)
    temporary_password: str = Field(min_length=8, max_length=72)


class AccountMemberInput(SupportBaseSchema):
    erp_user_id: UUID
    erp_tenant_id: UUID
    role: Literal[
        "business_requester",
        "business_admin",
        "business_approver",
        "business_manager",
    ]
    can_view_account_history: bool = False


class BusinessMemberInvitationInput(SupportBaseSchema):
    email: str = Field(
        min_length=3,
        max_length=320,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    )


class StaffRoleInput(SupportBaseSchema):
    erp_user_id: UUID
    erp_tenant_id: UUID
    role: Literal["support_agent", "support_lead"]


class CategoryInput(SupportBaseSchema):
    code: str = Field(min_length=1, max_length=40)
    name: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=2000)


class SkillInput(SupportBaseSchema):
    erp_user_id: UUID
    category_id: UUID


class TicketCreateInput(SupportBaseSchema):
    category_id: UUID
    title: str = Field(min_length=1, max_length=180)
    description: str = Field(min_length=1, max_length=10000)
    priority: Literal["LOW", "NORMAL", "HIGH", "URGENT"]
    impact: str | None = Field(default=None, max_length=500)
    system_area: str | None = Field(default=None, max_length=120)
    equipment_id: UUID | None = None


class TicketStatusInput(SupportBaseSchema):
    status: Literal[
        "NEW",
        "IN_PROGRESS",
        "WAITING_FOR_CUSTOMER",
        "WAITING_FOR_PARTS",
        "AWAITING_ESTIMATE_APPROVAL",
        "RESOLVED",
        "CLOSED",
    ]


class AssignmentInput(SupportBaseSchema):
    erp_user_id: UUID | None
    reason: str = Field(default="manual_reassignment", min_length=1, max_length=120)


class MessageCreateInput(SupportBaseSchema):
    body: str = Field(min_length=1, max_length=10000)
    internal: bool = False
    attachment_ids: list[UUID] = Field(default_factory=list, max_length=10)


class EquipmentCreateInput(SupportBaseSchema):
    description: str = Field(min_length=1, max_length=240)
    serial_number: str | None = Field(default=None, max_length=120)


class RepairCreateInput(SupportBaseSchema):
    equipment_id: UUID
    stage: str = Field(min_length=1, max_length=40)
    description: str = Field(min_length=1, max_length=5000)
    parts_note: str | None = Field(default=None, max_length=500)


class EstimateCreateInput(SupportBaseSchema):
    description: str = Field(min_length=1, max_length=5000)
    amount: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    currency: str = Field(default="BRL", pattern="^[A-Z]{3}$")


class EstimateDecisionInput(SupportBaseSchema):
    decision: Literal["APPROVED", "REJECTED"]
    note: str | None = Field(default=None, max_length=500)


class ResponseTargetInput(SupportBaseSchema):
    priority: Literal["LOW", "NORMAL", "HIGH", "URGENT"]
    category_id: UUID | None = None
    target_minutes: int = Field(gt=0, le=100000)


class BusinessHoursWindowInput(SupportBaseSchema):
    weekday: int = Field(ge=0, le=6)
    window_index: int = Field(ge=0, le=5)
    opens_at: str = Field(pattern=r"^\d{2}:\d{2}$")
    closes_at: str = Field(pattern=r"^\d{2}:\d{2}$")


class EntityOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime


class SupportActorOutput(BaseModel):
    actor_id: UUID
    actor_kind: str
    role: str
    customer_account_id: UUID | None
    is_staff: bool
    can_view_account: bool
    can_approve_estimates: bool
    account_history_granted: bool


class SupportStaffOutput(BaseModel):
    user_id: UUID
    email: str
    role: Literal["support_agent", "support_lead"]
    is_active: bool


class SupportCategoryOutput(EntityOutput):
    code: str
    name: str
    description: str | None = None
    is_active: bool


class SupportAccountOutput(EntityOutput):
    tenant_id: UUID
    account_type: Literal["INDIVIDUAL", "BUSINESS"]
    display_name: str
    erp_tenant_id: UUID | None
    is_active: bool


class SupportIdentityOutput(EntityOutput):
    customer_account_id: UUID
    email: str
    display_name: str
    is_active: bool
    last_login_at: datetime | None


class SupportMembershipOutput(EntityOutput):
    customer_account_id: UUID
    erp_user_id: UUID
    erp_tenant_id: UUID
    role: str
    can_view_account_history: bool
    is_active: bool
    email: str
    display_name: str


class SupportErpUserOutput(BaseModel):
    id: UUID
    email: str
    display_name: str


class SupportCompanyCandidateOutput(BaseModel):
    id: UUID
    legal_name: str
    trade_name: str
    document: str


class SupportStaffRoleOutput(EntityOutput):
    erp_user_id: UUID
    erp_tenant_id: UUID
    role: Literal["support_agent", "support_lead"]
    is_active: bool


class SupportSkillOutput(EntityOutput):
    erp_user_id: UUID
    category_id: UUID


class SupportEquipmentOutput(EntityOutput):
    customer_account_id: UUID
    description: str
    serial_number: str | None
    status: str


class SupportTicketOutput(EntityOutput):
    customer_account_id: UUID
    category_id: UUID
    requester_identity_id: UUID | None
    requester_erp_user_id: UUID | None
    assigned_to_user_id: UUID | None
    title: str
    description: str
    status: str
    priority: str
    impact: str | None
    system_area: str | None
    equipment_id: UUID | None
    first_response_at: datetime | None
    first_response_due_at: datetime | None
    resolved_at: datetime | None
    closed_at: datetime | None


class SupportMessageOutput(EntityOutput):
    customer_account_id: UUID
    ticket_id: UUID
    actor_id: UUID
    actor_kind: str
    body: str
    is_internal: bool


class SupportAttachmentOutput(EntityOutput):
    file_name: str
    content_type: str
    size_bytes: int


class SupportRepairOutput(EntityOutput):
    customer_account_id: UUID
    ticket_id: UUID
    equipment_id: UUID
    stage: str
    description: str
    parts_note: str | None


class SupportEstimateOutput(EntityOutput):
    customer_account_id: UUID
    ticket_id: UUID
    version: int
    description: str
    amount: Decimal
    currency: str


class SupportEstimateDecisionOutput(EntityOutput):
    estimate_id: UUID
    decision: str
    decided_by_id: UUID
    note: str | None


class SupportPendingEstimateOutput(BaseModel):
    ticket_id: UUID
    title: str
    status: str
    estimate_id: UUID
    version: int
    description: str
    amount: Decimal
    currency: str
    created_at: datetime


class SupportResponseTargetOutput(EntityOutput):
    category_id: UUID | None
    priority: str
    target_minutes: int


class SupportBusinessHoursOutput(EntityOutput):
    weekday: int
    window_index: int
    opens_at: time
    closes_at: time


class SupportReportsOutput(BaseModel):
    total_tickets: int
    by_status: dict[str, int]
    by_priority: dict[str, int]
    by_category: dict[str, int]
    average_first_response_business_minutes: float | None
    average_resolution_business_minutes: float | None
    average_open_age_business_minutes: float | None
    first_response_target_met: int
    first_response_target_breached: int
    first_response_targets_minutes: dict[str, int]
    estimate_decisions: dict[str, int]
