typedef SupportJson = Map<String, dynamic>;

SupportJson supportJson(Object? value) {
  if (value is SupportJson) return value;
  if (value is Map) return value.cast<String, dynamic>();
  throw const FormatException('Resposta de suporte inválida.');
}

String _requiredString(SupportJson json, String key) {
  final value = json[key];
  if (value is String && value.isNotEmpty) return value;
  throw FormatException(
    'Campo obrigatório ausente na resposta de suporte: $key.',
  );
}

DateTime? _date(SupportJson json, String key) {
  final value = json[key];
  return value is String ? DateTime.tryParse(value) : null;
}

class SupportActor {
  const SupportActor({
    required this.actorId,
    required this.actorKind,
    required this.role,
    required this.isStaff,
    required this.canViewAccount,
    required this.canApproveEstimates,
    required this.accountHistoryGranted,
    this.customerAccountId,
  });

  final String actorId;
  final String actorKind;
  final String role;
  final bool isStaff;
  final bool canViewAccount;
  final bool canApproveEstimates;
  final bool accountHistoryGranted;
  final String? customerAccountId;

  bool get canCreateTickets => const {
    'individual',
    'business_requester',
    'business_admin',
    'business_manager',
  }.contains(role);

  bool get canViewReports =>
      isStaff ||
      accountHistoryGranted ||
      const {
        'individual',
        'business_admin',
        'business_requester',
      }.contains(role);

  factory SupportActor.fromJson(SupportJson json) => SupportActor(
    actorId: _requiredString(json, 'actor_id'),
    actorKind: _requiredString(json, 'actor_kind'),
    role: _requiredString(json, 'role'),
    isStaff: json['is_staff'] as bool? ?? false,
    canViewAccount: json['can_view_account'] as bool? ?? false,
    canApproveEstimates: json['can_approve_estimates'] as bool? ?? false,
    accountHistoryGranted: json['account_history_granted'] as bool? ?? false,
    customerAccountId: json['customer_account_id'] as String?,
  );
}

class SupportAccount {
  const SupportAccount({
    required this.id,
    required this.accountType,
    required this.displayName,
    required this.isActive,
    this.erpTenantId,
  });

  final String id;
  final String accountType;
  final String displayName;
  final bool isActive;
  final String? erpTenantId;

  factory SupportAccount.fromJson(SupportJson json) => SupportAccount(
    id: _requiredString(json, 'id'),
    accountType: _requiredString(json, 'account_type'),
    displayName: _requiredString(json, 'display_name'),
    isActive: json['is_active'] as bool? ?? false,
    erpTenantId: json['erp_tenant_id'] as String?,
  );
}

class SupportCompanyCandidate {
  const SupportCompanyCandidate({
    required this.id,
    required this.legalName,
    required this.tradeName,
    required this.document,
  });

  final String id;
  final String legalName;
  final String tradeName;
  final String document;

  String get label => '$tradeName · $document';

  factory SupportCompanyCandidate.fromJson(SupportJson json) =>
      SupportCompanyCandidate(
        id: _requiredString(json, 'id'),
        legalName: _requiredString(json, 'legal_name'),
        tradeName: _requiredString(json, 'trade_name'),
        document: _requiredString(json, 'document'),
      );
}

class SupportIdentity {
  const SupportIdentity({
    required this.customerAccountId,
    required this.email,
    required this.displayName,
    required this.isActive,
  });

  final String customerAccountId;
  final String email;
  final String displayName;
  final bool isActive;

  factory SupportIdentity.fromJson(SupportJson json) => SupportIdentity(
    customerAccountId: _requiredString(json, 'customer_account_id'),
    email: _requiredString(json, 'email'),
    displayName: _requiredString(json, 'display_name'),
    isActive: json['is_active'] as bool? ?? false,
  );
}

class SupportMembership {
  const SupportMembership({
    required this.customerAccountId,
    required this.erpUserId,
    required this.erpTenantId,
    required this.role,
    required this.canViewAccountHistory,
    required this.isActive,
    required this.email,
    required this.displayName,
  });

  final String customerAccountId;
  final String erpUserId;
  final String erpTenantId;
  final String role;
  final bool canViewAccountHistory;
  final bool isActive;
  final String email;
  final String displayName;

  factory SupportMembership.fromJson(SupportJson json) => SupportMembership(
    customerAccountId: _requiredString(json, 'customer_account_id'),
    erpUserId: _requiredString(json, 'erp_user_id'),
    erpTenantId: _requiredString(json, 'erp_tenant_id'),
    role: _requiredString(json, 'role'),
    canViewAccountHistory: json['can_view_account_history'] as bool? ?? false,
    isActive: json['is_active'] as bool? ?? false,
    email: _requiredString(json, 'email'),
    displayName: _requiredString(json, 'display_name'),
  );
}

class SupportErpUser {
  const SupportErpUser({
    required this.id,
    required this.email,
    required this.displayName,
  });

  final String id;
  final String email;
  final String displayName;

  factory SupportErpUser.fromJson(SupportJson json) => SupportErpUser(
    id: _requiredString(json, 'id'),
    email: _requiredString(json, 'email'),
    displayName: _requiredString(json, 'display_name'),
  );
}

class SupportStaff {
  const SupportStaff({
    required this.userId,
    required this.email,
    required this.role,
    required this.isActive,
  });

  final String userId;
  final String email;
  final String role;
  final bool isActive;

  factory SupportStaff.fromJson(SupportJson json) => SupportStaff(
    userId: _requiredString(json, 'user_id'),
    email: _requiredString(json, 'email'),
    role: _requiredString(json, 'role'),
    isActive: json['is_active'] as bool? ?? false,
  );
}

class SupportResponseTarget {
  const SupportResponseTarget({
    required this.priority,
    required this.targetMinutes,
    this.categoryId,
  });

  final String priority;
  final int targetMinutes;
  final String? categoryId;

  factory SupportResponseTarget.fromJson(SupportJson json) =>
      SupportResponseTarget(
        priority: _requiredString(json, 'priority'),
        targetMinutes: (json['target_minutes'] as num).toInt(),
        categoryId: json['category_id'] as String?,
      );
}

class SupportBusinessHours {
  const SupportBusinessHours({
    required this.weekday,
    required this.windowIndex,
    required this.opensAt,
    required this.closesAt,
  });

  final int weekday;
  final int windowIndex;
  final String opensAt;
  final String closesAt;

  factory SupportBusinessHours.fromJson(SupportJson json) =>
      SupportBusinessHours(
        weekday: (json['weekday'] as num).toInt(),
        windowIndex: (json['window_index'] as num).toInt(),
        opensAt: _timeString(json['opens_at']),
        closesAt: _timeString(json['closes_at']),
      );
}

class SupportBusinessHoursInput {
  const SupportBusinessHoursInput({
    required this.weekday,
    required this.windowIndex,
    required this.opensAt,
    required this.closesAt,
  });

  final int weekday;
  final int windowIndex;
  final String opensAt;
  final String closesAt;

  SupportJson toJson() => {
    'weekday': weekday,
    'window_index': windowIndex,
    'opens_at': opensAt,
    'closes_at': closesAt,
  };
}

class SupportPendingEstimate {
  const SupportPendingEstimate({
    required this.ticketId,
    required this.title,
    required this.status,
    required this.estimateId,
    required this.version,
    required this.description,
    required this.amount,
    required this.currency,
    this.createdAt,
  });

  final String ticketId;
  final String title;
  final String status;
  final String estimateId;
  final int version;
  final String description;
  final num amount;
  final String currency;
  final DateTime? createdAt;

  factory SupportPendingEstimate.fromJson(SupportJson json) {
    final amount = json['amount'];
    if (amount is! num && amount is! String) {
      throw const FormatException(
        'Campo amount inválido na resposta de suporte.',
      );
    }
    return SupportPendingEstimate(
      ticketId: _requiredString(json, 'ticket_id'),
      title: _requiredString(json, 'title'),
      status: _requiredString(json, 'status'),
      estimateId: _requiredString(json, 'estimate_id'),
      version: (json['version'] as num).toInt(),
      description: _requiredString(json, 'description'),
      amount: amount is num ? amount : num.parse(amount),
      currency: _requiredString(json, 'currency'),
      createdAt: _date(json, 'created_at'),
    );
  }
}

class SupportAttachment {
  const SupportAttachment({
    required this.id,
    required this.fileName,
    required this.contentType,
    required this.sizeBytes,
  });

  final String id;
  final String fileName;
  final String contentType;
  final int sizeBytes;

  factory SupportAttachment.fromJson(SupportJson json) => SupportAttachment(
    id: _requiredString(json, 'id'),
    fileName: _requiredString(json, 'file_name'),
    contentType: _requiredString(json, 'content_type'),
    sizeBytes: (json['size_bytes'] as num).toInt(),
  );
}

String _timeString(Object? value) {
  if (value is String && value.length >= 5) return value.substring(0, 5);
  throw const FormatException('Horário inválido na resposta de suporte.');
}

class SupportCategory {
  const SupportCategory({
    required this.id,
    required this.name,
    required this.code,
    this.description,
  });

  final String id;
  final String name;
  final String code;
  final String? description;

  factory SupportCategory.fromJson(SupportJson json) => SupportCategory(
    id: _requiredString(json, 'id'),
    name: _requiredString(json, 'name'),
    code: _requiredString(json, 'code'),
    description: json['description'] as String?,
  );
}

class SupportTicket {
  const SupportTicket({
    required this.id,
    required this.title,
    required this.description,
    required this.status,
    required this.priority,
    required this.categoryId,
    required this.customerAccountId,
    required this.createdAt,
    this.impact,
    this.systemArea,
    this.equipmentId,
    this.assignedToUserId,
    this.firstResponseAt,
    this.firstResponseDueAt,
    this.resolvedAt,
    this.closedAt,
  });

  final String id;
  final String title;
  final String description;
  final String status;
  final String priority;
  final String categoryId;
  final String customerAccountId;
  final String? impact;
  final String? systemArea;
  final String? equipmentId;
  final String? assignedToUserId;
  final DateTime? createdAt;
  final DateTime? firstResponseAt;
  final DateTime? firstResponseDueAt;
  final DateTime? resolvedAt;
  final DateTime? closedAt;

  factory SupportTicket.fromJson(SupportJson json) => SupportTicket(
    id: _requiredString(json, 'id'),
    title: _requiredString(json, 'title'),
    description: _requiredString(json, 'description'),
    status: _requiredString(json, 'status'),
    priority: _requiredString(json, 'priority'),
    categoryId: _requiredString(json, 'category_id'),
    customerAccountId: _requiredString(json, 'customer_account_id'),
    impact: json['impact'] as String?,
    systemArea: json['system_area'] as String?,
    equipmentId: json['equipment_id'] as String?,
    assignedToUserId: json['assigned_to_user_id'] as String?,
    createdAt: _date(json, 'created_at'),
    firstResponseAt: _date(json, 'first_response_at'),
    firstResponseDueAt: _date(json, 'first_response_due_at'),
    resolvedAt: _date(json, 'resolved_at'),
    closedAt: _date(json, 'closed_at'),
  );
}

class SupportEquipment {
  const SupportEquipment({
    required this.id,
    required this.description,
    this.serialNumber,
    this.status,
  });

  final String id;
  final String description;
  final String? serialNumber;
  final String? status;

  factory SupportEquipment.fromJson(SupportJson json) => SupportEquipment(
    id: _requiredString(json, 'id'),
    description: _requiredString(json, 'description'),
    serialNumber: json['serial_number'] as String?,
    status: json['status'] as String?,
  );
}

class SupportMessage {
  const SupportMessage({
    required this.id,
    required this.body,
    required this.actorKind,
    required this.isInternal,
    this.createdAt,
  });

  final String id;
  final String body;
  final String actorKind;
  final bool isInternal;
  final DateTime? createdAt;

  factory SupportMessage.fromJson(SupportJson json) => SupportMessage(
    id: _requiredString(json, 'id'),
    body: _requiredString(json, 'body'),
    actorKind: _requiredString(json, 'actor_kind'),
    isInternal: json['is_internal'] as bool? ?? false,
    createdAt: _date(json, 'created_at'),
  );
}

class SupportRepair {
  const SupportRepair({
    required this.id,
    required this.equipmentId,
    required this.stage,
    required this.description,
    this.partsNote,
    this.createdAt,
  });

  final String id;
  final String equipmentId;
  final String stage;
  final String description;
  final String? partsNote;
  final DateTime? createdAt;

  factory SupportRepair.fromJson(SupportJson json) => SupportRepair(
    id: _requiredString(json, 'id'),
    equipmentId: _requiredString(json, 'equipment_id'),
    stage: _requiredString(json, 'stage'),
    description: _requiredString(json, 'description'),
    partsNote: json['parts_note'] as String?,
    createdAt: _date(json, 'created_at'),
  );
}

class SupportEstimate {
  const SupportEstimate({
    required this.id,
    required this.version,
    required this.description,
    required this.amount,
    required this.currency,
    this.createdAt,
  });

  final String id;
  final int version;
  final num amount;
  final String currency;
  final String description;
  final DateTime? createdAt;

  factory SupportEstimate.fromJson(SupportJson json) {
    final amount = json['amount'];
    if (amount is! num && amount is! String) {
      throw const FormatException(
        'Campo amount inválido na resposta de suporte.',
      );
    }
    return SupportEstimate(
      id: _requiredString(json, 'id'),
      version: (json['version'] as num?)?.toInt() ?? 1,
      description: _requiredString(json, 'description'),
      amount: amount is num ? amount : num.parse(amount),
      currency: _requiredString(json, 'currency'),
      createdAt: _date(json, 'created_at'),
    );
  }
}
