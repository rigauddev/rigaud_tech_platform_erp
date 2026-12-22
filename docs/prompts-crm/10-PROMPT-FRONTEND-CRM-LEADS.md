# Prompt 10 — Flutter: leads, funil e oportunidades

Implemente as telas comerciais do CRM integradas à API real disponível.

## Telas

1. Lista de leads.
2. Cadastro/edição de lead.
3. Detalhe do lead.
4. Visão Kanban de oportunidades.
5. Cadastro/edição de oportunidade.
6. Detalhe da oportunidade.
7. Atividades e tarefas.

## Lista de leads

- busca;
- filtros por status, origem e responsável;
- paginação;
- ação de criar;
- acesso ao detalhe;
- indicação de cliente associado.

## Formulários

- validação local para experiência;
- validação definitiva no backend;
- mensagens de erro legíveis;
- prevenção de envio duplicado;
- estados de salvamento.

## Kanban

- exibir funis e etapas;
- movimentar cartão entre etapas;
- confirmar e refletir mudança retornada pela API;
- registrar falhas de atualização;
- oferecer alternativa acessível ao arrastar e soltar;
- adaptar para telas menores.

## Regras

- Não criar cadastro de cliente paralelo.
- Conversão de lead deve chamar fluxo do ERP.
- Não presumir sucesso sem resposta da API.
- Respeitar permissões.
- Manter filtros e paginação coerentes.

## Testes

Widgets, validações, navegação, estados de erro/vazio e integração com camada de dados. Informar endpoints usados e campos que dependem de contrato ainda não disponível.
