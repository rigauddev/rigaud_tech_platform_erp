# Modelo de dados conceitual — CRM

Este modelo é uma referência de domínio. Não criar tabelas antes de comparar com os modelos existentes no ERP.

## 1. Entidades candidatas

| Entidade | Responsabilidade |
|---|---|
| `leads` | potenciais clientes e origem |
| `lead_sources` | fontes de captação |
| `pipelines` | funis comerciais |
| `pipeline_stages` | etapas dos funis |
| `opportunities` | negócios em andamento |
| `activities` | tarefas, ligações, reuniões e notas |
| `channel_accounts` | contas conectadas por empresa |
| `channel_contacts` | identificadores externos dos contatos |
| `conversations` | sessões de atendimento |
| `messages` | mensagens de entrada e saída |
| `message_attachments` | metadados de anexos |
| `quick_replies` | respostas rápidas |
| `conversation_assignments` | histórico de atribuição, se necessário |
| `webhook_events` | deduplicação e rastreamento de eventos |
| `outbox_events` | publicação confiável de eventos internos, se adotado |

## 2. Reutilizar do ERP

Não duplicar:
- empresas;
- usuários;
- clientes;
- departamentos, se já existirem;
- permissões;
- arquivos, se houver serviço comum;
- auditoria, se houver serviço comum;
- chamados, quando o módulo de suporte já fornecer esse domínio.

## 3. Campos conceituais

### Lead
- id;
- company_id, se multiempresa;
- nome;
- dados de contato mínimos;
- origem;
- status;
- responsável;
- customer_id opcional;
- created_at / updated_at.

### Opportunity
- id;
- company_id;
- lead_id e/ou customer_id;
- pipeline_id;
- stage_id;
- título;
- valor e moeda, se aplicável;
- previsão de fechamento;
- responsável;
- motivo de perda;
- datas.

### Conversation
- id;
- company_id;
- channel_account_id;
- customer_id opcional;
- channel_contact_id;
- status;
- prioridade;
- assigned_user_id opcional;
- last_message_at;
- created_at / updated_at.

### Message
- id;
- conversation_id;
- external_message_id opcional;
- direction (inbound/outbound);
- message_type;
- content ou referência segura ao conteúdo;
- status;
- sender/recipient metadata;
- timestamps.

## 4. Integridade

- Definir chaves estrangeiras.
- Aplicar unicidade para eventos/mensagens externas conforme escopo real do provedor.
- Criar índices para company_id, status, responsável, datas e IDs externos.
- Usar transações.
- Definir política de exclusão e retenção.
- Proteger anexos.
- Não confiar em company_id recebido do frontend.

## 5. Prompt para modelagem física

Compare este modelo com o banco real do ERP. Apresente tabela por tabela o que já existe, o que pode ser estendido e o que realmente precisa ser criado. Proponha migrations compatíveis, índices, constraints, relações e plano de migração. Não execute mudanças destrutivas. Aguarde aprovação antes de aplicar migrations.
