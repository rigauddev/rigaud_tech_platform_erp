import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/api/api_client.dart';
import '../data/crm_sales_remote_data_source.dart';
import '../domain/crm_sales.dart';

final crmSalesDataSourceProvider = Provider<CrmSalesRemoteDataSource>(
  (ref) => CrmSalesRemoteDataSource(ref.watch(dioProvider)),
);
final crmSalesControllerProvider =
    AsyncNotifierProvider<CrmSalesController, CrmSalesState>(
      CrmSalesController.new,
    );

class CrmSalesController extends AsyncNotifier<CrmSalesState> {
  CrmSalesRemoteDataSource get _source => ref.read(crmSalesDataSourceProvider);

  String? _search;

  @override
  Future<CrmSalesState> build() async => _load();

  Future<CrmSalesState> _load() async {
    final result = await Future.wait([
      _source.listLeads(search: _search),
      _source.listPipelines(),
      _source.listOpportunities(),
    ]);
    return CrmSalesState(
      leads: result[0] as List<CrmLead>,
      pipelines: result[1] as List<CrmPipeline>,
      opportunities: result[2] as List<CrmOpportunity>,
    );
  }

  Future<void> reload({String? search}) async {
    _search = search;
    state = const AsyncLoading();
    state = await AsyncValue.guard(_load);
  }

  Future<bool> createLead({
    required String name,
    String? email,
    String? phone,
    String? companyName,
    String? notes,
  }) async {
    final result = await AsyncValue.guard(
      () => _source.createLead(
        name: name,
        email: email,
        phone: phone,
        companyName: companyName,
        notes: notes,
      ),
    );
    if (!result.hasValue) return false;
    await reload();
    return true;
  }

  Future<bool> moveOpportunity(
    CrmOpportunity opportunity,
    String stageId,
  ) async {
    final result = await AsyncValue.guard(
      () => _source.moveOpportunity(opportunity.id, stageId: stageId),
    );
    if (!result.hasValue) return false;
    await reload();
    return true;
  }
}
