# CRM-009 - Frontend comercial

## Escopo

Esta task conecta o shell Flutter do CRM aos contratos reais de leads, funis e oportunidades. O objetivo e permitir acompanhamento comercial no desktop, tablet e celular sem criar outro login, outro cliente ou dados demonstrativos no frontend.

## Rotas e contratos

- `/crm/leads`: `GET /api/v1/crm/leads` e `POST /api/v1/crm/leads`; a busca usa o parametro `search`.
- `/crm/pipelines`: `GET /api/v1/crm/pipelines`; oportunidades sao agrupadas pelas etapas do primeiro funil retornado.
- `/crm/opportunities`: `GET /api/v1/crm/opportunities`.
- Movimentacao no Kanban: `PATCH /api/v1/crm/opportunities/{id}/stage`.
- `/crm/activities`: mantida como estado vazio documentado; o backend possui criacao, mas ainda nao possui endpoint de listagem.

## Responsividade

Em larguras de 850 px ou mais, leads aparecem em tabela. Abaixo disso, aparecem como cards com contato e status. O Kanban usa colunas horizontais a partir de 700 px e `ExpansionTile` por etapa em telas menores, evitando overflow em celulares.

## Integracao com suporte

O CRM nao duplica chamados. O atendimento deve continuar usando o modulo de Suporte do ERP e o cliente canonico `Customer`; a integracao entre os modulos deve ser feita em task propria, com os contratos de suporte existentes.
