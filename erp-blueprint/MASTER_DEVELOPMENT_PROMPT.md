# Master Development Prompt

Fonte operacional para qualquer agente, desenvolvedor ou sessão Codex da Rigaud Tech Platform ERP.

Este documento consolida a estratégia do projeto. Ele deve ser lido antes de qualquer Task, junto com `AGENTS.md`, `erp-blueprint/AGENTS.md`, ADRs, backlog, roadmap e documentação do módulo afetado.

Também devem ser lidos:

- `AI_DEVELOPMENT_CHARTER.md`
- `ERP_DECISIONS.md`
- `ERP_GLOSSARY.md`

## Identidade do Projeto

Nome oficial:

```text
Rigaud Tech Platform ERP
```

A plataforma é um ERP modular, multi-tenant e multiplataforma. O Core deve ser reutilizado por Restaurante, Loja de Roupas e futuros segmentos.

## Regra Principal

```text
Uma Task
Um Prompt
Uma Entrega
```

Cada execução deve identificar a Task atual, analisar a estrutura existente, usar a branch correta, implementar somente o escopo solicitado, atualizar testes e documentação, executar validações, apresentar relatório final e parar.

## Fontes Oficiais

Leitura obrigatória antes de alterar arquivos:

- `AGENTS.md`
- `erp-blueprint/AGENTS.md`
- `AI_DEVELOPMENT_CHARTER.md`
- `ERP_DECISIONS.md`
- `ERP_GLOSSARY.md`
- `CONTRIBUTING.md`
- `docs/governance/git-flow.md`
- `erp-blueprint/docs/project-plan.md`
- `erp-blueprint/docs/architecture/product-vision.md`
- `erp-blueprint/docs/architecture/development-workflow.md`
- `erp-blueprint/docs/backlog/master-backlog.md`
- `erp-blueprint/docs/roadmap/master-roadmap.md`
- ADRs em `erp-blueprint/docs/adr/`
- documentação do módulo afetado em `docs/`
- documentação local do módulo em `erp-platform/backend/app/modules/<module>/README.md` ou `erp-platform/frontend/lib/features/<feature>/README.md`, quando existir.

Antes de cada Task, quando houver dúvida técnica, comportamento específico de biblioteca ou modelagem de processo de mercado, o agente deve consultar documentação oficial das tecnologias envolvidas e referências de ERPs/WMS consolidados. A documentação da Task deve registrar referências consultadas, decisão arquitetural adotada e impacto futuro.

## Stack Oficial

Backend:

- Python 3.13
- FastAPI
- SQLAlchemy 2.x assíncrono
- Alembic
- Pydantic v2
- PostgreSQL
- Redis
- JWT
- Pytest
- Docker

Frontend:

- Flutter
- Riverpod
- GoRouter
- Dio
- Freezed
- MVVM
- Feature First
- Android, iOS, Web, Windows, Linux e macOS

Infraestrutura:

- Docker Compose
- PostgreSQL 16
- Redis
- Mailpit
- PgAdmin
- Nginx

Nenhuma tecnologia oficial deve ser substituída sem ADR futura.

## Arquitetura

Backend:

- Clean Architecture
- DDD simplificado
- Repository Pattern
- Use Case Pattern
- Dependency Injection
- Async/Await
- routers sem regra de negócio;
- endpoints sem acesso direto ao banco.

Frontend:

- Feature First
- MVVM
- Riverpod para estado
- GoRouter para navegação
- Dio para HTTP
- tema claro e escuro
- responsividade por plataforma
- widgets sem regra de negócio.

Regra multiplataforma permanente:

- nenhuma funcionalidade é considerada concluída se não nascer preparada para Web, Android, iOS, Windows, Linux e macOS;
- validações completas de Windows e Linux podem ocorrer em ambientes próprios, mas a implementação Flutter não deve introduzir dependências ou fluxos incompatíveis com essas plataformas;
- divergências entre SaaS e On-Premise não devem gerar bases de código separadas.

Regra de preparação evolutiva de entidades:

- toda nova entidade deve ser avaliada para suportar futuramente QR Code, código de barras, auditoria completa, sincronização offline, eventos Kafka, operação multi-filial e compatibilidade SaaS/On-Premise;
- toda nova entidade operacional deve possuir UUID interno e avaliar a necessidade de código curto para uso humano na operação;
- essa avaliação não autoriza implementar recursos futuros fora do escopo da Task;
- quando a Task não implementar um desses recursos, a documentação deve registrar a preparação ou o limite do escopo.

Organização esperada para módulos backend:

```text
erp-platform/backend/app/modules/<module>/
  application/
  domain/
  infrastructure/
  presentation/
  tests/
  README.md
```

## Multi-Tenancy

O tenant oficial é `Company`.

Entidades tenant-aware devem usar:

```text
tenant_id = companies.id
```

Regras permanentes:

- o frontend nunca define `tenant_id` confiável;
- login usa somente email e senha;
- o usuário pertence a exatamente uma empresa;
- o usuário possui exatamente uma filial ativa;
- o backend resolve tenant, filial ativa e papel pelo usuário autenticado;
- filtros por tenant são obrigatórios em repositórios e use cases;
- não misturar dados entre empresas;
- filiais devem pertencer ao tenant ativo;
- instalações SaaS usam API central e PostgreSQL compartilhado;
- instalações on-premises usam um único PostgreSQL local por empresa.
- tenant e deployment sao conceitos diferentes;
- deployments oficiais: `CLOUD_SHARED`, `CLOUD_DEDICATED`, `ON_PREMISE` e `HYBRID`;
- um tenant pode migrar entre deployments sem criar nova empresa;
- partner/reseller nao e tenant.

## Deployment E Distribuicao

Arquitetura oficial:

```text
ERP
  ↓
Deployment Layer
  ├── Cloud
  ├── On-Premise
  └── Hybrid
```

Regras:

- Cloud inicial e SaaS multi-tenant.
- Cloud Dedicated fica reservado para isolamento operacional ou contrato especial.
- On-Premise e o mesmo ERP rodando no ambiente local do cliente.
- Servidor On-Premise de producao recomendado: Linux.
- Windows, macOS, Linux, Android e iOS sao plataformas de acesso.
- Hybrid usa servidor local com Sync Gateway futuro para Rigaud Cloud.
- Offline-First completo e futuro, mas toda arquitetura deve considerar cache local, fila, idempotencia, sync, conflitos e versionamento.
- AI/MCP futuro deve respeitar tenant, branch, role, permissions e audit.

## SaaS, Planos e Feature Flags

A plataforma deve manter SaaS desacoplado dos módulos de negócio.

Conceitos oficiais:

- Planos
- Assinaturas
- Entitlements
- Feature Flags
- Billing Providers

Regras:

- módulos comerciais não devem conhecer detalhes de billing provider;
- billing real deve entrar por Strategy Pattern;
- `FakeBillingProvider` é aceito para desenvolvimento;
- bloqueios comerciais devem passar por entitlements/feature flags;
- integrações reais de cobrança e webhooks pertencem a Tasks futuras específicas.

## Segurança

Padrões obrigatórios:

- JWT com claims controladas pelo backend;
- JWT deve carregar `user_id`, `tenant_id`, `branch_id` e `role`;
- refresh token opaco e rotacionável;
- senhas sempre com hash;
- dados sensíveis nunca em logs;
- MFA habilitável/desabilitável por usuário;
- canais MFA preparados: email, telefone e aplicativo autenticador TOTP;
- RBAC preparado por roles, memberships e contexto ativo;
- validação de superusuário para endpoints administrativos.

## API, Logs e Auditoria

Toda API deve usar envelope padronizado:

```text
success
code
message
data
meta
request_id
timestamp
```

Regras:

- códigos e mensagens devem ficar no catálogo central;
- erros internos não devem vazar para o cliente;
- `request_id` deve acompanhar respostas e logs;
- `X-Correlation-ID` pode ser usado quando enviado pelo cliente;
- logs devem ser estruturados;
- auditoria persistida deve registrar eventos críticos;
- eventos de auditoria usam nomes estáveis como `category.created`.

## Banco de Dados

Regras permanentes:

- PostgreSQL compartilhado com isolamento lógico por `tenant_id`;
- UUID como identificador padrão;
- timestamps padronizados;
- soft delete quando aplicável;
- auditoria básica com `created_by`, `updated_by`, `deleted_by`;
- Alembic para migrations;
- migrations reversíveis;
- nenhuma tabela sem necessidade da Task;
- nenhuma entidade futura antecipada.

## Form Blueprint

A partir de REST-002, todo módulo com cadastro deve considerar um catálogo de formulários reutilizáveis.

Objetivo:

- acelerar implantação por segmento;
- permitir presets por ramo;
- reduzir configuração manual;
- manter cadastros compartilhados entre Restaurante, Loja e futuros segmentos.

Exemplos futuros:

- Restaurante: Bebidas, Pratos, Sobremesas.
- Loja: Camisetas, Calças, Tênis, Bolsas.
- Segmentos futuros: Farmácia, Oficina, Pet Shop.

Diretriz:

- documentar o blueprint do formulário quando um módulo de cadastro nascer;
- não implementar carregamento automático de presets sem Task específica;
- não misturar Form Blueprint com regra comercial do módulo.

## Documentacao Como Produto

DOC-009 congela a arquitetura de documentacao, Central de Ajuda e conhecimento.

Regras:

- documentacao nasce junto com a funcionalidade;
- `docs/index.md` e a entrada principal do produto;
- `docs/architecture/product-map.md` mantem o mapa vivo do produto;
- funcionalidades operacionais devem avaliar documentacao tecnica, Academy, Help Center, tutorial e FAQ;
- documentacao para usuario final deve explicar uso e resultado esperado, sem expor detalhes internos desnecessarios;
- documentacao tecnica deve registrar API, banco, regras, testes, troubleshooting e limites conhecidos quando aplicavel;
- conteudo de parceiros, revendedores, AI/MCP e Marketing AI permanece futuro ate task especifica;
- nenhum agente deve implementar Help Center, CMS, busca, portal de parceiro, IA ou automacao de marketing sem task propria.

## Backlog e Roadmap

Ordem oficial do Core Inventory e Inbound Logistics:

1. REST-001 — Cadastro de Produtos
2. DEV-010 — Tenant, Memberships, Filiais e Contexto Ativo
3. DEV-011 — Assinaturas, Planos e Limites
4. REST-002 — Categorias
5. DEV-012 — Authentication & Tenant Architecture Alignment
6. REST-003 — Inventory Engine
7. REST-004 — Warehouse Management
8. REST-005 — Warehouse Zones
9. REST-006 — Warehouse Locations
10. REST-007 — Receiving Documents
11. REST-008 — Goods Receipt
12. DOC-008 — Deployment & Distribution Architecture
13. DOC-009 — Product Documentation, Help Center & Knowledge Architecture
14. REST-009 — Put Away
15. REST-010 — Inventory Transactions
16. REST-011 — Inventory Count
17. REST-012 — Stock Adjustments
18. REST-013 — Transfers

Depois do Core Inventory, iniciar MVP Restaurante:

1. Restaurant-001 — Mesas
2. Restaurant-002 — Setores
3. Restaurant-003 — Garçons
4. Restaurant-004 — QR Code das Mesas
5. Restaurant-005 — Cardápio Online
6. Restaurant-006 — Pedidos
7. Restaurant-007 — Painel da Cozinha — KDS
8. Restaurant-008 — Delivery
9. Restaurant-009 — Caixa
10. Restaurant-010 — Cupom ou NFC-e

Não reordenar o backlog. Não avançar automaticamente para a próxima Task.

## Estratégia Engine-First

A partir da DOC-005, domínios comerciais reutilizáveis devem nascer como engines.

Fluxo obrigatório para engines:

```text
DOC
    ↓
IMPLEMENTAÇÃO
    ↓
REVIEW
    ↓
INTEGRAÇÃO
```

Regras:

- DOC congela domínio, eventos, fluxos, estados, integrações, offline strategy e limites.
- Implementação cria backend, frontend, testes e documentação operacional.
- Review estabiliza comportamento, segurança, performance e aderência arquitetural.
- Integração conecta a engine aos demais módulos.
- Toda engine deve ser demonstrável pelo Demo Environment quando aplicável.
- Kafka e Event Store permanecem planejados até tasks específicas.

## Dados Demo E Fluxos De Tela

- Toda Task que criar ou ampliar um módulo deve atualizar o seed compartilhado
  com dados suficientes para demonstrar os fluxos entregues, sempre que a
  funcionalidade for executável.
- O seed do módulo deve ser idempotente, respeitar tenant/filial e incluir as
  personas e permissões necessárias; não criar usuários duplicados por módulo
  quando a mesma identidade ERP e seus papéis forem suficientes.
- A documentação Academy do módulo deve incluir um fluxograma de navegação
  (preferencialmente Mermaid), inventário das telas e descrição do objetivo,
  ações e perfis autorizados de cada tela.
- Atualizações de telas devem manter esse material de treinamento coerente com
  a interface entregue. Não inventar fluxos de telas ainda não implementados.

## Git Flow

Não desenvolver diretamente em `main` ou `develop`.

Fluxo:

```text
develop
  -> feature/<task-id>-<descricao>
  -> commits pequenos
  -> push
  -> PR para develop
  -> validação integrada
  -> PR develop para main
  -> tag quando aplicável
```

Registrar no task registry:

- branch;
- commits;
- PR para develop;
- merge em develop;
- PR develop para main;
- merge em main;
- tag;
- testes executados;
- migrations;
- documentação.

## Testes e Validação

Validações padrão:

```bash
make lint
make test
make check-task TASK=<TASK-ID>
```

Backend:

```bash
docker compose --env-file .env.example exec -T backend ruff check app tests migrations
docker compose --env-file .env.example exec -T backend ruff format --check app tests migrations
docker compose --env-file .env.example exec -T backend pytest
```

Frontend:

```bash
cd erp-platform/frontend
flutter analyze
flutter test
flutter build web --dart-define=API_BASE_URL=http://localhost:8000
```

Plataformas:

- validar Android Emulator quando disponível;
- validar iOS Simulator somente em host macOS com Xcode configurado;
- validar macOS somente em host macOS;
- não executar builds Windows/Linux em host incompatível;
- registrar limitações reais no relatório final.

## Documentação

Cada Task deve atualizar, quando aplicável:

- `README.md`
- `CHANGELOG.md`
- `docs/<module>/`
- `docs/help/` para conteudo de ajuda, FAQ ou tutorial;
- `docs/architecture/product-map.md` quando o status do produto mudar;
- README local do módulo;
- Academy em `erp-blueprint/docs/academy/`;
- backlog;
- roadmap;
- task registry;
- OpenAPI, quando a API mudar.

## Proibições

Não fazer:

- funcionalidade fora da Task;
- CRUD futuro não solicitado;
- regra de negócio em widget ou router;
- acesso direto ao banco no endpoint;
- segredo em código ou documentação;
- URLs fixas sem configuração por ambiente;
- alteração de arquitetura sem ADR;
- reordenação de backlog;
- refatoração ampla sem necessidade;
- criação de arquitetura paralela;
- avanço automático para a próxima Task.

## Próxima Task Após Esta Diretriz

Depois deste documento estar versionado, a próxima feature planejada é:

```text
REST-002 — Categorias de Produtos
```

Ela deve iniciar em:

```text
feature/rest-002-product-categories
```

e deve continuar obedecendo a este Master Development Prompt.
