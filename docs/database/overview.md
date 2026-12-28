# Database Overview

A Rigaud Tech Platform ERP usa PostgreSQL 16 como banco relacional principal.

## Arquitetura

- PostgreSQL compartilhado.
- Schema compartilhado.
- Isolamento lógico por `tenant_id` em entidades pertencentes a uma empresa.
- SQLAlchemy 2.x assíncrono no backend.
- Alembic para evolução controlada do schema.

## SaaS e on-premises

No modo SaaS, o aplicativo desktop ou web não possui PostgreSQL próprio. Ele acessa a API central, e a API persiste dados no PostgreSQL compartilhado.

Em instalação on-premises, a arquitetura prevista é um servidor PostgreSQL único por instalação, não um banco individual por computador.

SQLite local fica reservado para uma estratégia futura offline-first, ainda não implementada.

## Persistência e backup

Volume Docker preserva dados entre reinícios de containers, mas não substitui backup.

Backup exige cópia externa verificável e restauração testada periodicamente.

## Administração local com PgAdmin

Com a stack Docker ativa, abra `http://localhost:5050` e entre com
`admin@rigaud.tech` / `admin`. Ao registrar o servidor pelo PgAdmin, use o host
`postgres` (nome do serviço na rede Compose), porta `5432`, banco `rigaud_erp`
e usuário/senha `rigaud`.

Aplicativos executados diretamente no Windows usam `localhost` como host do
PostgreSQL. Os valores são credenciais de desenvolvimento definidos em
`.env.example`; altere-os antes de qualquer ambiente compartilhado ou
produtivo. Para subir e consultar a stack, veja o guia de
[Docker Development](../development/docker.md).

## PostgreSQL, MySQL e MongoDB

PostgreSQL permanece a escolha adequada para este ERP e já é a tecnologia
oficial do projeto. O domínio depende de relações entre empresas, usuários,
filiais, lançamentos, estoque e documentos, com transações, chaves e
constraints consistentes. PostgreSQL também oferece JSONB para atributos
flexíveis quando houver necessidade, sem abandonar o modelo relacional.

MySQL também é um banco relacional capaz, mas substituí-lo pelo PostgreSQL
atual não traria benefício suficiente para justificar uma migração de stack.
MongoDB é orientado a documentos e pode servir a casos específicos futuros,
mas não deve substituir o banco transacional principal para os registros
relacionados de estoque, vendas e financeiro. A arquitetura aprovada mantém
PostgreSQL como fonte transacional; outras tecnologias só podem ser avaliadas
em uma Task e ADR próprias, sem duplicar a fonte de verdade.
