from dataclasses import dataclass
from uuid import UUID

INDIVIDUAL = "individual"
BUSINESS_REQUESTER = "business_requester"
BUSINESS_ADMIN = "business_admin"
BUSINESS_APPROVER = "business_approver"
BUSINESS_MANAGER = "business_manager"
SUPPORT_AGENT = "support_agent"
SUPPORT_LEAD = "support_lead"
SUPPORT_BOOTSTRAP_ROLE = "support_bootstrap"

STAFF_ROLES = {SUPPORT_AGENT, SUPPORT_LEAD}
BUSINESS_ROLES = {
    BUSINESS_REQUESTER,
    BUSINESS_ADMIN,
    BUSINESS_APPROVER,
    BUSINESS_MANAGER,
}
ACTIVE_STATUSES = {
    "NEW",
    "IN_PROGRESS",
    "WAITING_FOR_CUSTOMER",
    "WAITING_FOR_PARTS",
    "AWAITING_ESTIMATE_APPROVAL",
}

STATUS_TRANSITIONS = {
    "NEW": {"IN_PROGRESS", "WAITING_FOR_CUSTOMER", "WAITING_FOR_PARTS"},
    "IN_PROGRESS": {
        "WAITING_FOR_CUSTOMER",
        "WAITING_FOR_PARTS",
        "AWAITING_ESTIMATE_APPROVAL",
        "RESOLVED",
    },
    "WAITING_FOR_CUSTOMER": {"IN_PROGRESS", "RESOLVED"},
    "WAITING_FOR_PARTS": {"IN_PROGRESS", "RESOLVED"},
    "AWAITING_ESTIMATE_APPROVAL": {"IN_PROGRESS", "WAITING_FOR_PARTS", "RESOLVED"},
    "RESOLVED": {"IN_PROGRESS", "CLOSED"},
    "CLOSED": set(),
}


@dataclass(frozen=True)
class SupportActor:
    kind: str
    actor_id: UUID
    role: str
    customer_account_id: UUID | None = None
    erp_tenant_id: UUID | None = None
    email: str | None = None
    account_history_granted: bool = False

    @property
    def is_staff(self) -> bool:
        return self.role in STAFF_ROLES

    @property
    def can_view_account(self) -> bool:
        return self.role in {INDIVIDUAL, BUSINESS_ADMIN} or self.account_history_granted

    @property
    def can_approve_estimates(self) -> bool:
        return self.role in {INDIVIDUAL, BUSINESS_ADMIN, BUSINESS_APPROVER, BUSINESS_MANAGER}

    @property
    def can_view_financial_context(self) -> bool:
        return self.role in {
            INDIVIDUAL,
            BUSINESS_ADMIN,
            BUSINESS_APPROVER,
            BUSINESS_MANAGER,
        }
