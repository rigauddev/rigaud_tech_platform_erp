# Prompt 15 — Adaptar o CRM à arquitetura atual do ERP

## Instrução prioritária

Você está trabalhando em um ERP já existente e em desenvolvimento. Sua tarefa é integrar o CRM Inteligente à arquitetura real desse ERP. **Não crie uma arquitetura nova para o CRM e não reestruture o ERP para encaixar sua solução.**

A stack conhecida é Python/FastAPI, Flutter e PostgreSQL, mas os padrões concretos do repositório devem ser descobertos no código.

## Etapa A — Inspeção obrigatória

Examine o repositório e identifique:

### Backend
- organização real de pacotes e módulos;
- inicialização do FastAPI e registro de routers;
- padrão de dependências e injeção;
- ORM, sessão, repositórios e transações;
- Pydantic e convenções de schemas;
- migrations e naming;
- autenticação e autorização;
- multiempresa/tenant;
- cadastro central de clientes;
- usuários, departamentos e equipes;
- arquivos/anexos;
- notificações, eventos, filas e tarefas;
- auditoria e logs;
- tratamento global de exceções;
- testes e fixtures.

### Flutter
- organização real das features;
- roteamento e navegação;
- gerenciamento de estado;
- tema, tokens e componentes;
- cliente HTTP e interceptors;
- sessão e controle de acesso;
- tabelas, formulários, modais e notificações;
- responsividade;
- suporte atual a Web e Windows;
- testes.

### ERP e suporte
- módulos existentes e como são integrados;
- cadastro de clientes e relacionamentos;
- chamados, status, departamentos, SLA e histórico;
- permissões e menus existentes.

## Etapa B — Matriz de adaptação

Crie `CRM-MATRIZ-ADAPTACAO.md` com tabela:

| Necessidade do CRM | Componente atual do ERP | Reutilizar/estender/criar | Arquivos afetados | Risco |
|---|---|---|---|---|

Inclua pelo menos:
- clientes;
- usuários e responsáveis;
- empresas/tenants;
- permissões;
- leads e oportunidades;
- conversas e mensagens;
- anexos;
- notificações;
- chamados;
- auditoria;
- navegação Flutter;
- tema e componentes visuais;
- configuração Web/Windows.

## Etapa C — Plano de implementação

Crie um plano em pequenas entregas, com dependências, critérios de aceite e arquivos previstos. Separe:
- reutilização sem alteração;
- extensão compatível;
- novos componentes realmente necessários;
- lacunas que exigem decisão do responsável.

## Restrições

- Não codifique nesta etapa.
- Não crie pasta ou módulo até conhecer a convenção real.
- Não imponha Clean Architecture, DDD, Repository Pattern, Riverpod, Bloc, SQLAlchemy ou outra biblioteca se o ERP não a utiliza.
- Não troque tecnologias.
- Não duplique cliente, usuário, empresa ou chamado.
- Não faça refatoração geral.
- Não altere contratos usados por outros módulos sem plano de compatibilidade.

## Aprovação

Ao final, apresente a matriz e o plano para aprovação. Só depois da aprovação implemente a primeira etapa, alterando o mínimo possível.
