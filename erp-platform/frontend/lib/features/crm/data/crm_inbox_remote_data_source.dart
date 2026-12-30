import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/api/api_client.dart';
import '../../../core/api/api_response.dart';
import '../../users/data/user_remote_data_source.dart';
import '../../users/domain/user.dart';
import '../domain/crm_inbox.dart';

class CrmInboxRemoteDataSource {
  const CrmInboxRemoteDataSource(this._dio);
  final Dio _dio;

  Future<List<CrmConversation>> listConversations({int page = 1}) async {
    final response = await _dio.get<Map<String, dynamic>>(
      '/api/v1/crm/conversations',
      queryParameters: {'page': page, 'page_size': 50},
    );
    return apiDataList(
      response.data,
    ).whereType<Map<String, dynamic>>().map(CrmConversation.fromJson).toList();
  }

  Future<List<CrmMessage>> listMessages(
    String conversationId, {
    int page = 1,
  }) async {
    final response = await _dio.get<Map<String, dynamic>>(
      '/api/v1/crm/conversations/$conversationId/messages',
      queryParameters: {'page': page, 'page_size': 100},
    );
    return apiDataList(
      response.data,
    ).whereType<Map<String, dynamic>>().map(CrmMessage.fromJson).toList();
  }

  Future<CrmMessage> sendMessage(String conversationId, String body) async {
    final response = await _dio.post<Map<String, dynamic>>(
      '/api/v1/crm/conversations/$conversationId/messages',
      data: {'body': body, 'direction': 'OUTBOUND', 'message_type': 'TEXT'},
    );
    return CrmMessage.fromJson(apiDataObject(response.data));
  }

  Future<CrmMessage> addNote(String conversationId, String body) async {
    final response = await _dio.post<Map<String, dynamic>>(
      '/api/v1/crm/conversations/$conversationId/notes',
      data: {'body': body, 'direction': 'INTERNAL', 'message_type': 'NOTE'},
    );
    return CrmMessage.fromJson(apiDataObject(response.data));
  }

  Future<CrmConversation> updateConversation(
    String conversationId, {
    String? status,
    String? priority,
    String? customerId,
  }) async {
    final response = await _dio.patch<Map<String, dynamic>>(
      '/api/v1/crm/conversations/$conversationId',
      data: {
        if (status != null) 'status': status,
        if (priority != null) 'priority': priority,
        if (customerId != null) 'customer_id': customerId,
      },
    );
    return CrmConversation.fromJson(apiDataObject(response.data));
  }

  Future<CrmConversation> assignConversation(
    String conversationId,
    String? userId,
  ) async {
    final response = await _dio.post<Map<String, dynamic>>(
      '/api/v1/crm/conversations/$conversationId/assign',
      data: {'assigned_to_user_id': userId},
    );
    return CrmConversation.fromJson(apiDataObject(response.data));
  }
}

final crmInboxDataSourceProvider = Provider<CrmInboxRemoteDataSource>(
  (ref) => CrmInboxRemoteDataSource(ref.watch(dioProvider)),
);

final crmInboxUsersProvider = FutureProvider<List<UserProfile>>((ref) async {
  try {
    final page = await ref
        .watch(userRemoteDataSourceProvider)
        .list(pageSize: 100);
    return page.items.where((user) => user.isActive).toList();
  } catch (_) {
    return const [];
  }
});
