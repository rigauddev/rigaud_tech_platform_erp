# Matriz de adaptação do CRM à arquitetura atual do ERP

## Base e regra de adaptação

Esta matriz executa o Prompt 15 depois do diagnóstico em
[CRM-DIAGNOSTICO-ERP.md](./CRM-DIAGNOSTICO-ERP.md). A base examinada é o commit
`89c8b9e6cc0c6232c6240741bdd2888669415312` de `develop`. O CRM deve entrar no
aplicativo e backend existentes; não deve criar outro login, tenant, usuário,
cliente, sistema de permissões ou projeto Flutter.

O PR #62 de Suporte não está integrado ao commit base. Qualquer reaproveitamento
de código da branch desse PR permanece condicionado ao merge e à validação do
contrato após a integração. Caminhos descritos como “propostos” abaixo ainda
não existem.

## Sequência dos prompts

O pacote separa especificação de implementação. A sequência operacional
prevista é:

1. Prompts `02`, `03`, `16` e `17`: arquitetura, modelo, telas e fluxos como
   requisitos documentais; foram lidos nesta etapa.
2. Prompt `04`: fundação backend do CRM, sem leads ou conversas.
3. Prompt `05`: leads, funis, oportunidades e atividades.
4. Prompt `06`: conversas e inbox no backend.
5. Prompt `07`: canais e webhooks oficiais.
6. Prompt `08`: integração com Suporte, depois que o código/contrato de
   Suporte estiver integrado e apto a ser reutilizado.
7. Prompts `09`, `10`, `11` e `12`: fundação visual, leads, inbox e integração
   Flutter com APIs disponíveis.
8. Prompts `13` e `14`: testes/segurança e documentação de entrega.

Cada implementação deve continuar sendo uma entrega isolada por prompt/task;
este roteiro não autoriza executar todo o CRM em uma única alteração.

## Matriz

| Necessidade do CRM | Componente atual do ERP | Reutilizar/estender/criar | Arquivos afetados | Risco |
|---|---|---|---|---|
| Clientes e identidade de cliente | Não há modelo/rota/feature central de cliente em `develop`; `AuthUserModel` é usuário interno | **Decisão antes de criar.** Definir cadastro canônico compartilhado e seu responsável. Não criar `crm_customers` como cópia. Lead só referencia cliente após existir contrato oficial. | Existentes: `erp-platform/backend/app/modules/auth/infrastructure/models.py`, `erp-platform/backend/app/modules/companies/`; propostos após decisão: módulo Core de clientes ou extensão formal aprovada; CRM proposto: `erp-platform/backend/app/modules/crm/domain/` e `infrastructure/` | Alto: duplicação de pessoa/empresa, migração futura e conversão de lead inconsistentes. |
| Usuários e responsáveis | `AuthUserModel`, `AuthenticatedUser`, users API e memberships de empresa/filial | **Reutilizar.** Responsável deve ser usuário ERP existente; verificar vínculo ativo e escopo no servidor. Não criar CRM users. | `erp-platform/backend/app/modules/auth/domain/entities.py`, `auth/infrastructure/models.py`, `companies/infrastructure/models.py`, `users/presentation/router.py`; CRM proposto em `modules/crm/` | Médio: referências órfãs, papel/filial divergentes ou atribuição entre empresas. |
| Empresa/tenant e filial | `CompanyModel`, `BranchModel`, memberships, contexto ativo e `TenantMixin` | **Reutilizar.** Derivar tenant/filial do contexto autenticado e filtrar todos os repositórios CRM; não aceitar tenant confiável do Flutter. | `erp-platform/backend/app/modules/companies/infrastructure/models.py`, `auth/presentation/dependencies.py`, `database/mixins.py`, `database/tenant.py`; repositórios CRM propostos | Alto: vazamento multi-tenant se o novo repositório não filtrar explicitamente. |
| Permissões CRM | `app/security/rbac.py` define `Role`/`Permission`; `AuthUserModel.permissions` existe, porém não há política central consumida por todos | **Decisão e extensão.** Definir catálogo de permissões e enforcement server-side integrado ao mecanismo aprovado. Não confiar apenas em rotas Flutter nem assumir que o JSON representa permissões efetivas. | `erp-platform/backend/app/security/rbac.py`, `auth/domain/entities.py`, `auth/infrastructure/models.py`, `auth/presentation/dependencies.py`; guardas `frontend/lib/app/router/route_guard.dart`; módulo CRM proposto | Alto: controle apenas visual, permissões inconsistentes e exposição por acesso direto à API. |
| Fundação/configuração CRM | Configuração por empresa é requisito, mas não há CRM | **Criar depois da aprovação** como parte da feature CRM, usando ORM, schemas, API, migrations e auditoria já presentes. Determinar settings por tenant e filial conforme regra do produto. | Propostos: `erp-platform/backend/app/modules/crm/{application,domain,infrastructure,presentation,tests}/`; `backend/app/api/v1/router.py`; migration no diretório existente; `frontend/lib/features/crm/` | Médio/alto: criar flags/configuração antes de definir limites comerciais e escopo de tenant. |
| Leads e fontes | Nenhum modelo ou endpoint CRM; cadastro central de clientes ausente | **Criar no CRM** para potenciais clientes, sem representar lead como cliente ERP. Vincular a cadastro canônico apenas após sua decisão. | CRM backend proposto; migration CRM sequencial; frontend proposto `features/crm`; rotas e testes | Alto: conversão duplicada e dados pessoais sem política de retenção. |
| Funis, etapas, oportunidades e atividades | `sales` tem apenas esqueleto; sem entidades/rotas implementadas | **Criar no domínio CRM** seguindo padrão de módulo real; manter histórico de etapa/alterações e validar transições em serviço backend. | `erp-platform/backend/app/modules/sales/` é atualmente esqueleto; criação proposta em `modules/crm/`; frontend `features/crm/`; registro router | Médio: sobrepor a futura Sales/Order Engine ou antecipar decisões comerciais não aprovadas. |
| Contatos externos e vínculo de cliente | Nenhum modelo de contato de canal; cadastro central de clientes ausente | **Criar no CRM** como identidade externa separada do usuário ERP e do cliente canônico; associação a cliente exige correspondência confiável e ação autorizada. | CRM backend proposto; integração futura com cadastro canônico ainda a decidir; painel contextual em `frontend/lib/features/crm/` | Alto: vincular pessoa errada, mesclar cadastros indevidamente ou expor dados de cliente. |
| Conversas, mensagens e respostas rápidas | Sem domínio de conversas, mensagens ou respostas rápidas em `develop` | **Criar no CRM** apenas após definir retenção, status, direção, notas internas, ordenação, autorização de resposta e distinção de resposta rápida (inserir texto, não enviar automaticamente). | CRM backend proposto; migrations sequenciais; Flutter `features/crm/`; router API v1 | Alto: privacidade, concorrência, duplicidade e confusão entre nota e mensagem pública. |
| WhatsApp, Instagram e webhooks | Sem conectores CRM ou handlers de webhook | **Criar em etapa própria**, usando APIs oficiais após validar elegibilidade, credenciais e políticas dos provedores. Segredos ficam no backend. | CRM proposto; configuração backend; `settings.py` apenas se variáveis aprovadas; testes de integração com payloads fictícios; sem arquivos atuais equivalentes | Alto: falhas de assinatura, eventos duplicados, credenciais expostas e alegação falsa de integração ativa. |
| Anexos de conversa | Sem serviço genérico encontrado. A branch do PR #62 guarda anexos privados de Suporte no próprio módulo | **Decisão e possível serviço compartilhado**, ou escopo explícito do CRM; não reutilizar tabelas de Suporte sem contrato de ownership, autorização e retenção. | Suporte candidato após merge: `modules/support/infrastructure/models.py` e rota autorizada; CRM armazenamento/endpoint proposto apenas depois de decidir; UI `features/crm/` | Alto: exposição de arquivos entre canais/tenants e acoplamento com dados de chamados. |
| Notificações e tarefas assíncronas | Redis configurado/usado para MFA; nenhuma fila ou serviço genérico de notificação foi encontrado | **Decisão antes de implementar.** Definir notificações internas, destinatários, entrega, atualização em tempo real e política de retry. Redis isoladamente não fornece esse contrato. | `erp-platform/backend/app/core/settings.py`, `auth/infrastructure/mfa_challenges.py`; eventual componente novo somente aprovado; UI do CRM proposta | Alto: perder alertas ou criar processamento não confiável/duplicado. |
| Chamados e histórico de Suporte | Nenhum módulo de Suporte em `develop`; PR #62 aberto contém `SupportService`, router `/support` e migrations 0028/0029 | **Reutilizar somente após merge**, via serviço/contrato interno. O método atual `create_ticket(actor, data)` exige ator solicitante e nega staff; falta confirmar método interno de criação originada pelo CRM. | Branch do PR: `erp-platform/backend/app/modules/support/application/service.py`, `presentation/router.py`, `domain/permissions.py`; após merge, possíveis extensões no módulo existente; testes CRM/Suporte | Alto: violar autorização ou criar chamados duplicados; associação entre conta de suporte e cliente canônico ainda não definida. |
| Auditoria | `AuditService`, `audit_events`, repositório e envelope de auditoria existentes | **Reutilizar.** Registrar eventos estáveis para leads, etapas, vínculo de cliente, atribuição, notas e integração externa; sanitizar dados sensíveis. | `erp-platform/backend/app/modules/audit/application/service.py`, `audit/infrastructure/models.py`; módulo CRM proposto | Médio: conteúdo de mensagens ou tokens em metadata/logs se sanitização não for aplicada. |
| Visão geral e relatórios | Não há módulo/serviço de relatórios CRM; `sales` é esqueleto | **Criar depois que os dados e fórmulas forem aprovados.** Consultas devem respeitar permissões e tenant; métricas de primeira resposta/conversão só com eventos confiáveis. | CRM backend/frontend proposto; tema e componentes compartilhados; testes e documentação de fórmulas | Médio/alto: indicadores incorretos, vazamento de totais e custo de consultas sem paginação/índices. |
| Catálogos e configurações CRM | Não há fontes de lead, funis, motivos de perda, filas, prioridades ou respostas rápidas CRM em `develop` | **Criar dentro do módulo CRM** após aprovação dos itens configuráveis e da autorização administrativa; não reutilizar catálogos de domínio diferente por semelhança de nome. | CRM backend proposto, API v1 e feature Flutter; auditoria central | Médio: regra duplicada, catálogo incompatível e permissões administrativas excessivas. |
| API, schemas e transações | FastAPI router versionado, Pydantic, `AsyncSession`, `success_response`/`error_response`, Alembic; UoW existe mas não é padrão universal | **Reutilizar e seguir módulo por módulo.** Confirmar fronteira transacional e commit/rollback em cada caso. Migrar depois do merge do PR #62 e revalidar head Alembic. | `backend/app/api/v1/router.py`, `shared/api/responses.py`, `database/session.py`, `shared/infrastructure/unit_of_work.py`, `backend/migrations/versions/` | Médio: envelope diferente, commits parciais ou colisão de revision ID. |
| Navegação Flutter | GoRouter e `AppRoutes` central; `AppScaffold` contém navegação atual hard-coded | **Estender.** Registrar rotas CRM e integrar o módulo ao shell atual. Uma navegação específica do CRM só deve ser desenhada como extensão da navegação existente, não como app separado. | `erp-platform/frontend/lib/app/router/app_routes.dart`, `app_router.dart`, `app/router/route_guard.dart`, `shared/layouts/app_scaffold.dart` | Médio: rota sem proteção, menu visível sem permissão ou regressão no shell. |
| Tema e componentes visuais | `AppTheme`, `AppColors`, componentes compartilhados e widgets de estado | **Reutilizar.** Aplicar identidade azul/branca como uso dos tokens existentes; criar componentes CRM apenas onde não houver equivalente. | `erp-platform/frontend/lib/app/theme/app_theme.dart`, `app_colors.dart`, `shared/components/`, features existentes de cadastro | Baixo/médio: divergência visual e duplicação de formulários/tabelas. |
| Cliente HTTP e sessão | `Dio`, interceptor Bearer/refresh, `X-Request-ID`, envelope parser | **Reutilizar.** Novas fontes de dados seguem o cliente compartilhado; nunca armazenar token de Meta no Flutter. | `erp-platform/frontend/lib/core/api/api_client.dart`, `api_response.dart`, `api_error.dart`, `features/auth/` | Médio: tratamento divergente de erro/refresh ou segredo de provedor no cliente. |
| Web e Windows | Uma base Flutter; `AppConfig` recebe `API_BASE_URL`; documentação habilita Web e Windows | **Reutilizar e validar em cada etapa.** Windows é cliente; servidor On-Premise recomendado permanece Linux; não prometer instalador que não existe. | `erp-platform/frontend/lib/app/config/app_config.dart`, `pubspec.yaml`, `docs/frontend/platforms.md`, `docs/frontend/windows-desktop-installation.md` | Médio: dependência/plugin sem suporte desktop ou interpretação de Windows server em conflito com ADR. |
| Testes | Pytest unit/integration, `flutter_test`, analyze/build documentados; nenhum teste CRM existente | **Criar testes junto com cada entrega.** Cobrir tenant, permissões, relações, idempotência, rollback, falhas de provedor, anexos/PII, CORS/rate-limit quando aplicável, migrações em base vazia e atualizada, widgets/navegação e validação Web/Windows. | Backend `erp-platform/backend/tests/` ou módulo `tests/` conforme convenção da task; Flutter `erp-platform/frontend/test/`; suites CRM propostas | Alto: sem cobertura de isolamento ou de efeitos externos críticos. |

## Plano incremental de implementação

O responsável pediu para avançar com o desenvolvimento. Isso autoriza preparar
a próxima entrega, mas não resolve automaticamente as decisões de domínio
listadas no gate abaixo. O primeiro prompt de implementação é o `04`; não
inclui leads, inbox ou conectores.

| Ordem | Entrega candidata | Depende de | Critérios de aceite | Arquivos previstos (propostos) |
|---|---|---|---|---|
| 0 | Decisões de domínio e dependências | Aprovação do responsável | Definir cliente canônico; empresa/filial para CRM; permissões; política de mensagens/anexos; escopo Windows; integração interna de Suporte. Confirmar se PR #62 foi integrado. | Documentação de decisão e, se necessário, ADR; nenhum código CRM. |
| 1 | Fundação do CRM | Etapa 0 | Router e schemas no padrão existente; configuração por tenant; permissões validadas no backend; auditoria; isolamento e testes; migration com revision confirmado após estado integrado. | Propostos: `backend/app/modules/crm/{application,domain,infrastructure,presentation,tests}/`, `README.md`, router API v1, migration Alembic. |
| 2 | Leads, funis, oportunidades e atividades | Etapa 1 e decisão de clientes | CRUD/filtros/paginação; regras de etapa e histórico; associação segura com cliente; nenhuma duplicação de cadastro; testes de autorização e cross-tenant. | Propostos: arquivos de domínio/aplicação/persistência/apresentação CRM, migration sequencial, testes backend e `frontend/lib/features/crm/`. |
| 3 | Conversas internas e inbox | Etapa 1 | Contato externo distinto de cliente; mensagens públicas distintas de notas; histórico paginado, ordenação/idempotência e proteção multi-tenant; sem afirmar canal externo conectado. | Propostos: extensão de `modules/crm/`, migration, feature Flutter e rotas. |
| 4 | Canais oficiais | Etapa 3 e aprovação de credenciais/Meta | Webhook autenticado, processamento idempotente, status de envio real, falhas/retry rastreáveis; tokens somente no backend; teste autorizado antes de marcar conectado. | Propostos: conector(es) no módulo CRM, variáveis documentadas sem valores secretos, testes de webhook e integração. |
| 5 | Integração CRM–Suporte | Etapa 3 e PR #62 integrado | Interface interna autorizada; localizar chamado compatível; não criar ticket para conversa comercial; preservar mensagem/cliente/conversa; não duplicar em webhook repetido; auditar e testar rollback. | Extensão mínima no módulo `support` existente após merge e chamada a partir do serviço CRM; testes integrados e documentação. |
| 6 | Interfaces CRM incrementais | Contratos estáveis das etapas 1–5 | Rotas protegidas; estados de carregamento, vazio, erro, validação e conflito; Web e Windows redimensionáveis; navegação por teclado; testes de widget e `flutter analyze`. | Propostos: `frontend/lib/features/crm/{data,domain,presentation}/`, `app_routes.dart`, `app_router.dart`, `route_guard.dart`, `app_scaffold.dart` se necessário. |
| 7 | Relatórios e estabilização | Etapas de dados concluídas | Métricas com fórmula aprovada e escopo de permissão; testes; documentação e troubleshooting; nenhuma métrica estimada apresentada como oficial. | Propostos: extensão CRM backend/frontend, testes, documentação de entrega. |

## Gate de aprovação e questões abertas

1. **Cliente canônico:** qual módulo/dado será a fonte oficial de clientes?
   `develop` não contém esse cadastro. A decisão precisa evitar duplicar
   clientes no CRM e em futuros módulos de vendas/suporte.
2. **Escopo operacional:** CRM é isolado por empresa ou também por filial?
   A regra vigente impõe uma filial ativa única ao usuário, mas não define
   visibilidade comercial do CRM entre filiais.
3. **Permissões:** quais papéis/permissões podem visualizar todos os leads,
   conversas e valores, atribuir, exportar, apagar ou acessar notas internas?
   Deve ser resolvido no backend e alinhado à política geral de autorização.
4. **Suporte:** após merge do PR #62, qual contrato interno permitirá ao CRM
   criar ou associar um chamado em nome do contato sem burlar `SupportActor`?
   Qual associação canônica liga o cliente ERP à conta de Suporte?
5. **Notificações e atualização da inbox:** quais tipos de notificação e
   garantias são necessários? A infraestrutura atual não define fila,
   WebSocket/SSE ou serviço de notificação genérico.
6. **Anexos e retenção:** qual armazenamento, limite, retenção, exportação e
   política de acesso deve valer para arquivos de conversa?
7. **Canais:** quais contas Meta e permissões serão usadas para homologação e
   produção? Integração somente pode ser declarada ativa após validação real
   autorizada.
8. **Windows/On-Premise:** o requisito significa cliente Flutter Windows
   conectado ao servidor Linux recomendado ou exige servidor Windows? A segunda
   opção requer rever decisão arquitetural, não contemplada nesta task.
9. **Sequenciamento:** confirmar o MVP de CRM e se o fluxo inicial é leads,
   inbox ou ambos. Os prompts descrevem ambos, mas não autorizam reordenar o
   backlog do ERP.

## Resultado e próximo gate

Esta matriz descreve adaptação e lacunas, não cria contratos de API ativos,
modelos, tabelas ou permissões. Nenhuma implementação CRM foi iniciada. Antes
do Prompt 04, é necessário decidir a fonte de permissões e o escopo dos dados
CRM. A associação/conversão de clientes fica suspensa até existir um cadastro
canônico ou autorização explícita de uma task separada para criá-lo.
