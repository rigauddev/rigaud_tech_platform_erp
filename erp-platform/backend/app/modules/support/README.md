# Support

SUPPORT-001 implements the Rigaud technical-support pilot.

Support records belong to the configured Rigaud service tenant and are always
scoped to a support customer account. Business account members link to an
existing ERP user without adding a second ERP company membership. Individual
customers use a support-only identity and cannot access ERP features.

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

The approved account, permission, routing, SLA-measurement, repair, API, and
integration boundaries are in the SUPPORT-001 product contract and ADR 0011.
