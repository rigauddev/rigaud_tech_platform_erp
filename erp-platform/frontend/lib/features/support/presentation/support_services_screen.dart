import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../app/router/app_routes.dart';
import '../../../core/localization/app_language.dart';
import '../data/support_api.dart';
import '../domain/support_models.dart';
import 'support_labels.dart';
import 'support_widgets.dart';

class SupportServicesScreen extends ConsumerStatefulWidget {
  const SupportServicesScreen({super.key});

  @override
  ConsumerState<SupportServicesScreen> createState() =>
      _SupportServicesScreenState();
}

class _SupportServicesScreenState extends ConsumerState<SupportServicesScreen> {
  List<SupportCategory> _services = const [];
  Object? _error;
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _loadServices();
  }

  Future<void> _loadServices() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      _services = await ref.read(supportApiProvider).listPublicServices();
    } catch (error) {
      _error = error;
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final labels = SupportLabels(ref.watch(appLanguageProvider));
    return SupportScaffold(
      title: labels.serviceCatalogTitle,
      onBack: () => context.go(AppRoutes.supportLogin),
      body: SupportContent(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(
              labels.serviceCatalogTitle,
              style: Theme.of(
                context,
              ).textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.w700),
            ),
            const SizedBox(height: 8),
            Text(labels.serviceCatalogDescription),
            const SizedBox(height: 16),
            if (_loading)
              supportBusy()
            else if (_error != null)
              SupportError(
                message: supportErrorMessage(_error!, labels.unknownError),
                onRetry: _loadServices,
              )
            else if (_services.isEmpty)
              SupportCard(child: Text(labels.noCategories))
            else
              ..._services.map((service) {
                return Padding(
                  padding: const EdgeInsets.only(bottom: 12),
                  child: SupportCard(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            CircleAvatar(
                              child: Icon(_serviceIcon(service.code)),
                            ),
                            const SizedBox(width: 14),
                            Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    service.name,
                                    style: Theme.of(context)
                                        .textTheme
                                        .titleMedium
                                        ?.copyWith(fontWeight: FontWeight.w700),
                                  ),
                                  const SizedBox(height: 6),
                                  Text(
                                    service.description ?? '',
                                    style: Theme.of(context).textTheme.bodyMedium,
                                  ),
                                ],
                              ),
                            ),
                          ],
                        ),
                        const SizedBox(height: 16),
                        FilledButton.icon(
                          onPressed: () => context.go(
                            AppRoutes.supportRegisterDestination(
                              categoryId: service.id,
                            ),
                          ),
                          icon: const Icon(Icons.arrow_forward),
                          label: Text(labels.requestService),
                        ),
                        TextButton(
                          onPressed: () => context.go(
                            AppRoutes.supportLoginDestination(
                              categoryId: service.id,
                            ),
                          ),
                          child: Text(labels.alreadyHaveAccount),
                        ),
                      ],
                    ),
                  ),
                );
              }),
            const SizedBox(height: 8),
            SupportCard(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(labels.businessLoginNotice),
                  TextButton(
                    onPressed: () => context.go(AppRoutes.login),
                    child: Text(labels.erpLogin),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 12),
            Text(
              labels.ticketEstimateInfo,
              style: Theme.of(context).textTheme.bodySmall,
            ),
          ],
        ),
      ),
    );
  }

  IconData _serviceIcon(String code) => switch (code.toUpperCase()) {
    'EQUIPMENT' => Icons.computer_outlined,
    _ => Icons.support_agent,
  };
}
