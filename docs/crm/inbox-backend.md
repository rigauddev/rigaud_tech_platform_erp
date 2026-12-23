# CRM-006 — Conversas e Inbox Backend

Entregue:

- contas de canal sem tokens e em estado pendente;
- contatos externos separados de `Customer`;
- conversas tenant-aware;
- mensagens públicas e notas internas;
- deduplicação por `external_message_id`;
- atribuição com histórico;
- prioridade/status;
- histórico de mensagens paginado;
- anexos privados armazenados no módulo CRM.

Endpoints principais:

- `GET/POST /api/v1/crm/conversations`
- `GET /api/v1/crm/conversations/{id}`
- `GET /api/v1/crm/conversations/{id}/messages`
- `POST /api/v1/crm/conversations/{id}/messages`
- `POST /api/v1/crm/conversations/{id}/notes`
- `POST /api/v1/crm/conversations/{id}/assign`
- `PATCH /api/v1/crm/conversations/{id}`

Nenhum conector externo foi ativado ou simulado como conectado.
