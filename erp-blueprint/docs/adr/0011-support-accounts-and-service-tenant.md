# ADR 0011: Support Customer Accounts And Service Tenant

## Status

Accepted for the support-tenant and authorization decisions. The prohibition
on individual self-registration is superseded by ADR 0012.

## Context

Rigaud Tech will use the ERP to support both business customers and individual
customers. Business customer users must retain the existing `Company` tenant
and single-company membership rules. Individuals need a support identity
without being forced into a fictitious ERP company or receiving ERP access.

Support tickets, attachments, conversations, equipment, estimates and reports
must be managed by the Rigaud support operation while remaining isolated
between customers.

## Decision

- Support data is owned by a configured Rigaud service `Company` tenant.
- Every support record carries the service `tenant_id` and a mandatory
  `customer_account_id`; authorization always scopes records to both.
- `CustomerAccount` is a support-domain account with type `BUSINESS` or
  `INDIVIDUAL`. It is not an ERP `Company` and does not replace the tenant.
- Business account members link to an existing ERP user and its single ERP
  tenant. A support membership grants only account-scoped support access; it
  does not add another ERP membership or change active branch.
- Individual customers authenticate with a support-only identity and receive
  no ERP permissions. Public registration policy is defined by ADR 0012.
- Rigaud support technicians and leads receive explicit support roles. Access
  to customer content is restricted to their support assignment/queue and is
  audited; the generic superuser flag is not a substitute for support access.
- A platform superuser in the service tenant may explicitly opt into the
  initial `support_lead` role for their own identity. Until that role is
  persisted, this bootstrap capability cannot read or modify customer records.
- Customer visibility and estimate-approval authority are separate
  permissions. Individual account owners may approve their own estimates.
  Business requesters see their own tickets; customer administrators see their
  account's tickets; only explicitly authorized company administrators,
  managers or finance approvers can approve estimates.
- Estimate approval is tied to an immutable estimate version. A revised
  estimate requires a new decision.
- Automatic assignment matches ticket category to agent skills, then chooses
  an eligible agent with the lowest active workload. If none is eligible, the
  ticket remains in the unassigned queue.
- First-response targets are configurable by priority/category and calculated
  on the configured business-hours calendar. The pilot measures response time
  but does not promise an external SLA.
- WhatsApp is not API-integrated in the pilot. If a support number is
  configured, the application may open a click-to-chat URL with the ticket
  reference and customer-approved context; the agent records a summary in the
  ticket. No credentials or phone numbers are embedded in source.

## Consequences

- A new support-specific customer identity and account-membership model is
  required; it must not weaken DEC-001 or DOC-008.
- Support service tenant identity must be explicitly configured. Missing
  configuration must fail clearly; it must not fall back to the caller's
  tenant or trust a client-supplied tenant ID.
- Customer reports, search, attachments and repair records must all enforce
  both service tenant and customer-account scope.
- Full WhatsApp synchronization, automated messaging, parts inventory,
  payment capture, legal/signature workflow, AI/MCP and RAG remain out of
  scope.
