import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../app/router/app_routes.dart';
import '../../../core/localization/app_language.dart';
import '../data/support_api.dart';
import 'support_labels.dart';
import 'support_widgets.dart';

class SupportLoginScreen extends ConsumerStatefulWidget {
  const SupportLoginScreen({
    this.initialCategoryId,
    this.initialEmail,
    this.emailVerified = false,
    super.key,
  });

  final String? initialCategoryId;
  final String? initialEmail;
  final bool emailVerified;

  @override
  ConsumerState<SupportLoginScreen> createState() => _SupportLoginScreenState();
}

class _SupportLoginScreenState extends ConsumerState<SupportLoginScreen> {
  final _formKey = GlobalKey<FormState>();
  final _email = TextEditingController();
  final _password = TextEditingController();
  bool _submitting = false;
  String? _error;

  @override
  void initState() {
    super.initState();
    _email.text = widget.initialEmail ?? '';
  }

  @override
  void dispose() {
    _email.dispose();
    _password.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final labels = SupportLabels(ref.watch(appLanguageProvider));
    return SupportScaffold(
      title: labels.loginTitle,
      body: Center(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(20),
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 480),
            child: SupportCard(
              padding: const EdgeInsets.all(28),
              child: Form(
                key: _formKey,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    const CircleAvatar(
                      radius: 30,
                      child: Icon(Icons.support_agent, size: 32),
                    ),
                    const SizedBox(height: 18),
                    Text(
                      labels.loginTitle,
                      textAlign: TextAlign.center,
                      style: Theme.of(context).textTheme.headlineSmall
                          ?.copyWith(fontWeight: FontWeight.w700),
                    ),
                    const SizedBox(height: 8),
                    Text(labels.loginDescription, textAlign: TextAlign.center),
                    if (widget.emailVerified) ...[
                      const SizedBox(height: 12),
                      Text(labels.emailVerified, textAlign: TextAlign.center),
                    ],
                    const SizedBox(height: 24),
                    TextFormField(
                      controller: _email,
                      keyboardType: TextInputType.emailAddress,
                      autofillHints: const [AutofillHints.username],
                      decoration: InputDecoration(
                        labelText: labels.pt ? 'Email' : 'Email',
                        prefixIcon: const Icon(Icons.email_outlined),
                      ),
                      validator: (value) =>
                          value == null || !value.contains('@')
                          ? (labels.pt
                                ? 'Informe um email válido.'
                                : 'Enter a valid email.')
                          : null,
                    ),
                    const SizedBox(height: 14),
                    TextFormField(
                      controller: _password,
                      obscureText: true,
                      autofillHints: const [AutofillHints.password],
                      decoration: InputDecoration(
                        labelText: labels.pt ? 'Senha' : 'Password',
                        prefixIcon: const Icon(Icons.lock_outline),
                      ),
                      validator: (value) => value == null || value.isEmpty
                          ? (labels.pt
                                ? 'Informe sua senha.'
                                : 'Enter your password.')
                          : null,
                      onFieldSubmitted: (_) => _submit(labels),
                    ),
                    if (_error != null) ...[
                      const SizedBox(height: 14),
                      Text(
                        _error!,
                        style: TextStyle(
                          color: Theme.of(context).colorScheme.error,
                        ),
                      ),
                    ],
                    const SizedBox(height: 20),
                    FilledButton.icon(
                      onPressed: _submitting ? null : () => _submit(labels),
                      icon: _submitting
                          ? const SizedBox.square(
                              dimension: 18,
                              child: CircularProgressIndicator(strokeWidth: 2),
                            )
                          : const Icon(Icons.login),
                      label: Text(labels.pt ? 'Entrar no suporte' : 'Sign in'),
                    ),
                    const SizedBox(height: 12),
                    Text(
                      labels.businessLoginNotice,
                      textAlign: TextAlign.center,
                      style: Theme.of(context).textTheme.bodySmall,
                    ),
                    TextButton(
                      onPressed: () => context.go(AppRoutes.supportServices),
                      child: Text(labels.services),
                    ),
                    TextButton(
                      onPressed: () => context.go(
                        widget.initialCategoryId == null
                            ? AppRoutes.supportRegisterDestination()
                            : AppRoutes.supportRegisterDestination(
                                categoryId: widget.initialCategoryId,
                              ),
                      ),
                      child: Text(labels.createIndividualAccount),
                    ),
                    TextButton(
                      onPressed: () => context.go(AppRoutes.login),
                      child: Text(
                        labels.pt ? 'Ir para o login ERP' : 'Go to ERP sign in',
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }

  Future<void> _submit(SupportLabels labels) async {
    if (!_formKey.currentState!.validate()) return;
    setState(() {
      _submitting = true;
      _error = null;
    });
    try {
      await ref
          .read(supportApiProvider)
          .loginIndividual(email: _email.text.trim(), password: _password.text);
      if (mounted) {
        context.go(
          widget.initialCategoryId == null
              ? AppRoutes.supportIndividualPortal
              : AppRoutes.supportCreateTicket(
                  individual: true,
                  categoryId: widget.initialCategoryId,
                ),
        );
      }
    } catch (error) {
      if (mounted) {
        setState(
          () => _error = supportErrorMessage(error, labels.unknownError),
        );
      }
    } finally {
      if (mounted) setState(() => _submitting = false);
    }
  }
}
