# ADR 0012: Support Onboarding And Service Catalog

## Status

Accepted. Supersedes the public-registration rule in ADR 0011.

## Context

The Rigaud Tech support pilot must be usable by individuals who do not yet
have an ERP account, while business users must continue using their existing
ERP identities and the company tenant. The support portal also needs a
customer-facing service entry point without moving ticket or estimate records
to the institutional Wix site.

## Decision

- Support data remains owned by the configured Rigaud service `Company` tenant
  and every customer record remains scoped to its support account.
- An individual may create a support-only identity with email and password.
  The identity cannot authenticate or access the portal until its email is
  verified with a one-time six-digit code.
- The verification code is stored only as a keyed hash, expires using the
  existing OTP expiry setting, is limited by the existing OTP attempt setting,
  and can be resent no more than once per 60 seconds for the same pending
  identity. Responses do not disclose whether an email is already registered.
- In the current development deployment, verification mail is delivered to
  Mailpit. Production registration fails explicitly until a production email
  provider is configured; it must not report a successful send when delivery
  failed.
- A support lead may provision an individual identity directly; that
  administrator-provisioned identity is considered verified. This is distinct
  from public self-registration.
- Business customers do not self-register in the support portal. A business
  administrator grants support access to an already active ERP user in the
  same company. The user keeps the existing ERP identity, tenant and active
  branch; the grant adds only a support requester membership and does not
  create an ERP membership or send a separate invitation email.
- The public service catalog uses active support categories with descriptions
  as its entries. Selecting an entry starts the authenticated ticket workflow;
  it does not create a priced order or promise a service automatically.
- Support staff create, revise, and audit estimates in the ERP after evaluating
  a ticket. Authorized customers review and approve or reject the estimate in
  the ERP. Wix may describe services and link to the portal, but it does not
  own support requests, estimates, approvals, or customer data.

## Consequences

- ADR 0011 remains the source for service-tenant isolation, support roles,
  ticket routing, reporting, and integration boundaries; only its prohibition
  on individual self-registration is superseded.
- Individual onboarding and service-catalog routes must fail closed when the
  support service tenant is missing or inactive.
- Business access grants must verify the account, ERP tenant, user status and
  support role on the server. Client-provided tenant/account identifiers are
  never trusted.
- Service descriptions are customer-visible and must not contain internal
  routing or customer-specific information.
- A production email provider, email invitation delivery, price lists,
  checkout, parts sales, and marketplace workflows remain separate future
  work.
