# CRM Conversations and Inbox

Prompt 06 provides the internal conversation model. Channel accounts are
registered as `PENDING` and never store provider tokens. External contacts are
separate from canonical ERP customers; a conversation may be unidentified.

Messages distinguish public messages from internal notes and deduplicate by
external message ID within the tenant. All reads and writes are tenant-scoped.
External WhatsApp/Instagram delivery, webhook verification and real-time
transport are not claimed by this task.
