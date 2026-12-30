import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../app/theme/app_colors.dart';
import '../../../app/theme/app_spacing.dart';
import '../../../shared/components/app_empty_state.dart';
import '../../../shared/layouts/app_scaffold.dart';
import '../domain/crm_inbox.dart';
import 'crm_inbox_controller.dart';

class CrmInboxScreen extends ConsumerWidget {
  const CrmInboxScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final inbox = ref.watch(crmInboxControllerProvider);
    return AppScaffold(
      title: 'CRM - Caixa de entrada',
      actions: [
        IconButton(
          tooltip: 'Atualizar',
          onPressed: () =>
              ref.read(crmInboxControllerProvider.notifier).reload(),
          icon: const Icon(Icons.refresh),
        ),
      ],
      body: inbox.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (_, __) => _InboxError(
          onRetry: () => ref.invalidate(crmInboxControllerProvider),
        ),
        data: (data) {
          if (data.conversations.isEmpty) {
            return const AppEmptyState(
              title: 'Nenhuma conversa encontrada',
              message:
                  'As conversas recebidas pelos canais conectados aparecerao aqui.',
            );
          }
          return LayoutBuilder(
            builder: (context, constraints) => constraints.maxWidth >= 1050
                ? _DesktopInbox(data: data)
                : _MobileInbox(data: data),
          );
        },
      ),
    );
  }
}

class _DesktopInbox extends ConsumerWidget {
  const _DesktopInbox({required this.data});
  final CrmInboxState data;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return Row(
      children: [
        SizedBox(width: 310, child: _ConversationList(data: data)),
        const VerticalDivider(width: 1),
        Expanded(child: _ConversationPanel(data: data)),
        const VerticalDivider(width: 1),
        SizedBox(width: 280, child: _ContextPanel(data: data)),
      ],
    );
  }
}

class _MobileInbox extends ConsumerWidget {
  const _MobileInbox({required this.data});
  final CrmInboxState data;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    if (data.selectedConversationId == null) {
      return _ConversationList(data: data);
    }
    return Column(
      children: [
        Align(
          alignment: Alignment.centerLeft,
          child: TextButton.icon(
            onPressed: () =>
                ref.read(crmInboxControllerProvider.notifier).clearSelection(),
            icon: const Icon(Icons.arrow_back),
            label: const Text('Conversas'),
          ),
        ),
        Expanded(child: _ConversationPanel(data: data, showContext: true)),
      ],
    );
  }
}

class _ConversationList extends ConsumerWidget {
  const _ConversationList({required this.data});
  final CrmInboxState data;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return ListView.separated(
      padding: const EdgeInsets.all(AppSpacing.sm),
      itemCount: data.conversations.length,
      separatorBuilder: (_, __) => const SizedBox(height: AppSpacing.xs),
      itemBuilder: (context, index) {
        final item = data.conversations[index];
        final selected = item.id == data.selectedConversationId;
        return Card(
          color: selected ? AppColors.brand.withValues(alpha: .08) : null,
          child: ListTile(
            selected: selected,
            leading: CircleAvatar(
              child: Icon(_channelIcon(item.channelAccountId)),
            ),
            title: Text(
              item.subject?.isNotEmpty == true
                  ? item.subject!
                  : item.externalContactId,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
            ),
            subtitle: Text(
              '${item.status} - ${item.priority}\n${item.lastMessageAt == null ? 'Sem mensagens' : _date(item.lastMessageAt!)}',
              maxLines: 2,
            ),
            isThreeLine: true,
            onTap: () => ref
                .read(crmInboxControllerProvider.notifier)
                .selectConversation(item.id),
          ),
        );
      },
    );
  }
}

class _ConversationPanel extends ConsumerStatefulWidget {
  const _ConversationPanel({required this.data, this.showContext = false});
  final CrmInboxState data;
  final bool showContext;

  @override
  ConsumerState<_ConversationPanel> createState() => _ConversationPanelState();
}

class _ConversationPanelState extends ConsumerState<_ConversationPanel> {
  final _composer = TextEditingController();
  bool _internalNote = false;

  @override
  void dispose() {
    _composer.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final conversation = widget.data.selectedConversation;
    if (conversation == null) {
      return const AppEmptyState(
        title: 'Selecione uma conversa',
        message: 'Escolha uma conversa para visualizar o historico.',
      );
    }
    return Column(
      children: [
        _ConversationHeader(conversation: conversation, data: widget.data),
        Expanded(
          child: widget.data.messagesLoading
              ? const Center(child: CircularProgressIndicator())
              : widget.data.messages.isEmpty
              ? const AppEmptyState(
                  title: 'Sem mensagens',
                  message: 'Ainda nao existem mensagens nesta conversa.',
                )
              : ListView.builder(
                  padding: const EdgeInsets.all(AppSpacing.lg),
                  itemCount: widget.data.messages.length,
                  itemBuilder: (_, index) =>
                      _MessageBubble(message: widget.data.messages[index]),
                ),
        ),
        _Composer(
          controller: _composer,
          internalNote: _internalNote,
          onModeChanged: (value) => setState(() => _internalNote = value),
          onSend: _send,
        ),
        if (widget.showContext) _ContextPanel(data: widget.data),
      ],
    );
  }

  Future<void> _send() async {
    final body = _composer.text.trim();
    if (body.isEmpty) return;
    final ok = await ref
        .read(crmInboxControllerProvider.notifier)
        .send(body, internalNote: _internalNote);
    if (!mounted) return;
    if (ok) {
      _composer.clear();
    } else {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text(
            'Nao foi possivel enviar. A mensagem nao foi confirmada pelo servidor.',
          ),
        ),
      );
    }
  }
}

class _ConversationHeader extends ConsumerWidget {
  const _ConversationHeader({required this.conversation, required this.data});
  final CrmConversation conversation;
  final CrmInboxState data;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final controller = ref.read(crmInboxControllerProvider.notifier);
    return Padding(
      padding: const EdgeInsets.all(AppSpacing.md),
      child: Wrap(
        spacing: AppSpacing.sm,
        runSpacing: AppSpacing.sm,
        crossAxisAlignment: WrapCrossAlignment.center,
        children: [
          Text(
            conversation.subject?.isNotEmpty == true
                ? conversation.subject!
                : conversation.externalContactId,
            style: Theme.of(context).textTheme.titleMedium,
          ),
          _SelectField(
            value: conversation.status,
            values: const ['OPEN', 'PENDING', 'CLOSED'],
            onChanged: (value) => controller.updateSelected(status: value),
          ),
          _SelectField(
            value: conversation.priority,
            values: const ['LOW', 'NORMAL', 'HIGH', 'URGENT'],
            onChanged: (value) => controller.updateSelected(priority: value),
          ),
          SizedBox(
            width: 190,
            child: DropdownButtonFormField<String?>(
              value: conversation.assignedToUserId,
              decoration: const InputDecoration(
                labelText: 'Responsavel',
                isDense: true,
              ),
              items: [
                const DropdownMenuItem<String?>(
                  value: null,
                  child: Text('Sem responsavel'),
                ),
                ...data.users.map(
                  (user) => DropdownMenuItem<String?>(
                    value: user.id,
                    child: Text(user.title, overflow: TextOverflow.ellipsis),
                  ),
                ),
              ],
              onChanged: (value) => controller.assign(value),
            ),
          ),
        ],
      ),
    );
  }
}

class _MessageBubble extends StatelessWidget {
  const _MessageBubble({required this.message});
  final CrmMessage message;

  @override
  Widget build(BuildContext context) {
    final note = message.isInternalNote;
    final outbound = message.direction == 'OUTBOUND';
    return Align(
      alignment: outbound ? Alignment.centerRight : Alignment.centerLeft,
      child: Container(
        constraints: const BoxConstraints(maxWidth: 600),
        margin: const EdgeInsets.only(bottom: AppSpacing.sm),
        padding: const EdgeInsets.all(AppSpacing.md),
        decoration: BoxDecoration(
          color: note
              ? Colors.amber.shade50
              : outbound
              ? AppColors.brand.withValues(alpha: .12)
              : Colors.grey.shade100,
          borderRadius: BorderRadius.circular(12),
          border: note ? Border.all(color: Colors.amber.shade300) : null,
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              note
                  ? 'Nota interna'
                  : outbound
                  ? 'Enviada - ${message.status}'
                  : 'Recebida',
              style: Theme.of(context).textTheme.labelSmall,
            ),
            const SizedBox(height: AppSpacing.xs),
            Text(message.body),
            if (message.createdAt != null) ...[
              const SizedBox(height: AppSpacing.xs),
              Text(
                _date(message.createdAt!),
                style: Theme.of(context).textTheme.labelSmall,
              ),
            ],
          ],
        ),
      ),
    );
  }
}

class _Composer extends StatelessWidget {
  const _Composer({
    required this.controller,
    required this.internalNote,
    required this.onModeChanged,
    required this.onSend,
  });
  final TextEditingController controller;
  final bool internalNote;
  final ValueChanged<bool> onModeChanged;
  final VoidCallback onSend;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.all(AppSpacing.md),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.end,
        children: [
          Expanded(
            child: TextField(
              controller: controller,
              minLines: 1,
              maxLines: 4,
              decoration: InputDecoration(
                labelText: internalNote
                    ? 'Nota interna'
                    : 'Responder ao cliente',
                border: const OutlineInputBorder(),
              ),
            ),
          ),
          const SizedBox(width: AppSpacing.sm),
          Column(
            children: [
              Switch(value: internalNote, onChanged: onModeChanged),
              Text(
                internalNote ? 'Nota' : 'Resposta',
                style: Theme.of(context).textTheme.labelSmall,
              ),
            ],
          ),
          IconButton.filled(
            tooltip: 'Enviar',
            onPressed: onSend,
            icon: const Icon(Icons.send_outlined),
          ),
        ],
      ),
    );
  }
}

class _ContextPanel extends StatelessWidget {
  const _ContextPanel({required this.data});
  final CrmInboxState data;

  @override
  Widget build(BuildContext context) {
    final item = data.selectedConversation;
    if (item == null) return const SizedBox.shrink();
    return Card(
      margin: const EdgeInsets.all(AppSpacing.md),
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.md),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          mainAxisSize: MainAxisSize.min,
          children: [
            Text('Contexto', style: Theme.of(context).textTheme.titleMedium),
            const SizedBox(height: AppSpacing.sm),
            Text('Contato externo\n${item.externalContactId}'),
            const SizedBox(height: AppSpacing.sm),
            Text('Cliente ERP\n${item.customerId ?? 'Nao vinculado'}'),
            const SizedBox(height: AppSpacing.sm),
            Text('Canal\n${item.channelAccountId}'),
            const SizedBox(height: AppSpacing.sm),
            const Text(
              'Leads, oportunidades e chamados relacionados permanecem acessiveis nos modulos correspondentes.',
            ),
          ],
        ),
      ),
    );
  }
}

class _SelectField extends StatelessWidget {
  const _SelectField({
    required this.value,
    required this.values,
    required this.onChanged,
  });
  final String value;
  final List<String> values;
  final ValueChanged<String?> onChanged;
  @override
  Widget build(BuildContext context) => DropdownButton<String>(
    value: values.contains(value) ? value : values.first,
    items: values
        .map((item) => DropdownMenuItem(value: item, child: Text(item)))
        .toList(),
    onChanged: onChanged,
  );
}

class _InboxError extends StatelessWidget {
  const _InboxError({required this.onRetry});
  final VoidCallback onRetry;
  @override
  Widget build(BuildContext context) => Center(
    child: Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        const Text('Nao foi possivel carregar a caixa de entrada.'),
        const SizedBox(height: AppSpacing.md),
        OutlinedButton(
          onPressed: onRetry,
          child: const Text('Tentar novamente'),
        ),
      ],
    ),
  );
}

IconData _channelIcon(String value) => value.toLowerCase().contains('instagram')
    ? Icons.camera_alt_outlined
    : value.toLowerCase().contains('whatsapp')
    ? Icons.chat_outlined
    : Icons.forum_outlined;
String _date(DateTime value) =>
    '${value.day.toString().padLeft(2, '0')}/${value.month.toString().padLeft(2, '0')} ${value.hour.toString().padLeft(2, '0')}:${value.minute.toString().padLeft(2, '0')}';
