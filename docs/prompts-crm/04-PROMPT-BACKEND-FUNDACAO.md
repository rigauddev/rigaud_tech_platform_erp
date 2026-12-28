# Prompt 04 — Backend: fundação do CRM

## Objetivo

Implementar a fundação do CRM no backend FastAPI existente, reutilizando autenticação, clientes, empresas, permissões, banco e auditoria do ERP.

## Tarefas

1. Mapear o padrão atual de módulos e rotas.
2. Criar o módulo CRM seguindo a convenção existente.
3. Implementar configuração do CRM por empresa, se necessária.
4. Reutilizar o serviço de clientes.
5. Definir permissões para visualizar e administrar CRM.
6. Criar schemas de entrada/saída.
7. Criar serviços e persistência conforme o padrão existente.
8. Criar migrations necessárias.
9. Adicionar testes de autorização e isolamento multiempresa.
10. Documentar endpoints no OpenAPI e em Markdown.

## Regras

- Não criar login ou tabela de clientes paralela.
- Não confiar em IDs de empresa enviados pelo frontend.
- Validar permissão no servidor.
- Paginar listagens.
- Padronizar erros.
- Usar transações.
- Manter compatibilidade com os módulos existentes.

## Entrega

Apresente diagnóstico, arquivos alterados, migration, endpoints, exemplos HTTP, testes executados e comandos. Não implemente leads ou conversas nesta etapa.
