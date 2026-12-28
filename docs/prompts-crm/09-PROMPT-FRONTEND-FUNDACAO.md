# Prompt 09 — Flutter: fundação visual e navegação do CRM

Implemente a fundação visual do CRM Inteligente no aplicativo Flutter existente.

## Antes de codificar

Inspecione tema, navegação, roteamento, gerenciamento de estado, cliente HTTP, autenticação, componentes e permissões já adotados. Reutilize-os.

## Objetivo visual

- identidade moderna azul e branca;
- coerência com o design system do ERP;
- tipografia legível;
- hierarquia visual;
- componentes reutilizáveis;
- responsividade Web e Windows;
- acessibilidade e navegação por teclado.

## Navegação candidata

- Visão geral;
- Leads;
- Funis;
- Oportunidades;
- Atividades;
- Caixa de entrada;
- Respostas rápidas;
- Canais;
- Relatórios;
- Configurações.

Exibir menus conforme permissões do usuário e convenções do ERP.

## Componentes

- cabeçalho e breadcrumb;
- navegação lateral;
- filtros;
- busca;
- paginação;
- cards de indicadores;
- badges de status;
- estados de carregamento, erro e vazio;
- confirmação para ações relevantes.

## Integração

- Usar cliente HTTP central.
- Usar sessão do ERP.
- Não guardar credenciais de canais.
- Não acessar PostgreSQL.
- Não criar mocks silenciosos em produção.

## Entrega

Criar tema/componentes apenas se não existirem equivalentes. Entregar telas base navegáveis, rotas, permissões, testes de widgets e instruções para executar Web e Windows.
