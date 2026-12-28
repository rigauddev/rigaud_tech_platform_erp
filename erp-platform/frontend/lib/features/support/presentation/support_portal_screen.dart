import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../app/router/app_routes.dart';
import '../../../core/errors/app_error.dart';
import '../../../core/localization/app_language.dart';
import '../data/support_api.dart';
import '../domain/support_models.dart';
import 'support_labels.dart';
import 'support_widgets.dart';

class SupportPortalScreen extends ConsumerStatefulWidget {
  const SupportPortalScreen({this.individualSession = false, super.key});

  final bool individualSession;

  @override
  ConsumerState<SupportPortalScreen> createState() =>
      _SupportPortalScreenState();
}

class _SupportPortalScreenState extends ConsumerState<SupportPortalScreen> {
  bool _loading = true;
  Object? _error;
  List<SupportTicket> _tickets = const [];
  List<SupportCategory> _categories = const [];
  List<SupportPendingEstimate> _pendingEstimates = const [];
  SupportActor? _actor;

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
    final baseApi = ref.read(supportApiProvider);
    final api = widget.individualSession
        ? baseApi.forIndividualSession()
        : baseApi.forErpSession();
    try {
      final actor = await api.getMe();
      final values = await Future.wait([
        actor.role == 'business_approver'
            ? Future.value(const <SupportTicket>[])
            : api.listTickets(),
        api.listCategories(),
        if (actor.canApproveEstimates) api.listPendingEstimates(),
      ]);
      if (!mounted) return;
      setState(() {
        _actor = actor;
        _tickets = values[0] as List<SupportTicket>;
        _categories = values[1] as List<SupportCategory>;
        _pendingEstimates = actor.canApproveEstimates
            ? values[2] as List<SupportPendingEstimate>
            : const [];
      });
    } catch (error) {
      if (mounted) setState(() => _error = error);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final labels = SupportLabels(ref.watch(appLanguageProvider));
    final categoriesById = {for (final item in _categories) item.id: item.name};
    return SupportScaffold(
      title: labels.customerPortal,
      erpNavigation: !widget.individualSession,
      actions: [
        if (_actor?.canViewReports == true)
          TextButton.icon(
            onPressed: () => context.go(
              AppRoutes.supportReport(
                customer: true,
                individual: widget.individualSession,
              ),
            ),
            icon: const Icon(Icons.bar_chart_outlined),
            label: Text(labels.reports),
          ),
        IconButton(
          tooltip: labels.refresh,
          onPressed: _loading ? null : _load,
          icon: const Icon(Icons.refresh),
        ),
        if (widget.individualSession)
          IconButton(
            tooltip: labels.logout,
            onPressed: () async {
              await ref.read(supportApiProvider).logoutIndividual();
              if (context.mounted) context.go(AppRoutes.supportLogin);
            },
            icon: const Icon(Icons.logout),
          ),
      ],
      body: SupportContent(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Wrap(
              alignment: WrapAlignment.spaceBetween,
              crossAxisAlignment: WrapCrossAlignment.center,
              spacing: 12,
              runSpacing: 12,
              children: [
                Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      _actor?.role == 'business_approver'
                          ? labels.approverPortalTitle
                          : labels.tickets,
                      style: Theme.of(context).textTheme.headlineSmall
                          ?.copyWith(fontWeight: FontWeight.w700),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      _actor?.role == 'business_approver'
                          ? labels.approverPortalDescription
                          : labels.portalDescription,
                    ),
                  ],
                ),
                if (_actor?.canCreateTickets == true)
                  FilledButton.icon(
                    onPressed: () => context.go(
                      AppRoutes.supportCreateTicket(
                        individual: widget.individualSession,
                      ),
                    ),
                    icon: const Icon(Icons.add),
                    label: Text(labels.newTicket),
                  ),
                if (_actor?.role == 'business_admin')
                  OutlinedButton.icon(
                    onPressed: _loading ? null : () => _inviteMember(labels),
                    icon: const Icon(Icons.person_add_alt_1),
                    label: Text(labels.inviteBusinessMember),
                  ),
              ],
            ),
            const SizedBox(height: 20),
            if (_actor?.canApproveEstimates == true) ...[
              _PendingEstimates(
                estimates: _pendingEstimates,
                labels: labels,
                onDecision: (estimate, decision) =>
                    _decideEstimate(estimate, decision, labels),
              ),
              const SizedBox(height: 18),
            ],
            if (_loading)
              supportBusy()
            else if (_error != null)
              Column(
                children: [
                  SupportError(
                    message: supportErrorMessage(_error!, labels.unknownError),
                    onRetry: _load,
                  ),
                  if (_error is AppError &&
                      (_error as AppError).code == 'SUPPORT_AUTH_REQUIRED')
                    TextButton(
                      onPressed: () => context.go(AppRoutes.supportLogin),
                      child: Text(
                        labels.pt ? 'Entrar no suporte' : 'Sign in to support',
                      ),
                    ),
                ],
              )
            else if (_tickets.isEmpty && _actor?.role != 'business_approver')
              SupportCard(
                child: Column(
                  children: [
                    const Icon(Icons.inbox_outlined, size: 38),
                    const SizedBox(height: 10),
                    Text(labels.noTickets),
                  ],
                ),
              )
            else
              ..._tickets.map(
                (ticket) => Padding(
                  padding: const EdgeInsets.only(bottom: 12),
                  child: _TicketTile(
                    ticket: ticket,
                    category: categoriesById[ticket.categoryId],
                    labels: labels,
                    onTap: () => context.go(
                      AppRoutes.supportTicket(
                        ticket.id,
                        individual: widget.individualSession,
                      ),
                    ),
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }

  Future<void> _decideEstimate(
    SupportPendingEstimate estimate,
    String decision,
    SupportLabels labels,
  ) async {
    final accepted = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: Text(decision == 'APPROVED' ? labels.approve : labels.reject),
        content: Text(
          labels.pt
              ? 'Confirmar decisão para o orçamento de ${estimate.currency} ${estimate.amount.toStringAsFixed(2)}?'
              : 'Confirm this decision for the ${estimate.currency} ${estimate.amount.toStringAsFixed(2)} estimate?',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: Text(labels.pt ? 'Cancelar' : 'Cancel'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(context, true),
            child: Text(
              decision == 'APPROVED' ? labels.approve : labels.reject,
            ),
          ),
        ],
      ),
    );
    if (accepted != true || !mounted) return;
    try {
      final baseApi = ref.read(supportApiProvider);
      final api = widget.individualSession
          ? baseApi.forIndividualSession()
          : baseApi.forErpSession();
      await api.decideEstimate(
        estimateId: estimate.estimateId,
        decision: decision,
      );
      await _load();
    } catch (error) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(supportErrorMessage(error, labels.noPermission)),
          ),
        );
      }
    }
  }

  Future<void> _inviteMember(SupportLabels labels) async {
    final accountId = _actor?.customerAccountId;
    if (accountId == null) return;
    final emailController = TextEditingController();
    final email = await showDialog<String>(
      context: context,
      builder: (context) => AlertDialog(
        title: Text(labels.inviteBusinessMember),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(labels.businessMemberInviteHelp),
            const SizedBox(height: 12),
            TextField(
              controller: emailController,
              keyboardType: TextInputType.emailAddress,
              decoration: InputDecoration(
                labelText: labels.businessMemberEmail,
              ),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: Text(labels.cancel),
          ),
          FilledButton(
            onPressed: () =>
                Navigator.pop(context, emailController.text.trim()),
            child: Text(labels.inviteBusinessMember),
          ),
        ],
      ),
    );
    emailController.dispose();
    if (email == null || !mounted) return;
    if (!email.contains('@')) {
      ScaffoldMessenger.of(
        context,
      ).showSnackBar(SnackBar(content: Text(labels.invalidEmail)));
      return;
    }
    try {
      await ref
          .read(supportApiProvider)
          .forErpSession()
          .inviteBusinessMember(accountId: accountId, email: email);
      if (!mounted) return;
      ScaffoldMessenger.of(
        context,
      ).showSnackBar(SnackBar(content: Text(labels.businessMemberInvited)));
    } catch (error) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(supportErrorMessage(error, labels.unknownError)),
        ),
      );
    }
  }
}

class _PendingEstimates extends StatelessWidget {
  const _PendingEstimates({
    required this.estimates,
    required this.labels,
    required this.onDecision,
  });

  final List<SupportPendingEstimate> estimates;
  final SupportLabels labels;
  final void Function(SupportPendingEstimate, String) onDecision;

  @override
  Widget build(BuildContext context) => SupportCard(
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Text(
          labels.pendingEstimates,
          style: Theme.of(context).textTheme.titleLarge,
        ),
        const SizedBox(height: 8),
        if (estimates.isEmpty)
          Text(labels.noPendingEstimates)
        else
          ...estimates.map(
            (estimate) => Padding(
              padding: const EdgeInsets.only(top: 12),
              child: _PendingEstimateTile(
                estimate: estimate,
                labels: labels,
                onDecision: onDecision,
              ),
            ),
          ),
      ],
    ),
  );
}

class _PendingEstimateTile extends StatelessWidget {
  const _PendingEstimateTile({
    required this.estimate,
    required this.labels,
    required this.onDecision,
  });

  final SupportPendingEstimate estimate;
  final SupportLabels labels;
  final void Function(SupportPendingEstimate, String) onDecision;

  @override
  Widget build(BuildContext context) => DecoratedBox(
    decoration: BoxDecoration(
      color: const Color(0xFFFAFBFC),
      border: Border.all(color: const Color(0xFFE4E7EC)),
      borderRadius: BorderRadius.circular(12),
    ),
    child: Padding(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(
            estimate.title,
            style: Theme.of(
              context,
            ).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w700),
          ),
          if (estimate.description.isNotEmpty) ...[
            const SizedBox(height: 4),
            Text(estimate.description),
          ],
          const SizedBox(height: 10),
          Wrap(
            spacing: 8,
            runSpacing: 6,
            children: [
              _Tag(
                '${estimate.currency} ${estimate.amount.toStringAsFixed(2)}',
              ),
              _Tag('v${estimate.version}'),
            ],
          ),
          const SizedBox(height: 8),
          Wrap(
            alignment: WrapAlignment.end,
            spacing: 8,
            runSpacing: 4,
            children: [
              TextButton.icon(
                onPressed: () => onDecision(estimate, 'REJECTED'),
                icon: const Icon(Icons.cancel_outlined),
                label: Text(labels.reject),
              ),
              FilledButton.tonalIcon(
                onPressed: () => onDecision(estimate, 'APPROVED'),
                icon: const Icon(Icons.check_circle_outline),
                label: Text(labels.approve),
              ),
            ],
          ),
        ],
      ),
    ),
  );
}

class _TicketTile extends StatelessWidget {
  const _TicketTile({
    required this.ticket,
    required this.category,
    required this.labels,
    required this.onTap,
  });

  final SupportTicket ticket;
  final String? category;
  final SupportLabels labels;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) => SupportCard(
    padding: EdgeInsets.zero,
    child: ListTile(
      contentPadding: const EdgeInsets.symmetric(horizontal: 20, vertical: 8),
      onTap: onTap,
      title: Text(
        ticket.title,
        style: const TextStyle(fontWeight: FontWeight.w700),
      ),
      subtitle: Padding(
        padding: const EdgeInsets.only(top: 8),
        child: Wrap(
          spacing: 8,
          runSpacing: 6,
          children: [
            _Tag(labels.statusLabel(ticket.status)),
            _Tag(labels.priorityLabel(ticket.priority)),
            if (category != null) _Tag(category!),
            Text(supportDate(ticket.createdAt)),
          ],
        ),
      ),
      trailing: const Icon(Icons.chevron_right),
    ),
  );
}

class _Tag extends StatelessWidget {
  const _Tag(this.label);

  final String label;

  @override
  Widget build(BuildContext context) => DecoratedBox(
    decoration: BoxDecoration(
      color: const Color(0xFFF2F4F7),
      borderRadius: BorderRadius.circular(20),
    ),
    child: Padding(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
      child: Text(label, style: Theme.of(context).textTheme.labelSmall),
    ),
  );
}
