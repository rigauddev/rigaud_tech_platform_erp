# SUPPORT-001 — Suporte Técnico: Arquitetura e Operação

## Objetivo

Este material ensina a equipe a operar e evoluir o piloto de suporte, mantendo
identidades, dados e permissões separados do ERP e entre clientes.

## Mapa de navegação do piloto

```mermaid
flowchart TD
    ERPLogin["Login ERP"] --> StaffRole{"Papel de suporte"}
    StaffRole -->|Bootstrap| Activation["Gestão: ativação do primeiro líder"]
    Activation --> Queue["Painel da Rigaud: fila"]
    StaffRole -->|Atendente ou líder| Queue
    Queue --> Ticket["Detalhe do chamado"]
    Ticket --> Queue
    Queue --> Reports["Relatórios"]
    Reports --> Queue
    Queue --> Management["Gestão do suporte"]
    Management --> Accounts["Contas, membros e identidades"]
    Management --> Team["Equipe e competências"]
    Management --> Targets["Metas de primeira resposta"]
    Management --> Hours["Horário de atendimento"]
    Management --> Queue

    IndividualLogin["Login individual do suporte"] --> CustomerPortal["Portal do cliente"]
    CustomerPortal --> NewTicket["Abertura do chamado"]
    NewTicket --> CustomerTicket["Detalhe e acompanhamento"]
    CustomerPortal --> CustomerReports["Relatórios da conta"]
    CustomerTicket --> CustomerPortal
    CustomerReports --> CustomerPortal
```

### Inventário de telas

| Tela | Objetivo | Ações principais | Perfis |
|---|---|---|---|
| Login individual | Autenticar pessoa física no suporte | Entrar com identidade provisionada | Cliente individual |
| Portal do cliente | Consultar chamados e relatórios permitidos | Abrir chamado, consultar chamados, relatórios da conta | Cliente individual ou membro empresarial vinculado |
| Abertura do chamado | Descrever problema e anexar evidências aceitas | Selecionar categoria, prioridade, impacto, área e enviar | Cliente autorizado |
| Detalhe do chamado | Acompanhar conversa, status, reparo e orçamento | Responder, anexar arquivo, aprovar/rejeitar orçamento quando autorizado | Cliente autorizado ou equipe atribuída |
| Painel da Rigaud | Monitorar e distribuir atendimentos | Filtrar fila, abrir chamado, consultar relatórios e gestão | Atendente ou líder |
| Gestão do suporte | Configurar contas, equipe e metas | Provisionar identidades, vincular membros, configurar competências, metas e horários | Líder de suporte |
| Relatórios | Consultar volume e indicadores de atendimento | Analisar dados no escopo autorizado | Equipe Rigaud ou cliente da própria conta |

O mapa descreve somente as telas implementadas no piloto. Marketplace de
serviços/peças, formulários configuráveis, agendamento de visitas e anexos de
vídeo não fazem parte do contrato SUPPORT-001; devem ser especificados e
aprovados em uma Task de produto antes da implementação.

As telas da equipe e de usuários autenticados no ERP usam o menu lateral global.
O acesso individual ao suporte mantém seu portal isolado, sem expor a navegação
administrativa do ERP.

## Modelo de identidade e tenant

`Company` continua sendo o tenant ERP. Os registros de atendimento pertencem
ao tenant de serviço Rigaud e carregam `customer_account_id` obrigatório.
Todas as consultas também filtram pelo tenant de serviço. A conta de suporte
representa um cliente individual ou uma empresa e não substitui `Company`.

- Usuário empresarial: vínculo explícito de `AuthUser` e tenant ERP à conta de
  suporte; não criar segunda membership ERP.
- Pessoa física: identidade e token exclusivos de suporte, sem permissões de
  ERP.
- Equipe Rigaud: papel explícito `support_agent` ou `support_lead`.
- Superusuário ERP: pode optar explicitamente por ser o primeiro líder, mas não
  lê chamados ou dados de clientes antes da atribuição persistida.

`SUPPORT_SERVICE_TENANT_ID` deve ser o UUID de uma `Company` ativa da Rigaud.
O valor zerado dos exemplos é inválido intencionalmente. Tenant ausente ou
inválido interrompe a operação com erro explícito; não use tenant do token como
fallback.

### Dados de demonstração

Configure o tenant de serviço e execute `make demo-support`. O seed cria os
perfis de atendente, cliente empresarial e pessoa física, além de dois chamados
com conversas; o caso individual inclui diagnóstico e orçamento pendente de
aprovação. A operação é idempotente e não concede papel de suporte ao
administrador da plataforma. Consulte os logins em `docs/demo/accounts.md`.

## Autorização e escopo

O domínio verifica papel/capacidade antes de cada ação e aplica escopo no
repositório por `tenant_id` e, para dados de cliente, `customer_account_id`.
Não confiar em IDs de tenant/conta enviados no body. Notas internas e mensagens
públicas são separadas. A decisão de orçamento exige papel de aprovação,
corresponde à versão mais recente e não pode ser repetida.

Anexos têm tipo e tamanho validados, ficam privados e só são baixados por
endpoint autenticado. Não publicar URLs estáticas. O endpoint de upload recebe
bytes no body, MIME em `Content-Type` e nome em `X-File-Name`.

## Atendimento

Tickets exigem categoria, prioridade e descrição. Roteamento automático
encontra atendentes com competência na categoria e escolhe menor carga ativa;
sem elegíveis, mantém a fila sem responsável. Líderes podem atribuir, categorias
e habilidades.

Alvos de primeira resposta são configuráveis por prioridade/categoria e
calculados na zona definida por `SUPPORT_BUSINESS_TIMEZONE` e janelas de horas
úteis. A primeira resposta é a mensagem pública inicial de atendente; notas
internas não contam. Pausas e reaberturas são computadas pelos eventos de
status. O piloto mede, não promete SLA.

## API e persistência

As rotas vivem em `app/modules/support/presentation/router.py`; schemas
publicados especificam requests e responses. `application/service.py` concentra
regras de domínio e `infrastructure/repository.py` centraliza escopo SQL.
`0028_support_technical_support.py` cria contas, identidades, memberships,
papéis, tickets, mensagens, anexos, equipamentos, reparos, orçamentos, decisões,
metas, calendário e auditoria.

## Testes locais

```powershell
Set-Location erp-platform\backend
python -m pytest tests\unit\support -q
python -m ruff check app\modules\support tests\unit\support
```

```powershell
Set-Location erp-platform\frontend
flutter analyze
flutter test test\support
flutter build web
```

Contrato de produto: `docs/support/technical-support.md`. Guia do cliente e
perguntas frequentes: `docs/help/support/technical-support-pilot.md`.
