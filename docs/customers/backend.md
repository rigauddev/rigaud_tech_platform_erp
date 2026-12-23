# CORE-CLIENTS-002 — Implementação do Cadastro Canônico

## Entrega

Foi implementado o cadastro `Customer` no Core do ERP. A entidade é compartilhada
por tenant e possui tipo `INDIVIDUAL` ou `BUSINESS`, nome, documento normalizado,
contatos, observações e status ativo/inativo.

Endpoints:

- `POST /api/v1/customers`
- `GET /api/v1/customers?page=1&page_size=20&search=...&status=ACTIVE`
- `GET /api/v1/customers/{id}`
- `PATCH /api/v1/customers/{id}`
- `POST /api/v1/customers/{id}/activate`
- `POST /api/v1/customers/{id}/deactivate`

O tenant vem do JWT/contexto autenticado. O cliente não envia `tenant_id` no
payload. Criação, edição e alteração de status exigem `company_admin`,
`branch_manager` ou superusuário; leitura exige identidade ERP ativa.

## Limites

CRM, Suporte, Vendas e Restaurante ainda precisam de tasks próprias para usar o
cadastro. Esta entrega não converte leads, não migra `SupportCustomerAccount`,
não cria vínculos de canal e não implementa frontend.

## Migration

`0031_customers_core` cria a tabela `customers`, índices tenant-aware,
unicidade de documento por empresa, soft delete e campos básicos de auditoria.
