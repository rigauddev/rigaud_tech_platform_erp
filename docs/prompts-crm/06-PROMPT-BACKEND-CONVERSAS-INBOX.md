# Prompt 06 — Backend: conversas, mensagens e caixa de entrada

Implemente o domínio de atendimento omnichannel no backend existente, sem ainda presumir que os conectores externos estejam ativos.

## Escopo

- contas/canais conectados;
- contatos externos;
- conversas;
- mensagens recebidas e enviadas;
- anexos;
- filas e responsáveis;
- status de conversa;
- prioridade;
- histórico de atribuição;
- respostas rápidas;
- atualização em tempo real ou mecanismo de atualização compatível com a infraestrutura atual.

## Requisitos

- Conversa pode ser associada a cliente do ERP, mas também pode aguardar identificação.
- Diferenciar contato externo de cliente cadastrado.
- Mensagens devem registrar direção, tipo, timestamps e status.
- Distinguir mensagem pública de nota interna.
- Registrar ID externo para deduplicação.
- Impedir que mensagens de uma empresa sejam vistas por outra.
- Paginar histórico de mensagens.
- Armazenar anexos em serviço privado.
- Não retornar tokens de canais.

## API candidata

Adaptar aos padrões reais:
- `GET /api/v1/crm/conversations`
- `GET /api/v1/crm/conversations/{id}`
- `GET /api/v1/crm/conversations/{id}/messages`
- `POST /api/v1/crm/conversations/{id}/assign`
- `PATCH /api/v1/crm/conversations/{id}`
- `POST /api/v1/crm/conversations/{id}/messages`
- `POST /api/v1/crm/conversations/{id}/notes`

## Testes

Cobrir autorização, isolamento, paginação, ordenação, duplicidade de mensagens, atribuição e distinção entre nota interna e mensagem externa.

Entregar contratos, migrações, testes e documentação. Não simular integração com provedor como se fosse real.
