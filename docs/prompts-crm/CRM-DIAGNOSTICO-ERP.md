# Diagnóstico técnico do ERP para o CRM

## Status e escopo

Este relatório executa o Prompt 01 do pacote CRM sobre o estado local de
`develop` no commit `89c8b9e6cc0c6232c6240741bdd2888669415312`. A branch de
trabalho é `docs/doc-crm-001-erp-diagnostic`. O diagnóstico não altera código
de aplicação e separa requisitos do pacote CRM de capacidades comprovadas no
repositório.

## Validação do pacote de prompts

Os documentos de especificação e execução existem em `docs/prompts-crm/`: a
sequência cobre contexto, diagnóstico, arquitetura, modelo de dados, prompts
de backend e Flutter, testes, documentação, telas e fluxos (`00` a `17`). Eles
foram tratados como requisitos do CRM, não como evidência de código já
implementado no ERP. O Prompt 01 proíbe alterações durante o diagnóstico; o
Prompt 15 pede a matriz e plano antes da primeira implementação.

Há um arquivo adicional, `15-ADAPTACAO-ARQUITETURA-ATUAL-ERP.md`, que reúne o
conteúdo do Prompt 15 e repete grande parte da especificação de telas que
também existe em `16-ESPECIFICACAO-DE-TELAS.md`. O README do pacote aponta a
ordem canônica pelos arquivos `15-PROMPT-ADAPTAR-ARQUITETURA-ATUAL.md` e
`16-ESPECIFICACAO-DE-TELAS.md`; a duplicação deve ser mantida em mente para
evitar instruções divergentes.

O módulo de Suporte precisa ser lido com uma ressalva: o PR
[#62](https://github.com/rigauddev/rigaud_tech_platform_erp/pull/62), da branch
`feature/support-001-technical-support`, continua aberto e não está integrado
ao `develop` usado como base deste relatório. O PR aponta para `develop` no
commit `89c8b9e6cc0c6232c6240741bdd2888669415312` e sua branch contém o commit
`26b50cf40770aab0c16ae5a4ace07f5cee08ded2`, além das migrations `0028` e
`0029`. Portanto, recursos de Suporte descritos abaixo são evidência da branch
do PR, não da aplicação já integrada.

## Resumo executivo

- O ERP tem uma API FastAPI versionada, módulos backend organizados em
  `application`, `domain`, `infrastructure` e `presentation`, SQLAlchemy
  assíncrono, Alembic e PostgreSQL.
- O Flutter usa uma única aplicação com organização por feature, Riverpod,
  GoRouter, Dio, tema compartilhado e navegação centralizada.
- `Company` é a raiz oficial do tenant. A sessão autenticada carrega empresa,
  filial ativa, papel e escopo resolvidos pelo backend; o cliente não deve
  definir esses valores como autoridade.
- Não foi encontrado cadastro central de clientes em `develop`, nem módulo,
  modelo, rota ou teste correspondente. Usuários do ERP e contas de Suporte
  não são substitutos comprovados para um cadastro geral de clientes.
- Há uma estrutura inicial de tipos `Role` e `Permission` e um campo
  `auth_users.permissions`, mas não foi encontrada uma política/dependência
  central de autorização consumida por todos os módulos. As verificações
  existentes são específicas de cada área.
- Auditoria central existe em `audit_events` e `AuditService`. Não foi
  encontrada infraestrutura compartilhada de notificações, fila de tarefas,
  webhooks, outbox ou armazenamento privado de anexos em `develop`.
- O PR #62 contém um módulo funcional de Suporte, mas sua autenticação,
  papéis e identidade de conta são próprios desse domínio. A integração
  proposta pelo CRM exige contrato de serviço confiável; não se deve chamar
  endpoints públicos fingindo ser um solicitante nem duplicar chamados.
- O pacote CRM contém requisitos e endpoints candidatos, não prova de código
  implementado. Não existem rotas, telas, migrations ou testes CRM no commit
  analisado.

## Evidências da arquitetura atual

### Backend, API e módulos

`erp-platform/backend/app/main.py` cria a aplicação por `create_app()`, registra
middlewares e handlers e inclui o router versionado. O registro de módulos
fica em `erp-platform/backend/app/api/v1/router.py`, no objeto `api_router`,
com routers de Auth, Companies, Users, Audit, Products, Inventory, Restaurant
e Demo. Não há router de CRM nem de Suporte em `develop`.

Os módulos de negócio já implementados seguem a estrutura observada em
`erp-platform/backend/app/modules/restaurant/` e
`erp-platform/backend/app/modules/inventory/`: camadas
`application/domain/infrastructure/presentation`, modelos SQLAlchemy,
repositórios, schemas e routers. `sales`, `delivery` e `finance` têm diretórios
e READMEs esqueleto, sem entidades ou routers funcionais equivalentes a CRM.

Os routers existentes recebem dependências FastAPI e `AsyncSession`; regras de
aplicação ficam em use cases/serviços. `get_async_session()` em
`app/database/session.py` faz rollback em exceção e fecha a sessão. Existe
`SQLAlchemyUnitOfWork` em `app/shared/infrastructure/unit_of_work.py`, mas sua
presença não significa que todos os módulos já adotem uma única fronteira
transacional: o padrão usado deve ser confirmado no módulo alvo e os commits
precisam fazer parte explícita do fluxo.

### Banco, migrations e isolamento por tenant

`app/database/session.py` configura `AsyncSession` e SQLAlchemy assíncrono.
`app/database/mixins.py` oferece `TenantMixin`, `TimestampMixin`,
`SoftDeleteMixin` e `AuditMixin`; o `TenantMixin` declara a coluna, mas não
aplica sozinho filtro automático. `app/database/tenant.py` mantém o contexto
de tenant em `ContextVar`; os repositórios e use cases continuam responsáveis
por filtrar e validar o tenant correto.

As migrations Alembic ficam em
`erp-platform/backend/migrations/versions/`, com IDs numéricos sequenciais.
No `develop` analisado, a migration mais recente é `0027_inventory_transfer_audit_fix.py`.
As migrations `0028` e `0029` pertencem somente à branch do PR #62 e ainda
precisam ser revalidadas após a integração antes de determinar o próximo ID
CRM. Não se deve fixar um número de migration antecipadamente.

`CompanyModel` (`companies`) é a raiz tenant. `BranchModel`,
`CompanyMembershipModel` e `BranchMembershipModel` representam filiais e
vínculos. A regra congelada no ERP exige empresa única por usuário e uma
filial ativa única. O backend resolve o contexto autenticado; `tenant_id`,
`branch_id` ou papel enviados pelo Flutter não são autoridade.

### Identidade e autorização

`AuthUserModel` em `app/modules/auth/infrastructure/models.py` representa a
identidade autenticável existente (`auth_users`), com `tenant_id`,
`active_branch_id`, `role`, `permissions` JSON e `is_superuser`.
`AuthenticatedUser` em `app/modules/auth/domain/entities.py` carrega usuário,
tenant, contexto de filial, papel, escopo e flag de superusuário; não carrega a
lista `permissions`.

`app/security/rbac.py` contém apenas as estruturas de dados `Permission` e
`Role`. Foram encontrados controles explícitos por endpoint, por exemplo
`_require_superuser()` em `app/modules/users/presentation/router.py`; a
`RouteGuard` do Flutter também distingue sessão e superusuário. Não foi
identificado um serviço de políticas/permissões efetivas reutilizado por todos
os módulos. O campo JSON de permissões e os papéis de memberships não devem
ser tratados como um RBAC completo sem confirmar sua semântica e enforcement.

### Clientes e dados comerciais

Não foram encontrados `CustomerModel`, tabela `customers`, módulo/feature de
clientes, rotas ou testes de cadastro central de cliente em `develop`.
`AuthUserModel` é usuário interno/autenticável e não deve ser reaproveitado
como cliente. O cadastro de cliente indicado nos prompts CRM é, portanto, uma
lacuna real e uma decisão de domínio anterior à conversão lead→cliente.

Não há CRM comercial implementado: nenhuma feature de lead, funil, etapa,
oportunidade ou atividade, e nenhum modelo, migration ou endpoint CRM foi
encontrado. As estruturas de `sales`, `delivery` e `finance` permanecem
esqueletos.

### Auditoria, eventos, notificações e arquivos

O módulo `app/modules/audit/` fornece `AuditService`, persistência em
`audit_events` e endpoints administrativos. É o componente a reutilizar para
eventos CRM, respeitando o catálogo de nomes estáveis, `tenant_id`, ator e
sanitização.

`REDIS_URL` está configurado e Redis é usado pelo desafio de MFA; a busca no
backend atual não encontrou serviço genérico de jobs/filas, notificações,
webhooks, outbox ou reprocessamento. Também não foi encontrado serviço geral
de anexos/armazenamento privado. A existência de Redis não comprova fila de
processamento ou entrega de notificações.

### Flutter, navegação e API

O cliente está em `erp-platform/frontend/lib/`, organizado por
`features/<feature>`. O estado usa Riverpod, a navegação usa GoRouter e a
integração HTTP usa Dio. `app/router/app_router.dart` declara as rotas;
`app/router/route_guard.dart` protege autenticação e alguns caminhos de
superusuário; `shared/layouts/app_scaffold.dart` centraliza shell e navegação.
O menu de Restaurante é atualmente específico e expandido conforme a rota, não
um registro dinâmico de módulos/permissões.

`core/api/api_client.dart` acrescenta `X-Request-ID`, token Bearer e renovação
de sessão; também interpreta os envelopes da API. O backend centraliza
respostas em `app/shared/api/responses.py`, com `success`, `code`, `message`,
`data`, `meta`, `request_id`, `correlation_id` e `timestamp` (e alguns campos
de dados/meta também são expostos no nível superior por compatibilidade).
Esse contrato deve ser seguido por novas rotas.

O tema está em `app/theme/app_theme.dart` e `app/theme/app_colors.dart`;
features existentes fornecem exemplos de listagem, formulário, detalhe,
estado de carregamento/erro/vazio e testes de widget. O CRM deve reutilizar
esses componentes, sem criar um segundo aplicativo ou design system.

O `pubspec.yaml` inclui Riverpod, GoRouter, Dio e `responsive_framework`.
`AppConfig.fromEnvironment()` recebe `APP_ENV` e `API_BASE_URL`. Há testes
Flutter unitários/de widget e validação documentada para Web e Windows. O
documento oficial do ERP define Windows como plataforma cliente e recomenda
servidor Linux para On-Premise; também informa que ainda não há instalador
Windows de usuário final. Assim, “On-Premise para Windows” no pacote CRM
precisa ser esclarecido como cliente Windows conectado ao servidor ERP ou como
requisito de servidor, pois a segunda interpretação diverge da decisão vigente.

### Testes e ambientes

O backend configura Pytest e marcadores `unit` e `integration` em
`erp-platform/backend/pyproject.toml`; os testes estão em `backend/tests/`,
incluindo módulos Auth, Companies, Audit, Products e Inventory. O frontend
usa `flutter_test`, com testes de controllers, navegação, API e widgets. Não
há testes CRM em nenhuma dessas bases.

O arquivo `.env.example` contém configuração de ambiente, banco e Redis; as
variáveis de build Flutter são fornecidas por `AppConfig`. Nenhuma credencial
de canal CRM deve ser colocada no Flutter. Ainda não existem variáveis,
integrações ou comandos operacionais do CRM.

## Estado real do módulo de Suporte

No commit base `develop`, `app/modules/support/`, o router `/support`, as
migrations de suporte e `frontend/lib/features/support/` não estão presentes.
Na branch do PR #62 foi possível verificar:

- `SupportService` e modelos para contas de atendimento, identidade individual,
  memberships, equipe, categorias, chamados, mensagens, anexos, equipamentos,
  reparos, estimativas, metas de primeira resposta, horário comercial e
  auditoria de Suporte.
- Router `APIRouter(prefix="/support")` com operações de login/cadastro
  individual, catálogo, contas, equipe, chamados, fila, mensagens, anexos,
  reparos, estimativas e relatórios.
- `SupportActor` e papéis específicos do suporte; pessoas físicas usam
  identidade de suporte e token próprios. Membros de empresas podem ser
  vinculados a usuários ERP existentes.
- `SUPPORT_SERVICE_TENANT_ID` configura o tenant de serviço. A conta de suporte
  e a identidade individual são estruturas do domínio de Suporte, não prova
  de um cadastro geral de clientes CRM.
- Anexos de Suporte são blobs privados do próprio módulo; não há evidência de
  serviço compartilhado de armazenamento.
- `SupportService.create_ticket(actor, data)` exige um ator com conta
  solicitante e nega atores `is_staff`. Não foi encontrado nesse contrato um
  método interno confiável para o CRM criar chamado em nome de um contato.
  Essa fronteira precisa ser resolvida após o PR integrar, sem reutilizar uma
  rota pública com credenciais de usuário ou duplicar a regra de chamados.
- Testes de unidade do serviço e testes Flutter de API, modelos, navegação e
  portal existem na branch do PR; a base `develop` atual não os contém.

Os prompts CRM devem distinguir:

1. cliente/contato canônico do ERP (ainda ausente no `develop`);
2. contato externo identificado por canal (ainda não implementado);
3. conta/identidade de acesso ao serviço de Suporte (na branch do PR);
4. usuário autenticável do ERP (`auth_users`).

Esses conceitos não são intercambiáveis.

## Lacunas, riscos e decisões necessárias

| Lacuna ou risco | Evidência | Consequência para o CRM |
|---|---|---|
| Cadastro central de clientes ausente em `develop` | Sem modelo, rota ou feature de cliente | Definir o dono do cadastro canônico antes de associar/converter leads; não criar uma cópia específica do CRM sem aprovação. |
| Autorização efetiva não centralizada | `rbac.py` é estrutura mínima; guardas atuais verificam sessão/superusuário | Definir permissões CRM no backend e escopo de empresa/filial; a UI apenas acompanha a decisão do servidor. |
| Suporte ainda não integrado | PR #62 aberto; develop não contém o módulo nem migrations 0028/0029 | Planejar contra contrato real após merge e validar o próximo head Alembic antes de criar migrations CRM. |
| Fronteira de criação de chamado | Método de criação atual do PR exige ator solicitante e nega equipe | Acordar método/contrato interno autenticado de integração antes de implementar o fluxo CRM→Suporte. |
| Notificações e processamento assíncrono ausentes | Redis existe para MFA, sem serviço comum de fila/notification encontrado | Definir primeiro canal e garantias; não chamar Redis de fila nem prometer tempo real. |
| Webhooks e APIs Meta ausentes | Nenhum conector ou endpoint de webhook CRM em develop | Validar requisitos e credenciais oficiais em task própria; tratar assinatura, idempotência e falhas antes de ativar canal. |
| Armazenamento de anexos comum ausente | Só há armazenamento privado de Suporte na branch do PR | Decidir armazenamento/retention e autorização; não acoplar o CRM a tabela de blobs de Suporte sem contrato. |
| Operação Windows ambígua | Decisão ERP define Windows como cliente e Linux como servidor On-Premise recomendado | Confirmar se requisito é desktop Windows ou servidor Windows; não mudar a arquitetura de deployment nesta task. |
| Escopo de dados e privacidade | CRM envolve contatos, conversas e anexos, mas não há política CRM existente | Definir retenção, consentimento, mascaramento, exportação e auditoria antes de persistir mensagens reais. |

## Mapa de componentes a reutilizar

| Capacidade | Componente comprovado | Uso esperado |
|---|---|---|
| Identidade e sessão | `AuthUserModel`, `AuthenticatedUser`, `get_current_user` | Identidade de funcionários do ERP, sem outro login interno CRM. |
| Empresa e filial | `CompanyModel`, `BranchModel`, memberships e contexto ativo | Obter tenant/filial pelo contexto confiável do backend. |
| Persistência | `AsyncSession`, mixins e repositórios SQLAlchemy | Persistência CRM seguindo o padrão real dos módulos. |
| API e erros | `api_router`, schemas Pydantic e `success_response`/`error_response` | Registro de router, envelope e códigos centralizados. |
| Auditoria | `AuditService` e `audit_events` | Registrar alterações de lead, oportunidade, atribuição e vínculos. |
| Flutter HTTP/sessão | Dio, `api_client.dart`, secure storage | Consumo de API, request ID e sessão ERP. |
| Flutter navegação/tema | GoRouter, `AppScaffold`, `AppTheme` e cores | Uma feature CRM no aplicativo existente. |
| Suporte | `SupportService` e domínio do PR #62, somente após integração e contrato | Reuso de chamados; ainda falta a interface confiável de criação por origem CRM. |

## Estrutura candidata compatível

Esta estrutura é uma proposta documental baseada nas convenções observadas; não
foi criada. Os arquivos e nomes finais devem ser confirmados por etapa e não
implicam antecipar implementação:

```text
erp-platform/backend/app/modules/crm/
  application/
  domain/
  infrastructure/
  presentation/
  tests/
  README.md

erp-platform/frontend/lib/features/crm/
  data/
  domain/
  presentation/

erp-platform/backend/migrations/versions/
  <próximo ID confirmado após integrar migrations pendentes>
```

O router CRM seria incluído em `app/api/v1/router.py`; rotas e navegação
Flutter seriam registradas em `app/router/app_routes.dart`,
`app/router/app_router.dart` e, conforme aprovação do UX, no shell
`shared/layouts/app_scaffold.dart`. Nenhuma dessas alterações faz parte deste
diagnóstico.

## Plano incremental e dependências

| Etapa | Dependências | Entrega e critério de aceite |
|---|---|---|
| 0. Gate de domínio e integração | Aprovação do responsável | Definir cliente canônico, escopo tenant/filial, permissões e interpretação Windows; confirmar merge do PR #62 e interface CRM→Suporte. Sem essas respostas, não criar migrations ou contratos. |
| 1. Fundação CRM | Etapa 0 | Configuração do CRM por tenant, autorização backend, envelope API, auditoria, migrations e testes de isolamento; sem leads/conversas. |
| 2. CRM comercial | Etapa 1 e decisão do cadastro de clientes | Leads, fontes, funis, etapas, oportunidades, atividades e histórico; conversão/associação sem duplicar cliente; paginação, autorização e isolamento testados. |
| 3. Inbox interna | Etapa 1 | Contatos externos, conversas, mensagens e notas internas sem conector real; garantir diferença entre mensagem externa e nota, deduplicação por ID quando disponível, acesso por tenant e histórico paginado. |
| 4. Canais oficiais | Etapa 3, aprovação de credenciais e requisitos do provedor | Integrações oficiais WhatsApp/Instagram, validação de webhook, segredos somente no backend, idempotência, status e falhas verificáveis; nunca declarar canal ativo sem teste real autorizado. |
| 5. Integração com Suporte | Etapa 3 e PR #62 integrado | Contrato interno autorizado para localizar/reutilizar/criar chamado, preservar cliente/conversa e auditoria; testar mensagem não suporte, chamado existente, assunto distinto, duplicidade e rollback. |
| 6. Experiência Flutter incremental | Contratos de API das etapas anteriores | Features de leads/funil e inbox no mesmo app, rotas protegidas e UI responsiva, estados de carregamento/erro/vazio/sucesso, testes e validação Web/Windows conforme ambiente disponível. |

## Limites deste diagnóstico

- Nenhum endpoint sugerido em `docs/prompts-crm/` foi tratado como ativo.
- Nenhum código, migration, tela, conta externa ou credencial CRM foi criado.
- Não foram executados testes de aplicação; não houve alteração de aplicação.
- O status e o contrato de Suporte precisam ser revistos após a integração do
  PR #62. Este relatório descreve explicitamente o commit de `develop` que foi
  analisado.
