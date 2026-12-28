# Master Roadmap

Roadmap oficial da Rigaud Tech Platform ERP.

## Fase 1 — Fundação

- Workspace.
- Blueprint.
- Plataforma.
- Docker.
- Backend Starter.
- Flutter Starter.
- Banco de Dados Core.
- Autenticação.
- Empresas.
- Usuários.
- Governança, auditoria e respostas da API.
- Autenticação em dois fatores.
- Tenant, memberships, filiais e contexto ativo.
- Alinhamento Auth/Tenant: usuário com empresa única e filial ativa única.

Estado atual: concluído até DEV-012 em review.

Refinamento transversal em review: UI-002 — Navigation & Application Shell, com entrada direta no Login, navegação por contexto, retorno nas subtelas e identidade visual ajustada.

Correção transversal em review: UI-003 — Navigation Access & Login Brand Fix, com menu coerente com a guarda de rotas, acesso demo restrito à plataforma e marca de Login registrada no bundle Flutter.

Refinamento transversal em review: UI-004 — Localization & Login Flow, com seletor Português/English, conteúdo consistente nas telas alteradas e recuperação de senha visual preparada para integração futura.

Próxima task prevista: DEV-011 — Assinaturas, Planos e Limites.

## Fase 2 — Core Inventory E Inbound Logistics

Objetivo: concluir o fluxo compartilhado de estoque antes das operações de restaurante e varejo.

Suporte transversal:

- Demo Environment para desenvolvimento, QA e demonstrações.
- Inventory Engine Domain antes da implementação REST-003.
- Deployment & Distribution Architecture antes de ampliar distribuicao Cloud/On-Premise/Hybrid.
- Product Documentation, Help Center & Knowledge Architecture antes de ampliar funcionalidades operacionais.
- Windows Desktop Client Setup and Installation Testing (DOC-013) documenta
  somente o build local de QA; nao cria um instalador distribuivel nem altera a
  proxima task comercial DEV-011.
- On-Premise Installation Wizard & Licensing Architecture (DOC-012) prepara uma
  especificacao futura sem alterar a ordem comercial vigente nem a proxima task
  oficial DEV-011.

Engines planejadas:

- ENGINE-001 — Inventory Engine.
- ENGINE-002 — Order Engine.
- ENGINE-003 — Restaurant Engine.
- ENGINE-004 — POS Engine.
- ENGINE-005 — Financial Engine.
- ENGINE-006 — Reporting Engine.

Sequência:

- Produtos.
- Tenant, memberships, filiais e contexto ativo.
- Assinaturas, planos e limites.
- Categorias de Produtos.
- Alinhamento Auth/Tenant.
- Inventory Engine.
- Warehouse Management.
- Warehouse Zones.
- Warehouse Locations.
- Receiving Documents.
- Goods Receipt.
- Deployment & Distribution Architecture.
- Product Documentation, Help Center & Knowledge Architecture.
- Put Away.
- Inventory Transactions.
- Inventory Count.
- Stock Adjustments.
- Transfers.

## Fase 3 — MVP Restaurante

## Gate transversal — Core de Clientes

Antes do CRM comercial, o produto precisa do cadastro canônico compartilhado:

- `CORE-CLIENTS-001` — definição arquitetural do `Customer`.
- `CORE-CLIENTS-002` — implementação backend, API, migration e testes.

CRM, Suporte, Vendas e Restaurante devem referenciar esse cadastro por contrato,
sem duplicar clientes por módulo.

Objetivo: construir o fluxo operacional inicial de restaurante sobre o Core compartilhado.

Gate concluído/em revisão: DOC-011 — Restaurant Operations Core. O domínio único será configurável para Restaurante, Bar, Lanchonete, Café, Pizzaria, Food Truck e Delivery; Gestão, Garçom, KDS, PDV e Cliente/Menu Online permanecem experiências sobre a mesma plataforma.

Sequência:

- Mesas.
- Setores.
- Garçons.
- Menu do Dia e Disponibilidade Comercial. ✅ RESTAURANT-004 em review.
- QR Code da Mesa. 🔄 RESTAURANT-005 em review.
- Cardápio Online. 🔄 RESTAURANT-006 em review.
- Pedidos, notificação ao garçom e roteamento para cozinha.
- KDS e impressão de produção.
- Delivery.
- Caixa.
- Cupom ou NFC-e.

O app de Garçom será uma experiência focada no atendimento na mesma base Flutter e backend. Ele poderá encaminhar pagamento ao Caixa/PDV; impressão e KDS compartilharão roteamento por estação e, na task própria, controlarão fila, início, pronto/retirada e estimativa baseada em tempo médio e carga de preparo.

Experiencias ainda planejadas sobre essa base: gestao responsiva do restaurante, app operacional de garcom, KDS, app/portal do cliente por QR Code, PDV e entrada fiscal por NF-e/XML. Nenhuma delas esta implementada nesta fase de estoque.

## Fase 4 — MVP Loja de Roupas

Objetivo: reutilizar o Core e especializar o domínio Fashion.

Sequência:

- Produtos e variações.
- Categorias.
- Estoque compartilhado.
- Clientes.
- Pré-venda.
- Venda.
- Caixa.
- Cupom.
- NFC-e.

## Fase 5 — Evoluções Futuras

### EPIC-RESTAURANT-PRODUCTION

- Recipe Engine.
- Production Planning.
- Daily Production.
- Kitchen Production.
- Consumption.
- Waste.
- Forecast.
- AI Insights.

Produção permanece separada do estoque. Estoque registra consumo e perdas por eventos de `InventoryMovement`; receitas, planejamento e cozinha pertencem ao domínio Restaurant Production.

No MVP, a equipe publica diariamente os pratos disponíveis e a quantidade comercial vendável. Esta cota não substitui saldo físico. Restaurant Production será opcional por empresa e filial: quando habilitada no futuro, poderá sugerir ou limitar a cota por receita, produção, insumos e capacidade.

- Financial MVP.
- HR MVP com Employees, Departments, Shifts, Schedules, Vacation e Attendance.
- Production MVP, com cliente real aguardando esta capacidade.
- AI/MCP incremental.
- Marketplace.
- Offline-first.
- Armazenamento externo de backups.
- WAL e Point-in-Time Recovery.
- Permissões avançadas.
- Planos e cobrança SaaS.

## Piloto Independente — Suporte Técnico Rigaud

SUPPORT-001 foi iniciado por solicitação explícita do produto, sem alterar a
ordem congelada do Core Inventory, Restaurante ou Loja. O escopo aprovado está
em `docs/support/technical-support.md` e nas ADRs 0011 e 0012:

- contas de suporte para pessoas físicas e clientes empresariais, cadastro
  individual com email verificado e acesso empresarial concedido pelo
  administrador a usuários ERP existentes;
- catálogo público de serviços baseado em categorias de suporte;
- usuários empresariais associados ao tenant ERP existente, sem membership
  adicional de ERP;
- fila por prioridade/categoria, roteamento por competência e carga, prazos
  mensuráveis configurados por horas úteis;
- conversa auditável, encaminhamento manual para WhatsApp e resumo registrado;
- reparos, orçamento versionado e autorização por papel;
- integração bidirecional WhatsApp, partes/estoque, pagamentos e IA/RAG/MCP
  permanecem fora deste piloto.
