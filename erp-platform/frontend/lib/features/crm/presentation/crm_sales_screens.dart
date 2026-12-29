import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../app/theme/app_spacing.dart';
import '../../../shared/components/app_empty_state.dart';
import '../../../shared/layouts/app_scaffold.dart';
import '../domain/crm_sales.dart';
import 'crm_sales_controller.dart';

class CrmLeadsScreen extends ConsumerStatefulWidget {
  const CrmLeadsScreen({super.key});
  @override
  ConsumerState<CrmLeadsScreen> createState() => _CrmLeadsScreenState();
}

class _CrmLeadsScreenState extends ConsumerState<CrmLeadsScreen> {
  final _search = TextEditingController();
  @override
  void dispose() {
    _search.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final sales = ref.watch(crmSalesControllerProvider);
    return AppScaffold(
      title: 'CRM - Leads',
      actions: [
        IconButton(
          tooltip: 'Novo lead',
          onPressed: () => _createLead(context),
          icon: const Icon(Icons.person_add_alt_1_outlined),
        ),
      ],
      body: Column(
        children: [
          Padding(
            padding: const EdgeInsets.all(AppSpacing.lg),
            child: TextField(
              controller: _search,
              onSubmitted: (_) => ref
                  .read(crmSalesControllerProvider.notifier)
                  .reload(search: _search.text.trim()),
              decoration: const InputDecoration(
                labelText: 'Buscar lead',
                prefixIcon: Icon(Icons.search),
              ),
            ),
          ),
          Expanded(
            child: sales.when(
              loading: () => const Center(child: CircularProgressIndicator()),
              error: (_, __) => _ErrorState(
                onRetry: () => ref.invalidate(crmSalesControllerProvider),
              ),
              data: (data) => data.leads.isEmpty
                  ? const AppEmptyState(
                      title: 'Nenhum lead encontrado',
                      message:
                          'Crie um lead para iniciar a qualificacao comercial.',
                    )
                  : LayoutBuilder(
                      builder: (context, constraints) =>
                          constraints.maxWidth >= 850
                          ? _LeadTable(items: data.leads)
                          : _LeadCards(items: data.leads),
                    ),
            ),
          ),
        ],
      ),
    );
  }

  Future<void> _createLead(BuildContext context) async {
    final form = await showDialog<_LeadFormResult>(
      context: context,
      builder: (_) => const _LeadDialog(),
    );
    if (form == null || !context.mounted) return;
    final created = await ref
        .read(crmSalesControllerProvider.notifier)
        .createLead(
          name: form.name,
          email: form.email,
          phone: form.phone,
          companyName: form.companyName,
          notes: form.notes,
        );
    if (!context.mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(
          created
              ? 'Lead criado com sucesso.'
              : 'Nao foi possivel criar o lead.',
        ),
      ),
    );
  }
}

class _LeadTable extends StatelessWidget {
  const _LeadTable({required this.items});
  final List<CrmLead> items;
  @override
  Widget build(BuildContext context) => SingleChildScrollView(
    padding: const EdgeInsets.all(AppSpacing.lg),
    child: DataTable(
      columns: const [
        DataColumn(label: Text('Nome')),
        DataColumn(label: Text('Contato')),
        DataColumn(label: Text('Empresa')),
        DataColumn(label: Text('Status')),
        DataColumn(label: Text('Cliente ERP')),
      ],
      rows: items
          .map(
            (lead) => DataRow(
              cells: [
                DataCell(Text(lead.name)),
                DataCell(Text(lead.email ?? lead.phone ?? '-')),
                DataCell(Text(lead.companyName ?? '-')),
                DataCell(Text(lead.status)),
                DataCell(
                  Text(lead.customerId == null ? 'Nao vinculado' : 'Vinculado'),
                ),
              ],
            ),
          )
          .toList(),
    ),
  );
}

class _LeadCards extends StatelessWidget {
  const _LeadCards({required this.items});
  final List<CrmLead> items;
  @override
  Widget build(BuildContext context) => ListView.separated(
    padding: const EdgeInsets.all(AppSpacing.md),
    itemCount: items.length,
    separatorBuilder: (_, __) => const SizedBox(height: AppSpacing.sm),
    itemBuilder: (_, index) {
      final lead = items[index];
      return Card(
        child: ListTile(
          leading: const Icon(Icons.person_search_outlined),
          title: Text(lead.name),
          subtitle: Text(
            '${lead.companyName ?? 'Sem empresa'} - ${lead.email ?? lead.phone ?? 'Sem contato'}',
          ),
          trailing: Text(lead.status),
        ),
      );
    },
  );
}

class CrmOpportunitiesScreen extends ConsumerWidget {
  const CrmOpportunitiesScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final sales = ref.watch(crmSalesControllerProvider);
    return AppScaffold(
      title: 'CRM - Oportunidades',
      body: sales.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (_, __) => _ErrorState(
          onRetry: () => ref.invalidate(crmSalesControllerProvider),
        ),
        data: (data) => data.opportunities.isEmpty
            ? const AppEmptyState(
                title: 'Nenhuma oportunidade encontrada',
                message:
                    'As oportunidades criadas a partir dos leads aparecerao aqui.',
              )
            : ListView.separated(
                padding: const EdgeInsets.all(AppSpacing.lg),
                itemCount: data.opportunities.length,
                separatorBuilder: (_, __) =>
                    const SizedBox(height: AppSpacing.sm),
                itemBuilder: (_, index) {
                  final item = data.opportunities[index];
                  return Card(
                    child: ListTile(
                      leading: const Icon(Icons.trending_up_outlined),
                      title: Text(item.name),
                      subtitle: Text(
                        'Status: ${item.status} - Valor: ${item.amount ?? '-'}',
                      ),
                      trailing: Text(item.stageId),
                    ),
                  );
                },
              ),
      ),
    );
  }
}

class CrmPipelineScreen extends ConsumerWidget {
  const CrmPipelineScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final sales = ref.watch(crmSalesControllerProvider);
    return AppScaffold(
      title: 'CRM - Funil',
      body: sales.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (_, __) => _ErrorState(
          onRetry: () => ref.invalidate(crmSalesControllerProvider),
        ),
        data: (data) {
          if (data.pipelines.isEmpty)
            return const AppEmptyState(
              title: 'Nenhum funil configurado',
              message: 'Configure um funil antes de movimentar oportunidades.',
            );
          final pipeline = data.pipelines.first;
          return LayoutBuilder(
            builder: (context, constraints) {
              final onMove = (CrmOpportunity item) =>
                  _move(context, ref, item, pipeline);
              return constraints.maxWidth >= 700
                  ? _DesktopBoard(
                      pipeline: pipeline,
                      opportunities: data.opportunities,
                      onMove: onMove,
                    )
                  : _MobileBoard(
                      pipeline: pipeline,
                      opportunities: data.opportunities,
                      onMove: onMove,
                    );
            },
          );
        },
      ),
    );
  }

  Future<void> _move(
    BuildContext context,
    WidgetRef ref,
    CrmOpportunity item,
    CrmPipeline pipeline,
  ) async {
    final stage = await showDialog<CrmPipelineStage>(
      context: context,
      builder: (_) => SimpleDialog(
        title: const Text('Mover oportunidade'),
        children: pipeline.stages
            .map(
              (stage) => SimpleDialogOption(
                onPressed: () => Navigator.pop(context, stage),
                child: Text(stage.name),
              ),
            )
            .toList(),
      ),
    );
    if (stage == null || !context.mounted) return;
    final ok = await ref
        .read(crmSalesControllerProvider.notifier)
        .moveOpportunity(item, stage.id);
    if (!context.mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(
          ok ? 'Etapa atualizada.' : 'Nao foi possivel atualizar a etapa.',
        ),
      ),
    );
  }
}

class _DesktopBoard extends StatelessWidget {
  const _DesktopBoard({
    required this.pipeline,
    required this.opportunities,
    required this.onMove,
  });
  final CrmPipeline pipeline;
  final List<CrmOpportunity> opportunities;
  final ValueChanged<CrmOpportunity> onMove;
  @override
  Widget build(BuildContext context) => SingleChildScrollView(
    padding: const EdgeInsets.all(AppSpacing.lg),
    scrollDirection: Axis.horizontal,
    child: Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: pipeline.stages
          .map(
            (stage) => SizedBox(
              width: 250,
              child: Card(
                margin: const EdgeInsets.all(AppSpacing.xs),
                child: Padding(
                  padding: const EdgeInsets.all(AppSpacing.sm),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        stage.name,
                        style: const TextStyle(fontWeight: FontWeight.bold),
                      ),
                      const SizedBox(height: AppSpacing.sm),
                      ...opportunities
                          .where((item) => item.stageId == stage.id)
                          .map(
                            (item) => Card(
                              child: ListTile(
                                dense: true,
                                title: Text(item.name),
                                subtitle: Text(item.amount ?? '-'),
                                onTap: () => onMove(item),
                              ),
                            ),
                          ),
                    ],
                  ),
                ),
              ),
            ),
          )
          .toList(),
    ),
  );
}

class _MobileBoard extends StatelessWidget {
  const _MobileBoard({
    required this.pipeline,
    required this.opportunities,
    required this.onMove,
  });
  final CrmPipeline pipeline;
  final List<CrmOpportunity> opportunities;
  final ValueChanged<CrmOpportunity> onMove;
  @override
  Widget build(BuildContext context) => ListView(
    padding: const EdgeInsets.all(AppSpacing.md),
    children: [
      Text(
        'Funil: ${pipeline.name}',
        style: Theme.of(context).textTheme.titleLarge,
      ),
      const SizedBox(height: AppSpacing.md),
      ...pipeline.stages.map(
        (stage) => ExpansionTile(
          title: Text(stage.name),
          children: opportunities
              .where((item) => item.stageId == stage.id)
              .map(
                (item) =>
                    ListTile(title: Text(item.name), onTap: () => onMove(item)),
              )
              .toList(),
        ),
      ),
    ],
  );
}

class CrmActivitiesScreen extends StatelessWidget {
  const CrmActivitiesScreen({super.key});
  @override
  Widget build(BuildContext context) => const AppScaffold(
    title: 'CRM - Atividades',
    body: AppEmptyState(
      title: 'Atividades',
      message:
          'A API atual permite criar atividades, mas ainda nao expoe listagem. A tela sera conectada quando o contrato de consulta estiver disponivel.',
    ),
  );
}

class _ErrorState extends StatelessWidget {
  const _ErrorState({required this.onRetry});
  final VoidCallback onRetry;
  @override
  Widget build(BuildContext context) => Center(
    child: Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        const Text('Nao foi possivel carregar os dados do CRM.'),
        const SizedBox(height: AppSpacing.md),
        OutlinedButton(
          onPressed: onRetry,
          child: const Text('Tentar novamente'),
        ),
      ],
    ),
  );
}

class _LeadFormResult {
  const _LeadFormResult(
    this.name,
    this.email,
    this.phone,
    this.companyName,
    this.notes,
  );
  final String name;
  final String? email;
  final String? phone;
  final String? companyName;
  final String? notes;
}

class _LeadDialog extends StatefulWidget {
  const _LeadDialog();
  @override
  State<_LeadDialog> createState() => _LeadDialogState();
}

class _LeadDialogState extends State<_LeadDialog> {
  final name = TextEditingController();
  final email = TextEditingController();
  final phone = TextEditingController();
  final company = TextEditingController();
  final notes = TextEditingController();
  @override
  void dispose() {
    name.dispose();
    email.dispose();
    phone.dispose();
    company.dispose();
    notes.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: const Text('Novo lead'),
    content: SizedBox(
      width: 460,
      child: SingleChildScrollView(
        child: Column(
          children: [
            _field(name, 'Nome'),
            _field(email, 'Email'),
            _field(phone, 'Telefone'),
            _field(company, 'Empresa'),
            _field(notes, 'Observacoes', maxLines: 3),
          ],
        ),
      ),
    ),
    actions: [
      TextButton(
        onPressed: () => Navigator.pop(context),
        child: const Text('Cancelar'),
      ),
      FilledButton(
        onPressed: name.text.trim().isEmpty
            ? null
            : () => Navigator.pop(
                context,
                _LeadFormResult(
                  name.text.trim(),
                  _optional(email),
                  _optional(phone),
                  _optional(company),
                  _optional(notes),
                ),
              ),
        child: const Text('Criar'),
      ),
    ],
  );
  String? _optional(TextEditingController controller) =>
      controller.text.trim().isEmpty ? null : controller.text.trim();
  Widget _field(
    TextEditingController controller,
    String label, {
    int maxLines = 1,
  }) => Padding(
    padding: const EdgeInsets.only(bottom: AppSpacing.sm),
    child: TextField(
      controller: controller,
      maxLines: maxLines,
      decoration: InputDecoration(labelText: label),
      onChanged: (_) => setState(() {}),
    ),
  );
}
