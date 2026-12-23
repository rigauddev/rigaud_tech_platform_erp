# ADR 0013: Cadastro Canônico de Clientes no Core

## Status

Accepted

## Contexto

CRM, Suporte, Vendas e Restaurante precisam referenciar clientes. O ERP atual
possui `Company` como tenant e `AuthUser` como identidade interna, mas não possui
um cadastro geral de clientes. Criar `crm_customers` resolveria apenas um módulo
e geraria duplicação quando os demais domínios precisassem do mesmo cliente.

## Decisão

Criar, em uma task própria de implementação, um módulo Core de Clientes com
`Customer` como cadastro canônico compartilhado.

- `Customer` pertence a `Company` por `tenant_id`.
- O cadastro é compartilhado no tenant; escopo operacional por filial será uma
  relação explícita quando necessário.
- `Customer` não é `AuthUser`, `Company`, `SupportCustomerAccount` nem identidade
  externa de canal.
- CRM, Suporte, Vendas e Restaurante consumirão serviços/use cases do Core e não
  criarão tabelas concorrentes.
- Operações de merge, conversão e associação exigem autorização, auditoria e
  validação explícita; não haverá deduplicação automática silenciosa.
- O backend resolve tenant e contexto ativo. Nenhum `tenant_id` enviado pelo
  frontend será considerado confiável.

## Consequências

- CRM-005 depende da implementação do Core de Clientes.
- O módulo de Suporte mantém suas contas específicas até uma task de vínculo
  com `Customer`; não haverá migração implícita nesta decisão.
- Dados de contato, consentimento, retenção e identidade externa precisam de
  contratos próprios antes de integrações WhatsApp/Instagram.
- A implementação deverá usar UUID, isolamento por tenant, auditoria, soft
  delete quando aplicável, API padronizada e migrations reversíveis.

## Fora desta decisão

- CRUD, migrations e telas do cadastro.
- CRM leads/funis, tickets de Suporte, vendas, pedidos ou canais externos.
- Regras de cobrança, consentimento legal detalhado e matching automático.
