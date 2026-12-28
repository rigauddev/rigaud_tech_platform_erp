# CRM — Fluxo aprovado e sequência de entregas

Este documento antecede a implementação das telas comerciais reais. O protótipo navegável em `docs/crm/prototype/index.html` serve para validar navegação e entendimento do processo; seus dados são demonstrativos e não representam a API ou o banco.

## Fluxo principal

```mermaid
flowchart LR
    A[Entrada CRM] --> B[Visão geral]
    B --> C[Leads]
    C --> D{Lead qualificado?}
    D -- Não --> E[Atividade de retorno]
    E --> C
    D -- Sim --> F[Oportunidade]
    F --> G[Funil / Kanban]
    G --> H{Ganha?}
    H -- Não --> I[Registrar motivo de perda]
    H -- Sim --> J[Cliente ERP existente ou associação autorizada]
    K[WhatsApp / Instagram] --> L[Webhook autenticado]
    L --> M[Contato externo]
    M --> N[Conversa / Inbox]
    N --> O[Resposta externa ou nota interna]
    N --> P{Precisa suporte?}
    P -- Sim --> Q[Chamado no módulo Support]
    P -- Não --> R[Continuar atendimento CRM]
    Q --> N
```

## Navegação do protótipo

1. Visão geral → Leads.
2. Leads → detalhe do lead → criar oportunidade.
3. Oportunidade → Kanban → movimentar etapa.
4. Inbox → conversa → contexto do cliente → abrir chamado.
5. Canais → status Meta → voltar à Inbox.
6. Suporte → chamado relacionado → voltar à conversa.

## Sequência de branches e prompts

As branches futuras não devem ser criadas todas antecipadamente, pois cada uma deve nascer do `develop` validado após o merge da anterior. A sequência planejada é:

| Ordem | Task / Prompt | Branch a criar no início | Escopo |
|---:|---|---|---|
| 0 | `DOC-CRM-002` — este protótipo | `docs/doc-crm-002-flow-prototype` | Fluxo, navegação e validação visual antes do código real |
| 1 | Prompt 10 — CRM comercial | `feature/crm-009-frontend-sales` | Leads, formulários, detalhes, oportunidades, Kanban e atividades |
| 2 | Prompt 11 — Inbox | `feature/crm-010-frontend-inbox` | Lista de conversas, mensagens, notas, atribuição e contexto |
| 3 | Prompt 12 — Suporte no CRM | `feature/crm-011-frontend-support-link` | Vínculo e abertura de chamados usando Support existente |
| 4 | Prompt 07 — integração Meta completa | `feature/crm-012-meta-send-and-processing` | Envio, normalização, status, retry e teste autorizado WhatsApp/Instagram |
| 5 | Prompt 13 — qualidade e segurança | `feature/crm-013-crm-quality-security` | Testes integrados, isolamento, segurança e validação multiplataforma |
| 6 | Prompt 14 — documentação da entrega | `docs/doc-crm-003-delivery-documentation` | Manual técnico, Help Center, FAQ, tutorial e evidências |

Essa tabela é planejamento. A regra permanente continua sendo uma Task, um Prompt e uma Entrega por branch/PR.

## Critérios para aprovar o protótipo

- O usuário entende onde começa um lead e quando ele vira oportunidade.
- A movimentação do Kanban não esconde a necessidade de confirmação do backend.
- A Inbox diferencia mensagem externa de nota interna.
- O cliente canônico do ERP aparece como vínculo, não como cadastro paralelo.
- Um chamado de suporte pode ser aberto a partir da conversa e retorna ao mesmo contexto.
- WhatsApp e Instagram aparecem como canais com status, mas não prometem conexão sem credenciais e teste Meta.
- Em telas menores, os painéis da Inbox podem virar etapas sem perder o contexto.

## Limites

O protótipo não chama API, não grava dados, não usa credenciais e não substitui os testes de widget. Depois da aprovação visual, o Prompt 10 será implementado sobre os contratos backend existentes.
