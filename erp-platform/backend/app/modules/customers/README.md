# Core Customers

`Customer` is the canonical tenant-scoped customer registry shared by CRM,
Support, Sales and Restaurant.

## API

- `POST /api/v1/customers`
- `GET /api/v1/customers`
- `GET /api/v1/customers/{id}`
- `PATCH /api/v1/customers/{id}`
- `POST /api/v1/customers/{id}/activate`
- `POST /api/v1/customers/{id}/deactivate`

The backend derives `tenant_id` from the authenticated ERP user. Reads require
an active ERP identity; writes require `company_admin`, `branch_manager` or
superuser. All repository queries include the tenant filter.

This module does not implement lead conversion, support account migration,
external channel identities or module-specific customer workflows.
