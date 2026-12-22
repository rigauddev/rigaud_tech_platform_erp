import 'dart:convert';
import 'dart:typed_data';

import 'package:dio/dio.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:rigaud_tech_erp/app/router/route_guard.dart';
import 'package:rigaud_tech_erp/core/api/api_error.dart';
import 'package:rigaud_tech_erp/core/storage/secure_storage.dart';
import 'package:rigaud_tech_erp/features/support/data/support_api.dart';
import 'package:rigaud_tech_erp/features/support/domain/support_models.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test(
    'support login keeps the ERP token and sends support token only to support APIs',
    () async {
      final storage = SecureStorage(const FlutterSecureStorage());
      await storage.writeTokens(
        accessToken: 'erp-access-token',
        refreshToken: 'erp-refresh-token',
      );
      final adapter = _SupportAdapter((request, _) {
        if (request.path.endsWith('/login')) {
          expect(request.headers['Authorization'], isNull);
          return _jsonResponse({
            'success': true,
            'code': 'API_SUCCESS',
            'message': 'ok',
            'data': {
              'access_token': _supportToken(),
              'token_type': 'bearer',
              'expires_in': 900,
            },
          });
        }
        expect(request.path, '/api/v1/support/categories');
        expect(request.headers['Authorization'], 'Bearer ${_supportToken()}');
        return _jsonResponse({
          'success': true,
          'code': 'API_SUCCESS',
          'message': 'ok',
          'data': [],
        });
      });
      final api = SupportApi(
        Dio(BaseOptions(baseUrl: 'https://api.example'))
          ..httpClientAdapter = adapter,
        storage,
      );

      await api.loginIndividual(
        email: 'person@example.com',
        password: 'secret',
      );
      expect(await storage.readAccessToken(), 'erp-access-token');
      expect(await storage.readRefreshToken(), 'erp-refresh-token');
      expect(await storage.readSupportAccessToken(), _supportToken());
      expect(await api.hasIndividualSession(), isTrue);
      expect(await api.forIndividualSession().listCategories(), isEmpty);

      final erpGuard = RouteGuard(
        enabled: true,
        isAuthenticated: false,
        isSuperuser: false,
      );
      expect(erpGuard.redirect('/dashboard'), '/login');
      expect(erpGuard.redirect('/support/login'), isNull);
      expect(erpGuard.redirect('/support/services'), isNull);
      expect(erpGuard.redirect('/support/register'), isNull);
      expect(erpGuard.redirect('/support/portal'), isNull);
      expect(erpGuard.redirect('/support/team'), '/login');

      await api.logoutIndividual();
      expect(await storage.readSupportAccessToken(), isNull);
      expect(await storage.readAccessToken(), 'erp-access-token');
      expect(await storage.readRefreshToken(), 'erp-refresh-token');
    },
  );

  test('registration and public service catalog do not require a session', () async {
    final storage = SecureStorage(const FlutterSecureStorage());
    final requests = <String>[];
    final adapter = _SupportAdapter((request, _) {
      requests.add('${request.method} ${request.path}');
      expect(request.headers['Authorization'], isNull);
      final data = switch (request.path) {
        '/api/v1/support/services' => [
          {
            'id': 'equipment-id',
            'created_at': '2026-12-01T00:00:00Z',
            'code': 'EQUIPMENT',
            'name': 'Equipamentos',
            'description': 'Diagnóstico e reparo.',
            'is_active': true,
          },
        ],
        _ => {'accepted': true, 'message': 'ok'},
      };
      return _jsonResponse({
        'success': true,
        'code': 'API_SUCCESS',
        'message': 'ok',
        'data': data,
      });
    });
    final api = SupportApi(
      Dio(BaseOptions(baseUrl: 'https://api.example'))
        ..httpClientAdapter = adapter,
      storage,
    );

    await api.registerIndividual(
      email: 'person@example.com',
      displayName: 'Person',
      password: 'strong-password',
    );
    await api.verifyIndividualEmail(email: 'person@example.com', code: '123456');
    final services = await api.listPublicServices();

    expect(services.single.description, 'Diagnóstico e reparo.');
    expect(
      requests,
      contains('POST /api/v1/support/auth/individual/register'),
    );
    expect(
      requests,
      contains('POST /api/v1/support/auth/individual/verify-email'),
    );
    expect(requests, contains('GET /api/v1/support/services'));
  });

  test('company invitation grants access through the existing ERP identity', () async {
    final storage = SecureStorage(const FlutterSecureStorage());
    await storage.writeAccessToken('erp-access-token');
    final adapter = _SupportAdapter((request, _) {
      expect(request.method, 'POST');
      expect(
        request.path,
        '/api/v1/support/accounts/account-id/members/invite',
      );
      expect(request.headers['Authorization'], 'Bearer erp-access-token');
      return _jsonResponse({
        'success': true,
        'code': 'API_SUCCESS',
        'message': 'ok',
        'data': {
          'id': 'membership-id',
          'created_at': '2026-12-01T00:00:00Z',
          'customer_account_id': 'account-id',
          'erp_user_id': 'user-id',
          'erp_tenant_id': 'company-id',
          'role': 'business_requester',
          'can_view_account_history': false,
          'is_active': true,
          'email': 'coworker@example.com',
          'display_name': 'Coworker',
        },
      });
    });
    final api = SupportApi(
      Dio(BaseOptions(baseUrl: 'https://api.example'))
        ..httpClientAdapter = adapter,
      storage,
    );

    final member = await api.inviteBusinessMember(
      accountId: 'account-id',
      email: 'coworker@example.com',
    );

    expect(member.role, 'business_requester');
    expect(member.email, 'coworker@example.com');
  });

  test('staff support requests explicitly use the ERP session', () async {
    final storage = SecureStorage(const FlutterSecureStorage());
    await storage.writeTokens(
      accessToken: 'erp-access-token',
      refreshToken: 'erp-refresh-token',
    );
    await storage.writeSupportAccessToken(_supportToken());
    final adapter = _SupportAdapter((request, _) {
      expect(request.headers['Authorization'], 'Bearer erp-access-token');
      return _jsonResponse({
        'success': true,
        'code': 'API_SUCCESS',
        'message': 'ok',
        'data': [],
      });
    });
    final api = SupportApi(
      Dio(BaseOptions(baseUrl: 'https://api.example'))
        ..httpClientAdapter = adapter,
      storage,
    );

    expect(await api.forErpSession().listCategories(), isEmpty);
  });

  test('ERP and individual sessions never fall back to each other', () async {
    final storage = SecureStorage(const FlutterSecureStorage());
    await storage.writeTokens(
      accessToken: 'erp-access-token',
      refreshToken: 'erp-refresh-token',
    );
    await storage.writeSupportAccessToken(_supportToken());
    final adapter = _SupportAdapter((request, _) {
      expect(request.path, '/api/v1/support/me');
      final expected =
          request.headers['Authorization'] == 'Bearer erp-access-token'
          ? 'Bearer erp-access-token'
          : 'Bearer ${_supportToken()}';
      expect(request.headers['Authorization'], expected);
      return _jsonResponse({
        'success': true,
        'code': 'API_SUCCESS',
        'message': 'ok',
        'data': {
          'actor_id': 'actor-id',
          'actor_kind': 'erp',
          'role': 'business_requester',
          'customer_account_id': 'account-id',
          'is_staff': false,
          'can_view_account': false,
          'can_approve_estimates': false,
          'account_history_granted': false,
        },
      });
    });
    final api = SupportApi(
      Dio(BaseOptions(baseUrl: 'https://api.example'))
        ..httpClientAdapter = adapter,
      storage,
    );

    await api.getMe();
    await api.forIndividualSession().getMe();
    expect(await storage.readAccessToken(), 'erp-access-token');
    expect(await storage.readSupportAccessToken(), _supportToken());
  });

  test(
    'selected auth context fails closed when its own token is missing',
    () async {
      final storage = SecureStorage(const FlutterSecureStorage());
      await storage.writeSupportAccessToken(_supportToken());
      final adapter = _SupportAdapter((_, _) {
        fail('A request must not be sent with a token from another context.');
      });
      final api = SupportApi(
        Dio(BaseOptions(baseUrl: 'https://api.example'))
          ..httpClientAdapter = adapter,
        storage,
      );

      await expectLater(api.getMe(), throwsA(isA<ApiError>()));
      await expectLater(api.forErpSession().getMe(), throwsA(isA<ApiError>()));
    },
  );

  test(
    'management and approval methods use the published support routes',
    () async {
      final storage = SecureStorage(const FlutterSecureStorage());
      await storage.writeAccessToken('erp-access-token');
      final paths = <String>[];
      final adapter = _SupportAdapter((request, _) {
        paths.add('${request.method} ${request.path}');
        final data = switch (request.path) {
          '/api/v1/support/accounts' when request.method == 'POST' => {
            'id': 'account-id',
            'created_at': '2026-12-01T00:00:00Z',
            'tenant_id': 'service-tenant',
            'account_type': 'INDIVIDUAL',
            'display_name': 'Person',
            'erp_tenant_id': null,
            'is_active': true,
          },
          '/api/v1/support/accounts/account-id/identities/individual'
              when request.method == 'POST' =>
            {
              'id': 'identity-id',
              'created_at': '2026-12-01T00:00:00Z',
              'customer_account_id': 'account-id',
              'email': 'person@example.com',
              'display_name': 'Person',
              'is_active': true,
              'last_login_at': null,
            },
          '/api/v1/support/accounts/account-id/identities/individual' => [],
          '/api/v1/support/company-candidates' => [
            {
              'id': 'company-id',
              'legal_name': 'Acme Serviços Ltda.',
              'trade_name': 'Acme',
              'document': '12345678000199',
            },
          ],
          '/api/v1/support/accounts/account-id/erp-users' => [
            {
              'id': 'user-id',
              'email': 'person@example.com',
              'display_name': 'Person',
            },
          ],
          '/api/v1/support/accounts/account-id/members'
              when request.method == 'POST' =>
            {
              'id': 'membership-id',
              'created_at': '2026-12-01T00:00:00Z',
              'customer_account_id': 'account-id',
              'erp_user_id': 'user-id',
              'erp_tenant_id': 'erp-tenant',
              'role': 'business_requester',
              'can_view_account_history': false,
              'is_active': true,
              'email': 'person@example.com',
              'display_name': 'Person',
            },
          '/api/v1/support/staff/candidates' => [
            {
              'id': 'user-id',
              'email': 'agent@example.com',
              'display_name': 'Agent',
            },
          ],
          '/api/v1/support/estimates/pending' => [
            {
              'ticket_id': 'ticket-id',
              'title': 'Repair',
              'status': 'AWAITING_ESTIMATE_APPROVAL',
              'estimate_id': 'estimate-id',
              'version': 1,
              'description': 'Replace part',
              'amount': '25.00',
              'currency': 'BRL',
              'created_at': '2026-12-01T00:00:00Z',
            },
          ],
          '/api/v1/support/tickets/ticket-id/attachments' => [
            {
              'id': 'attachment-id',
              'created_at': '2026-12-01T00:00:00Z',
              'file_name': 'photo.png',
              'content_type': 'image/png',
              'size_bytes': 42,
            },
          ],
          '/api/v1/support/business-hours' when request.method == 'GET' => [
            {
              'id': 'hours-id',
              'created_at': '2026-12-01T00:00:00Z',
              'weekday': 0,
              'window_index': 0,
              'opens_at': '09:00:00',
              'closes_at': '17:00:00',
            },
          ],
          _ => [],
        };
        return _jsonResponse({
          'success': true,
          'code': 'API_SUCCESS',
          'message': 'ok',
          'data': data,
        });
      });
      final api = SupportApi(
        Dio(BaseOptions(baseUrl: 'https://api.example'))
          ..httpClientAdapter = adapter,
        storage,
      ).forErpSession();

      await api.createAccount(accountType: 'INDIVIDUAL', displayName: 'Person');
      await api.listAccounts();
      await api.searchCompanyCandidates('Acme');
      await api.listAccountMembers('account-id');
      await api.listIndividualIdentities('account-id');
      await api.provisionIndividualIdentity(
        accountId: 'account-id',
        email: 'person@example.com',
        displayName: 'Person',
        temporaryPassword: 'one-time-password',
      );
      await api.searchAccountErpUsers('account-id', 'person@');
      await api.linkAccountMember(
        accountId: 'account-id',
        erpUserId: 'user-id',
        erpTenantId: 'erp-tenant',
        role: 'business_requester',
        canViewAccountHistory: false,
      );
      await api.searchStaffCandidates('agent');
      await api.listStaff();
      await api.assignStaffRole(
        erpUserId: 'user-id',
        erpTenantId: 'service-tenant',
        role: 'support_agent',
      );
      await api.assignStaffSkill(
        erpUserId: 'user-id',
        categoryId: 'category-id',
      );
      await api.listResponseTargets();
      await api.saveResponseTarget(
        priority: 'HIGH',
        targetMinutes: 45,
        categoryId: 'category-id',
      );
      final pending = await api.listPendingEstimates();
      final attachments = await api.listAttachments('ticket-id');
      final hours = await api.listBusinessHours();
      await api.saveBusinessHours([
        const SupportBusinessHoursInput(
          weekday: 0,
          windowIndex: 0,
          opensAt: '09:00',
          closesAt: '17:00',
        ),
      ]);

      expect(pending.single.estimateId, 'estimate-id');
      expect(attachments.single.fileName, 'photo.png');
      expect(hours.single.opensAt, '09:00');
      expect(paths, contains('POST /api/v1/support/accounts'));
      expect(paths, contains('GET /api/v1/support/accounts'));
      expect(
        paths,
        contains('GET /api/v1/support/accounts/account-id/members'),
      );
      expect(
        paths,
        contains(
          'POST /api/v1/support/accounts/account-id/identities/individual',
        ),
      );
      expect(
        paths,
        contains('GET /api/v1/support/accounts/account-id/erp-users'),
      );
      expect(
        paths,
        contains('POST /api/v1/support/accounts/account-id/members'),
      );
      expect(paths, contains('GET /api/v1/support/staff/candidates'));
      expect(paths, contains('GET /api/v1/support/staff'));
      expect(paths, contains('PUT /api/v1/support/staff/roles'));
      expect(paths, contains('POST /api/v1/support/staff/skills'));
      expect(paths, contains('GET /api/v1/support/response-targets'));
      expect(paths, contains('PUT /api/v1/support/response-targets'));
      expect(paths, contains('GET /api/v1/support/estimates/pending'));
      expect(
        paths,
        contains('GET /api/v1/support/tickets/ticket-id/attachments'),
      );
      expect(paths, contains('PUT /api/v1/support/business-hours'));
    },
  );

  test('raw attachment upload uses bytes, MIME and X-File-Name', () async {
    final storage = SecureStorage(const FlutterSecureStorage());
    await storage.writeSupportAccessToken(_supportToken());
    const bytes = [0x25, 0x50, 0x44, 0x46, 0x2d, 0x31];
    RequestOptions? uploadRequest;
    List<int>? uploadedBody;
    final adapter = _SupportAdapter((request, body) {
      uploadRequest = request;
      uploadedBody = body;
      return _jsonResponse({
        'success': true,
        'code': 'API_SUCCESS',
        'message': 'ok',
        'data': {
          'id': 'attachment-id',
          'file_name': 'manual.pdf',
          'content_type': 'application/pdf',
          'size_bytes': bytes.length,
        },
      });
    });
    final api = SupportApi(
      Dio(BaseOptions(baseUrl: 'https://api.example'))
        ..httpClientAdapter = adapter,
      storage,
    ).forIndividualSession();

    final attachment = await api.uploadAttachment(
      fileName: 'manual.pdf',
      contentType: 'application/pdf',
      bytes: bytes,
      ticketId: 'ticket-id',
    );

    expect(attachment.id, 'attachment-id');
    expect(attachment.contentType, 'application/pdf');
    expect(uploadRequest?.method, 'POST');
    expect(uploadRequest?.path, '/api/v1/support/attachments');
    expect(
      uploadRequest?.headers['Authorization'],
      'Bearer ${_supportToken()}',
    );
    expect(uploadRequest?.headers['X-File-Name'], 'manual.pdf');
    expect(uploadRequest?.contentType, 'application/pdf');
    expect(uploadRequest?.queryParameters['ticket_id'], 'ticket-id');
    expect(uploadedBody, bytes);
  });

  test(
    'private attachment download sends the selected ERP bearer token',
    () async {
      final storage = SecureStorage(const FlutterSecureStorage());
      await storage.writeTokens(
        accessToken: 'erp-access-token',
        refreshToken: 'erp-refresh-token',
      );
      await storage.writeSupportAccessToken(_supportToken());
      final adapter = _SupportAdapter((request, _) {
        expect(request.path, '/api/v1/support/attachments/attachment-id');
        expect(request.headers['Authorization'], 'Bearer erp-access-token');
        return ResponseBody.fromBytes(
          [0x89, 0x50, 0x4e, 0x47],
          200,
          headers: {
            Headers.contentTypeHeader: ['image/png'],
          },
        );
      });
      final api = SupportApi(
        Dio(BaseOptions(baseUrl: 'https://api.example'))
          ..httpClientAdapter = adapter,
        storage,
      ).forErpSession();

      expect(await api.downloadAttachment('attachment-id'), [
        0x89,
        0x50,
        0x4e,
        0x47,
      ]);
    },
  );

  test('API errors are surfaced and do not write a support session', () async {
    final storage = SecureStorage(const FlutterSecureStorage());
    await storage.writeAccessToken('erp-token');
    final adapter = _SupportAdapter(
      (request, _) => _jsonResponse({
        'success': false,
        'code': 'AUTH_INVALID_CREDENTIALS',
        'message': 'Invalid credentials',
        'data': null,
      }, statusCode: 401),
    );
    final api = SupportApi(
      Dio(BaseOptions(baseUrl: 'https://api.example'))
        ..httpClientAdapter = adapter,
      storage,
    );

    await expectLater(
      api.loginIndividual(email: 'person@example.com', password: 'wrong'),
      throwsA(isA<ApiError>()),
    );
    expect(await storage.readSupportAccessToken(), isNull);
    expect(await storage.readAccessToken(), 'erp-token');
  });
}

String _supportToken() {
  final payload = base64Url
      .encode(utf8.encode('{"token_type":"support_access"}'))
      .replaceAll('=', '');
  return 'header.$payload.signature';
}

ResponseBody _jsonResponse(
  Map<String, Object?> value, {
  int statusCode = 200,
}) => ResponseBody.fromString(
  jsonEncode(value),
  statusCode,
  headers: {
    Headers.contentTypeHeader: [Headers.jsonContentType],
  },
);

class _SupportAdapter implements HttpClientAdapter {
  _SupportAdapter(this.respond);

  final ResponseBody Function(RequestOptions, List<int>) respond;

  @override
  Future<ResponseBody> fetch(
    RequestOptions options,
    Stream<Uint8List>? requestStream,
    Future<void>? cancelFuture,
  ) async {
    final body = <int>[];
    if (requestStream != null) {
      await for (final chunk in requestStream) {
        body.addAll(chunk);
      }
    }
    return respond(options, body);
  }

  @override
  void close({bool force = false}) {}
}
