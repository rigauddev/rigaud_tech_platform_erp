# CRM Flutter — fundação visual

Esta entrega integra a navegação inicial do CRM ao aplicativo Flutter existente. Ela reutiliza `AppScaffold`, `AppRoutes`, `RouteGuard`, o tema do ERP e o `ProviderScope` existente.

As telas desta etapa são base navegável. Elas não criam dados fictícios e não acessam PostgreSQL. Leads, funil, Inbox, canais Meta e relatórios serão conectados às APIs em tasks próprias.

## Rotas

- `/crm` — visão geral;
- `/crm/leads` — leads;
- `/crm/pipelines` — funis;
- `/crm/opportunities` — oportunidades;
- `/crm/activities` — atividades;
- `/crm/inbox` — caixa de entrada;
- `/crm/quick-replies` — respostas rápidas;
- `/crm/channels` — canais;
- `/crm/reports` — relatórios;
- `/crm/settings` — configurações.

Todas as rotas exigem sessão do ERP. A autorização de negócio permanece no backend; a tela não armazena tokens de WhatsApp ou Instagram.
