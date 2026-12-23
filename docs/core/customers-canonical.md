# CORE-CLIENTS-001 — Cadastro Canônico de Clientes

## Objetivo

Definir o contrato do cadastro compartilhado de clientes do Rigaud Tech
Platform ERP. `Customer` será a fonte oficial reutilizada por CRM, Suporte,
Vendas e Restaurante, sem criar cópias específicas por módulo.

Esta entrega é de definição arquitetural. Ela não cria tabela, migration, API,
tela ou migração de dados.

## Decisões do domínio

- `Customer` é uma entidade de negócio pertencente a uma `Company`.
- O tenant é sempre resolvido pelo backend autenticado; o frontend não escolhe
  `tenant_id`.
- Um cliente pode ser pessoa física ou pessoa jurídica, representado por
  `customer_type` (`INDIVIDUAL` ou `BUSINESS`).
- O cliente possui UUID interno estável, nome de exibição, dados de contato,
  documento normalizado opcional e status operacional.
- O cadastro é compartilhado entre filiais do mesmo tenant. Um uso em filial é
  uma relação operacional futura, não uma duplicação do cliente.
- Usuário ERP (`AuthUser`) não é cliente. Um usuário pode ser representante ou
  contato de um cliente mediante relação explícita futura.
- Identidades de canal, como WhatsApp e Instagram, não substituem `Customer`.
  Elas serão vínculos externos em tasks próprias.
- A unicidade de documento, email e telefone deve ser definida com cuidado e
  nunca deve mesclar pessoas automaticamente. A conversão/mesclagem exige ação
  autorizada e auditoria.

## Contrato mínimo futuro

O módulo Core de Clientes deverá fornecer:

- criação, consulta, alteração, ativação e inativação;
- busca paginada e filtrada por tenant;
- contatos e representantes sem duplicar identidade autenticável;
- vínculo opcional com filial para uso operacional;
- auditoria de criação, alteração, inativação, associação e merge;
- respostas padronizadas e permissões server-side.

Conversão de lead, abertura de chamado, venda, pedido de restaurante e
integrações externas não pertencem ao Core de Clientes. Esses módulos chamarão
o contrato oficial por serviços/use cases, sem acesso direto à tabela.

## Integração com módulos existentes

| Módulo | Integração planejada |
|---|---|
| CRM | Lead pode apontar para `customer_id` após validação; conversão chama o serviço oficial. |
| Suporte | `SupportCustomerAccount` continua específico do suporte e receberá vínculo explícito ao `Customer` quando a task de integração for executada. |
| Vendas | Pedidos e oportunidades referenciam `customer_id`; não criam cadastro paralelo. |
| Restaurante | Pedido/cliente do atendimento pode referenciar `Customer`; pré-cadastro temporário deve ser tratado por contrato próprio. |

## Limites e próximas tasks

1. `CORE-CLIENTS-001`: esta especificação e decisão arquitetural.
2. `CORE-CLIENTS-002`: implementação backend do cadastro canônico, migration,
   API, testes e documentação operacional.
3. Tasks próprias: adaptação CRM/lead, vínculo Suporte–Customer, Vendas e
   Restaurante.

O Prompt 05 do CRM permanece bloqueado até `CORE-CLIENTS-002` estar integrado
ou até existir uma decisão formal equivalente aprovada.
