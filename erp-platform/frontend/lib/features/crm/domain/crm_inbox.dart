import '../../users/domain/user.dart';

class CrmConversation {
  const CrmConversation({
    required this.id,
    required this.channelAccountId,
    required this.externalContactId,
    required this.status,
    required this.priority,
    this.customerId,
    this.assignedToUserId,
    this.subject,
    this.lastMessageAt,
  });

  final String id;
  final String channelAccountId;
  final String externalContactId;
  final String? customerId;
  final String? assignedToUserId;
  final String? subject;
  final String status;
  final String priority;
  final DateTime? lastMessageAt;

  factory CrmConversation.fromJson(Map<String, dynamic> json) {
    return CrmConversation(
      id: json['id'] as String? ?? '',
      channelAccountId: json['channel_account_id'] as String? ?? '',
      externalContactId: json['external_contact_id'] as String? ?? '',
      customerId: json['customer_id'] as String?,
      assignedToUserId: json['assigned_to_user_id'] as String?,
      subject: json['subject'] as String?,
      status: json['status'] as String? ?? 'OPEN',
      priority: json['priority'] as String? ?? 'NORMAL',
      lastMessageAt: DateTime.tryParse(
        json['last_message_at'] as String? ?? '',
      ),
    );
  }
}

class CrmMessage {
  const CrmMessage({
    required this.id,
    required this.conversationId,
    required this.direction,
    required this.messageType,
    required this.body,
    required this.status,
    required this.isInternalNote,
    required this.createdAt,
    this.externalMessageId,
    this.authorUserId,
  });

  final String id;
  final String conversationId;
  final String? externalMessageId;
  final String direction;
  final String messageType;
  final String body;
  final String status;
  final bool isInternalNote;
  final String? authorUserId;
  final DateTime? createdAt;

  factory CrmMessage.fromJson(Map<String, dynamic> json) {
    return CrmMessage(
      id: json['id'] as String? ?? '',
      conversationId: json['conversation_id'] as String? ?? '',
      externalMessageId: json['external_message_id'] as String?,
      direction: json['direction'] as String? ?? 'OUTBOUND',
      messageType: json['message_type'] as String? ?? 'TEXT',
      body: json['body'] as String? ?? '',
      status: json['status'] as String? ?? '',
      isInternalNote: json['is_internal_note'] as bool? ?? false,
      authorUserId: json['author_user_id'] as String?,
      createdAt: DateTime.tryParse(json['created_at'] as String? ?? ''),
    );
  }
}

class CrmInboxState {
  const CrmInboxState({
    this.conversations = const [],
    this.messages = const [],
    this.users = const [],
    this.selectedConversationId,
    this.messagesLoading = false,
  });

  final List<CrmConversation> conversations;
  final List<CrmMessage> messages;
  final List<UserProfile> users;
  final String? selectedConversationId;
  final bool messagesLoading;

  CrmConversation? get selectedConversation {
    for (final conversation in conversations) {
      if (conversation.id == selectedConversationId) return conversation;
    }
    return null;
  }

  CrmInboxState copyWith({
    List<CrmConversation>? conversations,
    List<CrmMessage>? messages,
    List<UserProfile>? users,
    String? selectedConversationId,
    bool clearSelection = false,
    bool? messagesLoading,
  }) {
    return CrmInboxState(
      conversations: conversations ?? this.conversations,
      messages: messages ?? this.messages,
      users: users ?? this.users,
      selectedConversationId: clearSelection
          ? null
          : selectedConversationId ?? this.selectedConversationId,
      messagesLoading: messagesLoading ?? this.messagesLoading,
    );
  }
}
