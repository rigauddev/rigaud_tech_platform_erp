import 'package:flutter_test/flutter_test.dart';
import 'package:rigaud_tech_erp/features/crm/domain/crm_sales.dart';

void main() {
  test('converte lead da API preservando vinculo com Customer', () {
    final lead = CrmLead.fromJson({
      'id': 'lead-1',
      'name': 'Maria',
      'status': 'QUALIFIED',
      'customer_id': 'customer-1',
      'company_name': 'Clinica Azul',
    });

    expect(lead.name, 'Maria');
    expect(lead.customerId, 'customer-1');
    expect(lead.companyName, 'Clinica Azul');
  });

  test('converte etapas e valor da oportunidade', () {
    final pipeline = CrmPipeline.fromJson({
      'id': 'pipeline-1',
      'name': 'Vendas',
      'stages': [
        {'id': 'stage-1', 'name': 'Novo', 'position': 1, 'is_closed': false},
      ],
    });
    final opportunity = CrmOpportunity.fromJson({
      'id': 'opportunity-1',
      'name': 'Contrato anual',
      'pipeline_id': 'pipeline-1',
      'stage_id': 'stage-1',
      'status': 'OPEN',
      'amount': 1200,
    });

    expect(pipeline.stages.single.name, 'Novo');
    expect(opportunity.amount, '1200');
  });
}
