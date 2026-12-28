# Prompt 11 — Flutter: caixa de entrada omnichannel

Implemente a caixa de entrada unificada do CRM para Web e Windows.

## Layout desktop

- coluna de conversas;
- painel central de mensagens;
- painel contextual do cliente/conversa;
- cabeçalho com canal, status e responsável.

Em telas menores, transformar painéis em navegação por etapas ou abas.

## Lista de conversas

Mostrar:
- nome/identificador do contato;
- canal;
- prévia da última mensagem;
- data/hora;
- não lidas;
- status;
- prioridade;
- responsável.

## Conversa

- histórico paginado;
- mensagens de entrada e saída;
- anexos;
- status de envio/entrega;
- campo de resposta;
- envio de mensagem;
- nota interna claramente separada;
- atribuição e transferência;
- alteração de status/prioridade.

## Painel do cliente

- cliente vinculado;
- dados permitidos do ERP;
- histórico relevante;
- leads/oportunidades relacionadas;
- chamados relacionados;
- ação para abrir registro no módulo correspondente.

## Atualização

Utilizar WebSocket, SSE, polling ou mecanismo já adotado pelo projeto. Não adicionar infraestrutura em tempo real sem avaliar a existente.

## Segurança e UX

- não mostrar conversas sem permissão;
- não expor tokens;
- distinguir claramente nota interna de resposta ao cliente;
- não mostrar envio como concluído antes da confirmação;
- tratar falhas e permitir reenvio seguro quando suportado;
- confirmar ações destrutivas.

## Entrega

Telas, estados, integração com API, testes e validação em Flutter Web e Windows.
