# CRM Backend Foundation

This module currently provides only company-scoped CRM activation settings.
It reuses the ERP authentication, `Company` tenant context, audit service and
standard API response envelope.

## API

- `GET /api/v1/crm/settings` — authenticated CRM visibility check.
- `PUT /api/v1/crm/settings` — enables or disables CRM for the active company.

The backend derives `tenant_id` from the authenticated user. The update
operation is restricted to superusers, `company_admin` and `branch_manager`.

Leads, customers, conversations, channels and support linkage are intentionally
not implemented here. `develop` does not yet contain a canonical customer
service, so this task does not create a parallel CRM customer table.
