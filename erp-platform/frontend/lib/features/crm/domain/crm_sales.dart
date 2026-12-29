class CrmLead {
  const CrmLead({
    required this.id,
    required this.name,
    required this.status,
    this.email,
    this.phone,
    this.companyName,
    this.customerId,
    this.ownerUserId,
    this.notes,
  });
  final String id;
  final String name;
  final String status;
  final String? email;
  final String? phone;
  final String? companyName;
  final String? customerId;
  final String? ownerUserId;
  final String? notes;

  factory CrmLead.fromJson(Map<String, dynamic> json) => CrmLead(
    id: json['id'] as String? ?? '',
    name: json['name'] as String? ?? '',
    status: json['status'] as String? ?? 'NEW',
    email: json['email'] as String?,
    phone: json['phone'] as String?,
    companyName: json['company_name'] as String?,
    customerId: json['customer_id'] as String?,
    ownerUserId: json['owner_user_id'] as String?,
    notes: json['notes'] as String?,
  );
}

class CrmPipelineStage {
  const CrmPipelineStage({
    required this.id,
    required this.name,
    required this.position,
    required this.isClosed,
  });
  final String id;
  final String name;
  final int position;
  final bool isClosed;

  factory CrmPipelineStage.fromJson(Map<String, dynamic> json) =>
      CrmPipelineStage(
        id: json['id'] as String? ?? '',
        name: json['name'] as String? ?? '',
        position: (json['position'] as num?)?.toInt() ?? 0,
        isClosed: json['is_closed'] as bool? ?? false,
      );
}

class CrmPipeline {
  const CrmPipeline({
    required this.id,
    required this.name,
    required this.stages,
  });
  final String id;
  final String name;
  final List<CrmPipelineStage> stages;

  factory CrmPipeline.fromJson(Map<String, dynamic> json) => CrmPipeline(
    id: json['id'] as String? ?? '',
    name: json['name'] as String? ?? '',
    stages: (json['stages'] as List<dynamic>? ?? const [])
        .whereType<Map<String, dynamic>>()
        .map(CrmPipelineStage.fromJson)
        .toList(),
  );
}

class CrmOpportunity {
  const CrmOpportunity({
    required this.id,
    required this.name,
    required this.pipelineId,
    required this.stageId,
    required this.status,
    this.leadId,
    this.customerId,
    this.amount,
    this.lostReason,
  });
  final String id;
  final String name;
  final String pipelineId;
  final String stageId;
  final String status;
  final String? leadId;
  final String? customerId;
  final String? amount;
  final String? lostReason;

  factory CrmOpportunity.fromJson(Map<String, dynamic> json) => CrmOpportunity(
    id: json['id'] as String? ?? '',
    name: json['name'] as String? ?? '',
    pipelineId: json['pipeline_id'] as String? ?? '',
    stageId: json['stage_id'] as String? ?? '',
    status: json['status'] as String? ?? 'OPEN',
    leadId: json['lead_id'] as String?,
    customerId: json['customer_id'] as String?,
    amount: json['amount']?.toString(),
    lostReason: json['lost_reason'] as String?,
  );
}

class CrmSalesState {
  const CrmSalesState({
    this.leads = const [],
    this.pipelines = const [],
    this.opportunities = const [],
  });
  final List<CrmLead> leads;
  final List<CrmPipeline> pipelines;
  final List<CrmOpportunity> opportunities;
}
