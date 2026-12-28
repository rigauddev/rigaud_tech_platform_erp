# Pacote de especificação e prompts — CRM Inteligente

**Stack informada:** FastAPI + Python, Flutter e PostgreSQL.
**Destino:** módulo integrado ao ERP existente.
**Plataformas:** Web e Windows on-premise.
**Canais previstos:** WhatsApp e Instagram.

## Aviso sobre o pacote

Este pacote descreve escopo, telas, comportamentos, fluxos, regras e prompts de implementação. Ele não significa que o código já foi implementado nem que os endpoints/tabelas propostos já existam.

A arquitetura atual do ERP é a autoridade. Os documentos deste pacote são requisitos funcionais a adaptar, não uma ordem para criar uma arquitetura paralela.

## Ordem obrigatória

1. `00-CONTEXTO-E-REGRAS.md`
2. `01-DIAGNOSTICO-ERP.md`
3. `15-PROMPT-ADAPTAR-ARQUITETURA-ATUAL.md`
4. `02-ARQUITETURA-CRM.md`
5. `03-MODELO-DADOS-CRM.md`
6. `16-ESPECIFICACAO-DE-TELAS.md`
7. `17-FLUXOS-E-REGRAS-FUNCIONAIS.md`
8. Prompts de backend e frontend existentes.
9. `13-PROMPT-TESTES-SEGURANCA.md`
10. `14-PROMPT-DOCUMENTACAO-ENTREGA.md`

## Como usar

- Coloque a pasta em `docs/prompts-crm/`.
- Forneça à IA os documentos gerais do ERP e os arquivos de código relevantes.
- Execute uma etapa por vez.
- Não solicite implementação antes do diagnóstico e do mapa de adaptação.
- Aprove o plano antes de migrations, alterações estruturais ou mudanças transversais.
- Atualize os documentos conforme decisões reais do projeto.

## Princípio central

**Preservar o ERP. Integrar o CRM. Não reconstruir o que já existe.**

## Relatórios DOC-CRM-001

Os prompts 01 e 15 foram executados sem alteração de código:

- [Diagnóstico técnico do ERP](./CRM-DIAGNOSTICO-ERP.md) registra a base
  examinada, componentes reutilizáveis, lacunas, riscos e dependências,
  distinguindo `develop` do PR de Suporte ainda não integrado.
- [Matriz de adaptação do CRM](./CRM-MATRIZ-ADAPTACAO.md) relaciona cada
  necessidade aos componentes reais do ERP e apresenta um plano incremental
  sujeito à aprovação.

As rotas, tabelas, arquivos e integrações presentes nos prompts do pacote são
requisitos candidatos, não funcionalidades implementadas. Não iniciar código
CRM antes da aprovação da matriz e da resolução dos gates documentados.
