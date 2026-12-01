import '../../../core/localization/app_language.dart';

class SupportLabels {
  const SupportLabels(this.language);

  final AppLanguage language;

  bool get pt => language == AppLanguage.portuguese;

  String get loginTitle =>
      pt ? 'Acesse o Suporte Técnico' : 'Technical Support';
  String get loginDescription => pt
      ? 'Entre com a identidade de suporte criada pela equipe Rigaud.'
      : 'Sign in with the support identity provisioned by the Rigaud team.';
  String get customerPortal => pt ? 'Portal do cliente' : 'Customer portal';
  String get teamWorkspace => pt ? 'Painel da Rigaud' : 'Rigaud workspace';
  String get teamManagement => pt ? 'Gestão do suporte' : 'Support management';
  String get team => pt ? 'Equipe' : 'Team';
  String get accounts => pt ? 'Contas de suporte' : 'Support accounts';
  String get createAccount => pt ? 'Criar conta' : 'Create account';
  String get noAccounts => pt
      ? 'Nenhuma conta de suporte cadastrada.'
      : 'No support accounts have been created.';
  String get accountType => pt ? 'Tipo de conta' : 'Account type';
  String get businessAccount => pt ? 'Empresa' : 'Business';
  String get individualAccount => pt ? 'Pessoa física' : 'Individual';
  String get accountName => pt ? 'Nome da conta' : 'Account name';
  String get erpTenantId => pt
      ? 'Buscar empresa por nome ou CNPJ'
      : 'Search company by name or tax ID';
  String get erpTenantRequired =>
      pt ? 'Informe a empresa ERP vinculada.' : 'Enter the linked ERP company.';
  String get erpTenantHelp => pt
      ? 'Selecione uma empresa ERP ativa para vincular à conta de suporte.'
      : 'Select an active ERP company to link to the support account.';
  String get searchCompany => pt ? 'Buscar empresas' : 'Search companies';
  String get noCompanyCandidates =>
      pt ? 'Nenhuma empresa encontrada.' : 'No companies found.';
  String get minimumCompanySearch => pt
      ? 'Digite ao menos 3 caracteres para buscar.'
      : 'Enter at least 3 characters to search.';
  String get selectCompany => pt ? 'Selecione uma empresa' : 'Select a company';
  String get invalidUuid =>
      pt ? 'Informe um UUID válido.' : 'Enter a valid UUID.';
  String get supportTenantUnavailable => pt
      ? 'O token ERP não contém tenant_id; a API não oferece outro campo para este cadastro.'
      : 'The ERP token has no tenant_id claim, and the API provides no alternate field for this operation.';
  String get supportBootstrapTitle =>
      pt ? 'Ativar liderança inicial' : 'Activate initial support lead';
  String get supportBootstrapDescription => pt
      ? 'Esta identidade ainda não tem papel de equipe. A API permite que o usuário bootstrap solicite explicitamente o próprio papel de líder.'
      : 'This identity has no team role yet. The API allows a bootstrap user to explicitly request their own support lead role.';
  String get activateSupportLead =>
      pt ? 'Ativar meu papel de líder' : 'Activate my lead role';
  String get cancel => pt ? 'Cancelar' : 'Cancel';
  String get required => pt ? 'Obrigatório' : 'Required';
  String get close => pt ? 'Fechar' : 'Close';
  String get noMembers =>
      pt ? 'Nenhum membro vinculado.' : 'No linked members.';
  String get noIndividualIdentities => pt
      ? 'Nenhuma identidade individual provisionada.'
      : 'No individual identities provisioned.';
  String get historyAccess => pt ? 'histórico da conta' : 'account history';
  String get linkErpUser => pt ? 'Vincular usuário ERP' : 'Link ERP user';
  String get createIndividualIdentity =>
      pt ? 'Criar identidade individual' : 'Create individual identity';
  String get displayName => pt ? 'Nome de exibição' : 'Display name';
  String get email => 'Email';
  String get invalidEmail =>
      pt ? 'Informe um email válido.' : 'Enter a valid email.';
  String get provision => pt ? 'Provisionar' : 'Provision';
  String get identityCreated => pt ? 'Identidade criada' : 'Identity created';
  String get temporaryPasswordOnce => pt
      ? 'Copie esta senha temporária agora. Ela não será exibida novamente.'
      : 'Copy this temporary password now. It will not be shown again.';
  String get searchEmailMinimum => pt
      ? 'Digite ao menos 3 caracteres do email.'
      : 'Enter at least 3 email characters.';
  String get supportRole => pt ? 'Papel de suporte' : 'Support role';
  String get grantAccountHistory => pt
      ? 'Conceder consulta ao histórico da conta'
      : 'Grant account history access';
  String get link => pt ? 'Vincular' : 'Link';
  String get assignTeamRole =>
      pt ? 'Atribuir papel à equipe Rigaud' : 'Assign Rigaud team role';
  String get searchErpUserByEmail =>
      pt ? 'Buscar usuário ERP por email' : 'Search ERP user by email';
  String get activeSupportStaff =>
      pt ? 'Equipe de suporte ativa' : 'Active support staff';
  String get noStaff =>
      pt ? 'Nenhum atendente configurado.' : 'No support staff configured.';
  String get assignCompetency =>
      pt ? 'Atribuir competência por categoria' : 'Assign category competency';
  String get agent => pt ? 'Atendente' : 'Agent';
  String get assign => pt ? 'Atribuir' : 'Assign';
  String get save => pt ? 'Salvar' : 'Save';
  String get responseTargets =>
      pt ? 'Metas de primeira resposta' : 'First response targets';
  String get targetMinutes => pt ? 'Minutos úteis' : 'Business minutes';
  String get noTargets =>
      pt ? 'Nenhuma meta configurada.' : 'No response targets configured.';
  String get minutes => pt ? 'min úteis' : 'business min';
  String get invalidTarget => pt
      ? 'Informe um número de minutos maior que zero.'
      : 'Enter a number of minutes greater than zero.';
  String get businessHours => pt ? 'Horário comercial' : 'Business hours';
  String get addHoursWindow =>
      pt ? 'Adicionar faixa de horário' : 'Add hours window';
  String get saveHours => pt ? 'Salvar horário' : 'Save hours';
  String get noHours => pt
      ? 'Nenhum horário comercial configurado.'
      : 'No business hours configured.';
  String get businessHoursTimezoneNote => pt
      ? 'A API não define fuso horário; os horários são enviados como hora local.'
      : 'The API does not define a time zone; hours are sent as local time.';
  String get remove => pt ? 'Remover' : 'Remove';
  String get weekday => pt ? 'Dia da semana' : 'Weekday';
  String get opensAt => pt ? 'Abre às' : 'Opens at';
  String get closesAt => pt ? 'Fecha às' : 'Closes at';
  String get hoursRangeInvalid => pt
      ? 'O horário de abertura deve ser anterior ao fechamento.'
      : 'Opening time must be earlier than closing time.';
  String get hoursWindowLimit => pt
      ? 'O contrato aceita até seis faixas por dia.'
      : 'The API allows up to six windows per day.';
  String get add => pt ? 'Adicionar' : 'Add';
  String get continueLabel => pt ? 'Continuar' : 'Continue';
  String get reports => pt ? 'Relatórios' : 'Reports';
  String get tickets => pt ? 'Chamados' : 'Tickets';
  String get newTicket => pt ? 'Abrir chamado' : 'New ticket';
  String get createTicket => pt ? 'Enviar chamado' : 'Submit ticket';
  String get ticketTitle => pt ? 'Resumo do problema' : 'Issue summary';
  String get category => pt ? 'Categoria' : 'Category';
  String get priority => pt ? 'Prioridade' : 'Priority';
  String get impact => pt ? 'Impacto' : 'Impact';
  String get description => pt ? 'Descrição detalhada' : 'Detailed description';
  String get area => pt ? 'Área do ERP' : 'ERP area';
  String get equipment => pt ? 'Equipamento' : 'Equipment';
  String get noEquipment => pt ? 'Sem equipamento' : 'No equipment';
  String get attachments => pt ? 'Anexos' : 'Attachments';
  String get addFiles => pt ? 'Adicionar arquivos' : 'Add files';
  String get status => pt ? 'Status' : 'Status';
  String get categoryFilter =>
      pt ? 'Filtrar por categoria' : 'Filter by category';
  String get allCategories => pt ? 'Todas as categorias' : 'All categories';
  String get allPriorities => pt ? 'Todas as prioridades' : 'All priorities';
  String get allStatuses => pt ? 'Todos os status' : 'All statuses';
  String get assigned => pt ? 'Responsável' : 'Assignee';
  String get assignee => pt ? 'Atendente' : 'Agent';
  String get unassigned => pt ? 'Sem responsável' : 'Unassigned';
  String get staffDirectoryUnavailable => pt
      ? 'O diretório de atendentes não está disponível para esta sessão.'
      : 'The staff directory is not available to this session.';
  String get created => pt ? 'Criado' : 'Created';
  String get conversation => pt ? 'Conversa' : 'Conversation';
  String get messageHint => pt ? 'Escreva uma mensagem…' : 'Write a message…';
  String get send => pt ? 'Enviar' : 'Send';
  String get internalNote => pt ? 'Nota interna' : 'Internal note';
  String get repairs => pt ? 'Reparos' : 'Repairs';
  String get addRepair => pt ? 'Registrar atualização' : 'Add repair update';
  String get repairStage => pt ? 'Etapa do reparo' : 'Repair stage';
  String get partsNote => pt ? 'Observação de peças' : 'Parts note';
  String get estimates => pt ? 'Orçamentos' : 'Estimates';
  String get pendingEstimates => pt
      ? 'Orçamentos aguardando sua decisão'
      : 'Estimates awaiting your decision';
  String get noPendingEstimates =>
      pt ? 'Não há orçamentos pendentes.' : 'There are no pending estimates.';
  String get downloadAttachment => pt ? 'Baixar anexo' : 'Download attachment';
  String get newEstimate =>
      pt ? 'Nova versão de orçamento' : 'New estimate version';
  String get approve => pt ? 'Aprovar' : 'Approve';
  String get reject => pt ? 'Rejeitar' : 'Reject';
  String get queue => pt ? 'Fila de atendimento' : 'Support queue';
  String get claim => pt ? 'Assumir' : 'Claim';
  String get reassign => pt ? 'Reatribuir' : 'Reassign';
  String get assigneeId => pt ? 'ID do atendente (UUID)' : 'Agent ID (UUID)';
  String get refresh => pt ? 'Atualizar' : 'Refresh';
  String get noTickets =>
      pt ? 'Nenhum chamado encontrado.' : 'No tickets found.';
  String get retry => pt ? 'Tentar novamente' : 'Try again';
  String get logout => pt ? 'Sair do suporte' : 'Leave support';
  String get back => pt ? 'Voltar' : 'Back';
  String get businessLoginNotice => pt
      ? 'Clientes empresariais: entre no ERP e abra Suporte técnico pelo menu.'
      : 'Business customers: sign in to ERP, then open Technical support from the menu.';
  String get noCategories => pt
      ? 'Não há categorias de suporte disponíveis.'
      : 'No support categories are available.';
  String get noPermission => pt
      ? 'A API não autorizou esta operação para a sessão atual.'
      : 'The API did not authorize this operation for the current session.';
  String get noEquipmentAccess => pt
      ? 'A API não disponibilizou equipamentos para este papel. O chamado ainda pode ser aberto sem seleção.'
      : 'The API did not expose equipment for this role. You can still submit without selecting one.';
  String get responseTime =>
      pt ? 'Primeira resposta (min. úteis)' : 'First response (business min.)';
  String get resolutionTime =>
      pt ? 'Resolução (min. úteis)' : 'Resolution (business min.)';
  String get openAge => pt
      ? 'Idade média em aberto (min. úteis)'
      : 'Average open age (business min.)';
  String get targetMet => pt ? 'Meta atingida' : 'Target met';
  String get targetBreached => pt ? 'Meta excedida' : 'Target exceeded';
  String get totalTickets => pt ? 'Total de chamados' : 'Total tickets';
  String get statusBreakdown => pt ? 'Por status' : 'By status';
  String get priorityBreakdown => pt ? 'Por prioridade' : 'By priority';
  String get categoryBreakdown => pt ? 'Por categoria' : 'By category';
  String get estimateDecisions =>
      pt ? 'Decisões de orçamento' : 'Estimate decisions';
  String get whatsapp =>
      pt ? 'Continuar pelo WhatsApp' : 'Continue on WhatsApp';
  String get noWhatsapp => pt
      ? 'Canal WhatsApp indisponível neste deployment.'
      : 'WhatsApp is not configured for this deployment.';

  String statusLabel(String value) => switch (value) {
    'NEW' => pt ? 'Novo' : 'New',
    'IN_PROGRESS' => pt ? 'Em andamento' : 'In progress',
    'WAITING_FOR_CUSTOMER' =>
      pt ? 'Aguardando cliente' : 'Waiting for customer',
    'WAITING_FOR_PARTS' => pt ? 'Aguardando peças' : 'Waiting for parts',
    'AWAITING_ESTIMATE_APPROVAL' =>
      pt ? 'Aguardando aprovação' : 'Awaiting approval',
    'RESOLVED' => pt ? 'Resolvido' : 'Resolved',
    'CLOSED' => pt ? 'Encerrado' : 'Closed',
    _ => value,
  };

  String priorityLabel(String value) => switch (value) {
    'LOW' => pt ? 'Baixa' : 'Low',
    'NORMAL' => pt ? 'Normal' : 'Normal',
    'HIGH' => pt ? 'Alta' : 'High',
    'URGENT' => pt ? 'Urgente' : 'Urgent',
    _ => value,
  };

  String get unknownError => pt
      ? 'Ocorreu um erro ao comunicar com o suporte.'
      : 'An error occurred while communicating with support.';
  String get uploadError => pt
      ? 'Não foi possível enviar todos os anexos.'
      : 'Not all attachments could be uploaded.';
  String get saved => pt ? 'Alteração enviada.' : 'Update submitted.';
  String get unauthorizedBusinessApprovals => pt
      ? 'A aprovação está disponível somente para identidades autorizadas pela API.'
      : 'Approval is available only to identities authorized by the API.';
  String get attachmentHistoryUnavailable => pt
      ? 'Os anexos são carregados pelo endpoint privado autorizado.'
      : 'Attachments are loaded from the authorized private endpoint.';
}
