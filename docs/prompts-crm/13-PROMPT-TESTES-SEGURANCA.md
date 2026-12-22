# Prompt 13 — Testes, segurança e validação ponta a ponta

Faça uma revisão do CRM integrado ao ERP e implemente testes faltantes.

## Backend

- testes unitários de serviços;
- testes de endpoints;
- autorização por papel/permissão;
- isolamento entre empresas;
- integridade de relações;
- transações e rollback;
- deduplicação de webhook;
- idempotência;
- falhas de envio;
- integração CRM-suporte;
- migrations em banco vazio e banco atualizado.

## Flutter

- testes unitários;
- widget tests;
- navegação;
- formulários;
- estados de carregamento, erro e vazio;
- controle de acesso na interface;
- tratamento de sessão expirada;
- testes Web e Windows.

## Cenários ponta a ponta

1. Criar lead e oportunidade.
2. Associar lead a cliente existente.
3. Receber mensagem externa e criar conversa.
4. Receber webhook repetido sem duplicar mensagem.
5. Vincular contato a cliente.
6. Classificar solicitação como suporte.
7. Criar chamado vinculado à conversa.
8. Anexar nova mensagem ao chamado existente.
9. Impedir que nota interna seja enviada ao cliente.
10. Impedir acesso de uma empresa aos dados de outra.
11. Tratar falha de provedor e reprocessamento.
12. Operar interface em Web e Windows.

## Segurança

Revisar tokens, logs, upload, autorização por objeto, CORS, rate limiting, validação de webhook, dependências e proteção de dados pessoais.

## Saída

Relatório `CRM-RELATORIO-TESTES-SEGURANCA.md` com testes executados, resultado, evidência, falhas conhecidas e correções. Não declarar teste aprovado se não foi executado.
