# Prompt 07 — Backend: WhatsApp, Instagram e webhooks

Implemente conectores para WhatsApp Business Platform e Instagram Messaging utilizando APIs oficiais da Meta e a documentação vigente.

## Antes de codificar

- Confirmar requisitos de conta e elegibilidade.
- Confirmar permissões e escopos necessários.
- Identificar versões atuais da API.
- Verificar processo de revisão/publicação do aplicativo.
- Registrar dependências e limitações de cada canal.

## Componentes

- configuração de conta por empresa;
- armazenamento seguro de tokens;
- verificação de webhook;
- validação de assinatura conforme documentação;
- parser/normalizador de eventos;
- serviço de envio;
- registro de status;
- deduplicação;
- fila de processamento e reprocessamento;
- monitoramento de conexão e credenciais.

## Regras

1. Tokens ficam exclusivamente no backend.
2. Nunca enviar tokens ao Flutter.
3. Validar autenticidade do webhook.
4. Responder rapidamente e processar trabalho demorado em segundo plano.
5. Persistir ID externo do evento/mensagem.
6. Tornar o processamento idempotente.
7. Respeitar janela de atendimento, modelos aprovados, consentimento e políticas da Meta.
8. Tratar falhas, expiração e revogação de tokens.
9. Separar contas e credenciais por empresa.
10. Não usar automação de WhatsApp Web, captura de sessão ou API não oficial em produção.

## Saída

- endpoints de webhook;
- serviços de integração;
- configuração segura;
- migrations;
- testes com payloads fictícios;
- guia de configuração da Meta;
- variáveis de ambiente documentadas sem segredos;
- limitações de homologação.

Não afirme que uma integração está ativa sem credenciais válidas e teste real autorizado.
