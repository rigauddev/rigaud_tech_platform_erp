# Prompt 01 — Diagnóstico do ERP existente

## Prompt para executar

Atue como arquiteto de software sênior especializado em Python, FastAPI, PostgreSQL e Flutter.

Precisamos implementar o CRM Inteligente dentro deste ERP já existente. Antes de criar qualquer código, faça um diagnóstico técnico do repositório disponibilizado.

### Inspecione

**Backend**
- estrutura de diretórios;
- ponto de entrada FastAPI;
- routers e versionamento de API;
- autenticação, sessão e autorização;
- modelos e ORM;
- migrations;
- conexão e transações de banco;
- cadastro de empresas/tenants;
- cadastro central de clientes;
- usuários, papéis e permissões;
- logs e auditoria;
- tarefas assíncronas, filas e notificações;
- testes e configuração de ambientes.

**Frontend Flutter**
- estrutura de pastas;
- roteamento;
- gerenciamento de estado;
- tema e componentes compartilhados;
- cliente HTTP;
- autenticação;
- telas e navegação do ERP;
- tratamento de erros;
- suporte Web e Windows;
- testes existentes.

**Módulo de suporte**
- modelos, serviços, rotas e telas existentes;
- estados e fluxo de chamados;
- vínculo com clientes;
- notificações e histórico.

### Entregáveis

1. Relatório `CRM-DIAGNOSTICO-ERP.md`.
2. Mapa de componentes que devem ser reutilizados.
3. Lacunas necessárias para implementar CRM.
4. Riscos de integração e incompatibilidades.
5. Proposta de estrutura de arquivos compatível com o projeto real.
6. Plano incremental, com dependências entre etapas.

### Restrições

- Não altere arquivos nesta etapa.
- Não crie estruturas duplicadas.
- Não presuma que a arquitetura sugerida nos documentos é igual à arquitetura real.
- Cite caminhos e símbolos encontrados no repositório.
- Se não tiver acesso a algum arquivo, registre a limitação.
