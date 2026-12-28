# Prompt 05 — Backend: leads, funis e oportunidades

Implemente o domínio comercial do CRM no backend FastAPI existente.

## Escopo

- cadastro e edição de leads;
- fontes de captação;
- atribuição de responsável;
- qualificação e status;
- funis configuráveis;
- etapas de funil;
- oportunidades;
- movimentação entre etapas;
- atividades e tarefas;
- histórico de alterações;
- filtros, busca e paginação.

## Regras de negócio

1. Reutilizar cadastro de clientes do ERP.
2. Um lead pode ainda não ser cliente.
3. Permitir associação a cliente existente com validação.
4. Conversão de lead em cliente deve chamar o fluxo oficial do ERP, sem duplicar cadastro.
5. Oportunidade deve manter histórico de mudanças de etapa.
6. Registrar responsável e alterações relevantes.
7. Motivos de perda devem ser configuráveis ou seguir catálogo existente.
8. Isolar dados por empresa.
9. Validar permissões em todas as operações.

## Endpoints candidatos

Adaptar ao padrão encontrado, sem duplicar rotas:
- `GET/POST /api/v1/crm/leads`
- `GET/PATCH /api/v1/crm/leads/{id}`
- `GET/POST /api/v1/crm/pipelines`
- `GET/POST /api/v1/crm/opportunities`
- `PATCH /api/v1/crm/opportunities/{id}/stage`
- `GET/POST /api/v1/crm/activities`

## Testes

- criar lead;
- impedir acesso entre empresas;
- associar cliente;
- impedir conversão duplicada;
- movimentar oportunidade;
- registrar histórico;
- filtrar e paginar;
- negar operações sem permissão.

Entregue migration, schemas, serviços, rotas, testes e documentação. Não implemente interface Flutter nesta etapa.
