# Suporte Técnico Rigaud — Contrato do Piloto

## Escopo aprovado

O piloto atende dúvidas técnicas sobre o ERP e acompanha reparos básicos de
equipamentos. Suporta contas empresariais e individuais; a central é operada
pela Rigaud Tech.

### Experiência do cliente

- Abrir chamado com categoria, resumo, área do ERP ou equipamento afetado,
  impacto, descrição, contato e capturas de tela.
- Consultar status, conversa visível ao cliente, etapas de reparo e decisão
  do orçamento dentro da conta autorizada.
- Enviar mensagem e anexo visíveis ao cliente.
- Abrir o WhatsApp com referência/contexto do chamado se houver número
  configurado; o atendente registra o resumo da conversa no chamado.
- Consultar orçamento de reparo versionado e aprovar ou rejeitar se autorizado.

### Experiência da equipe Rigaud

- Monitorar chamados novos e sem responsável por prioridade, prazo da primeira
  resposta e idade. A fila pode ser atualizada consultando a API; WebSocket
  não é requisito do piloto.
- Distribuir chamados por competência na categoria e, em seguida, pela menor
  quantidade de chamados ativos do atendente elegível. Sem atendente elegível,
  manter na fila sem responsável.
- Assumir/reencaminhar, alterar status, registrar nota interna, responder ao
  cliente, atualizar diagnóstico/reparo do equipamento e revisar orçamentos.
- Consultar relatórios de volume, categoria, prioridade, idade, primeira
  resposta, resolução e decisões de orçamento. Relatórios de cliente limitados
  à conta correspondente.

## Identidade e permissões

Os registros pertencem ao tenant de serviço Rigaud configurado e contêm um
`customer_account_id` obrigatório. Todas as leituras e gravações verificam a
conta; nenhum dos identificadores é confiado apenas por vir no payload.
Configure `SUPPORT_SERVICE_TENANT_ID` com o UUID de uma `Company` Rigaud ativa.
Os exemplos de ambiente usam UUID zerado inválido; o serviço responde `503`
até a configuração real e nunca usa o tenant do usuário como fallback.
No Docker Compose, defina essa variável no ambiente do host antes de subir ou
recriar o backend; o Compose a encaminha explicitamente ao serviço.

Para demonstrar os fluxos do piloto, configure esse UUID e execute
`make demo-support`. O comando é idempotente, cria uma conta empresarial e
uma individual, e configura atendente, categorias, chamados, mensagens,
reparo, orçamento e metas. Ele não concede papel de suporte ao
`platform@rigaudtech.com`; use o fluxo de ativação explícita para provisionar
o primeiro líder. Os logins e senha de desenvolvimento estão em
`docs/demo/accounts.md`.

| Ator | Escopo de chamados | Permissões principais |
|---|---|---|
| Cliente pessoa física | Sua conta individual | Abrir/consultar chamados, responder, acompanhar reparo, aprovar/rejeitar orçamento próprio |
| Solicitante empresarial | Chamados abertos por ele | Abrir/consultar próprios chamados, responder, fornecer evidências |
| Administrador do cliente empresarial | Todos os chamados da conta vinculada | Gerenciar membros de suporte e consultar histórico da conta |
| Gestor/aprovador financeiro empresarial | Orçamento e contexto mínimo; visibilidade adicional somente se concedida | Aprovar/rejeitar orçamento da conta vinculada |
| Atendente Rigaud | Chamados atribuídos e fila permitida | Responder, nota interna, diagnóstico, atualização do reparo e preparação de orçamento |
| Líder de suporte Rigaud | Fila/equipe sob sua gestão | Reatribuir, gerir competências/roteamento, escalar e consultar relatórios da equipe |
| Superusuário da plataforma | Sem acesso implícito ao suporte | Deve receber papel explícito; acesso auditado |

Membros empresariais vinculam um `AuthUser` ERP existente e seu tenant de
empresa à conta de suporte; isso não cria outra associação ERP. Pessoas físicas
usam identidade exclusiva de suporte, sem acesso ao ERP. Visibilidade de
chamados e poder de aprovar orçamento são permissões independentes.

Pessoas físicas podem se cadastrar publicamente com email e senha, mas só
entram no portal depois de confirmar o código enviado por email. O código é
armazenado como hash, expira conforme a configuração OTP, tem limite de
tentativas e reenvio limitado a uma vez por minuto. A resposta de cadastro não
revela se o email já existe. Identidades individuais criadas diretamente por
um líder de suporte são consideradas verificadas.

Usuários empresariais não fazem cadastro no portal. Um administrador da
empresa concede acesso a um usuário ERP ativo da própria empresa; o acesso é
como solicitante e não cria uma identidade ERP ou membership adicional. Esse
fluxo concede acesso imediatamente e não envia um email separado de convite.

O catálogo público lista categorias ativas com descrição. Escolher um serviço
leva ao fluxo autenticado de abertura do chamado; não há preço, checkout ou
venda automática. Quando necessário, a equipe registra uma versão do orçamento
no chamado e o cliente autorizado aprova ou rejeita dentro do ERP. A página
institucional Wix pode divulgar serviços e encaminhar ao portal, mas não
armazena chamados, orçamentos ou aprovações.

No desenvolvimento, o código de verificação chega ao Mailpit. A entrega SMTP
de desenvolvimento está desabilitada em produção; enquanto não existir um
provedor de email de produção configurado, o cadastro falha explicitamente
com `503` em vez de confirmar um envio inexistente.

## Ciclo do chamado e relatórios

Status iniciais: `NEW`, `IN_PROGRESS`, `WAITING_FOR_CUSTOMER`,
`WAITING_FOR_PARTS`, `AWAITING_ESTIMATE_APPROVAL`, `RESOLVED`, `CLOSED`.
Prioridade e categoria são obrigatórias para roteamento. Metas de primeira
resposta são configuráveis por prioridade/categoria e usam calendário de horas
úteis. O piloto mede os tempos, mas não promete SLA externo.

A primeira resposta é registrada na primeira mensagem do atendente visível ao
cliente. Notas internas não contam como resposta. Reabertura, pausa e
calendário útil devem constar explicitamente no histórico para cálculo dos
indicadores.

Para iniciar a equipe, um superusuário ERP pertencente ao tenant de serviço
pode solicitar explicitamente seu próprio papel `support_lead` em
`PUT /support/staff/roles`. Essa operação não concede acesso a chamados antes
da atribuição persistida; depois, o líder configura os demais papéis.

## Dados e auditoria

Entidades do suporte: conta do cliente, identidade exclusiva de suporte,
associação empresarial, categoria, competência do atendente, chamado,
histórico de atribuição, mensagem, anexo, equipamento, atualização de reparo,
versão de orçamento, decisão de aprovação e evento de auditoria.

Auditar criação, mudanças de categoria/prioridade/status, atribuição,
mensagens internas e externas, acesso a anexos, mudanças em equipamento,
revisões/decisões de orçamento e acesso privilegiado, com ator e data/hora.
Separar notas internas das mensagens visíveis. Validar tipo/tamanho dos
arquivos e servi-los somente por endpoint autorizado, nunca por URL pública.

## Contrato de API

O frontend e backend compartilham estes recursos sob `/api/v1`:

- `POST /support/auth/individual/login`: autenticar identidade exclusiva de
  suporte com email verificado.
- `POST /support/auth/individual/register`: iniciar cadastro individual; a
  resposta é genérica para evitar enumeração de emails.
- `POST /support/auth/individual/verify-email`: validar o código de seis
  dígitos e ativar a identidade individual.
- `GET /support/services`: catálogo público de categorias ativas com
  descrição.
- `GET /support/me`: ator autenticado, conta vinculada e capacidades de suporte.
- `GET/POST /support/tickets`: listar no escopo autorizado/abrir chamado.
- `GET /support/tickets/{id}`: detalhes visíveis ao ator autorizado.
- `GET /support/tickets/{id}/attachments`: metadados dos anexos autorizados.
- `POST /support/attachments`: enviar anexo privado validado; a resposta
  fornece referência para anexar ao chamado.
- `GET/POST /support/tickets/{id}/messages`: histórico e envio de mensagem;
  agente pode marcar nota interna se tiver permissão.
- `GET /support/queue`: fila de trabalho visível à equipe Rigaud.
- `GET /support/staff`: atendentes ativos, somente para líder de suporte.
- `GET /support/staff/candidates`: busca de usuários ERP do tenant de serviço
  para atribuição de papel, somente para líder.
- `GET/POST /support/accounts`: listar/criar contas de suporte (liderança).
- `GET /support/company-candidates`: buscar empresas ERP ativas para vínculo,
  por nome ou documento (liderança).
- `GET /support/accounts/{id}/members` e `POST /support/accounts/{id}/members`:
  consultar/vincular usuários do tenant ERP correspondente.
- `POST /support/accounts/{id}/members/invite`: administrador empresarial
  concede acesso de solicitante a um usuário ERP ativo da própria empresa.
- `GET /support/accounts/{id}/identities/individual`: listar identidades
  individuais provisionadas sem expor credenciais.
- `POST /support/accounts/{id}/identities/individual`: provisionar identidade
  exclusiva de pessoa física, com senha temporária exibida uma única vez.
- `GET /support/accounts/{id}/erp-users`: buscar usuários ERP do cliente por
  email para vínculo empresarial.
- `GET /support/estimates/pending`: resumos mínimos de orçamentos aguardando
  decisão na conta autorizada.
- `POST /support/tickets/{id}/claim`: assumir chamado disponível.
- `PATCH /support/tickets/{id}/status`: transição autorizada de status.
- `GET/POST /support/tickets/{id}/repairs`: histórico e atualização de reparo.
- `GET/POST /support/tickets/{id}/estimates`: consultar/criar versão de orçamento.
- `POST /support/estimates/{id}/decision`: decisão de aprovação/rejeição.
- `GET /support/reports`: indicadores da equipe ou da conta autorizada.
- `GET/PUT /support/response-targets` e `GET/PUT /support/business-hours`:
  consultar/configurar metas de resposta e calendário útil (liderança).

O upload em `POST /support/attachments` recebe bytes brutos, o MIME em
`Content-Type` e o nome em `X-File-Name`; não usa `multipart/form-data`.
Todos os recursos verificam tenant e conta no servidor. Schemas tipados e
paginação/filtros são publicados no OpenAPI.

## Limites de integração

- API de provedor WhatsApp fica para depois. Link click-to-chat opcional usa
  configuração de deployment; não incluir número ou credencial no código.
- Peças são descritivas no piloto; não movimentar ou reservar estoque.
- Sem pagamentos, assinatura eletrônica, diagnóstico automático, AI/MCP ou RAG.
- Prazos de retenção e calendários de suporte específicos de cliente precisam
  de configuração operacional antes de produção.

## Referências consultadas

- [Atlassian Service Management Forms](https://support.atlassian.com/jira-service-management-cloud/docs/what-are-forms/)
- [Atlassian Service Management Queues](https://support.atlassian.com/jira-service-management-cloud/docs/what-are-queues/)
- [Odoo Helpdesk](https://www.odoo.com/documentation/18.0/applications/services/helpdesk.html)
- [Odoo Helpdesk after-sales](https://www.odoo.com/documentation/18.0/applications/services/helpdesk/advanced/after_sales.html)
- [Odoo repair orders](https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/repairs/repair_orders.html)
- [Meta WhatsApp webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview)
- [Brazil LGPD, Law 13.709/2018](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm)
