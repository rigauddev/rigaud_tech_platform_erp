# Especificação funcional de telas — CRM Inteligente

Este documento define o comportamento esperado. A aparência final deve seguir os componentes e o design system já existentes no ERP. Os nomes de telas podem ser adaptados à navegação atual.

## 1. Entrada do CRM / Visão geral

**Objetivo:** dar ao usuário uma visão rápida da operação comercial e do atendimento, respeitando suas permissões.

**Elementos**
- seletor de período;
- indicadores: leads novos, oportunidades abertas, valor do pipeline se aplicável, conversas aguardando, chamados originados do CRM;
- gráfico de leads por origem;
- resumo por etapa do funil;
- atividades vencidas e próximas;
- conversas sem responsável;
- atalhos para criar lead e abrir caixa de entrada.

**Comportamentos**
- filtros por período, responsável e equipe, conforme permissões;
- clicar em indicador abre listagem filtrada;
- estados de carregamento, vazio e erro;
- não exibir indicadores para dados que o usuário não pode acessar.

## 2. Lista de leads

**Colunas/dados**
- nome;
- empresa/organização, se aplicável;
- telefone/e-mail parcialmente mascarados conforme permissão;
- origem;
- status;
- responsável;
- data de criação;
- última interação.

**Ações**
- pesquisar;
- filtrar por origem, status, responsável e período;
- ordenar;
- paginar;
- criar lead;
- abrir detalhe;
- editar;
- associar a cliente existente;
- converter pelo fluxo oficial do ERP, se essa operação existir.

**Validações**
- evitar duplicidade conforme regras configuradas;
- não mesclar pessoas automaticamente por nome parecido;
- validar permissões no backend.

## 3. Criar/editar lead

**Campos**
- nome ou identificação;
- telefone;
- e-mail;
- empresa;
- origem;
- observações;
- responsável;
- status;
- cliente ERP associado, opcional.

**Comportamentos**
- máscaras e validação amigável;
- erros do servidor apresentados junto ao campo correspondente;
- confirmar cancelamento se houver alterações;
- não criar automaticamente cliente ERP sem seguir o fluxo oficial.

## 4. Detalhe do lead

**Seções**
- dados principais;
- responsável e status;
- origem;
- atividades;
- notas;
- histórico de alterações;
- oportunidades relacionadas;
- cliente associado, se houver.

**Ações**
- editar;
- registrar atividade;
- criar oportunidade;
- associar cliente;
- converter conforme fluxo do ERP.

## 5. Funis e Kanban

**Estrutura**
- seletor de funil;
- colunas por etapa;
- cartões de oportunidade;
- filtros por responsável, período, valor e status.

**Cartão**
- título;
- lead/cliente;
- valor, se aplicável;
- responsável;
- data prevista;
- próxima atividade.

**Comportamentos**
- mover cartão entre etapas;
- validar transição no backend;
- refletir a mudança apenas após confirmação;
- registrar histórico;
- permitir alternativa acessível ao arrastar e soltar;
- indicar falha e permitir tentar novamente.

## 6. Detalhe da oportunidade

**Dados**
- título;
- lead/cliente;
- funil e etapa;
- valor/moeda;
- probabilidade, se adotada;
- previsão de fechamento;
- responsável;
- produtos/serviços, se ERP possuir catálogo integrado;
- atividades;
- notas;
- histórico de etapas.

**Ações**
- editar;
- mudar etapa;
- registrar atividade;
- marcar ganha/perdida;
- exigir motivo de perda quando aplicável.

## 7. Atividades e tarefas

**Tipos possíveis**
- ligação;
- reunião;
- e-mail;
- retorno;
- tarefa;
- nota.

**Tela**
- lista por data;
- filtros por responsável, tipo, status e vencimento;
- criação e edição;
- marcar concluída;
- vínculo com lead, cliente ou oportunidade.

## 8. Caixa de entrada omnichannel

**Layout desktop**
- painel esquerdo: filtros e lista de conversas;
- painel central: mensagens da conversa selecionada;
- painel direito: contexto do contato/cliente e registros relacionados.

**Lista**
- nome/identificador;
- ícone/nome do canal;
- prévia da última mensagem;
- horário;
- contador de não lidas;
- status;
- prioridade;
- responsável.

**Filtros**
- todas;
- minhas;
- não atribuídas;
- não lidas;
- abertas;
- aguardando cliente;
- encerradas;
- canal;
- equipe;
- período.

**Painel de mensagens**
- histórico cronológico;
- diferenciação visual entre entrada, saída e nota interna;
- anexos;
- status de envio;
- campo de resposta;
- envio;
- nota interna;
- respostas rápidas;
- transferência/atribuição;
- prioridade e status.

**Painel contextual**
- contato do canal;
- cliente ERP vinculado;
- botão para vincular cliente;
- dados permitidos do cliente;
- leads/oportunidades;
- chamados relacionados;
- botão para abrir cadastro do ERP.

**Regras**
- nota interna nunca aparece como mensagem externa;
- mensagens antigas carregam sob demanda;
- falha de envio deve ser visível;
- não exibir sucesso antes da confirmação do backend;
- telas menores devem adaptar os três painéis para navegação em etapas.

## 9. Perfil do contato / vínculo de cliente

- mostrar identificadores de canal disponíveis;
- pesquisar cliente no cadastro central;
- permitir vincular ou corrigir vínculo conforme permissão;
- apresentar alerta antes de alterar vínculo já confirmado;
- registrar auditoria da associação;
- não mesclar cadastros automaticamente.

## 10. Respostas rápidas

- listar por categoria;
- pesquisar;
- criar/editar/arquivar conforme permissão;
- inserir texto no campo de resposta;
- suportar variáveis somente se o backend validar e resolver com segurança;
- não enviar automaticamente ao selecionar.

## 11. Canais e integrações

**Tela administrativa**
- canal;
- empresa/conta conectada;
- status da conexão;
- data da última sincronização/evento;
- status de credencial;
- ações conectar, reconectar, testar e desconectar conforme API.

**Segurança**
- nunca exibir token completo;
- mostrar apenas estado e metadados não sensíveis;
- ações administrativas protegidas;
- exibir requisitos pendentes de configuração da Meta.

## 12. Relatórios

Relatórios iniciais:
- leads por origem;
- conversão por etapa;
- oportunidades por funil;
- motivos de perda;
- atividades por responsável;
- volume de conversas por canal;
- tempo de primeira resposta, se houver dados confiáveis;
- chamados originados de conversas.

Filtros e exportação devem respeitar permissões e limites.

## 13. Estados comuns a todas as telas

- carregando;
- vazio com orientação de próxima ação;
- erro de rede;
- erro de validação;
- sem permissão;
- sessão expirada;
- salvando;
- sucesso confirmado;
- conflito/registro alterado por outro usuário.

## 14. Critérios visuais e responsivos

- respeitar tema do ERP, usando azul e branco como identidade do CRM quando compatível;
- manter consistência com botões, campos, tabelas e modais já existentes;
- Web/Windows: aproveitar espaço horizontal;
- telas estreitas: transformar tabelas em cartões ou permitir rolagem controlada;
- suportar redimensionamento de janela;
- navegação por teclado;
- não depender apenas de cor para indicar status;
- manter contraste e acessibilidade.
