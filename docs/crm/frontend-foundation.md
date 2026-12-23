# CRM-008 — Fundação visual Flutter

## Diagnóstico aplicado

O ERP já possuía GoRouter, `RouteGuard`, Riverpod, `AppScaffold`, tema azul/branco, componentes de estado e testes Flutter. Não foi criada uma segunda aplicação nem uma nova biblioteca.

## Entrega

A fundação cria uma entrada CRM no menu lateral e rotas protegidas para a visão geral e os espaços funcionais previstos. A visão geral comunica claramente quais APIs já existem e quais interfaces ainda serão entregues; ela não apresenta métricas inventadas.

O item `Canais` informa que WhatsApp Business e Instagram Messaging dependem de credenciais, permissões e validação Meta. Credenciais nunca são armazenadas no Flutter.

## Validação

Executar a partir de `erp-platform/frontend`:

```bash
flutter analyze
flutter test
```

Web no Docker continua disponível pela stack oficial em `http://localhost:3000`; Windows usa a mesma base Flutter e a configuração de API existente.
