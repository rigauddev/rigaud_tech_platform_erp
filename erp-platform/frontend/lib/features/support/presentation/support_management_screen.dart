import 'dart:math';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../app/router/app_routes.dart';
import '../../../core/localization/app_language.dart';
import '../data/support_api.dart';
import '../domain/support_models.dart';
import 'support_labels.dart';
import 'support_widgets.dart';

class SupportManagementScreen extends ConsumerStatefulWidget {
  const SupportManagementScreen({super.key});

  @override
  ConsumerState<SupportManagementScreen> createState() =>
      _SupportManagementScreenState();
}

class _SupportManagementScreenState
    extends ConsumerState<SupportManagementScreen> {
  late Future<SupportActor> _actorFuture;
  bool _promoting = false;
  Object? _error;

  @override
  void initState() {
    super.initState();
    _actorFuture = ref.read(supportApiProvider).forErpSession().getMe();
  }

  @override
  Widget build(BuildContext context) {
    final labels = SupportLabels(ref.watch(appLanguageProvider));
    return FutureBuilder<SupportActor>(
      future: _actorFuture,
      builder: (context, snapshot) {
        if (snapshot.connectionState == ConnectionState.waiting) {
          return SupportScaffold(
            title: labels.teamManagement,
            onBack: () => context.go(AppRoutes.supportTeam),
            erpNavigation: true,
            body: supportBusy(),
          );
        }
        if (snapshot.hasError) {
          return SupportScaffold(
            title: labels.teamManagement,
            onBack: () => context.go(AppRoutes.supportTeam),
            erpNavigation: true,
            body: SupportContent(
              child: SupportError(
                message: supportErrorMessage(
                  snapshot.error!,
                  labels.noPermission,
                ),
                onRetry: () => setState(
                  () => _actorFuture = ref
                      .read(supportApiProvider)
                      .forErpSession()
                      .getMe(),
                ),
              ),
            ),
          );
        }
        final actor = snapshot.data!;
        if (actor.role == 'support_bootstrap') {
          return SupportScaffold(
            title: labels.teamManagement,
            onBack: () => context.go(AppRoutes.supportTeam),
            erpNavigation: true,
            body: SupportContent(
              child: SupportCard(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Text(
                      labels.supportBootstrapTitle,
                      style: Theme.of(context).textTheme.titleLarge,
                    ),
                    const SizedBox(height: 8),
                    Text(labels.supportBootstrapDescription),
                    if (_error != null) ...[
                      const SizedBox(height: 10),
                      Text(
                        supportErrorMessage(_error!, labels.noPermission),
                        style: TextStyle(
                          color: Theme.of(context).colorScheme.error,
                        ),
                      ),
                    ],
                    const SizedBox(height: 14),
                    Align(
                      alignment: AlignmentDirectional.centerStart,
                      child: FilledButton(
                        onPressed: _promoting
                            ? null
                            : () => _promoteBootstrapActor(actor, labels),
                        child: Text(labels.activateSupportLead),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          );
        }
        return _buildManagement(context, labels);
      },
    );
  }

  Widget _buildManagement(BuildContext context, SupportLabels labels) {
    return DefaultTabController(
      length: 4,
      child: SupportScaffold(
        title: labels.teamManagement,
        onBack: () => context.go(AppRoutes.supportTeam),
        erpNavigation: true,
        body: SupportContent(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              TabBar(
                isScrollable: true,
                tabs: [
                  Tab(text: labels.accounts),
                  Tab(text: labels.team),
                  Tab(text: labels.responseTargets),
                  Tab(text: labels.businessHours),
                ],
              ),
              const SizedBox(height: 16),
              SizedBox(
                height: 680,
                child: TabBarView(
                  children: [
                    _AccountsPanel(labels: labels),
                    _StaffPanel(labels: labels),
                    _ResponseTargetsPanel(labels: labels),
                    _BusinessHoursPanel(labels: labels),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Future<void> _promoteBootstrapActor(
    SupportActor actor,
    SupportLabels labels,
  ) async {
    setState(() {
      _promoting = true;
      _error = null;
    });
    try {
      final api = ref.read(supportApiProvider).forErpSession();
      final tenantId = await api.erpTenantIdFromToken();
      if (tenantId == null) throw StateError(labels.supportTenantUnavailable);
      await api.assignStaffRole(
        erpUserId: actor.actorId,
        erpTenantId: tenantId,
        role: 'support_lead',
      );
      if (mounted) setState(() => _actorFuture = api.getMe());
    } catch (error) {
      if (mounted) setState(() => _error = error);
    } finally {
      if (mounted) setState(() => _promoting = false);
    }
  }
}

class _AccountsPanel extends ConsumerStatefulWidget {
  const _AccountsPanel({required this.labels});

  final SupportLabels labels;

  @override
  ConsumerState<_AccountsPanel> createState() => _AccountsPanelState();
}

class _AccountsPanelState extends ConsumerState<_AccountsPanel> {
  List<SupportAccount> _accounts = const [];
  bool _loading = true;
  Object? _error;

  SupportApi get _api => ref.read(supportApiProvider).forErpSession();

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final accounts = await _api.listAccounts();
      if (mounted) setState(() => _accounts = accounts);
    } catch (error) {
      if (mounted) setState(() => _error = error);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) => ListView(
    children: [
      Wrap(
        alignment: WrapAlignment.spaceBetween,
        crossAxisAlignment: WrapCrossAlignment.center,
        spacing: 12,
        runSpacing: 8,
        children: [
          Text(
            widget.labels.accounts,
            style: Theme.of(context).textTheme.titleLarge,
          ),
          FilledButton.icon(
            onPressed: _loading ? null : _createAccount,
            icon: const Icon(Icons.add_business_outlined),
            label: Text(widget.labels.createAccount),
          ),
        ],
      ),
      const SizedBox(height: 12),
      if (_loading)
        supportBusy()
      else if (_error != null)
        SupportError(
          message: supportErrorMessage(_error!, widget.labels.noPermission),
          onRetry: _load,
        )
      else if (_accounts.isEmpty)
        SupportCard(child: Text(widget.labels.noAccounts))
      else
        ..._accounts.map(
          (account) => _AccountTile(
            key: ValueKey(account.id),
            account: account,
            labels: widget.labels,
            api: _api,
          ),
        ),
    ],
  );

  Future<void> _createAccount() async {
    final name = TextEditingController();
    final companySearch = TextEditingController();
    var type = 'BUSINESS';
    var searchingCompanies = false;
    String? selectedCompanyId;
    String? companySearchError;
    List<SupportCompanyCandidate> companyCandidates = const [];
    final formKey = GlobalKey<FormState>();

    Future<void> searchCompanies(
      BuildContext dialogContext,
      StateSetter setDialogState,
    ) async {
      final search = companySearch.text.trim();
      if (search.length < 3) {
        setDialogState(
          () => companySearchError = widget.labels.minimumCompanySearch,
        );
        return;
      }
      setDialogState(() {
        searchingCompanies = true;
        companySearchError = null;
      });
      try {
        final matches = await _api.searchCompanyCandidates(search);
        if (!dialogContext.mounted) return;
        setDialogState(() {
          companyCandidates = matches;
          selectedCompanyId = null;
        });
      } catch (error) {
        if (!dialogContext.mounted) return;
        setDialogState(
          () => companySearchError = supportErrorMessage(
            error,
            widget.labels.noPermission,
          ),
        );
      } finally {
        if (dialogContext.mounted) {
          setDialogState(() => searchingCompanies = false);
        }
      }
    }

    final result = await showDialog<SupportJson>(
      context: context,
      builder: (context) => StatefulBuilder(
        builder: (context, setDialogState) => AlertDialog(
          title: Text(widget.labels.createAccount),
          content: SizedBox(
            width: 440,
            child: Form(
              key: formKey,
              child: SingleChildScrollView(
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    DropdownButtonFormField<String>(
                      initialValue: type,
                      decoration: InputDecoration(
                        labelText: widget.labels.accountType,
                      ),
                      items: [
                        DropdownMenuItem(
                          value: 'BUSINESS',
                          child: Text(widget.labels.businessAccount),
                        ),
                        DropdownMenuItem(
                          value: 'INDIVIDUAL',
                          child: Text(widget.labels.individualAccount),
                        ),
                      ],
                      onChanged: (value) {
                        if (value != null) {
                          setDialogState(() {
                            type = value;
                            selectedCompanyId = null;
                          });
                        }
                      },
                    ),
                    TextFormField(
                      controller: name,
                      maxLength: 180,
                      decoration: InputDecoration(
                        labelText: widget.labels.accountName,
                      ),
                      validator: (value) =>
                          _requiredValidator(value, widget.labels),
                    ),
                    if (type == 'BUSINESS')
                      Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          TextFormField(
                            controller: companySearch,
                            enabled: !searchingCompanies,
                            decoration: InputDecoration(
                              labelText: widget.labels.erpTenantId,
                              helperText: widget.labels.erpTenantHelp,
                            ),
                            onChanged: (_) => setDialogState(() {
                              selectedCompanyId = null;
                              companyCandidates = const [];
                              companySearchError = null;
                            }),
                            onFieldSubmitted: (_) =>
                                searchCompanies(context, setDialogState),
                          ),
                          const SizedBox(height: 8),
                          OutlinedButton.icon(
                            onPressed: searchingCompanies
                                ? null
                                : () =>
                                      searchCompanies(context, setDialogState),
                            icon: searchingCompanies
                                ? const SizedBox.square(
                                    dimension: 18,
                                    child: CircularProgressIndicator(
                                      strokeWidth: 2,
                                    ),
                                  )
                                : const Icon(Icons.search),
                            label: Text(widget.labels.searchCompany),
                          ),
                          if (companySearchError != null)
                            Align(
                              alignment: Alignment.centerLeft,
                              child: Text(
                                companySearchError!,
                                style: TextStyle(
                                  color: Theme.of(context).colorScheme.error,
                                ),
                              ),
                            ),
                          if (companyCandidates.isNotEmpty)
                            DropdownButtonFormField<String>(
                              initialValue: selectedCompanyId,
                              decoration: InputDecoration(
                                labelText: widget.labels.selectCompany,
                              ),
                              items: companyCandidates
                                  .map(
                                    (company) => DropdownMenuItem(
                                      value: company.id,
                                      child: Text(
                                        company.label,
                                        overflow: TextOverflow.ellipsis,
                                      ),
                                    ),
                                  )
                                  .toList(),
                              onChanged: (value) => setDialogState(
                                () => selectedCompanyId = value,
                              ),
                              validator: (value) => value == null
                                  ? widget.labels.erpTenantRequired
                                  : null,
                            )
                          else if (!searchingCompanies &&
                              companySearchError == null &&
                              companySearch.text.trim().length >= 3)
                            Align(
                              alignment: Alignment.centerLeft,
                              child: Text(widget.labels.noCompanyCandidates),
                            ),
                        ],
                      ),
                  ],
                ),
              ),
            ),
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(context),
              child: Text(widget.labels.cancel),
            ),
            FilledButton(
              onPressed: searchingCompanies
                  ? null
                  : () {
                      if (!formKey.currentState!.validate()) return;
                      Navigator.pop(context, {
                        'account_type': type,
                        'display_name': name.text.trim(),
                        'erp_tenant_id': type == 'BUSINESS'
                            ? selectedCompanyId
                            : null,
                      });
                    },
              child: Text(widget.labels.createAccount),
            ),
          ],
        ),
      ),
    );
    name.dispose();
    companySearch.dispose();
    if (result == null) return;
    try {
      await _api.createAccount(
        accountType: result['account_type'] as String,
        displayName: result['display_name'] as String,
        erpTenantId: result['erp_tenant_id'] as String?,
      );
      await _load();
    } catch (error) {
      _showError(error);
    }
  }

  void _showError(Object error) {
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(supportErrorMessage(error, widget.labels.noPermission)),
      ),
    );
  }
}

class _AccountTile extends ConsumerStatefulWidget {
  const _AccountTile({
    required this.account,
    required this.labels,
    required this.api,
    super.key,
  });

  final SupportAccount account;
  final SupportLabels labels;
  final SupportApi api;

  @override
  ConsumerState<_AccountTile> createState() => _AccountTileState();
}

class _AccountTileState extends ConsumerState<_AccountTile> {
  late Future<List<Object>> _directoryFuture;

  @override
  void initState() {
    super.initState();
    _directoryFuture = _loadDirectory();
  }

  Future<List<Object>> _loadDirectory() async {
    if (widget.account.accountType == 'INDIVIDUAL') {
      return widget.api.listIndividualIdentities(widget.account.id);
    }
    return widget.api.listAccountMembers(widget.account.id);
  }

  void _refreshDirectory() {
    setState(() {
      _directoryFuture = _loadDirectory();
    });
  }

  @override
  Widget build(BuildContext context) => SupportCard(
    padding: EdgeInsets.zero,
    child: ExpansionTile(
      title: Text(widget.account.displayName),
      subtitle: Text(
        '${widget.account.accountType}${widget.account.erpTenantId == null ? '' : ' · ${widget.account.erpTenantId}'}',
      ),
      childrenPadding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
      children: [
        FutureBuilder<List<Object>>(
          future: _directoryFuture,
          builder: (context, snapshot) {
            if (snapshot.connectionState == ConnectionState.waiting) {
              return supportBusy();
            }
            if (snapshot.hasError) {
              return SupportError(
                message: supportErrorMessage(
                  snapshot.error!,
                  widget.labels.noPermission,
                ),
                onRetry: _refreshDirectory,
              );
            }
            final directory = snapshot.data ?? const <Object>[];
            final isIndividual = widget.account.accountType == 'INDIVIDUAL';
            return Column(
              children: [
                if (directory.isEmpty)
                  Align(
                    alignment: Alignment.centerLeft,
                    child: Text(
                      isIndividual
                          ? widget.labels.noIndividualIdentities
                          : widget.labels.noMembers,
                    ),
                  )
                else if (isIndividual)
                  ...directory.cast<SupportIdentity>().map(
                    (identity) => ListTile(
                      dense: true,
                      contentPadding: EdgeInsets.zero,
                      leading: const Icon(Icons.person_outline),
                      title: Text(identity.displayName),
                      subtitle: Text(identity.email),
                    ),
                  )
                else
                  ...directory.cast<SupportMembership>().map(
                    (member) => ListTile(
                      dense: true,
                      contentPadding: EdgeInsets.zero,
                      leading: const Icon(Icons.person_outline),
                      title: Text(member.displayName),
                      subtitle: Text(
                        '${member.email} · ${member.role}${member.canViewAccountHistory ? ' · ${widget.labels.historyAccess}' : ''}',
                      ),
                    ),
                  ),
                const SizedBox(height: 8),
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    if (widget.account.accountType == 'BUSINESS')
                      OutlinedButton.icon(
                        onPressed: widget.account.erpTenantId == null
                            ? null
                            : _linkBusinessMember,
                        icon: const Icon(Icons.person_add_alt_1),
                        label: Text(widget.labels.linkErpUser),
                      )
                    else
                      OutlinedButton.icon(
                        onPressed: _provisionIdentity,
                        icon: const Icon(Icons.person_add_alt_1),
                        label: Text(widget.labels.createIndividualIdentity),
                      ),
                  ],
                ),
              ],
            );
          },
        ),
      ],
    ),
  );

  Future<void> _linkBusinessMember() async {
    final result = await showDialog<SupportMembership>(
      context: context,
      builder: (context) => _LinkBusinessMemberDialog(
        account: widget.account,
        api: widget.api,
        labels: widget.labels,
      ),
    );
    if (result != null) _refreshDirectory();
  }

  Future<void> _provisionIdentity() async {
    final name = TextEditingController();
    final email = TextEditingController();
    final formKey = GlobalKey<FormState>();
    final result = await showDialog<List<String>>(
      context: context,
      builder: (context) => AlertDialog(
        title: Text(widget.labels.createIndividualIdentity),
        content: Form(
          key: formKey,
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextFormField(
                controller: name,
                maxLength: 160,
                decoration: InputDecoration(
                  labelText: widget.labels.displayName,
                ),
                validator: (value) => _requiredValidator(value, widget.labels),
              ),
              TextFormField(
                controller: email,
                keyboardType: TextInputType.emailAddress,
                decoration: InputDecoration(labelText: widget.labels.email),
                validator: (value) => (value ?? '').contains('@')
                    ? null
                    : widget.labels.invalidEmail,
              ),
            ],
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: Text(widget.labels.cancel),
          ),
          FilledButton(
            onPressed: () {
              if (formKey.currentState!.validate()) {
                Navigator.pop(context, [name.text.trim(), email.text.trim()]);
              }
            },
            child: Text(widget.labels.provision),
          ),
        ],
      ),
    );
    name.dispose();
    email.dispose();
    if (result == null) return;
    final temporaryPassword = _temporaryPassword();
    try {
      final identity = await widget.api.provisionIndividualIdentity(
        accountId: widget.account.id,
        displayName: result[0],
        email: result[1],
        temporaryPassword: temporaryPassword,
      );
      _refreshDirectory();
      if (!mounted) return;
      await showDialog<void>(
        context: context,
        barrierDismissible: false,
        builder: (context) => AlertDialog(
          title: Text(widget.labels.identityCreated),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('${identity.displayName} · ${identity.email}'),
              const SizedBox(height: 12),
              Text(widget.labels.temporaryPasswordOnce),
              const SizedBox(height: 6),
              SelectableText(
                temporaryPassword,
                style: Theme.of(context).textTheme.titleMedium,
              ),
            ],
          ),
          actions: [
            FilledButton(
              onPressed: () => Navigator.pop(context),
              child: Text(widget.labels.close),
            ),
          ],
        ),
      );
    } catch (error) {
      _showError(error);
    }
  }

  String _temporaryPassword() {
    const characters =
        'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789!@#%';
    final random = Random.secure();
    return List.generate(
      20,
      (_) => characters[random.nextInt(characters.length)],
    ).join();
  }

  void _showError(Object error) {
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(supportErrorMessage(error, widget.labels.noPermission)),
      ),
    );
  }
}

class _LinkBusinessMemberDialog extends ConsumerStatefulWidget {
  const _LinkBusinessMemberDialog({
    required this.account,
    required this.api,
    required this.labels,
  });

  final SupportAccount account;
  final SupportApi api;
  final SupportLabels labels;

  @override
  ConsumerState<_LinkBusinessMemberDialog> createState() =>
      _LinkBusinessMemberDialogState();
}

class _LinkBusinessMemberDialogState
    extends ConsumerState<_LinkBusinessMemberDialog> {
  final _email = TextEditingController();
  List<SupportErpUser> _candidates = const [];
  String _role = 'business_requester';
  bool _history = false;
  bool _searching = false;
  bool _saving = false;
  Object? _error;

  @override
  void dispose() {
    _email.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: Text(widget.labels.linkErpUser),
    content: SizedBox(
      width: 500,
      child: SingleChildScrollView(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            TextField(
              controller: _email,
              keyboardType: TextInputType.emailAddress,
              decoration: InputDecoration(
                labelText: widget.labels.email,
                suffixIcon: IconButton(
                  onPressed: _searching ? null : _search,
                  icon: const Icon(Icons.search),
                ),
              ),
              onSubmitted: (_) => _search(),
            ),
            const SizedBox(height: 10),
            if (_error != null)
              Text(
                supportErrorMessage(_error!, widget.labels.noPermission),
                style: TextStyle(color: Theme.of(context).colorScheme.error),
              ),
            ..._candidates.map(
              (user) => ListTile(
                leading: Icon(
                  _selected?.id == user.id
                      ? Icons.radio_button_checked
                      : Icons.radio_button_off,
                ),
                onTap: () => setState(() => _selected = user),
                title: Text(user.displayName),
                subtitle: Text(user.email),
              ),
            ),
            if (_selected != null) ...[
              DropdownButtonFormField<String>(
                initialValue: _role,
                decoration: InputDecoration(
                  labelText: widget.labels.supportRole,
                ),
                items:
                    const [
                          'business_requester',
                          'business_admin',
                          'business_manager',
                          'business_approver',
                        ]
                        .map(
                          (role) =>
                              DropdownMenuItem(value: role, child: Text(role)),
                        )
                        .toList(),
                onChanged: (value) {
                  if (value != null) setState(() => _role = value);
                },
              ),
              CheckboxListTile(
                contentPadding: EdgeInsets.zero,
                value: _history,
                onChanged: (value) => setState(() => _history = value ?? false),
                title: Text(widget.labels.grantAccountHistory),
              ),
            ],
          ],
        ),
      ),
    ),
    actions: [
      TextButton(
        onPressed: _saving ? null : () => Navigator.pop(context),
        child: Text(widget.labels.cancel),
      ),
      FilledButton(
        onPressed: _saving || _selected == null ? null : _link,
        child: _saving
            ? const SizedBox.square(
                dimension: 18,
                child: CircularProgressIndicator(strokeWidth: 2),
              )
            : Text(widget.labels.link),
      ),
    ],
  );

  SupportErpUser? _selected;

  Future<void> _search() async {
    final search = _email.text.trim();
    if (search.length < 3) {
      setState(() => _error = widget.labels.searchEmailMinimum);
      return;
    }
    setState(() {
      _searching = true;
      _error = null;
      _selected = null;
    });
    try {
      final users = await widget.api.searchAccountErpUsers(
        widget.account.id,
        search,
      );
      if (mounted) setState(() => _candidates = users);
    } catch (error) {
      if (mounted) setState(() => _error = error);
    } finally {
      if (mounted) setState(() => _searching = false);
    }
  }

  Future<void> _link() async {
    final user = _selected;
    final tenantId = widget.account.erpTenantId;
    if (user == null || tenantId == null) return;
    setState(() => _saving = true);
    try {
      final member = await widget.api.linkAccountMember(
        accountId: widget.account.id,
        erpUserId: user.id,
        erpTenantId: tenantId,
        role: _role,
        canViewAccountHistory: _history,
      );
      if (mounted) Navigator.pop(context, member);
    } catch (error) {
      if (mounted) setState(() => _error = error);
    } finally {
      if (mounted) setState(() => _saving = false);
    }
  }
}

class _StaffPanel extends ConsumerStatefulWidget {
  const _StaffPanel({required this.labels});

  final SupportLabels labels;

  @override
  ConsumerState<_StaffPanel> createState() => _StaffPanelState();
}

class _StaffPanelState extends ConsumerState<_StaffPanel> {
  final _search = TextEditingController();
  List<SupportErpUser> _candidates = const [];
  List<SupportStaff> _staff = const [];
  List<SupportCategory> _categories = const [];
  SupportErpUser? _selectedUser;
  String _role = 'support_agent';
  String? _skillUserId;
  String? _skillCategoryId;
  bool _loading = true;
  bool _searching = false;
  bool _saving = false;
  Object? _error;

  SupportApi get _api => ref.read(supportApiProvider).forErpSession();

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void dispose() {
    _search.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final results = await Future.wait([
        _api.listStaff(),
        _api.listCategories(),
      ]);
      if (!mounted) return;
      setState(() {
        _staff = results[0] as List<SupportStaff>;
        _categories = results[1] as List<SupportCategory>;
      });
    } catch (error) {
      if (mounted) setState(() => _error = error);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) => ListView(
    children: [
      Text(widget.labels.team, style: Theme.of(context).textTheme.titleLarge),
      const SizedBox(height: 10),
      SupportCard(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(
              widget.labels.assignTeamRole,
              style: Theme.of(context).textTheme.titleMedium,
            ),
            const SizedBox(height: 8),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              crossAxisAlignment: WrapCrossAlignment.center,
              children: [
                SizedBox(
                  width: 320,
                  child: TextField(
                    controller: _search,
                    keyboardType: TextInputType.emailAddress,
                    decoration: InputDecoration(
                      labelText: widget.labels.searchErpUserByEmail,
                      suffixIcon: IconButton(
                        onPressed: _searching ? null : _findCandidates,
                        icon: const Icon(Icons.search),
                      ),
                    ),
                    onSubmitted: (_) => _findCandidates(),
                  ),
                ),
                SizedBox(
                  width: 200,
                  child: DropdownButtonFormField<String>(
                    initialValue: _role,
                    decoration: InputDecoration(
                      labelText: widget.labels.supportRole,
                    ),
                    items: const ['support_agent', 'support_lead']
                        .map(
                          (role) =>
                              DropdownMenuItem(value: role, child: Text(role)),
                        )
                        .toList(),
                    onChanged: (value) {
                      if (value != null) setState(() => _role = value);
                    },
                  ),
                ),
              ],
            ),
            if (_selectedUser != null)
              ListTile(
                contentPadding: EdgeInsets.zero,
                title: Text(_selectedUser!.displayName),
                subtitle: Text(_selectedUser!.email),
                trailing: FilledButton(
                  onPressed: _saving ? null : _assignRole,
                  child: Text(widget.labels.save),
                ),
              ),
            if (_candidates.isNotEmpty)
              ..._candidates.map(
                (user) => ListTile(
                  contentPadding: EdgeInsets.zero,
                  leading: Icon(
                    _selectedUser?.id == user.id
                        ? Icons.radio_button_checked
                        : Icons.radio_button_off,
                  ),
                  onTap: () => setState(() => _selectedUser = user),
                  title: Text(user.displayName),
                  subtitle: Text(user.email),
                ),
              ),
          ],
        ),
      ),
      const SizedBox(height: 12),
      if (_error != null)
        SupportError(
          message: supportErrorMessage(_error!, widget.labels.noPermission),
          onRetry: _load,
        ),
      if (_loading)
        supportBusy()
      else
        SupportCard(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(
                widget.labels.activeSupportStaff,
                style: Theme.of(context).textTheme.titleMedium,
              ),
              if (_staff.isEmpty)
                Padding(
                  padding: const EdgeInsets.only(top: 10),
                  child: Text(widget.labels.noStaff),
                )
              else
                ..._staff.map(
                  (member) => ListTile(
                    contentPadding: EdgeInsets.zero,
                    leading: const Icon(Icons.support_agent),
                    title: Text(member.email),
                    subtitle: Text(member.role),
                    trailing: Icon(
                      member.isActive
                          ? Icons.check_circle_outline
                          : Icons.pause_circle_outline,
                    ),
                  ),
                ),
            ],
          ),
        ),
      const SizedBox(height: 12),
      SupportCard(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(
              widget.labels.assignCompetency,
              style: Theme.of(context).textTheme.titleMedium,
            ),
            const SizedBox(height: 8),
            Wrap(
              spacing: 12,
              runSpacing: 8,
              children: [
                SizedBox(
                  width: 300,
                  child: DropdownButtonFormField<String?>(
                    initialValue: _skillUserId,
                    decoration: InputDecoration(labelText: widget.labels.agent),
                    items: _staff
                        .where((member) => member.isActive)
                        .map(
                          (member) => DropdownMenuItem<String?>(
                            value: member.userId,
                            child: Text(
                              member.email,
                              overflow: TextOverflow.ellipsis,
                            ),
                          ),
                        )
                        .toList(),
                    onChanged: (value) => setState(() => _skillUserId = value),
                  ),
                ),
                SizedBox(
                  width: 260,
                  child: DropdownButtonFormField<String?>(
                    initialValue: _skillCategoryId,
                    decoration: InputDecoration(
                      labelText: widget.labels.category,
                    ),
                    items: _categories
                        .map(
                          (category) => DropdownMenuItem<String?>(
                            value: category.id,
                            child: Text(category.name),
                          ),
                        )
                        .toList(),
                    onChanged: (value) =>
                        setState(() => _skillCategoryId = value),
                  ),
                ),
                FilledButton(
                  onPressed:
                      _saving ||
                          _skillUserId == null ||
                          _skillCategoryId == null
                      ? null
                      : _assignSkill,
                  child: Text(widget.labels.assign),
                ),
              ],
            ),
          ],
        ),
      ),
    ],
  );

  Future<void> _findCandidates() async {
    final search = _search.text.trim();
    if (search.length < 3) {
      setState(() => _error = widget.labels.searchEmailMinimum);
      return;
    }
    setState(() {
      _searching = true;
      _error = null;
      _selectedUser = null;
    });
    try {
      final results = await _api.searchStaffCandidates(search);
      if (mounted) setState(() => _candidates = results);
    } catch (error) {
      if (mounted) setState(() => _error = error);
    } finally {
      if (mounted) setState(() => _searching = false);
    }
  }

  Future<void> _assignRole() async {
    final user = _selectedUser;
    if (user == null) return;
    final tenantId = await _api.erpTenantIdFromToken();
    if (tenantId == null) {
      setState(() => _error = widget.labels.supportTenantUnavailable);
      return;
    }
    await _runSave(
      () => _api.assignStaffRole(
        erpUserId: user.id,
        erpTenantId: tenantId,
        role: _role,
      ),
    );
    if (_error == null) {
      setState(() {
        _selectedUser = null;
        _candidates = const [];
      });
      await _load();
    }
  }

  Future<void> _assignSkill() async {
    await _runSave(
      () => _api.assignStaffSkill(
        erpUserId: _skillUserId!,
        categoryId: _skillCategoryId!,
      ),
    );
  }

  Future<void> _runSave(Future<void> Function() action) async {
    setState(() {
      _saving = true;
      _error = null;
    });
    try {
      await action();
      if (mounted) {
        ScaffoldMessenger.of(
          context,
        ).showSnackBar(SnackBar(content: Text(widget.labels.saved)));
      }
    } catch (error) {
      if (mounted) setState(() => _error = error);
    } finally {
      if (mounted) setState(() => _saving = false);
    }
  }
}

class _ResponseTargetsPanel extends ConsumerStatefulWidget {
  const _ResponseTargetsPanel({required this.labels});

  final SupportLabels labels;

  @override
  ConsumerState<_ResponseTargetsPanel> createState() =>
      _ResponseTargetsPanelState();
}

class _ResponseTargetsPanelState extends ConsumerState<_ResponseTargetsPanel> {
  List<SupportResponseTarget> _targets = const [];
  List<SupportCategory> _categories = const [];
  String _priority = 'NORMAL';
  String? _categoryId;
  final _minutes = TextEditingController(text: '60');
  bool _loading = true;
  bool _saving = false;
  Object? _error;

  SupportApi get _api => ref.read(supportApiProvider).forErpSession();

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void dispose() {
    _minutes.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final results = await Future.wait([
        _api.listResponseTargets(),
        _api.listCategories(),
      ]);
      if (mounted) {
        setState(() {
          _targets = results[0] as List<SupportResponseTarget>;
          _categories = results[1] as List<SupportCategory>;
        });
      }
    } catch (error) {
      if (mounted) setState(() => _error = error);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) => ListView(
    children: [
      Text(
        widget.labels.responseTargets,
        style: Theme.of(context).textTheme.titleLarge,
      ),
      const SizedBox(height: 10),
      SupportCard(
        child: Wrap(
          spacing: 12,
          runSpacing: 8,
          crossAxisAlignment: WrapCrossAlignment.center,
          children: [
            SizedBox(
              width: 170,
              child: DropdownButtonFormField<String>(
                initialValue: _priority,
                decoration: InputDecoration(labelText: widget.labels.priority),
                items: const ['LOW', 'NORMAL', 'HIGH', 'URGENT']
                    .map(
                      (priority) => DropdownMenuItem(
                        value: priority,
                        child: Text(widget.labels.priorityLabel(priority)),
                      ),
                    )
                    .toList(),
                onChanged: (value) {
                  if (value != null) setState(() => _priority = value);
                },
              ),
            ),
            SizedBox(
              width: 240,
              child: DropdownButtonFormField<String?>(
                initialValue: _categoryId,
                decoration: InputDecoration(labelText: widget.labels.category),
                items: [
                  DropdownMenuItem<String?>(
                    value: null,
                    child: Text(widget.labels.allCategories),
                  ),
                  ..._categories.map(
                    (category) => DropdownMenuItem<String?>(
                      value: category.id,
                      child: Text(category.name),
                    ),
                  ),
                ],
                onChanged: (value) => setState(() => _categoryId = value),
              ),
            ),
            SizedBox(
              width: 180,
              child: TextField(
                controller: _minutes,
                keyboardType: TextInputType.number,
                decoration: InputDecoration(
                  labelText: widget.labels.targetMinutes,
                ),
              ),
            ),
            FilledButton(
              onPressed: _saving ? null : _save,
              child: Text(widget.labels.save),
            ),
          ],
        ),
      ),
      if (_error != null)
        SupportError(
          message: supportErrorMessage(_error!, widget.labels.noPermission),
          onRetry: _load,
        ),
      const SizedBox(height: 10),
      if (_loading)
        supportBusy()
      else if (_targets.isEmpty)
        SupportCard(child: Text(widget.labels.noTargets))
      else
        SupportCard(
          child: Column(
            children: _targets.map((target) {
              final category = _categories
                  .where((item) => item.id == target.categoryId)
                  .firstOrNull
                  ?.name;
              return ListTile(
                contentPadding: EdgeInsets.zero,
                title: Text(
                  '${widget.labels.priorityLabel(target.priority)} · ${category ?? widget.labels.allCategories}',
                ),
                trailing: Text(
                  '${target.targetMinutes} ${widget.labels.minutes}',
                ),
              );
            }).toList(),
          ),
        ),
    ],
  );

  Future<void> _save() async {
    final target = int.tryParse(_minutes.text.trim());
    if (target == null || target < 1) {
      setState(() => _error = widget.labels.invalidTarget);
      return;
    }
    setState(() {
      _saving = true;
      _error = null;
    });
    try {
      await _api.saveResponseTarget(
        priority: _priority,
        categoryId: _categoryId,
        targetMinutes: target,
      );
      await _load();
    } catch (error) {
      if (mounted) setState(() => _error = error);
    } finally {
      if (mounted) setState(() => _saving = false);
    }
  }
}

class _BusinessHoursPanel extends ConsumerStatefulWidget {
  const _BusinessHoursPanel({required this.labels});

  final SupportLabels labels;

  @override
  ConsumerState<_BusinessHoursPanel> createState() =>
      _BusinessHoursPanelState();
}

class _BusinessHoursPanelState extends ConsumerState<_BusinessHoursPanel> {
  List<SupportBusinessHours> _windows = const [];
  bool _loading = true;
  bool _saving = false;
  Object? _error;

  SupportApi get _api => ref.read(supportApiProvider).forErpSession();

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final windows = await _api.listBusinessHours();
      if (mounted) setState(() => _windows = windows);
    } catch (error) {
      if (mounted) setState(() => _error = error);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) => ListView(
    children: [
      Wrap(
        alignment: WrapAlignment.spaceBetween,
        crossAxisAlignment: WrapCrossAlignment.center,
        spacing: 12,
        runSpacing: 8,
        children: [
          Text(
            widget.labels.businessHours,
            style: Theme.of(context).textTheme.titleLarge,
          ),
          FilledButton.icon(
            onPressed: _loading || _saving ? null : _addWindow,
            icon: const Icon(Icons.add),
            label: Text(widget.labels.addHoursWindow),
          ),
          OutlinedButton(
            onPressed: _loading || _saving ? null : _save,
            child: Text(widget.labels.saveHours),
          ),
        ],
      ),
      const SizedBox(height: 10),
      if (_error != null)
        SupportError(
          message: supportErrorMessage(_error!, widget.labels.noPermission),
          onRetry: _load,
        ),
      if (_loading)
        supportBusy()
      else if (_windows.isEmpty)
        SupportCard(child: Text(widget.labels.noHours))
      else
        SupportCard(
          child: Column(
            children: [
              ..._windows.map(
                (window) => ListTile(
                  contentPadding: EdgeInsets.zero,
                  title: Text(_weekday(window.weekday)),
                  subtitle: Text('${window.opensAt} – ${window.closesAt}'),
                  trailing: IconButton(
                    tooltip: widget.labels.remove,
                    onPressed: _saving
                        ? null
                        : () => setState(
                            () => _windows = _windows
                                .where((item) => item != window)
                                .toList(),
                          ),
                    icon: const Icon(Icons.delete_outline),
                  ),
                ),
              ),
              const SizedBox(height: 8),
              Text(widget.labels.businessHoursTimezoneNote),
            ],
          ),
        ),
    ],
  );

  Future<void> _addWindow() async {
    final result = await showDialog<SupportBusinessHoursInput>(
      context: context,
      builder: (context) =>
          _BusinessHoursDialog(labels: widget.labels, existing: _windows),
    );
    if (result == null) return;
    setState(() {
      _windows =
          [
            ..._windows,
            SupportBusinessHours(
              weekday: result.weekday,
              windowIndex: result.windowIndex,
              opensAt: result.opensAt,
              closesAt: result.closesAt,
            ),
          ]..sort((a, b) {
            final dayOrder = a.weekday.compareTo(b.weekday);
            return dayOrder != 0
                ? dayOrder
                : a.windowIndex.compareTo(b.windowIndex);
          });
    });
  }

  Future<void> _save() async {
    setState(() {
      _saving = true;
      _error = null;
    });
    try {
      await _api.saveBusinessHours(
        _windows
            .map(
              (window) => SupportBusinessHoursInput(
                weekday: window.weekday,
                windowIndex: window.windowIndex,
                opensAt: window.opensAt,
                closesAt: window.closesAt,
              ),
            )
            .toList(),
      );
      await _load();
      if (mounted) {
        ScaffoldMessenger.of(
          context,
        ).showSnackBar(SnackBar(content: Text(widget.labels.saved)));
      }
    } catch (error) {
      if (mounted) setState(() => _error = error);
    } finally {
      if (mounted) setState(() => _saving = false);
    }
  }

  String _weekday(int weekday) {
    const portuguese = [
      'Segunda-feira',
      'Terça-feira',
      'Quarta-feira',
      'Quinta-feira',
      'Sexta-feira',
      'Sábado',
      'Domingo',
    ];
    const english = [
      'Monday',
      'Tuesday',
      'Wednesday',
      'Thursday',
      'Friday',
      'Saturday',
      'Sunday',
    ];
    return widget.labels.pt ? portuguese[weekday] : english[weekday];
  }
}

class _BusinessHoursDialog extends StatefulWidget {
  const _BusinessHoursDialog({required this.labels, required this.existing});

  final SupportLabels labels;
  final List<SupportBusinessHours> existing;

  @override
  State<_BusinessHoursDialog> createState() => _BusinessHoursDialogState();
}

class _BusinessHoursDialogState extends State<_BusinessHoursDialog> {
  int _weekday = 0;
  TimeOfDay _opens = const TimeOfDay(hour: 9, minute: 0);
  TimeOfDay _closes = const TimeOfDay(hour: 17, minute: 0);
  Object? _error;

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: Text(widget.labels.addHoursWindow),
    content: Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        DropdownButtonFormField<int>(
          initialValue: _weekday,
          decoration: InputDecoration(labelText: widget.labels.weekday),
          items: List.generate(
            7,
            (day) => DropdownMenuItem(value: day, child: Text(_dayName(day))),
          ),
          onChanged: (value) {
            if (value != null) setState(() => _weekday = value);
          },
        ),
        ListTile(
          contentPadding: EdgeInsets.zero,
          title: Text(widget.labels.opensAt),
          trailing: TextButton(
            onPressed: () async {
              final selected = await showTimePicker(
                context: context,
                initialTime: _opens,
              );
              if (selected != null) setState(() => _opens = selected);
            },
            child: Text(_formatTime(_opens)),
          ),
        ),
        ListTile(
          contentPadding: EdgeInsets.zero,
          title: Text(widget.labels.closesAt),
          trailing: TextButton(
            onPressed: () async {
              final selected = await showTimePicker(
                context: context,
                initialTime: _closes,
              );
              if (selected != null) setState(() => _closes = selected);
            },
            child: Text(_formatTime(_closes)),
          ),
        ),
        if (_error != null)
          Text(
            '$_error',
            style: TextStyle(color: Theme.of(context).colorScheme.error),
          ),
      ],
    ),
    actions: [
      TextButton(
        onPressed: () => Navigator.pop(context),
        child: Text(widget.labels.cancel),
      ),
      FilledButton(onPressed: _add, child: Text(widget.labels.add)),
    ],
  );

  void _add() {
    final opens = _opens.hour * 60 + _opens.minute;
    final closes = _closes.hour * 60 + _closes.minute;
    final dayWindows = widget.existing.where(
      (item) => item.weekday == _weekday,
    );
    if (opens >= closes) {
      setState(() => _error = widget.labels.hoursRangeInvalid);
      return;
    }
    if (dayWindows.length >= 6) {
      setState(() => _error = widget.labels.hoursWindowLimit);
      return;
    }
    final index = List.generate(6, (value) => value).firstWhere(
      (value) => !dayWindows.any((item) => item.windowIndex == value),
    );
    Navigator.pop(
      context,
      SupportBusinessHoursInput(
        weekday: _weekday,
        windowIndex: index,
        opensAt: _formatTime(_opens),
        closesAt: _formatTime(_closes),
      ),
    );
  }

  String _dayName(int day) {
    const portuguese = [
      'Segunda-feira',
      'Terça-feira',
      'Quarta-feira',
      'Quinta-feira',
      'Sexta-feira',
      'Sábado',
      'Domingo',
    ];
    const english = [
      'Monday',
      'Tuesday',
      'Wednesday',
      'Thursday',
      'Friday',
      'Saturday',
      'Sunday',
    ];
    return widget.labels.pt ? portuguese[day] : english[day];
  }
}

String _formatTime(TimeOfDay time) =>
    '${time.hour.toString().padLeft(2, '0')}:${time.minute.toString().padLeft(2, '0')}';

String? _requiredValidator(String? value, SupportLabels labels) =>
    value == null || value.trim().isEmpty ? labels.required : null;
