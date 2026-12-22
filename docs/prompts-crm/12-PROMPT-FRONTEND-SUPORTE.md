# Prompt 12 — Flutter: chamados vinculados ao CRM

Integre a experiência do CRM com o módulo de suporte do ERP.

## Na caixa de entrada

- mostrar se existe chamado relacionado;
- abrir detalhe do chamado;
- criar chamado a partir da conversa quando autorizado;
- selecionar categoria/departamento/prioridade conforme API;
- confirmar antes de criar;
- exibir protocolo retornado pelo backend.

## No detalhe do chamado

- mostrar cliente;
- origem do chamado;
- conversa relacionada;
- histórico de mensagens/interações;
- status, prioridade, responsável e SLA;
- ação para voltar à conversa;
- distinção entre nota interna e resposta externa.

## Regras

- reutilizar telas e serviços de suporte existentes;
- não criar segundo módulo de chamados;
- não enviar nota interna ao cliente;
- respeitar permissões;
- refletir status confirmado pela API;
- lidar com chamados criados por outros canais.

## Entrega

Implementar os pontos de integração, testes de navegação e estados de erro. Documentar qualquer contrato de API que ainda precise ser criado no backend.
