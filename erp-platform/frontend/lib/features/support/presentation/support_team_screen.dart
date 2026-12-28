import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../app/router/app_routes.dart';
import '../../../core/localization/app_language.dart';
import '../data/support_api.dart';
import '../domain/support_models.dart';
import 'support_labels.dart';
import 'support_widgets.dart';

class SupportTeamScreen extends ConsumerStatefulWidget {
  const SupportTeamScreen({super.key});

  @override
  ConsumerState<SupportTeamScreen> createState() => _SupportTeamScreenState();
}

class _SupportTeamScreenState extends ConsumerState<SupportTeamScreen> {
  bool _loading = true;
  Object? _error;
  List<SupportTicket> _queue = const [];
  List<SupportCategory> _categories = const [];
  List<SupportStaff> _staff = const [];
  String? _categoryFilter;
  String? _priorityFilter;
  String? _statusFilter;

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
      final api = ref.read(supportApiProvider).forErpSession();
      final actor = await api.getMe();
      if (actor.role == 'support_bootstrap') {
        if (mounted) context.go(AppRoutes.supportManagement);
        return;
      }
      final values = await Future.wait([api.getQueue(), api.listCategories()]);
      if (!mounted) return;
      setState(() {
        _queue = values[0] as List<SupportTicket>;
        _categories = values[1] as List<SupportCategory>;
      });
      try {
        final staff = await api.listStaff();
        if (mounted) setState(() => _staff = staff);
      } catch (_) {
        if (mounted) setState(() => _staff = const []);
      }
    } catch (error) {
      if (mounted) setState(() => _error = error);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final labels = SupportLabels(ref.watch(appLanguageProvider));
    final categoryById = {for (final item in _categories) item.id: item.name};
    final visibleQueue = _queue.where((ticket) {
      return (_categoryFilter == null ||
              ticket.categoryId == _categoryFilter) &&
          (_priorityFilter == null || ticket.priority == _priorityFilter) &&
          (_statusFilter == null || ticket.status == _statusFilter);
    }).toList();
    final unassigned = visibleQueue
        .where((ticket) => ticket.assignedToUserId == null)
        .length;
    return SupportScaffold(
      title: labels.teamWorkspace,
      erpNavigation: true,
      actions: [
        TextButton.icon(
          onPressed: () => context.go(AppRoutes.supportReports),
          icon: const Icon(Icons.bar_chart_outlined),
          label: Text(labels.reports),
        ),
        TextButton.icon(
          onPressed: () => context.go(AppRoutes.supportManagement),
          icon: const Icon(Icons.settings_outlined),
          label: Text(labels.teamManagement),
        ),
        IconButton(
          tooltip: labels.refresh,
          onPressed: _loading ? null : _load,
          icon: const Icon(Icons.refresh),
        ),
      ],
      body: SupportContent(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(
              labels.queue,
              style: Theme.of(
                context,
              ).textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.w700),
            ),
            const SizedBox(height: 16),
            Wrap(
              spacing: 12,
              runSpacing: 12,
              children: [
                _QueueMetric(
                  label: labels.tickets,
                  value: visibleQueue.length.toString(),
                  icon: Icons.confirmation_number_outlined,
                ),
                _QueueMetric(
                  label: labels.pt ? 'Sem responsável' : 'Unassigned',
                  value: unassigned.toString(),
                  icon: Icons.person_search_outlined,
                ),
                _QueueMetric(
                  label: labels.pt ? 'Urgentes' : 'Urgent',
                  value: visibleQueue
                      .where((ticket) => ticket.priority == 'URGENT')
                      .length
                      .toString(),
                  icon: Icons.priority_high,
                ),
              ],
            ),
            const SizedBox(height: 18),
            SupportCard(
              child: Wrap(
                spacing: 12,
                runSpacing: 12,
                children: [
                  SizedBox(
                    width: 220,
                    child: DropdownButtonFormField<String?>(
                      initialValue: _categoryFilter,
                      decoration: InputDecoration(
                        labelText: labels.categoryFilter,
                      ),
                      items: [
                        DropdownMenuItem<String?>(
                          value: null,
                          child: Text(labels.allCategories),
                        ),
                        ..._categories.map(
                          (category) => DropdownMenuItem<String?>(
                            value: category.id,
                            child: Text(category.name),
                          ),
                        ),
                      ],
                      onChanged: (value) =>
                          setState(() => _categoryFilter = value),
                    ),
                  ),
                  SizedBox(
                    width: 180,
                    child: DropdownButtonFormField<String?>(
                      initialValue: _priorityFilter,
                      decoration: InputDecoration(labelText: labels.priority),
                      items: [
                        DropdownMenuItem<String?>(
                          value: null,
                          child: Text(labels.allPriorities),
                        ),
                        ...['LOW', 'NORMAL', 'HIGH', 'URGENT'].map(
                          (priority) => DropdownMenuItem<String?>(
                            value: priority,
                            child: Text(labels.priorityLabel(priority)),
                          ),
                        ),
                      ],
                      onChanged: (value) =>
                          setState(() => _priorityFilter = value),
                    ),
                  ),
                  SizedBox(
                    width: 220,
                    child: DropdownButtonFormField<String?>(
                      initialValue: _statusFilter,
                      decoration: InputDecoration(labelText: labels.status),
                      items: [
                        DropdownMenuItem<String?>(
                          value: null,
                          child: Text(labels.allStatuses),
                        ),
                        ...const [
                          'NEW',
                          'IN_PROGRESS',
                          'WAITING_FOR_CUSTOMER',
                          'WAITING_FOR_PARTS',
                          'AWAITING_ESTIMATE_APPROVAL',
                        ].map(
                          (status) => DropdownMenuItem<String?>(
                            value: status,
                            child: Text(labels.statusLabel(status)),
                          ),
                        ),
                      ],
                      onChanged: (value) =>
                          setState(() => _statusFilter = value),
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 16),
            if (_loading)
              supportBusy()
            else if (_error != null)
              SupportError(
                message: supportErrorMessage(_error!, labels.noPermission),
                onRetry: _load,
              )
            else if (visibleQueue.isEmpty)
              SupportCard(
                child: Center(
                  child: Text(
                    _queue.isEmpty
                        ? labels.pt
                              ? 'A fila está vazia no momento.'
                              : 'The queue is currently empty.'
                        : labels.pt
                        ? 'Nenhum chamado corresponde aos filtros.'
                        : 'No tickets match these filters.',
                  ),
                ),
              )
            else
              ...visibleQueue.map(
                (ticket) => Padding(
                  padding: const EdgeInsets.only(bottom: 12),
                  child: _QueueTicketCard(
                    ticket: ticket,
                    category: categoryById[ticket.categoryId],
                    labels: labels,
                    onClaim: ticket.assignedToUserId == null
                        ? () => _claim(ticket, labels)
                        : null,
                    assignee: _staff
                        .where(
                          (member) => member.userId == ticket.assignedToUserId,
                        )
                        .firstOrNull
                        ?.email,
                    onAssign: () => _assign(ticket, labels),
                    onOpen: () => context.go(
                      AppRoutes.supportTicket(ticket.id, staff: true),
                    ),
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }

  Future<void> _claim(SupportTicket ticket, SupportLabels labels) async {
    try {
      await ref.read(supportApiProvider).forErpSession().claimTicket(ticket.id);
      if (!mounted) return;
      context.go(AppRoutes.supportTicket(ticket.id, staff: true));
    } catch (error) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(supportErrorMessage(error, labels.noPermission)),
          ),
        );
        _load();
      }
    }
  }

  Future<void> _assign(SupportTicket ticket, SupportLabels labels) async {
    var selectedAgentId = ticket.assignedToUserId;
    final currentAssigneeMissing =
        ticket.assignedToUserId != null &&
        !_staff.any((member) => member.userId == ticket.assignedToUserId);
    final agentId = await showDialog<String?>(
      context: context,
      builder: (context) => AlertDialog(
        title: Text(labels.reassign),
        content: SizedBox(
          width: 420,
          child: _staff.isEmpty
              ? Text(labels.staffDirectoryUnavailable)
              : StatefulBuilder(
                  builder: (context, setDialogState) =>
                      DropdownButtonFormField<String?>(
                        initialValue: selectedAgentId,
                        decoration: InputDecoration(labelText: labels.assignee),
                        items: [
                          DropdownMenuItem<String?>(
                            value: null,
                            child: Text(labels.unassigned),
                          ),
                          if (currentAssigneeMissing)
                            DropdownMenuItem<String?>(
                              value: ticket.assignedToUserId,
                              child: Text(
                                '${labels.assigned} · ${ticket.assignedToUserId}',
                              ),
                            ),
                          ..._staff
                              .where((member) => member.isActive)
                              .map(
                                (member) => DropdownMenuItem<String?>(
                                  value: member.userId,
                                  child: Text(
                                    '${member.email} · ${member.role}',
                                  ),
                                ),
                              ),
                        ],
                        onChanged: (value) =>
                            setDialogState(() => selectedAgentId = value),
                      ),
                ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: Text(labels.pt ? 'Cancelar' : 'Cancel'),
          ),
          FilledButton(
            onPressed: _staff.isEmpty
                ? null
                : () => Navigator.pop(context, selectedAgentId ?? ''),
            child: Text(labels.reassign),
          ),
        ],
      ),
    );
    if (agentId == null) return;
    try {
      await ref
          .read(supportApiProvider)
          .forErpSession()
          .assignTicket(
            ticketId: ticket.id,
            erpUserId: agentId.isEmpty ? null : agentId,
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
}

class _QueueMetric extends StatelessWidget {
  const _QueueMetric({
    required this.label,
    required this.value,
    required this.icon,
  });

  final String label;
  final String value;
  final IconData icon;

  @override
  Widget build(BuildContext context) => SizedBox(
    width: 210,
    child: SupportCard(
      padding: const EdgeInsets.all(16),
      child: Row(
        children: [
          Icon(icon, color: const Color(0xFF155EEF)),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(value, style: Theme.of(context).textTheme.titleLarge),
                Text(label, overflow: TextOverflow.ellipsis),
              ],
            ),
          ),
        ],
      ),
    ),
  );
}

class _QueueTicketCard extends StatelessWidget {
  const _QueueTicketCard({
    required this.ticket,
    required this.category,
    required this.labels,
    required this.onClaim,
    required this.onAssign,
    required this.onOpen,
    required this.assignee,
  });

  final SupportTicket ticket;
  final String? category;
  final SupportLabels labels;
  final VoidCallback? onClaim;
  final VoidCallback onAssign;
  final VoidCallback onOpen;
  final String? assignee;

  @override
  Widget build(BuildContext context) => SupportCard(
    padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 14),
    child: LayoutBuilder(
      builder: (context, constraints) {
        final compact = constraints.maxWidth < 640;
        final content = Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              ticket.title,
              style: const TextStyle(fontWeight: FontWeight.w700),
            ),
            const SizedBox(height: 8),
            Wrap(
              spacing: 8,
              runSpacing: 6,
              children: [
                Text(labels.priorityLabel(ticket.priority)),
                Text('· ${labels.statusLabel(ticket.status)}'),
                if (category != null) Text('· $category'),
                Text('· ${supportDate(ticket.firstResponseDueAt)}'),
              ],
            ),
            const SizedBox(height: 6),
            Text(
              '${labels.pt ? 'Conta' : 'Account'} ${ticket.customerAccountId.substring(0, ticket.customerAccountId.length < 8 ? ticket.customerAccountId.length : 8)}${assignee == null ? '' : ' · ${labels.assigned}: $assignee'}',
              style: Theme.of(context).textTheme.bodySmall,
            ),
          ],
        );
        final actions = Wrap(
          spacing: 8,
          children: [
            if (onClaim != null)
              FilledButton.tonal(onPressed: onClaim, child: Text(labels.claim)),
            OutlinedButton(
              onPressed: onOpen,
              child: Text(labels.pt ? 'Abrir' : 'Open'),
            ),
            IconButton(
              tooltip: labels.reassign,
              onPressed: onAssign,
              icon: const Icon(Icons.person_add_alt_1_outlined),
            ),
          ],
        );
        return compact
            ? Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [content, const SizedBox(height: 12), actions],
              )
            : Row(
                children: [
                  Expanded(child: content),
                  const SizedBox(width: 16),
                  actions,
                ],
              );
      },
    ),
  );
}
