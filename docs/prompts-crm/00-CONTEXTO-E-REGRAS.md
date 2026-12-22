# Contexto permanente — CRM Inteligente integrado ao ERP existente

## Produto e tecnologias

- ERP já em desenvolvimento.
- Backend Python + FastAPI.
- Frontend Flutter.
- Banco PostgreSQL.
- Aplicação Web e instalação on-premise para Windows.
- CRM Inteligente integrado ao ERP.
- Canais planejados: WhatsApp e Instagram.
- Cadastro de clientes já centralizado no ERP.
- Módulo de suporte em desenvolvimento.
- Identidade visual desejada para o CRM: moderna, azul e branca, respeitando o design system do ERP.

## Regra arquitetural absoluta

A arquitetura atual do ERP é a fonte de verdade. O CRM deve ser implementado como módulo nativo dentro dela.

**Não adaptar, substituir ou reorganizar a arquitetura do ERP para acomodar o CRM**, salvo necessidade técnica comprovada, documentada e aprovada pelo responsável pelo projeto.

Antes de qualquer código:
1. inspecionar repositório, estrutura, dependências e convenções;
2. localizar componentes equivalentes já existentes;
3. mapear autenticação, usuários, empresas, permissões, clientes, API, banco, auditoria, notificações, arquivos e suporte;
4. identificar como módulos novos são registrados e exibidos na navegação;
5. propor o menor conjunto de mudanças necessário.

## Regras inegociáveis

1. Não criar outro projeto, login, banco, cadastro de clientes ou módulo de suporte paralelo.
2. Não impor uma nova arquitetura em camadas, pastas, ORM, roteador, gerenciador de estado ou biblioteca visual.
3. Reutilizar padrões existentes mesmo que sejam diferentes dos exemplos deste pacote.
4. Criar novas abstrações somente quando houver lacuna real e benefício demonstrável.
5. Não renomear nem mover arquivos existentes sem necessidade e aprovação.
6. Não alterar módulos não relacionados ao CRM.
7. Não executar migrations destrutivas ou alterações de dados sem autorização.
8. Não presumir que exemplos de endpoints ou tabelas deste pacote já existam.
9. O Flutter não acessa PostgreSQL diretamente.
10. Regras de negócio e autorização ficam protegidas no backend.
11. Respeitar isolamento por empresa/tenant conforme o mecanismo já existente.
12. Tokens externos permanecem no backend e protegidos.
13. Usar APIs oficiais de WhatsApp e Instagram.
14. Mensagens repetidas de webhook não podem gerar registros ou chamados duplicados.
15. Não criar chamado para toda mensagem: aplicar classificação e regras configuráveis.
16. Distinguir mensagem externa de nota interna.
17. Toda funcionalidade entregue precisa de testes e documentação Markdown.

## Entrega obrigatória de cada etapa

- diagnóstico do que existe;
- proposta de adaptação à arquitetura atual;
- arquivos que serão criados/alterados;
- justificativa de cada mudança;
- código/diff;
- migrations, se necessárias;
- testes executados e resultados reais;
- instruções de configuração e execução;
- documentação `.md` atualizada;
- riscos, pendências e plano de reversão quando aplicável.

Se faltar acesso ao código ou informação essencial, interrompa a implementação e solicite o material específico. Não invente a arquitetura.
