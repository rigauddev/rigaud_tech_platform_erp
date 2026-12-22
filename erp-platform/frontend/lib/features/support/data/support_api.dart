import 'dart:convert';
import 'dart:typed_data';

import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../app/config/app_config_provider.dart';
import '../../../core/api/api_error.dart';
import '../../../core/api/api_response.dart';
import '../../../core/api/api_client.dart' show mapDioError;
import '../../../core/storage/secure_storage.dart';
import '../../../core/utils/request_id.dart';
import '../domain/support_models.dart';

final supportApiProvider = Provider<SupportApi>((ref) {
  final config = ref.watch(appConfigProvider);
  return SupportApi(
    Dio(
      BaseOptions(
        baseUrl: config.apiBaseUrl,
        connectTimeout: const Duration(seconds: 10),
        receiveTimeout: const Duration(seconds: 20),
        sendTimeout: const Duration(seconds: 20),
        headers: const {'Accept': 'application/json'},
      ),
    ),
    ref.watch(secureStorageProvider),
  );
});

class SupportApi {
  SupportApi(this._dio, this._storage, {bool individualSession = false})
    : _individualSession = individualSession;

  final Dio _dio;
  final SecureStorage _storage;
  final bool _individualSession;

  SupportApi forErpSession() =>
      SupportApi(_dio, _storage, individualSession: false);

  SupportApi forIndividualSession() =>
      SupportApi(_dio, _storage, individualSession: true);

  Future<String?> _individualToken() => _storage.readSupportAccessToken();

  Future<bool> hasIndividualSession() async {
    final token = await _individualToken();
    if (token == null) return false;
    try {
      final payload = token.split('.')[1];
      final decoded = jsonDecode(
        utf8.decode(base64Url.decode(base64Url.normalize(payload))),
      );
      return decoded is Map && decoded['token_type'] == 'support_access';
    } on Object {
      return false;
    }
  }

  Future<String?> erpTenantIdFromToken() async {
    final token = await _storage.readAccessToken();
    if (token == null) return null;
    try {
      final payload = token.split('.')[1];
      final decoded = jsonDecode(
        utf8.decode(base64Url.decode(base64Url.normalize(payload))),
      );
      final tenantId = decoded is Map ? decoded['tenant_id'] : null;
      return tenantId is String && tenantId.isNotEmpty ? tenantId : null;
    } on Object {
      return null;
    }
  }

  Future<void> loginIndividual({
    required String email,
    required String password,
  }) async {
    final response = await _request(
      'POST',
      '/api/v1/support/auth/individual/login',
      data: {'email': email, 'password': password},
      authenticated: false,
    );
    final data = _dataObject(response.data);
    final token = data['access_token'];
    if (token is! String || token.isEmpty) {
      throw const FormatException(
        'A API não retornou o token de suporte esperado.',
      );
    }
    await _storage.writeSupportAccessToken(token);
  }

  Future<void> registerIndividual({
    required String email,
    required String displayName,
    required String password,
  }) async {
    await _request(
      'POST',
      '/api/v1/support/auth/individual/register',
      data: {
        'email': email,
        'display_name': displayName,
        'password': password,
      },
      authenticated: false,
    );
  }

  Future<void> verifyIndividualEmail({
    required String email,
    required String code,
  }) async {
    await _request(
      'POST',
      '/api/v1/support/auth/individual/verify-email',
      data: {'email': email, 'code': code},
      authenticated: false,
    );
  }

  Future<void> logoutIndividual() => _storage.clearSupportAccessToken();

  Future<List<SupportCategory>> listPublicServices() async {
    final response = await _request(
      'GET',
      '/api/v1/support/services',
      authenticated: false,
    );
    return _dataList(
      response.data,
    ).map((item) => SupportCategory.fromJson(supportJson(item))).toList();
  }

  Future<List<SupportCategory>> listCategories() async =>
      _list('/api/v1/support/categories', SupportCategory.fromJson);

  Future<SupportActor> getMe() async => SupportActor.fromJson(
    _dataObject((await _request('GET', '/api/v1/support/me')).data),
  );

  Future<List<SupportEquipment>> listEquipment() async =>
      _list('/api/v1/support/equipment', SupportEquipment.fromJson);

  Future<List<SupportTicket>> listTickets({
    int page = 1,
    int pageSize = 50,
  }) async => _list(
    '/api/v1/support/tickets',
    SupportTicket.fromJson,
    query: {'page': page, 'page_size': pageSize},
  );

  Future<SupportTicket> getTicket(String ticketId) async =>
      SupportTicket.fromJson(
        _dataObject(
          (await _request('GET', '/api/v1/support/tickets/$ticketId')).data,
        ),
      );

  Future<SupportTicket> createTicket(SupportJson input) async =>
      SupportTicket.fromJson(
        _dataObject(
          (await _request('POST', '/api/v1/support/tickets', data: input)).data,
        ),
      );

  Future<List<SupportTicket>> getQueue() async =>
      _list('/api/v1/support/queue', SupportTicket.fromJson);

  Future<List<SupportAccount>> listAccounts() async {
    const pageSize = 100;
    final accounts = <SupportAccount>[];
    var page = 1;
    var totalPages = 1;
    do {
      final response = await _request(
        'GET',
        '/api/v1/support/accounts',
        query: {'page': page, 'page_size': pageSize},
      );
      final envelope = ApiEnvelope.fromJson(supportJson(response.data));
      accounts.addAll(
        _dataList(
          response.data,
        ).map((item) => SupportAccount.fromJson(supportJson(item))),
      );
      totalPages = envelope.meta?.totalPages ?? 1;
      page++;
    } while (page <= totalPages);
    return accounts;
  }

  Future<SupportAccount> createAccount({
    required String accountType,
    required String displayName,
    String? erpTenantId,
  }) async => SupportAccount.fromJson(
    _dataObject(
      (await _request(
        'POST',
        '/api/v1/support/accounts',
        data: {
          'account_type': accountType,
          'display_name': displayName,
          'erp_tenant_id': erpTenantId,
        },
      )).data,
    ),
  );

  Future<List<SupportCompanyCandidate>> searchCompanyCandidates(
    String search,
  ) async => _list(
    '/api/v1/support/company-candidates',
    SupportCompanyCandidate.fromJson,
    query: {'search': search},
  );

  Future<List<SupportMembership>> listAccountMembers(String accountId) async =>
      _list(
        '/api/v1/support/accounts/$accountId/members',
        SupportMembership.fromJson,
      );

  Future<List<SupportIdentity>> listIndividualIdentities(
    String accountId,
  ) async => _list(
    '/api/v1/support/accounts/$accountId/identities/individual',
    SupportIdentity.fromJson,
  );

  Future<List<SupportErpUser>> searchAccountErpUsers(
    String accountId,
    String email,
  ) async => _list(
    '/api/v1/support/accounts/$accountId/erp-users',
    SupportErpUser.fromJson,
    query: {'search': email},
  );

  Future<SupportMembership> linkAccountMember({
    required String accountId,
    required String erpUserId,
    required String erpTenantId,
    required String role,
    required bool canViewAccountHistory,
  }) async => SupportMembership.fromJson(
    _dataObject(
      (await _request(
        'POST',
        '/api/v1/support/accounts/$accountId/members',
        data: {
          'erp_user_id': erpUserId,
          'erp_tenant_id': erpTenantId,
          'role': role,
          'can_view_account_history': canViewAccountHistory,
        },
      )).data,
    ),
  );

  Future<SupportMembership> inviteBusinessMember({
    required String accountId,
    required String email,
  }) async => SupportMembership.fromJson(
    _dataObject(
      (await _request(
        'POST',
        '/api/v1/support/accounts/$accountId/members/invite',
        data: {'email': email},
      )).data,
    ),
  );

  Future<SupportIdentity> provisionIndividualIdentity({
    required String accountId,
    required String email,
    required String displayName,
    required String temporaryPassword,
  }) async => SupportIdentity.fromJson(
    _dataObject(
      (await _request(
        'POST',
        '/api/v1/support/accounts/$accountId/identities/individual',
        data: {
          'email': email,
          'display_name': displayName,
          'temporary_password': temporaryPassword,
        },
      )).data,
    ),
  );

  Future<List<SupportErpUser>> searchStaffCandidates(String email) async =>
      _list(
        '/api/v1/support/staff/candidates',
        SupportErpUser.fromJson,
        query: {'search': email},
      );

  Future<List<SupportStaff>> listStaff() async =>
      _list('/api/v1/support/staff', SupportStaff.fromJson);

  Future<void> assignStaffRole({
    required String erpUserId,
    required String erpTenantId,
    required String role,
  }) async {
    await _request(
      'PUT',
      '/api/v1/support/staff/roles',
      data: {
        'erp_user_id': erpUserId,
        'erp_tenant_id': erpTenantId,
        'role': role,
      },
    );
  }

  Future<void> assignStaffSkill({
    required String erpUserId,
    required String categoryId,
  }) async {
    await _request(
      'POST',
      '/api/v1/support/staff/skills',
      data: {'erp_user_id': erpUserId, 'category_id': categoryId},
    );
  }

  Future<List<SupportResponseTarget>> listResponseTargets() async =>
      _list('/api/v1/support/response-targets', SupportResponseTarget.fromJson);

  Future<void> saveResponseTarget({
    required String priority,
    required int targetMinutes,
    String? categoryId,
  }) async {
    await _request(
      'PUT',
      '/api/v1/support/response-targets',
      data: {
        'priority': priority,
        'category_id': categoryId,
        'target_minutes': targetMinutes,
      },
    );
  }

  Future<List<SupportBusinessHours>> listBusinessHours() async =>
      _list('/api/v1/support/business-hours', SupportBusinessHours.fromJson);

  Future<void> saveBusinessHours(
    List<SupportBusinessHoursInput> windows,
  ) async {
    await _request(
      'PUT',
      '/api/v1/support/business-hours',
      data: windows.map((window) => window.toJson()).toList(),
    );
  }

  Future<List<SupportPendingEstimate>> listPendingEstimates() async => _list(
    '/api/v1/support/estimates/pending',
    SupportPendingEstimate.fromJson,
  );

  Future<SupportTicket> claimTicket(String ticketId) async =>
      SupportTicket.fromJson(
        _dataObject(
          (await _request(
            'POST',
            '/api/v1/support/tickets/$ticketId/claim',
          )).data,
        ),
      );

  Future<SupportTicket> assignTicket({
    required String ticketId,
    required String? erpUserId,
    String reason = 'manual_reassignment',
  }) async => SupportTicket.fromJson(
    _dataObject(
      (await _request(
        'PUT',
        '/api/v1/support/tickets/$ticketId/assignment',
        data: {'erp_user_id': erpUserId, 'reason': reason},
      )).data,
    ),
  );

  Future<SupportTicket> updateStatus(String ticketId, String status) async =>
      SupportTicket.fromJson(
        _dataObject(
          (await _request(
            'PATCH',
            '/api/v1/support/tickets/$ticketId/status',
            data: {'status': status},
          )).data,
        ),
      );

  Future<List<SupportMessage>> listMessages(String ticketId) async => _list(
    '/api/v1/support/tickets/$ticketId/messages',
    SupportMessage.fromJson,
  );

  Future<List<SupportAttachment>> listAttachments(String ticketId) async =>
      _list(
        '/api/v1/support/tickets/$ticketId/attachments',
        SupportAttachment.fromJson,
      );

  Future<void> sendMessage({
    required String ticketId,
    required String body,
    bool internal = false,
    List<String> attachmentIds = const [],
  }) async {
    await _request(
      'POST',
      '/api/v1/support/tickets/$ticketId/messages',
      data: {
        'body': body,
        'internal': internal,
        'attachment_ids': attachmentIds,
      },
    );
  }

  Future<SupportAttachmentReference> uploadAttachment({
    required String fileName,
    required String contentType,
    required List<int> bytes,
    String? ticketId,
  }) async {
    final response = await _request(
      'POST',
      '/api/v1/support/attachments',
      data: Uint8List.fromList(bytes),
      query: ticketId == null ? null : {'ticket_id': ticketId},
      options: Options(
        contentType: contentType,
        headers: {'X-File-Name': fileName},
      ),
    );
    final data = _dataObject(response.data);
    return SupportAttachmentReference(
      id: _requiredResponseString(data, 'id'),
      fileName: _requiredResponseString(data, 'file_name'),
      sizeBytes: (data['size_bytes'] as num?)?.toInt() ?? bytes.length,
      contentType: _requiredResponseString(data, 'content_type'),
    );
  }

  Future<List<int>> downloadAttachment(String attachmentId) async {
    try {
      final response = await _dio.get<List<int>>(
        '/api/v1/support/attachments/$attachmentId',
        options: Options(
          responseType: ResponseType.bytes,
          headers: {
            ...await _authorizationHeaders(),
            'X-Request-ID': createRequestId(),
          },
        ),
      );
      return response.data ?? const [];
    } on DioException catch (error) {
      throw mapDioError(error);
    }
  }

  Future<List<SupportRepair>> listRepairs(String ticketId) async => _list(
    '/api/v1/support/tickets/$ticketId/repairs',
    SupportRepair.fromJson,
  );

  Future<void> createRepair({
    required String ticketId,
    required String equipmentId,
    required String stage,
    required String description,
    String? partsNote,
  }) async {
    await _request(
      'POST',
      '/api/v1/support/tickets/$ticketId/repairs',
      data: {
        'equipment_id': equipmentId,
        'stage': stage,
        'description': description,
        'parts_note': partsNote,
      },
    );
  }

  Future<List<SupportEstimate>> listEstimates(String ticketId) async => _list(
    '/api/v1/support/tickets/$ticketId/estimates',
    SupportEstimate.fromJson,
  );

  Future<void> createEstimate({
    required String ticketId,
    required String description,
    required String amount,
    String currency = 'BRL',
  }) async {
    await _request(
      'POST',
      '/api/v1/support/tickets/$ticketId/estimates',
      data: {
        'description': description,
        'amount': amount,
        'currency': currency,
      },
    );
  }

  Future<void> decideEstimate({
    required String estimateId,
    required String decision,
    String? note,
  }) async {
    await _request(
      'POST',
      '/api/v1/support/estimates/$estimateId/decision',
      data: {'decision': decision, 'note': note},
    );
  }

  Future<SupportJson> getReports() async =>
      _dataObject((await _request('GET', '/api/v1/support/reports')).data);

  Future<List<T>> _list<T>(
    String path,
    T Function(SupportJson) parse, {
    Map<String, dynamic>? query,
  }) async {
    final response = await _request('GET', path, query: query);
    final data = _dataList(response.data);
    return data.map((item) => parse(supportJson(item))).toList();
  }

  Future<Response<dynamic>> _request(
    String method,
    String path, {
    Object? data,
    Map<String, dynamic>? query,
    Options? options,
    bool authenticated = true,
  }) async {
    final headers = <String, dynamic>{'X-Request-ID': createRequestId()};
    if (authenticated) headers.addAll(await _authorizationHeaders());
    try {
      final response = await _dio.request<dynamic>(
        path,
        data: data,
        queryParameters: query,
        options: (options ?? Options()).copyWith(
          method: method,
          headers: {...?options?.headers, ...headers},
        ),
      );
      final envelope = ApiEnvelope.fromJson(supportJson(response.data));
      if (!envelope.success) {
        throw ApiError(envelope.message, code: envelope.code);
      }
      return response;
    } on DioException catch (error) {
      throw mapDioError(error);
    }
  }

  Future<Map<String, dynamic>> _authorizationHeaders() async {
    final token = _individualSession
        ? await _storage.readSupportAccessToken()
        : await _storage.readAccessToken();
    if (token == null || token.isEmpty) {
      throw const ApiError(
        'Autentique-se no contexto de suporte selecionado para continuar.',
        code: 'SUPPORT_AUTH_REQUIRED',
      );
    }
    return {'Authorization': 'Bearer $token'};
  }

  SupportJson _dataObject(Object? response) {
    final envelope = ApiEnvelope.fromJson(supportJson(response));
    if (!envelope.success) {
      throw ApiError(envelope.message, code: envelope.code);
    }
    return supportJson(envelope.data);
  }

  List<dynamic> _dataList(Object? response) {
    final envelope = ApiEnvelope.fromJson(supportJson(response));
    if (!envelope.success) {
      throw ApiError(envelope.message, code: envelope.code);
    }
    if (envelope.data is! List) {
      throw const FormatException('A API não retornou uma lista de suporte.');
    }
    return envelope.data as List<dynamic>;
  }
}

class SupportAttachmentReference {
  const SupportAttachmentReference({
    required this.id,
    required this.fileName,
    required this.sizeBytes,
    required this.contentType,
  });

  final String id;
  final String fileName;
  final int sizeBytes;
  final String contentType;
}

String _requiredResponseString(SupportJson json, String key) {
  final value = json[key];
  if (value is String && value.isNotEmpty) return value;
  throw FormatException(
    'Campo obrigatório ausente na resposta de suporte: $key.',
  );
}
