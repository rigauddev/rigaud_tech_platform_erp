import 'package:dio/dio.dart';

import '../../../core/api/api_response.dart';
import '../domain/crm_sales.dart';

class CrmSalesRemoteDataSource {
  const CrmSalesRemoteDataSource(this._dio);
  final Dio _dio;

  Future<List<CrmLead>> listLeads({String? search, String? status}) async {
    final response = await _dio.get<Map<String, dynamic>>(
      '/api/v1/crm/leads',
      queryParameters: {
        'page': 1,
        'page_size': 100,
        if (search?.trim().isNotEmpty == true) 'search': search,
        if (status?.isNotEmpty == true) 'status': status,
      },
    );
    return apiDataList(
      response.data,
    ).whereType<Map<String, dynamic>>().map(CrmLead.fromJson).toList();
  }

  Future<CrmLead> createLead({
    required String name,
    String? email,
    String? phone,
    String? companyName,
    String? notes,
  }) async {
    final response = await _dio.post<Map<String, dynamic>>(
      '/api/v1/crm/leads',
      data: {
        'name': name,
        'email': email,
        'phone': phone,
        'company_name': companyName,
        'notes': notes,
      },
    );
    return CrmLead.fromJson(apiDataObject(response.data));
  }

  Future<List<CrmPipeline>> listPipelines() async {
    final response = await _dio.get<Map<String, dynamic>>(
      '/api/v1/crm/pipelines',
    );
    return apiDataList(
      response.data,
    ).whereType<Map<String, dynamic>>().map(CrmPipeline.fromJson).toList();
  }

  Future<List<CrmOpportunity>> listOpportunities() async {
    final response = await _dio.get<Map<String, dynamic>>(
      '/api/v1/crm/opportunities',
      queryParameters: {'page': 1, 'page_size': 100},
    );
    return apiDataList(
      response.data,
    ).whereType<Map<String, dynamic>>().map(CrmOpportunity.fromJson).toList();
  }

  Future<CrmOpportunity> moveOpportunity(
    String id, {
    required String stageId,
    String? status,
    String? lostReason,
  }) async {
    final response = await _dio.patch<Map<String, dynamic>>(
      '/api/v1/crm/opportunities/$id/stage',
      data: {
        'stage_id': stageId,
        if (status != null) 'status': status,
        if (lostReason != null) 'lost_reason': lostReason,
      },
    );
    return CrmOpportunity.fromJson(apiDataObject(response.data));
  }
}
