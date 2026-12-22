import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:rigaud_tech_erp/core/localization/app_language.dart';
import 'package:rigaud_tech_erp/core/storage/secure_storage.dart';
import 'package:rigaud_tech_erp/features/support/data/support_api.dart';
import 'package:rigaud_tech_erp/features/support/domain/support_models.dart';
import 'package:rigaud_tech_erp/features/support/presentation/support_portal_screen.dart';

void main() {
  testWidgets(
    'business approver sees estimate decisions but no ticket action',
    (tester) async {
      tester.view.physicalSize = const Size(320, 900);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);

      final api = _PortalSupportApi(
        actor: _actor('business_approver', canApproveEstimates: true),
        estimates: const [
          SupportPendingEstimate(
            ticketId: 'ticket-id',
            title: 'Reparo do equipamento',
            status: 'AWAITING_ESTIMATE_APPROVAL',
            estimateId: 'estimate-id',
            version: 2,
            description: 'Substituição da peça.',
            amount: 74.5,
            currency: 'BRL',
          ),
        ],
      );
      await tester.pumpWidget(_portal(api));
      await tester.pumpAndSettle();

      expect(find.text('Orçamentos aguardando sua decisão'), findsNWidgets(2));
      expect(find.text('Aprovar'), findsOneWidget);
      expect(find.text('Rejeitar'), findsOneWidget);
      expect(find.text('Abrir chamado'), findsNothing);
      expect(find.text('Relatórios'), findsNothing);
      expect(find.text('Nenhum chamado encontrado.'), findsNothing);
      expect(find.text('BRL 74.50'), findsOneWidget);
      expect(tester.takeException(), isNull);
    },
  );

  testWidgets('business requester retains the ticket creation action', (
    tester,
  ) async {
    final api = _PortalSupportApi(actor: _actor('business_requester'));
    await tester.pumpWidget(_portal(api));
    await tester.pumpAndSettle();

    expect(find.text('Abrir chamado'), findsOneWidget);
    expect(find.text('Relatórios'), findsOneWidget);
    expect(find.text('Nenhum chamado encontrado.'), findsOneWidget);
  });
}

Widget _portal(_PortalSupportApi api) => ProviderScope(
  overrides: [
    supportApiProvider.overrideWithValue(api),
    appLanguageProvider.overrideWith(_PortugueseLanguageController.new),
  ],
  child: const MaterialApp(home: SupportPortalScreen(individualSession: true)),
);

SupportActor _actor(String role, {bool canApproveEstimates = false}) =>
    SupportActor(
      actorId: 'actor-id',
      actorKind: 'erp',
      role: role,
      isStaff: false,
      canViewAccount: false,
      canApproveEstimates: canApproveEstimates,
      accountHistoryGranted: false,
      customerAccountId: 'account-id',
    );

class _PortalSupportApi extends SupportApi {
  _PortalSupportApi({required this.actor, this.estimates = const []})
    : super(Dio(), SecureStorage(const FlutterSecureStorage()));

  final SupportActor actor;
  final List<SupportPendingEstimate> estimates;

  @override
  SupportApi forErpSession() => this;

  @override
  SupportApi forIndividualSession() => this;

  @override
  Future<SupportActor> getMe() async => actor;

  @override
  Future<List<SupportTicket>> listTickets({
    int page = 1,
    int pageSize = 50,
  }) async => const [];

  @override
  Future<List<SupportCategory>> listCategories() async => const [];

  @override
  Future<List<SupportPendingEstimate>> listPendingEstimates() async =>
      estimates;
}

class _PortugueseLanguageController extends AppLanguageController {
  @override
  AppLanguage build() => AppLanguage.portuguese;
}
