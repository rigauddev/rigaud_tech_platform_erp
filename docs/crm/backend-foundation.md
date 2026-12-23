# CRM — Fundação Backend

## Escopo entregue

O Prompt 04 cria a configuração inicial do CRM por empresa, usando o tenant
resolvido pelo login do ERP. A configuração é auditada e segue o envelope padrão
da API.

Endpoints:

- `GET /api/v1/crm/settings`
- `PUT /api/v1/crm/settings`

Exemplo de atualização:

```http
PUT /api/v1/crm/settings
Authorization: Bearer <access-token>
Content-Type: application/json

{"is_enabled": true}
```

O `tenant_id` não é aceito no payload. A leitura exige acesso de visualização;
a alteração exige superusuário, `company_admin` ou `branch_manager`.

## Limites

O `develop` não possui cadastro canônico de clientes. Por isso, esta entrega não
cria `crm_customers`, leads, funis, conversas, canais, telas ou integração com
Suporte. A associação de clientes depende de uma decisão/task própria para não
duplicar o cadastro do ERP.

## Migration

`0030_crm_settings` cria uma linha opcional por `Company`, com isolamento por
`tenant_id`, timestamps e campos básicos de auditoria.
