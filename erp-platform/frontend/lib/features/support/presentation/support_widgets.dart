import 'package:flutter/material.dart';

import '../../../app/theme/app_colors.dart';
import '../../../core/errors/app_error.dart';
import '../../../shared/layouts/app_scaffold.dart';

class SupportScaffold extends StatelessWidget {
  const SupportScaffold({
    required this.title,
    required this.body,
    this.actions = const [],
    this.onBack,
    this.erpNavigation = false,
    super.key,
  });

  final String title;
  final Widget body;
  final List<Widget> actions;
  final VoidCallback? onBack;
  final bool erpNavigation;

  @override
  Widget build(BuildContext context) {
    if (erpNavigation) {
      return AppScaffold(
        headerTitle: title,
        actions: actions,
        onBack: onBack,
        body: body,
      );
    }

    return Scaffold(
      backgroundColor: AppColors.neutral50,
      appBar: AppBar(
        backgroundColor: Colors.white,
        surfaceTintColor: Colors.transparent,
        leading: onBack == null
            ? null
            : IconButton(
                tooltip: 'Back',
                onPressed: onBack,
                icon: const Icon(Icons.arrow_back),
              ),
        title: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Icon(Icons.support_agent, color: AppColors.brand),
            const SizedBox(width: 10),
            Flexible(
              child: Text(
                title,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: const TextStyle(fontWeight: FontWeight.w700),
              ),
            ),
          ],
        ),
        actions: actions,
      ),
      body: SafeArea(top: false, child: body),
    );
  }
}

class SupportContent extends StatelessWidget {
  const SupportContent({required this.child, super.key});

  final Widget child;

  @override
  Widget build(BuildContext context) => LayoutBuilder(
    builder: (context, constraints) {
      final horizontal = constraints.maxWidth < 600 ? 16.0 : 28.0;
      return SingleChildScrollView(
        child: Align(
          alignment: Alignment.topCenter,
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 1120),
            child: Padding(
              padding: EdgeInsets.fromLTRB(horizontal, 20, horizontal, 32),
              child: child,
            ),
          ),
        ),
      );
    },
  );
}

class SupportCard extends StatelessWidget {
  const SupportCard({
    required this.child,
    this.padding = const EdgeInsets.all(20),
    super.key,
  });

  final Widget child;
  final EdgeInsetsGeometry padding;

  @override
  Widget build(BuildContext context) => Card(
    elevation: 0,
    color: Colors.white,
    shape: RoundedRectangleBorder(
      borderRadius: BorderRadius.circular(14),
      side: const BorderSide(color: AppColors.neutral200),
    ),
    child: Padding(padding: padding, child: child),
  );
}

class SupportError extends StatelessWidget {
  const SupportError({required this.message, this.onRetry, super.key});

  final String message;
  final VoidCallback? onRetry;

  @override
  Widget build(BuildContext context) => SupportCard(
    child: Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Icon(Icons.error_outline, color: AppColors.error),
        const SizedBox(width: 12),
        Expanded(child: Text(message)),
        if (onRetry != null)
          TextButton(onPressed: onRetry, child: const Text('Retry')),
      ],
    ),
  );
}

Widget supportBusy() => const Center(
  child: Padding(
    padding: EdgeInsets.all(32),
    child: CircularProgressIndicator(),
  ),
);

String supportDate(DateTime? date) {
  if (date == null) return '—';
  final local = date.toLocal();
  final day = local.day.toString().padLeft(2, '0');
  final month = local.month.toString().padLeft(2, '0');
  final hour = local.hour.toString().padLeft(2, '0');
  final minute = local.minute.toString().padLeft(2, '0');
  return '$day/$month/${local.year} $hour:$minute';
}

String supportErrorMessage(Object error, String fallback) {
  if (error is AppError) return error.message;
  final text = error.toString();
  final marker = '): ';
  final index = text.indexOf(marker);
  return index >= 0 ? text.substring(index + marker.length) : fallback;
}
