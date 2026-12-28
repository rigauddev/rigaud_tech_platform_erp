import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../app/router/app_routes.dart';
import '../../../core/localization/app_language.dart';
import '../data/support_api.dart';
import 'support_labels.dart';
import 'support_widgets.dart';

class SupportRegistrationScreen extends ConsumerStatefulWidget {
  const SupportRegistrationScreen({this.initialCategoryId, super.key});

  final String? initialCategoryId;

  @override
  ConsumerState<SupportRegistrationScreen> createState() =>
      _SupportRegistrationScreenState();
}

class _SupportRegistrationScreenState
    extends ConsumerState<SupportRegistrationScreen> {
  final _formKey = GlobalKey<FormState>();
  final _name = TextEditingController();
  final _email = TextEditingController();
  final _password = TextEditingController();
  final _passwordConfirmation = TextEditingController();
  final _code = TextEditingController();
  bool _verificationStep = false;
  bool _submitting = false;
  String? _message;
  String? _error;

  @override
  void dispose() {
    _name.dispose();
    _email.dispose();
    _password.dispose();
    _passwordConfirmation.dispose();
    _code.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final labels = SupportLabels(ref.watch(appLanguageProvider));
    return SupportScaffold(
      title: _verificationStep ? labels.verifyEmailTitle : labels.registerTitle,
      onBack: () => context.go(AppRoutes.supportServices),
      body: Center(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(20),
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 520),
            child: SupportCard(
              padding: const EdgeInsets.all(28),
              child: Form(
                key: _formKey,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Text(
                      _verificationStep
                          ? labels.verifyEmailTitle
                          : labels.registerTitle,
                      style: Theme.of(context).textTheme.headlineSmall
                          ?.copyWith(fontWeight: FontWeight.w700),
                    ),
                    const SizedBox(height: 8),
                    Text(
                      _verificationStep
                          ? labels.verifyEmailDescription
                          : labels.serviceCatalogDescription,
                    ),
                    if (!_verificationStep) ...[
                      const SizedBox(height: 20),
                      TextFormField(
                        controller: _name,
                        maxLength: 160,
                        decoration: InputDecoration(
                          labelText: labels.displayName,
                        ),
                        validator: (value) => _required(value, labels),
                      ),
                      const SizedBox(height: 12),
                      TextFormField(
                        controller: _email,
                        keyboardType: TextInputType.emailAddress,
                        autofillHints: const [AutofillHints.email],
                        decoration: InputDecoration(labelText: labels.email),
                        validator: (value) =>
                            value == null ||
                                !value.contains('@') ||
                                value.trim().length < 3
                            ? labels.invalidEmail
                            : null,
                      ),
                      const SizedBox(height: 12),
                      TextFormField(
                        controller: _password,
                        obscureText: true,
                        maxLength: 72,
                        autofillHints: const [AutofillHints.newPassword],
                        decoration: InputDecoration(labelText: labels.password),
                        validator: (value) =>
                            value == null ||
                                value.length < 8 ||
                                value.length > 72 ||
                                !RegExp(r'[A-Za-z]').hasMatch(value) ||
                                !RegExp(r'[0-9]').hasMatch(value)
                            ? labels.passwordRequirement
                            : null,
                      ),
                      const SizedBox(height: 12),
                      TextFormField(
                        controller: _passwordConfirmation,
                        obscureText: true,
                        decoration: InputDecoration(
                          labelText: labels.confirmPassword,
                        ),
                        validator: (value) => value != _password.text
                            ? labels.passwordMismatch
                            : null,
                      ),
                    ] else ...[
                      const SizedBox(height: 20),
                      TextFormField(
                        controller: _code,
                        keyboardType: TextInputType.number,
                        maxLength: 6,
                        decoration: InputDecoration(
                          labelText: labels.verificationCode,
                        ),
                        validator: (value) =>
                            value == null ||
                                !RegExp(r'^\d{6}$').hasMatch(value.trim())
                            ? labels.verificationCodeLength
                            : null,
                      ),
                    ],
                    if (_message != null) ...[
                      const SizedBox(height: 8),
                      Text(_message!),
                    ],
                    if (_error != null) ...[
                      const SizedBox(height: 8),
                      Text(
                        _error!,
                        style: TextStyle(
                          color: Theme.of(context).colorScheme.error,
                        ),
                      ),
                    ],
                    const SizedBox(height: 16),
                    FilledButton(
                      onPressed: _submitting
                          ? null
                          : () => _verificationStep
                                ? _verify(labels)
                                : _register(labels),
                      child: _submitting
                          ? const SizedBox.square(
                              dimension: 18,
                              child: CircularProgressIndicator(strokeWidth: 2),
                            )
                          : Text(
                              _verificationStep
                                  ? labels.confirmEmail
                                  : labels.sendVerificationCode,
                            ),
                    ),
                    if (_verificationStep)
                      TextButton(
                        onPressed: _submitting ? null : () => _resend(labels),
                        child: Text(labels.resendCode),
                      ),
                    TextButton(
                      onPressed: () => context.go(
                        AppRoutes.supportLoginDestination(
                          categoryId: widget.initialCategoryId,
                        ),
                      ),
                      child: Text(labels.alreadyHaveAccount),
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

  Future<void> _register(SupportLabels labels) async {
    if (!_formKey.currentState!.validate()) return;
    setState(() {
      _submitting = true;
      _error = null;
      _message = null;
    });
    try {
      await ref
          .read(supportApiProvider)
          .registerIndividual(
            email: _email.text.trim(),
            displayName: _name.text.trim(),
            password: _password.text,
          );
      if (mounted) {
        setState(() {
          _verificationStep = true;
          _message = labels.checkEmail;
        });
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

  Future<void> _verify(SupportLabels labels) async {
    if (!_formKey.currentState!.validate()) return;
    setState(() {
      _submitting = true;
      _error = null;
      _message = null;
    });
    try {
      await ref
          .read(supportApiProvider)
          .verifyIndividualEmail(
            email: _email.text.trim(),
            code: _code.text.trim(),
          );
      if (mounted) {
        context.go(
          AppRoutes.supportLoginDestination(
            categoryId: widget.initialCategoryId,
            email: _email.text.trim(),
            verified: true,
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

  Future<void> _resend(SupportLabels labels) async {
    setState(() {
      _submitting = true;
      _error = null;
      _message = null;
    });
    try {
      await ref
          .read(supportApiProvider)
          .registerIndividual(
            email: _email.text.trim(),
            displayName: _name.text.trim(),
            password: _password.text,
          );
      if (mounted) setState(() => _message = labels.checkEmail);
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

  String? _required(String? value, SupportLabels labels) =>
      value == null || value.trim().isEmpty ? labels.required : null;
}
