# Fluxo de Desenvolvimento

Toda funcionalidade deve seguir:

```text
Planejamento
    ↓
Task
    ↓
Implementação
    ↓
Testes
    ↓
Documentação
    ↓
Academy
    ↓
Revisão
    ↓
Merge
```

Engines comerciais devem seguir:

```text
DOC
    ↓
IMPLEMENTAÇÃO
    ↓
REVIEW
    ↓
INTEGRAÇÃO
```

O documento DOC congela domínio, eventos, fluxos, estados, offline strategy e integrações antes de qualquer implementação.

## Regra Principal

```text
Uma Task
Um Prompt
Uma Entrega
```

O Codex deve:

- Analisar o projeto existente.
- Ler `AGENTS.md`.
- Ler a Task.
- Ler documentação relacionada.
- Implementar somente a Task solicitada.
- Executar testes.
- Atualizar documentação.
- Atualizar `CHANGELOG.md`.
- Apresentar relatório.
- Parar.

## Entrega Obrigatória

Cada Task somente pode ser considerada concluída quando possuir:

- Código, quando aplicável.
- Testes.
- Documentação.
- `CHANGELOG.md`.
- Migrations, quando aplicável.
- Academy.
- Comandos de validação.
- Resultado dos testes.
- Mensagem de commit sugerida.
- Seed demo idempotente com dados necessários para demonstrar os fluxos
  implementados, ou justificativa documentada quando a funcionalidade ainda
  não puder ser executada.
- Fluxograma de navegação das telas, inventário e descrições funcionais na
  documentação Academy do módulo.

## Seed E Material De Treinamento Por Módulo

Ao criar ou ampliar um módulo:

1. Atualize o seed compartilhado com dados e personas para exercitar os fluxos
   entregues, respeitando tenant, filial e permissões.
2. Mantenha o seed idempotente e cubra-o com testes quando houver lógica nova.
3. Inclua na Academy um fluxograma de navegação, o inventário das telas e uma
   descrição do objetivo, ações e perfis autorizados de cada tela.
4. Atualize os materiais de treinamento junto com mudanças de interface.

Use Mermaid ou outro formato versionável. Documente apenas telas e fluxos
entregues; itens futuros devem aparecer claramente identificados como
planejados.

## Proibições Permanentes

O Codex não pode:

- Alterar arquitetura por iniciativa própria.
- Reordenar backlog.
- Antecipar Tasks.
- Implementar funcionalidades futuras.
- Recriar estruturas existentes.
- Criar arquitetura paralela.
- Substituir tecnologias definidas.
- Misturar múltiplas Tasks.
- Incluir regras de negócio em routers.
- Acessar banco diretamente em endpoints.
- Ignorar testes.
- Ignorar documentação.
- Ignorar migrations.
- Seguir automaticamente após concluir a Task.
