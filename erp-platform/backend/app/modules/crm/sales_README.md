# CRM Commercial Backend

Prompt 05 adds tenant-scoped lead, source, pipeline, opportunity and activity
records to the existing CRM module. Leads may reference the canonical Core
`Customer`, but this task does not convert leads or create customers.

All writes require the current CRM administrator policy; all reads derive the
tenant from the authenticated ERP context. Opportunity stage changes append an
immutable history row.
