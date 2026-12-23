import 'package:flutter/material.dart';

import '../../../app/theme/app_colors.dart';
import '../../../app/theme/app_spacing.dart';
import '../../../shared/layouts/app_scaffold.dart';

class CrmFoundationScreen extends StatelessWidget {
  const CrmFoundationScreen({this.section = 'Visão geral', super.key});

  final String section;

  static const _sections = <String, _CrmSection>{
    'Visão geral': _CrmSection(
      Icons.dashboard_outlined,
      'Acompanhe a operação comercial e de atendimento em um só lugar.',
      'Os indicadores serão conectados às APIs do CRM nas próximas entregas.',
    ),
    'Leads': _CrmSection(
      Icons.person_search_outlined,
      'Organize potenciais clientes e acompanhe a qualificação.',
      'A lista de leads será conectada ao backend CRM na próxima etapa.',
    ),
    'Funis': _CrmSection(
      Icons.view_kanban_outlined,
      'Visualize etapas comerciais e movimentação das oportunidades.',
      'O Kanban será implementado depois da fundação visual.',
    ),
    'Oportunidades': _CrmSection(
      Icons.trending_up_outlined,
      'Gerencie negócios abertos, ganhos e perdas.',
      'As oportunidades já possuem API; a interface será entregue em task própria.',
    ),
    'Atividades': _CrmSection(
      Icons.task_alt_outlined,
      'Planeje retornos, reuniões e tarefas comerciais.',
      'A agenda de atividades será conectada posteriormente.',
    ),
    'Caixa de entrada': _CrmSection(
      Icons.inbox_outlined,
      'Centralize conversas, notas internas e atendimentos.',
      'A Inbox será construída sobre o backend de conversas já integrado.',
    ),
    'Respostas rápidas': _CrmSection(
      Icons.flash_on_outlined,
      'Reutilize respostas aprovadas durante o atendimento.',
      'Respostas rápidas ainda não possuem contrato backend.',
    ),
    'Canais': _CrmSection(
      Icons.hub_outlined,
      'Acompanhe WhatsApp Business e Instagram Messaging.',
      'A configuração dos canais permanece pendente até credenciais e validação Meta.',
    ),
    'Relatórios': _CrmSection(
      Icons.bar_chart_outlined,
      'Consulte indicadores comerciais e de atendimento.',
      'Relatórios serão criados somente após a aprovação das métricas e fórmulas.',
    ),
    'Configurações': _CrmSection(
      Icons.settings_outlined,
      'Configure o CRM respeitando empresa, filial e permissões do ERP.',
      'As configurações do CRM serão conectadas ao backend existente.',
    ),
  };

  @override
  Widget build(BuildContext context) {
    final data = _sections[section] ?? _sections['Visão geral']!;
    return AppScaffold(
      title: 'CRM',
      body: LayoutBuilder(
        builder: (context, constraints) {
          final compact = constraints.maxWidth < 720;
          return SingleChildScrollView(
            padding: EdgeInsets.all(compact ? AppSpacing.md : AppSpacing.xl),
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 1180),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  _CrmBreadcrumb(section: section),
                  const SizedBox(height: AppSpacing.xl),
                  _CrmHero(section: section, data: data),
                  const SizedBox(height: AppSpacing.xl),
                  if (section == 'Visão geral')
                    _OverviewCards(compact: compact)
                  else
                    _FoundationNotice(data: data),
                  const SizedBox(height: AppSpacing.xl),
                  _ScopeCard(compact: compact),
                ],
              ),
            ),
          );
        },
      ),
    );
  }
}

class _CrmSection {
  const _CrmSection(this.icon, this.description, this.message);
  final IconData icon;
  final String description;
  final String message;
}

class _CrmBreadcrumb extends StatelessWidget {
  const _CrmBreadcrumb({required this.section});
  final String section;

  @override
  Widget build(BuildContext context) => Row(
    children: [
      const Text('ERP'),
      const Padding(
        padding: EdgeInsets.symmetric(horizontal: AppSpacing.xs),
        child: Icon(Icons.chevron_right, size: 18),
      ),
      const Text('CRM'),
      const Padding(
        padding: EdgeInsets.symmetric(horizontal: AppSpacing.xs),
        child: Icon(Icons.chevron_right, size: 18),
      ),
      Text(section, style: const TextStyle(fontWeight: FontWeight.w600)),
    ],
  );
}

class _CrmHero extends StatelessWidget {
  const _CrmHero({required this.section, required this.data});
  final String section;
  final _CrmSection data;

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    return Card(
      color: colors.primary.withValues(alpha: 0.07),
      elevation: 0,
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.xl),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            CircleAvatar(
              backgroundColor: colors.primary,
              foregroundColor: Colors.white,
              child: Icon(data.icon),
            ),
            const SizedBox(width: AppSpacing.md),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    section,
                    style: Theme.of(context).textTheme.headlineMedium,
                  ),
                  const SizedBox(height: AppSpacing.xs),
                  Text(
                    data.description,
                    style: Theme.of(context).textTheme.bodyLarge,
                  ),
                ],
              ),
            ),
            const SizedBox(width: AppSpacing.md),
            const Chip(label: Text('Fundação visual')),
          ],
        ),
      ),
    );
  }
}

class _OverviewCards extends StatelessWidget {
  const _OverviewCards({required this.compact});
  final bool compact;

  @override
  Widget build(BuildContext context) {
    const items = [
      (
        'Leads',
        Icons.person_search_outlined,
        'API comercial pronta para a próxima tela.',
      ),
      (
        'Oportunidades',
        Icons.trending_up_outlined,
        'Funis e etapas já existem no backend.',
      ),
      (
        'Inbox',
        Icons.inbox_outlined,
        'Conversas internas prontas para ganhar interface.',
      ),
      (
        'Canais',
        Icons.hub_outlined,
        'Meta preparada para configuração segura.',
      ),
    ];
    return GridView.builder(
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      itemCount: items.length,
      gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
        crossAxisCount: compact ? 1 : 2,
        crossAxisSpacing: AppSpacing.md,
        mainAxisSpacing: AppSpacing.md,
        childAspectRatio: compact ? 4.2 : 3.2,
      ),
      itemBuilder: (context, index) {
        final item = items[index];
        return Card(
          child: ListTile(
            leading: Icon(item.$2, color: AppColors.brand),
            title: Text(item.$1),
            subtitle: Text(item.$3),
          ),
        );
      },
    );
  }
}

class _FoundationNotice extends StatelessWidget {
  const _FoundationNotice({required this.data});
  final _CrmSection data;

  @override
  Widget build(BuildContext context) => Card(
    child: Padding(
      padding: const EdgeInsets.all(AppSpacing.xl),
      child: Row(
        children: [
          Icon(
            Icons.info_outline,
            color: Theme.of(context).colorScheme.primary,
          ),
          const SizedBox(width: AppSpacing.md),
          Expanded(child: Text(data.message)),
        ],
      ),
    ),
  );
}

class _ScopeCard extends StatelessWidget {
  const _ScopeCard({required this.compact});
  final bool compact;

  @override
  Widget build(BuildContext context) => Card(
    child: Padding(
      padding: const EdgeInsets.all(AppSpacing.lg),
      child: Wrap(
        spacing: AppSpacing.lg,
        runSpacing: AppSpacing.md,
        children: [
          const _ScopeItem(
            icon: Icons.security_outlined,
            label: 'Sessão do ERP',
          ),
          const _ScopeItem(
            icon: Icons.business_outlined,
            label: 'Empresa atual',
          ),
          _ScopeItem(
            icon: Icons.devices_outlined,
            label: compact ? 'Layout responsivo' : 'Web e Windows',
          ),
          const _ScopeItem(
            icon: Icons.lock_outline,
            label: 'Permissões no backend',
          ),
        ],
      ),
    ),
  );
}

class _ScopeItem extends StatelessWidget {
  const _ScopeItem({required this.icon, required this.label});
  final IconData icon;
  final String label;

  @override
  Widget build(BuildContext context) => Row(
    mainAxisSize: MainAxisSize.min,
    children: [
      Icon(icon, size: 18, color: AppColors.success),
      const SizedBox(width: AppSpacing.xs),
      Text(label),
    ],
  );
}
