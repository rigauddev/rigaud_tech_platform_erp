# CRM-005 — Leads, Funis e Oportunidades

Implementado no backend:

- fontes de lead;
- funis e etapas;
- leads com vínculo opcional ao `Customer` canônico;
- oportunidades;
- histórico de movimentação de etapa;
- atividades/tarefas;
- filtros e paginação básica;
- isolamento por tenant e autorização server-side.

Endpoints principais:

- `GET/POST /api/v1/crm/sources`
- `GET/POST /api/v1/crm/pipelines`
- `GET/POST /api/v1/crm/leads`
- `PATCH /api/v1/crm/leads/{id}`
- `GET/POST /api/v1/crm/opportunities`
- `PATCH /api/v1/crm/opportunities/{id}/stage`
- `POST /api/v1/crm/activities`

A conversão de lead em cliente não é automática nesta Task. Quando for
necessária, deverá chamar o serviço oficial do Core de Clientes em uma entrega
própria, com validação de duplicidade e auditoria.
