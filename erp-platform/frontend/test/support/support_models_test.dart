import 'package:flutter_test/flutter_test.dart';
import 'package:rigaud_tech_erp/features/support/domain/support_models.dart';

void main() {
  test('parses a support service description', () {
    final service = SupportCategory.fromJson({
      'id': 'service-id',
      'created_at': '2026-12-01T00:00:00Z',
      'code': 'EQUIPMENT',
      'name': 'Equipamentos',
      'description': 'Diagnóstico e manutenção.',
      'is_active': true,
    });

    expect(service.code, 'EQUIPMENT');
    expect(service.description, 'Diagnóstico e manutenção.');
  });

  test(
    'parses support ticket fields and nullable timestamps from model output',
    () {
      final ticket = SupportTicket.fromJson({
        'id': 'ticket-id',
        'customer_account_id': 'account-id',
        'category_id': 'category-id',
        'title': 'Cannot access stock',
        'description': 'The page is not loading.',
        'status': 'NEW',
        'priority': 'HIGH',
        'impact': 'Warehouse team blocked',
        'system_area': 'Inventory',
        'equipment_id': null,
        'assigned_to_user_id': null,
        'created_at': '2026-11-30T12:00:00Z',
        'first_response_at': null,
        'first_response_due_at': null,
        'resolved_at': null,
        'closed_at': null,
      });

      expect(ticket.customerAccountId, 'account-id');
      expect(ticket.title, 'Cannot access stock');
      expect(ticket.status, 'NEW');
      expect(ticket.createdAt, DateTime.parse('2026-11-30T12:00:00Z'));
      expect(ticket.firstResponseAt, isNull);
    },
  );

  test('parses decimal estimates returned as JSON numbers or strings', () {
    final estimate = SupportEstimate.fromJson({
      'id': 'estimate-id',
      'version': 3,
      'description': 'Replace the component',
      'amount': '125.50',
      'currency': 'BRL',
      'created_at': '2026-11-30T12:00:00Z',
    });

    expect(estimate.version, 3);
    expect(estimate.amount, 125.5);
  });

  test('rejects incomplete ticket responses instead of inventing defaults', () {
    expect(
      () => SupportTicket.fromJson({'id': 'ticket-id'}),
      throwsA(isA<FormatException>()),
    );
  });

  test('reads estimate authorization from the support actor response', () {
    final actor = SupportActor.fromJson({
      'actor_id': 'member-id',
      'actor_kind': 'erp',
      'role': 'business_approver',
      'customer_account_id': 'account-id',
      'is_staff': false,
      'can_view_account': false,
      'can_approve_estimates': true,
      'account_history_granted': false,
    });

    expect(actor.canApproveEstimates, isTrue);
    expect(actor.canViewAccount, isFalse);
    expect(actor.role, 'business_approver');
  });

  test('parses support company and identity listings without credentials', () {
    final company = SupportCompanyCandidate.fromJson({
      'id': 'company-id',
      'legal_name': 'Acme Serviços Ltda.',
      'trade_name': 'Acme',
      'document': '12345678000199',
    });
    final identity = SupportIdentity.fromJson({
      'id': 'identity-id',
      'created_at': '2026-12-01T00:00:00Z',
      'customer_account_id': 'account-id',
      'email': 'person@example.com',
      'display_name': 'Person',
      'is_active': true,
      'last_login_at': null,
    });

    expect(company.label, 'Acme · 12345678000199');
    expect(identity.email, 'person@example.com');
    expect(identity.isActive, isTrue);
  });

  test('parses only the fields exposed by the pending estimate summary', () {
    final estimate = SupportPendingEstimate.fromJson({
      'ticket_id': 'ticket-id',
      'title': 'Device repair',
      'status': 'AWAITING_ESTIMATE_APPROVAL',
      'estimate_id': 'estimate-id',
      'version': 2,
      'description': 'Replace damaged part',
      'amount': '74.50',
      'currency': 'BRL',
      'created_at': '2026-12-01T10:00:00Z',
    });

    expect(estimate.estimateId, 'estimate-id');
    expect(estimate.version, 2);
    expect(estimate.amount, 74.5);
  });
}
