import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:rigaud_tech_erp/core/localization/app_language.dart';
import 'package:rigaud_tech_erp/core/localization/app_strings.dart';
import 'package:rigaud_tech_erp/features/auth/domain/auth_state.dart';
import 'package:rigaud_tech_erp/features/auth/presentation/auth_controller.dart';
import 'package:rigaud_tech_erp/shared/layouts/app_scaffold.dart';

void main() {
  testWidgets('keeps menu and back navigation available on narrow screens', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(800, 900);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    final router = GoRouter(
      initialLocation: '/support/management',
      routes: [
        GoRoute(
          path: '/support/management',
          builder: (context, state) => AppScaffold(
            headerTitle: 'Gestão do suporte',
            onBack: () => context.go('/support/team'),
            body: const Text('Gestão'),
          ),
        ),
        GoRoute(
          path: '/support/team',
          builder: (context, state) => const AppScaffold(
            headerTitle: 'Fila de atendimento',
            body: Text('Equipe'),
          ),
        ),
      ],
    );
    addTearDown(router.dispose);

    await tester.pumpWidget(
      ProviderScope(
        overrides: [
          authControllerProvider.overrideWith(
            _UnauthenticatedAuthController.new,
          ),
          appStringsProvider.overrideWithValue(
            const AppStrings(AppLanguage.portuguese),
          ),
        ],
        child: MaterialApp.router(routerConfig: router),
      ),
    );
    await tester.pumpAndSettle();

    expect(find.byTooltip('Voltar'), findsOneWidget);
    expect(find.byTooltip('Cardápio'), findsOneWidget);

    await tester.tap(find.byTooltip('Voltar'));
    await tester.pumpAndSettle();
    expect(find.text('Equipe'), findsOneWidget);

    router.go('/support/management');
    await tester.pumpAndSettle();
    await tester.tap(find.byTooltip('Cardápio'));
    await tester.pumpAndSettle();
    expect(find.text('Suporte técnico'), findsOneWidget);

    await tester.tap(find.text('Suporte técnico'));
    await tester.pumpAndSettle();
    expect(find.text('Equipe'), findsOneWidget);
  });
}

class _UnauthenticatedAuthController extends AuthController {
  @override
  Future<AuthState> build() async => const AuthState.unauthenticated();
}
