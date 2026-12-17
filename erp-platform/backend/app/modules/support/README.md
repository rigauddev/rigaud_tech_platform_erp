# Support

SUPPORT-001 implements the Rigaud technical-support pilot.

Support records belong to the configured Rigaud service tenant and are always
scoped to a support customer account. Business account members link to an
existing ERP user without adding a second ERP company membership. Individual
customers use a support-only identity and cannot access ERP features. Public
individual registration requires email verification; business administrators
can grant requester access only to active ERP users in their own company.

The public service catalog exposes active support categories with descriptions.
Selecting a service starts a ticket; estimates are created, versioned and
approved inside the ERP rather than in Wix.

Set `SUPPORT_SERVICE_TENANT_ID` to the UUID of the active Rigaud service
`Company` before using any support route. Missing or inactive service tenant
configuration fails closed with `503`; no caller tenant is used as a fallback.

An ERP superuser in that configured tenant can explicitly assign support staff
roles through `PUT /api/v1/support/staff/roles`; this provisioning-only access
does not grant queue, ticket, account, attachment, or report access. A support
lead can then provision customer accounts, identities, memberships, categories,
skills, first-response targets, and business hours. Attachments are stored as
private database blobs and are returned only through the authorized download
route.

The approved account, permission, onboarding, catalog, routing,
SLA-measurement, repair, API, and integration boundaries are in the SUPPORT-001
product contract and ADRs 0011 and 0012. Development email verification uses
Mailpit; production registration fails explicitly until a production provider
is configured.
