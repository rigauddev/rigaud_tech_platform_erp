# 15 — Regra obrigatória de adaptação à arquitetura atual do ERP

## Objetivo

Toda implementação do CRM Inteligente deve ser feita **dentro da arquitetura real do ERP já em desenvolvimento**. O CRM deve se adaptar ao ERP. Não se deve reconstruir, substituir ou reorganizar o ERP para acomodar uma arquitetura genérica proposta para o CRM.

Este documento é obrigatório e deve ser anexado a todas as tarefas de backend e frontend.

## 1. Inspeção antes de qualquer alteração

Antes de criar ou modificar código, o desenvolvedor/IA deve:

1. Inspecionar a estrutura real do repositório.
2. Identificar o padrão atual de módulos, nomes, pastas e arquivos.
3. Identificar como o FastAPI registra routers e dependências.
4. Identificar ORM, modelos, repositórios, serviços e migrations utilizados.
5. Identificar autenticação, sessão, usuários, empresas, papéis e permissões.
6. Identificar o cadastro central de clientes e seus relacionamentos.
7. Identificar os padrões de resposta, erros, paginação, logs e auditoria.
8. No Flutter, identificar roteamento, gerenciamento de estado, tema, componentes, cliente HTTP e padrão de organização de features.
9. Identificar o que já existe no módulo de suporte.
10. Apresentar um mapa do que será reutilizado, estendido ou criado.

Não começar a implementação enquanto esse diagnóstico não estiver concluído e as dúvidas arquiteturais relevantes não estiverem resolvidas.

## 2. Hierarquia de decisões

Em caso de conflito, seguir esta ordem:

1. Arquitetura e padrões efetivamente existentes no ERP.
2. Requisitos funcionais aprovados do CRM.
3. Padrões recomendados neste pacote de prompts.
4. Preferências técnicas sugeridas pela IA.

Não introduzir uma nova biblioteca, framework, ORM, gerenciador de estado, padrão de repositório, sistema de autenticação ou estrutura de pastas apenas porque é uma preferência pessoal.

Se uma mudança estrutural for realmente necessária, explicar:
- problema que ela resolve;
- alternativas consideradas;
- impacto nos módulos existentes;
- riscos de migração;
- impacto em Web e Windows;
- custo de manutenção;
- plano de rollback.

Aguardar aprovação antes de realizar mudança estrutural relevante.

## 3. Reutilização obrigatória

Reutilizar, quando existentes:
- autenticação e login do ERP;
- usuários e perfis;
- empresas/tenants;
- cadastro central de clientes;
- departamentos;
- permissões;
- auditoria;
- notificações;
- armazenamento de arquivos;
- serviços de suporte e chamados;
- componentes visuais;
- cliente HTTP;
- roteamento;
- tema e design system.

Não criar cópias dessas estruturas no CRM.

## 4. Limites de alteração

- Fazer alterações pequenas e localizadas.
- Não reescrever módulos inteiros sem necessidade aprovada.
- Não renomear ou mover arquivos existentes sem justificativa e aprovação.
- Não alterar contratos usados por outros módulos sem plano de compatibilidade.
- Não executar migrations destrutivas sem autorização.
- Não mudar versões de dependências sem avaliar compatibilidade.
- Manter o sistema existente funcionando durante a implementação incremental.

## 5. Regra de arquitetura backend

O módulo CRM deve seguir o padrão de backend que o ERP já utiliza. Os nomes `router.py`, `service.py`, `repository.py`, `models.py` e `schemas.py` são apenas exemplos; não devem ser impostos se o ERP usar outro padrão.

Toda regra de negócio deve respeitar autenticação, autorização, empresa/tenant e transações existentes.

## 6. Regra de arquitetura Flutter

O CRM deve utilizar o mesmo aplicativo Flutter do ERP, sua navegação, autenticação, tema, componentes e gerenciamento de estado existentes.

Não criar um segundo aplicativo Flutter independente, a menos que exista decisão expressa de produto para isso.

A interface deve funcionar em Web e Windows conforme as capacidades e limitações reais do projeto atual.

## 7. Relatório obrigatório antes de cada etapa

Antes de implementar cada etapa, apresentar:

| Item | Resposta exigida |
|---|---|
| Arquitetura encontrada | Caminhos e padrões reais |
| Código reutilizado | Arquivos, classes, serviços e componentes |
| Código a estender | O que será ampliado |
| Código novo | Arquivos que realmente precisam ser criados |
| Banco de dados | Modelos e migrations afetados |
| API | Rotas e contratos afetados |
| Frontend | Rotas, telas e componentes afetados |
| Riscos | Compatibilidade e impacto em outros módulos |
| Testes | Como comprovar que o ERP continua funcionando |

## 8. Prompt obrigatório para cada tarefa

> Implemente esta funcionalidade do CRM Inteligente dentro do ERP existente. Antes de codificar, inspecione o repositório e siga rigorosamente a arquitetura, convenções, bibliotecas, autenticação, permissões, banco de dados, componentes e padrões que já estão em uso.
>
> O CRM deve se adaptar à arquitetura atual do ERP. Não crie um sistema paralelo, outro login, outro cadastro de clientes, outro mecanismo de permissões ou uma segunda aplicação Flutter.
>
> Primeiro apresente o diagnóstico e os arquivos existentes que serão reutilizados. Depois apresente a lista exata de arquivos que pretende alterar ou criar. Não faça refatorações amplas nem mudanças estruturais sem explicar o motivo e obter aprovação.
>
> Implemente somente o escopo solicitado, com migrations compatíveis, testes, documentação Markdown e instruções de execução. Não declare sucesso sem executar os testes e apresentar os resultados reais.

---

# 16 — Especificação detalhada de telas e comportamentos do CRM

Este documento define o nível mínimo de detalhamento que cada tela deve possuir antes de ser considerada especificada para implementação. O desenho visual final deve seguir o design system existente no ERP, mantendo a identidade azul e branca do CRM.

## Regras gerais de interface

Todas as telas devem definir:
- objetivo da tela;
- rota/menu e permissões;
- campos e dados exibidos;
- botões e ações;
- filtros e ordenação;
- validações;
- carregamento;
- estado vazio;
- erro de API;
- sucesso;
- paginação ou rolagem;
- comportamento Web e Windows;
- confirmação de ações importantes;
- testes de interface.

Não inventar campos ou regras que conflitem com os cadastros existentes no ERP.

## Tela 1 — Visão geral do CRM

### Objetivo
Apresentar a situação comercial e de atendimento de forma resumida.

### Indicadores candidatos
- leads novos no período;
- leads por etapa;
- oportunidades abertas;
- valor total de oportunidades, se houver valores;
- oportunidades ganhas e perdidas;
- atividades atrasadas;
- conversas aguardando atendimento;
- chamados relacionados, se permitido.

### Filtros
- período;
- funil;
- responsável;
- equipe/departamento.

### Ações
- criar lead;
- abrir funil;
- abrir caixa de entrada;
- abrir atividades.

Os indicadores devem vir da API e respeitar permissões e escopo da empresa.

## Tela 2 — Lista de leads

### Colunas/campos candidatos
- nome;
- empresa/organização, se aplicável;
- telefone/e-mail conforme dados disponíveis;
- origem;
- status;
- responsável;
- data de criação;
- última interação.

### Ações
- novo lead;
- abrir detalhe;
- editar;
- atribuir responsável;
- alterar status;
- associar a cliente existente;
- converter conforme fluxo oficial do ERP.

### Filtros
- texto;
- status;
- origem;
- responsável;
- período;
- leads sem responsável.

### Regras
- paginação no servidor;
- confirmação em ações sensíveis;
- não criar cliente duplicado;
- validar permissões no backend.

## Tela 3 — Cadastro e edição de lead

### Campos
Definir com base no cadastro atual e nas necessidades comerciais:
- nome ou identificação;
- empresa/organização, se aplicável;
- telefone;
- e-mail;
- origem;
- observações;
- responsável;
- status;
- cliente relacionado, opcional.

### Comportamentos
- validar formatos;
- indicar campos obrigatórios;
- apresentar erros do backend junto ao campo correspondente;
- impedir duplo envio;
- preservar valores em falha de rede;
- permitir cancelar sem salvar;
- confirmar saída se houver alterações não salvas.

## Tela 4 — Detalhe do lead

### Seções
- dados principais;
- contato;
- origem e qualificação;
- responsável;
- atividades;
- histórico;
- oportunidades relacionadas;
- cliente vinculado, quando houver.

### Ações
- editar;
- atribuir;
- criar atividade;
- criar oportunidade;
- associar cliente;
- converter pelo fluxo do ERP;
- arquivar, se a política permitir.

## Tela 5 — Funil Kanban

### Elementos
- seletor de funil;
- colunas por etapa;
- cartões de oportunidade;
- filtros por responsável e período;
- total de oportunidades e valor por etapa, se aplicável.

### Cartão
- título;
- cliente/lead;
- responsável;
- valor, se aplicável;
- previsão de fechamento;
- próxima atividade.

### Ações
- abrir detalhe;
- criar oportunidade;
- mover para outra etapa;
- marcar como ganha ou perdida.

### Regras
- movimentação deve ser confirmada pelo backend;
- registrar histórico da etapa;
- oferecer alternativa ao arrastar e soltar;
- tratar conflito quando outro usuário alterar o registro simultaneamente.

## Tela 6 — Cadastro/detalhe de oportunidade

### Campos candidatos
- título;
- lead ou cliente;
- funil;
- etapa;
- valor e moeda;
- previsão de fechamento;
- responsável;
- descrição;
- origem;
- motivo de perda, quando aplicável.

### Ações
- salvar;
- alterar etapa;
- marcar ganha;
- marcar perdida;
- criar tarefa;
- consultar histórico.

Validar transições no backend e manter histórico.

## Tela 7 — Atividades e tarefas

### Tipos candidatos
- ligação;
- reunião;
- e-mail;
- retorno;
- tarefa;
- nota.

### Campos
- título;
- tipo;
- data/hora;
- responsável;
- lead/cliente/oportunidade relacionada;
- descrição;
- status;
- lembrete, se suportado.

### Ações
- criar;
- editar;
- concluir;
- reagendar;
- cancelar.

## Tela 8 — Caixa de entrada omnichannel

### Layout desktop
- painel de filtros e conversas;
- painel de mensagens;
- painel contextual do contato/cliente.

### Lista de conversas
- contato;
- canal;
- prévia da última mensagem;
- horário;
- não lidas;
- status;
- responsável;
- prioridade.

### Filtros
- todas;
- não atribuídas;
- minhas conversas;
- aguardando;
- encerradas;
- canal;
- equipe;
- período.

### Ações
- abrir conversa;
- atribuir;
- transferir;
- alterar prioridade;
- encerrar/reabrir;
- localizar ou associar cliente;
- abrir chamado relacionado.

A lista deve atualizar sem exigir recarga completa, utilizando a estratégia de atualização já suportada pelo ERP.

## Tela 9 — Detalhe da conversa

### Histórico
- mensagens recebidas;
- mensagens enviadas;
- data/hora;
- status de envio;
- anexos;
- identificação do canal.

### Compositor
- campo de texto;
- respostas rápidas;
- anexos, quando suportados;
- enviar;
- indicação de falha;
- nota interna em modo visualmente distinto.

### Painel contextual
- contato externo;
- cliente ERP associado;
- histórico relevante;
- leads/oportunidades;
- chamados relacionados.

### Regras
- nota interna nunca pode ser enviada ao canal;
- não exibir envio como concluído antes da confirmação do backend/provedor;
- respeitar janela e política do canal;
- impedir duplicidade por duplo clique/reenvio;
- tratar conversa sem cliente confirmado.

## Tela 10 — Contatos e associação de cliente

Permitir:
- visualizar identificadores externos;
- procurar cliente no cadastro central;
- associar contato ao cliente;
- remover associação com permissão e auditoria;
- resolver possíveis duplicidades com confirmação humana.

Não fazer mesclagem automática por nome semelhante.

## Tela 11 — Respostas rápidas

Campos:
- título;
- atalho;
- texto;
- categoria;
- canais permitidos;
- status ativo/inativo.

Ações:
- criar;
- editar;
- arquivar;
- pesquisar;
- inserir na conversa.

Validar permissões e limites de cada canal. Respostas rápidas não substituem modelos aprovados exigidos pelo provedor.

## Tela 12 — Configuração de canais

Exibir:
- canal;
- conta conectada;
- empresa;
- estado da conexão;
- permissões concedidas;
- data da última sincronização;
- alertas de credencial expirada.

Ações administrativas:
- iniciar conexão/configuração;
- validar webhook;
- renovar/revogar credencial;
- desconectar;
- consultar eventos e falhas.

Tokens nunca devem ser exibidos integralmente no Flutter.

## Tela 13 — Relatórios do CRM

Relatórios candidatos:
- leads por origem;
- conversão por etapa;
- oportunidades ganhas/perdidas;
- tempo médio por etapa;
- atividades por responsável;
- conversas por canal;
- tempo de primeira resposta;
- volume de atendimento.

Filtros por período, equipe, responsável e canal. Definir fórmulas com a área de negócio antes de apresentar indicadores como métricas oficiais.

## Tela 14 — Configurações e permissões

Configurações candidatas:
- funis e etapas;
- fontes de leads;
- motivos de perda;
- categorias;
- prioridades;
- filas;
- respostas rápidas;
- regras de distribuição;
- permissões.

Reutilizar o módulo de administração do ERP quando possível.

## Critérios gerais de aceite das telas

Uma tela somente está pronta quando:
1. está integrada à navegação do ERP;
2. respeita permissões;
3. consome API real ou está explicitamente marcada como protótipo;
4. possui estados de carregamento, vazio, erro e sucesso;
5. valida dados;
6. funciona em Web e Windows dentro do escopo;
7. possui testes pertinentes;
8. está documentada em Markdown;
9. não duplica dados ou serviços existentes.
