# Guia de Suporte Técnico

Este guia orienta clientes e equipe Rigaud no piloto de suporte do ERP.

## Para clientes

### Acessar o suporte

- Pessoa física: entre pelo acesso de Suporte usando a identidade provisionada
  ou crie uma conta individual com email e senha. Informe o código de seis
  dígitos recebido por email para ativar a conta; no ambiente de desenvolvimento,
  a mensagem fica disponível no Mailpit.
- Empresa: entre no ERP com seu usuário e abra **Suporte do Cliente**. O acesso
  depende de vínculo explícito da sua conta empresarial ao suporte.

O administrador empresarial pode conceder acesso ao suporte a um usuário ERP
ativo da mesma empresa. O usuário mantém seu login ERP e recebe o papel de
solicitante; não é criada outra conta ERP.

### Abrir chamado

1. Selecione **Novo chamado**.
2. Informe título, categoria, prioridade, impacto, descrição e área do sistema.
3. Se o atendimento envolver equipamento, selecione-o ou informe os dados
   solicitados pela equipe.
4. Anexe capturas ou documentos aceitos (JPG, PNG, WebP, PDF ou TXT; até 10 MB
   por arquivo).
5. Envie o chamado e guarde sua referência.

O suporte distribui o chamado conforme categoria/competência e carga ativa dos
atendentes disponíveis. O cliente pode acompanhar status, conversa pública,
reparo e orçamento. Notas internas não são exibidas no portal.

No catálogo de serviços, a seleção inicia a abertura do chamado. Não há compra
ou cobrança automática. Quando o técnico identifica que o serviço exige
orçamento, ele cria uma versão no chamado; o cliente autorizado consulta e
aprova ou rejeita o orçamento dentro do ERP. O Wix apenas divulga e direciona
ao portal, sem armazenar dados transacionais.

O aprovador financeiro empresarial vê somente os resumos mínimos de orçamentos
pendentes para decidir. Esse papel não abre chamados nem consulta a lista de
chamados pelo portal.

### Aprovar orçamento de reparo

Abra **Orçamentos pendentes**, confira a versão, descrição e valor e escolha
aprovar ou rejeitar. Em conta empresarial, somente administrador, gestor ou
aprovador financeiro explicitamente autorizado pode decidir. Uma nova versão
substitui a anterior e exige nova decisão.

## Para a equipe Rigaud

- A fila destaca prioridade, categoria, prazo de primeira resposta e chamados
  sem responsável. Use os filtros para localizar o trabalho.
- Atendentes recebem tickets conforme habilidades configuradas; líderes podem
  assumir ou reatribuir dentro da equipe.
- Responda no histórico do chamado. Use **Nota interna** apenas para informação
  que não deve aparecer ao cliente.
- Registre diagnóstico e etapas de reparo no chamado do equipamento.
- Crie uma nova versão do orçamento quando preço/escopo mudar; nunca sobrescreva
  uma decisão anterior.
- Use relatórios para acompanhar volume, categorias recorrentes, tempos e
  decisões. O cliente vê somente os dados autorizados da própria conta.

## Administração do piloto

Um líder de suporte pode cadastrar contas individuais/empresariais, provisionar
identidades individuais, vincular usuários ERP, definir papéis de suporte,
categorias e competências, e configurar metas de resposta e calendário de horas
úteis. Administradores empresariais concedem acesso somente a usuários ERP
ativos da própria empresa. A meta é uma medição interna configurável e não
constitui promessa de SLA.

O primeiro líder é ativado por opt-in explícito de um superusuário ERP no tenant
de serviço; isso não concede acesso a chamados antes da gravação do papel.

## Perguntas frequentes

**O usuário pessoa física precisa de uma empresa no ERP?**

Não. A identidade pessoa física é exclusiva do suporte e não recebe acesso ERP.

**Por que não consigo ver chamados de outro colaborador?**

Solicitantes empresariais veem os próprios chamados. Administrador e outros
papéis com permissão podem ver o histórico da conta conforme o vínculo.

**O WhatsApp está integrado ao ERP?**

Não há sincronização com provedor no piloto. Quando o ambiente configura um
número, o botão abre uma conversa externa com a referência do chamado; o
atendente registra o resumo no ERP.

**O prazo da primeira resposta é um SLA contratado?**

Não. O piloto mede metas internas por prioridade/categoria e calendário útil,
sem compromisso externo de SLA.

**Como faço se o anexo não carregar?**

Confirme o tipo permitido, limite de 10 MB e conexão. Se persistir, descreva o
erro no chamado e avise a equipe de suporte.
