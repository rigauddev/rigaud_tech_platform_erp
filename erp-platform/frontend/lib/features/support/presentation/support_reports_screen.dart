import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../app/router/app_routes.dart';
import '../../../core/localization/app_language.dart';
import '../data/support_api.dart';
import '../domain/support_models.dart';
import 'support_labels.dart';
import 'support_widgets.dart';

class SupportReportsScreen extends ConsumerStatefulWidget {
  const SupportReportsScreen({
    this.customerView = false,
    this.individualSession = false,
    super.key,
  });

  final bool customerView;
  final bool individualSession;

  @override
  ConsumerState<SupportReportsScreen> createState() =>
      _SupportReportsScreenState();
}

class _SupportReportsScreenState extends ConsumerState<SupportReportsScreen> {
  bool _loading = true;
  Object? _error;
  SupportJson? _report;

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
      final api = ref.read(supportApiProvider);
      final scopedApi = widget.individualSession
          ? api.forIndividualSession()
          : api.forErpSession();
      final data = await scopedApi.getReports();
      if (mounted) setState(() => _report = data);
    } catch (error) {
      if (mounted) setState(() => _error = error);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final labels = SupportLabels(ref.watch(appLanguageProvider));
    final data = _report;
    return SupportScaffold(
      title: labels.reports,
      erpNavigation: !widget.individualSession,
      onBack: () {
        context.go(
          widget.customerView
              ? widget.individualSession
                    ? AppRoutes.supportIndividualPortal
                    : AppRoutes.supportPortal
              : AppRoutes.supportTeam,
        );
      },
      actions: [
        IconButton(
          tooltip: labels.refresh,
          onPressed: _loading ? null : _load,
          icon: const Icon(Icons.refresh),
        ),
      ],
      body: SupportContent(
        child: _loading
            ? supportBusy()
            : _error != null
            ? SupportError(
                message: supportErrorMessage(_error!, labels.noPermission),
                onRetry: _load,
              )
            : data == null
            ? SupportCard(child: Text(labels.noTickets))
            : Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text(
                    labels.reports,
                    style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                  const SizedBox(height: 16),
                  Wrap(
                    spacing: 12,
                    runSpacing: 12,
                    children: [
                      _MetricCard(
                        label: labels.totalTickets,
                        value: '${data['total_tickets'] ?? 0}',
                      ),
                      _MetricCard(
                        label: labels.responseTime,
                        value: _minutes(
                          data['average_first_response_business_minutes'],
                        ),
                      ),
                      _MetricCard(
                        label: labels.resolutionTime,
                        value: _minutes(
                          data['average_resolution_business_minutes'],
                        ),
                      ),
                      _MetricCard(
                        label: labels.openAge,
                        value: _minutes(
                          data['average_open_age_business_minutes'],
                        ),
                      ),
                      _MetricCard(
                        label: labels.targetMet,
                        value: '${data['first_response_target_met'] ?? 0}',
                      ),
                      _MetricCard(
                        label: labels.targetBreached,
                        value: '${data['first_response_target_breached'] ?? 0}',
                      ),
                    ],
                  ),
                  const SizedBox(height: 14),
                  _BreakdownCard(
                    title: labels.statusBreakdown,
                    data: _asMap(data['by_status']),
                    displayName: labels.statusLabel,
                  ),
                  const SizedBox(height: 12),
                  _BreakdownCard(
                    title: labels.priorityBreakdown,
                    data: _asMap(data['by_priority']),
                    displayName: labels.priorityLabel,
                  ),
                  const SizedBox(height: 12),
                  _BreakdownCard(
                    title: labels.categoryBreakdown,
                    data: _asMap(data['by_category']),
                    displayName: (value) => value,
                  ),
                  const SizedBox(height: 12),
                  _BreakdownCard(
                    title: labels.estimateDecisions,
                    data: _asMap(data['estimate_decisions']),
                    displayName: (value) => value,
                  ),
                ],
              ),
      ),
    );
  }

  String _minutes(Object? value) {
    if (value is num) return value.toStringAsFixed(0);
    return '—';
  }

  Map<String, dynamic> _asMap(Object? value) {
    if (value is Map<String, dynamic>) return value;
    if (value is Map) return value.cast<String, dynamic>();
    return const {};
  }
}

class _MetricCard extends StatelessWidget {
  const _MetricCard({required this.label, required this.value});

  final String label;
  final String value;

  @override
  Widget build(BuildContext context) => SizedBox(
    width: 200,
    child: SupportCard(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(value, style: Theme.of(context).textTheme.headlineSmall),
          const SizedBox(height: 4),
          Text(label),
        ],
      ),
    ),
  );
}

class _BreakdownCard extends StatelessWidget {
  const _BreakdownCard({
    required this.title,
    required this.data,
    required this.displayName,
  });

  final String title;
  final Map<String, dynamic> data;
  final String Function(String) displayName;

  @override
  Widget build(BuildContext context) => SupportCard(
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(title, style: Theme.of(context).textTheme.titleMedium),
        const Divider(height: 24),
        if (data.isEmpty)
          const Text('—')
        else
          ...data.entries.map(
            (entry) => Padding(
              padding: const EdgeInsets.only(bottom: 8),
              child: Row(
                children: [
                  Expanded(child: Text(displayName(entry.key))),
                  Text(
                    '${entry.value}',
                    style: const TextStyle(fontWeight: FontWeight.w700),
                  ),
                ],
              ),
            ),
          ),
      ],
    ),
  );
}
