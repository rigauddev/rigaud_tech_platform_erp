import 'package:flutter_test/flutter_test.dart';
import 'package:rigaud_tech_erp/features/crm/domain/crm_inbox.dart';

void main() {
  test('converte conversa com status, prioridade e responsável', () {
    final conversation = CrmConversation.fromJson({
      'id': 'conversation-1',
      'channel_account_id': 'channel-1',
      'external_contact_id': 'contact-1',
      'customer_id': 'customer-1',
      'assigned_to_user_id': 'user-1',
      'status': 'OPEN',
      'priority': 'HIGH',
    });

    expect(conversation.customerId, 'customer-1');
    expect(conversation.assignedToUserId, 'user-1');
    expect(conversation.priority, 'HIGH');
  });

  test('preserva a distinção entre nota interna e mensagem externa', () {
    final note = CrmMessage.fromJson({
      'id': 'message-1',
      'conversation_id': 'conversation-1',
      'direction': 'INTERNAL',
      'message_type': 'NOTE',
      'body': 'Retornar amanhã',
      'status': 'INTERNAL',
      'is_internal_note': true,
      'created_at': '2026-12-30T12:00:00Z',
    });

    expect(note.isInternalNote, isTrue);
    expect(note.messageType, 'NOTE');
    expect(note.body, 'Retornar amanhã');
  });
}
