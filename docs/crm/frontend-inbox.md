# CRM-010 - Caixa de entrada omnichannel

## Escopo

A caixa de entrada reutiliza o shell Flutter do ERP e os contratos existentes do backend CRM. Em desktop, exibe lista de conversas, conversa atual e contexto lateral. Em telas menores, apresenta primeiro a lista e depois a conversa com o contexto abaixo, evitando três colunas estreitas.

## Contratos utilizados

- `GET /api/v1/crm/conversations` para a lista paginada;
- `GET /api/v1/crm/conversations/{id}/messages` para o histórico;
- `POST /api/v1/crm/conversations/{id}/messages` para resposta ao cliente;
- `POST /api/v1/crm/conversations/{id}/notes` para nota interna;
- `POST /api/v1/crm/conversations/{id}/assign` para atribuição;
- `PATCH /api/v1/crm/conversations/{id}` para status e prioridade.

O contrato atual não retorna nome de contato, prévia de mensagem, contador de não lidas ou nome de canal. A tela usa identificadores e campos disponíveis, sem inventar dados. O endpoint de usuários é opcional para a atribuição: se o acesso for restrito, a conversa continua utilizável sem a lista de responsáveis.

## Atualização e segurança

O projeto não possui WebSocket ou SSE adotado para CRM. Esta Task oferece atualização manual, sem criar uma segunda infraestrutura. O frontend não armazena tokens de canais e não marca uma resposta como enviada antes da confirmação da API. Mensagens internas têm visual e endpoint distintos.

O painel contextual mantém apenas IDs permitidos pelo contrato. Leads, oportunidades e chamados continuam sendo abertos nos módulos próprios em Tasks de integração específicas.
