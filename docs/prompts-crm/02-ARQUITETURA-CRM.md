# Arquitetura funcional do CRM Inteligente

## 1. Módulos

### Fundação
- reutilização de empresas, usuários, login, permissões e clientes do ERP;
- configuração de CRM por empresa;
- preferências e parâmetros.

### CRM comercial
- leads;
- fontes de captação;
- funis;
- etapas;
- oportunidades;
- atividades;
- tarefas e lembretes;
- motivos de perda;
- histórico do relacionamento.

### Atendimento omnichannel
- contas/canais conectados;
- contatos externos;
- conversas;
- mensagens;
- anexos;
- filas;
- atribuição de atendentes;
- respostas rápidas;
- status de entrega.

### Automação
- regras de roteamento;
- classificação de intenção;
- sugestões de resposta;
- resumo de conversa;
- transferência para atendente humano.

### Integração com suporte
- criação de chamado a partir de conversa;
- associação de mensagens a chamado existente;
- sincronização de status e histórico;
- abertura do cadastro de cliente.

## 2. Navegação proposta

- CRM / Visão geral
- Leads
- Funis e oportunidades
- Atividades
- Atendimento / Caixa de entrada
- Respostas rápidas
- Canais e integrações
- Relatórios
- Configurações

O menu deve seguir o padrão de navegação e permissões já utilizado pelo ERP.

## 3. Entidades e vínculos

- Lead: pode ser associado a cliente existente ou convertido em cliente conforme regra do ERP.
- Oportunidade: pertence a funil e etapa; pode estar vinculada a lead e/ou cliente.
- Conversa: pertence à empresa, canal e contato externo; associa cliente quando identificado.
- Mensagem: pertence à conversa e possui direção, tipo, status e identificador externo.
- Chamado: pertence ao módulo de suporte, cliente e, quando originado do atendimento, conversa relacionada.

## 4. Regras de domínio

- Não duplicar o cadastro de clientes.
- Não confundir lead, cliente, contato de canal e usuário do ERP.
- Não presumir que um contato de rede social seja cliente confirmado.
- Não criar chamado apenas porque chegou uma mensagem.
- Não misturar oportunidade comercial com chamado técnico.
- Registrar alterações importantes no histórico.
- Garantir isolamento por empresa.

## 5. Requisitos de experiência

- Interface azul e branca, conforme tema do ERP.
- Caixa de entrada com lista, conversa e painel contextual do cliente.
- Kanban com movimentação acessível por mouse e teclado.
- Indicadores de canal, responsável, prioridade e status.
- Layout responsivo Web e Windows.
- Acessibilidade e estados de carregamento/erro/vazio.

## 6. Não objetivos da primeira entrega

Não implementar de início:
- construtor visual complexo de chatbot;
- disparos massivos de marketing;
- IA autônoma que envia mensagens sem aprovação;
- comunidade;
- integrações não oficiais;
- microserviços sem necessidade demonstrada.

## 7. Prompt de arquitetura

Com base no diagnóstico real do ERP, desenhe a arquitetura do CRM como módulo integrado. Mostre limites de domínio, reutilização de componentes, fluxos de dados, contratos de API e dependências. Não gere código ainda. Registre decisões e dúvidas que exigem confirmação.
