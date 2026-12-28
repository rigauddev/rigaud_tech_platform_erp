import 'dart:typed_data';

import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../../app/config/app_config_provider.dart';
import '../../../app/router/app_routes.dart';
import '../../../core/localization/app_language.dart';
import '../data/support_api.dart';
import '../domain/support_models.dart';
import '../domain/support_selected_file.dart';
import 'support_labels.dart';
import 'support_widgets.dart';

const _statusTransitions = <String, List<String>>{
  'NEW': ['IN_PROGRESS', 'WAITING_FOR_CUSTOMER', 'WAITING_FOR_PARTS'],
  'IN_PROGRESS': [
    'WAITING_FOR_CUSTOMER',
    'WAITING_FOR_PARTS',
    'AWAITING_ESTIMATE_APPROVAL',
    'RESOLVED',
  ],
  'WAITING_FOR_CUSTOMER': ['IN_PROGRESS', 'RESOLVED'],
  'WAITING_FOR_PARTS': ['IN_PROGRESS', 'RESOLVED'],
  'AWAITING_ESTIMATE_APPROVAL': [
    'IN_PROGRESS',
    'WAITING_FOR_PARTS',
    'RESOLVED',
  ],
  'RESOLVED': ['IN_PROGRESS', 'CLOSED'],
};

class SupportTicketDetailScreen extends ConsumerStatefulWidget {
  const SupportTicketDetailScreen({
    required this.ticketId,
    this.staffView = false,
    this.individualSession = false,
    super.key,
  });

  final String ticketId;
  final bool staffView;
  final bool individualSession;

  @override
  ConsumerState<SupportTicketDetailScreen> createState() =>
      _SupportTicketDetailScreenState();
}

class _SupportTicketDetailScreenState
    extends ConsumerState<SupportTicketDetailScreen> {
  final _messageController = TextEditingController();
  SupportTicket? _ticket;
  List<SupportMessage> _messages = const [];
  List<SupportRepair> _repairs = const [];
  List<SupportEstimate> _estimates = const [];
  List<SupportAttachment> _ticketAttachments = const [];
  List<SupportSelectedFile> _attachments = const [];
  bool _internal = false;
  bool _loading = true;
  bool _saving = false;
  Object? _error;

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void dispose() {
    _messageController.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    final baseApi = ref.read(supportApiProvider);
    final scopedApi = widget.staffView || !widget.individualSession
        ? baseApi.forErpSession()
        : baseApi.forIndividualSession();
    try {
      final values = await Future.wait([
        scopedApi.getTicket(widget.ticketId),
        scopedApi.listMessages(widget.ticketId),
        scopedApi.listRepairs(widget.ticketId),
        scopedApi.listAttachments(widget.ticketId),
        widget.staffView
            ? scopedApi.listEstimates(widget.ticketId)
            : Future.value(const <SupportEstimate>[]),
      ]);
      if (!mounted) return;
      setState(() {
        _ticket = values[0] as SupportTicket;
        _messages = values[1] as List<SupportMessage>;
        _repairs = values[2] as List<SupportRepair>;
        _ticketAttachments = values[3] as List<SupportAttachment>;
        _estimates = values[4] as List<SupportEstimate>;
      });
    } catch (error) {
      if (mounted) setState(() => _error = error);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final labels = SupportLabels(ref.watch(appLanguageProvider));
    final ticket = _ticket;
    final title = ticket?.title ?? labels.tickets;
    return SupportScaffold(
      title: title,
      erpNavigation: !widget.individualSession,
      onBack: () => context.go(
        widget.staffView
            ? AppRoutes.supportTeam
            : widget.individualSession
            ? AppRoutes.supportIndividualPortal
            : AppRoutes.supportPortal,
      ),
      actions: [
        IconButton(
          tooltip: labels.refresh,
          onPressed: _loading ? null : _load,
          icon: const Icon(Icons.refresh),
        ),
      ],
      body: SupportContent(
        child: _loading
            ? supportBusy()
            : _error != null
            ? SupportError(
                message: supportErrorMessage(_error!, labels.noPermission),
                onRetry: _load,
              )
            : ticket == null
            ? SupportCard(child: Text(labels.noTickets))
            : Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  _ticketHeader(context, ticket, labels),
                  const SizedBox(height: 14),
                  if (widget.staffView) ...[
                    _statusCard(ticket, labels),
                    const SizedBox(height: 14),
                  ],
                  _messagesCard(ticket, labels),
                  const SizedBox(height: 14),
                  _repairsCard(ticket, labels),
                  if (widget.staffView) ...[
                    const SizedBox(height: 14),
                    _estimatesCard(ticket, labels),
                  ],
                ],
              ),
      ),
    );
  }

  Widget _ticketHeader(
    BuildContext context,
    SupportTicket ticket,
    SupportLabels labels,
  ) {
    final config = ref.watch(appConfigProvider);
    final whatsappNumber = config.supportWhatsappNumber.replaceAll(
      RegExp(r'\D'),
      '',
    );
    return SupportCard(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            ticket.title,
            style: Theme.of(
              context,
            ).textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.w700),
          ),
          const SizedBox(height: 8),
          Wrap(
            spacing: 10,
            runSpacing: 8,
            children: [
              _TicketTag(labels.statusLabel(ticket.status)),
              _TicketTag(labels.priorityLabel(ticket.priority)),
              _TicketTag(
                '${labels.pt ? 'Categoria' : 'Category'} · ${ticket.categoryId.substring(0, 8)}',
              ),
              _TicketTag(
                '${labels.created} · ${supportDate(ticket.createdAt)}',
              ),
              if (ticket.firstResponseDueAt != null)
                _TicketTag(
                  '${labels.pt ? 'Meta de resposta' : 'Response target'} · ${supportDate(ticket.firstResponseDueAt)}',
                ),
            ],
          ),
          const SizedBox(height: 14),
          Text(ticket.description),
          if (ticket.impact?.isNotEmpty == true) ...[
            const SizedBox(height: 12),
            Text('${labels.impact}: ${ticket.impact}'),
          ],
          if (ticket.systemArea?.isNotEmpty == true) ...[
            const SizedBox(height: 6),
            Text('${labels.area}: ${ticket.systemArea}'),
          ],
          if (ticket.assignedToUserId != null) ...[
            const SizedBox(height: 6),
            Text('${labels.assigned}: ${ticket.assignedToUserId}'),
          ],
          if (whatsappNumber.isNotEmpty) ...[
            const SizedBox(height: 12),
            OutlinedButton.icon(
              onPressed: () async {
                final uri = Uri.https('wa.me', '/$whatsappNumber', {
                  'text': labels.pt
                      ? 'Olá, preciso continuar o atendimento do chamado ${ticket.id}.'
                      : 'Hello, I need to continue support ticket ${ticket.id}.',
                });
                await launchUrl(uri, mode: LaunchMode.externalApplication);
              },
              icon: const Icon(Icons.open_in_new),
              label: Text(labels.whatsapp),
            ),
          ] else
            Padding(
              padding: const EdgeInsets.only(top: 10),
              child: Text(
                labels.noWhatsapp,
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ),
        ],
      ),
    );
  }

  Widget _statusCard(SupportTicket ticket, SupportLabels labels) {
    final nextStatuses = _statusTransitions[ticket.status] ?? const <String>[];
    final statuses = [ticket.status, ...nextStatuses];
    return SupportCard(
      child: Row(
        children: [
          Expanded(
            child: Text(
              labels.status,
              style: Theme.of(context).textTheme.titleMedium,
            ),
          ),
          DropdownButton<String>(
            value: ticket.status,
            items: statuses
                .map(
                  (status) => DropdownMenuItem(
                    value: status,
                    child: Text(labels.statusLabel(status)),
                  ),
                )
                .toList(),
            onChanged: nextStatuses.isEmpty
                ? null
                : (status) {
                    if (status != null && status != ticket.status) {
                      _changeStatus(status, labels);
                    }
                  },
          ),
        ],
      ),
    );
  }

  Widget _messagesCard(
    SupportTicket ticket,
    SupportLabels labels,
  ) => SupportCard(
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Text(
          labels.conversation,
          style: Theme.of(context).textTheme.titleLarge,
        ),
        const SizedBox(height: 12),
        if (_messages.isEmpty)
          Text(labels.pt ? 'Ainda não há mensagens.' : 'No messages yet.')
        else
          ..._messages.map(
            (message) => _MessageBubble(message: message, labels: labels),
          ),
        if (_ticketAttachments.isNotEmpty) ...[
          const Divider(height: 24),
          Text(
            labels.attachments,
            style: Theme.of(context).textTheme.titleMedium,
          ),
          const SizedBox(height: 6),
          ..._ticketAttachments.map(
            (attachment) => ListTile(
              contentPadding: EdgeInsets.zero,
              leading: Icon(
                _isImage(attachment.contentType)
                    ? Icons.image_outlined
                    : Icons.insert_drive_file_outlined,
              ),
              title: Text(attachment.fileName, overflow: TextOverflow.ellipsis),
              subtitle: Text(
                '${attachment.contentType} · ${(attachment.sizeBytes / 1024).ceil()} KB',
              ),
              trailing: IconButton(
                tooltip: labels.downloadAttachment,
                onPressed: _saving
                    ? null
                    : () => _downloadAttachment(attachment, labels),
                icon: const Icon(Icons.download_outlined),
              ),
              onTap: _isImage(attachment.contentType)
                  ? () => _previewAttachment(attachment, labels)
                  : null,
            ),
          ),
        ],
        const Divider(height: 28),
        TextField(
          controller: _messageController,
          minLines: 2,
          maxLines: 6,
          maxLength: 10000,
          decoration: InputDecoration(
            labelText: labels.messageHint,
            border: const OutlineInputBorder(),
          ),
        ),
        if (widget.staffView)
          SwitchListTile(
            contentPadding: EdgeInsets.zero,
            title: Text(labels.internalNote),
            value: _internal,
            onChanged: (value) => setState(() => _internal = value),
          ),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          crossAxisAlignment: WrapCrossAlignment.center,
          children: [
            OutlinedButton.icon(
              onPressed: _saving ? null : _pickMessageAttachments,
              icon: const Icon(Icons.attach_file),
              label: Text(labels.addFiles),
            ),
            FilledButton.icon(
              onPressed: _saving ? null : () => _sendMessage(ticket, labels),
              icon: _saving
                  ? const SizedBox.square(
                      dimension: 18,
                      child: CircularProgressIndicator(strokeWidth: 2),
                    )
                  : const Icon(Icons.send),
              label: Text(labels.send),
            ),
          ],
        ),
      ],
    ),
  );

  Widget _repairsCard(
    SupportTicket ticket,
    SupportLabels labels,
  ) => SupportCard(
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Row(
          children: [
            Expanded(
              child: Text(
                labels.repairs,
                style: Theme.of(context).textTheme.titleLarge,
              ),
            ),
            if (widget.staffView && ticket.equipmentId != null)
              OutlinedButton.icon(
                onPressed: _saving ? null : () => _createRepair(ticket, labels),
                icon: const Icon(Icons.build_outlined),
                label: Text(labels.addRepair),
              ),
          ],
        ),
        const SizedBox(height: 10),
        if (_repairs.isEmpty)
          Text(
            labels.pt ? 'Nenhuma atualização de reparo.' : 'No repair updates.',
          )
        else
          ..._repairs.map(
            (repair) => ListTile(
              contentPadding: EdgeInsets.zero,
              leading: const Icon(Icons.build_circle_outlined),
              title: Text(repair.stage),
              subtitle: Text(
                '${repair.description}${repair.partsNote?.isNotEmpty == true ? '\n${labels.partsNote}: ${repair.partsNote}' : ''}\n${supportDate(repair.createdAt)}',
              ),
            ),
          ),
        if (widget.staffView && ticket.equipmentId == null)
          Padding(
            padding: const EdgeInsets.only(top: 8),
            child: Text(
              labels.pt
                  ? 'Vincule um equipamento ao chamado antes de registrar reparos.'
                  : 'Link equipment to this ticket before recording repair updates.',
            ),
          ),
      ],
    ),
  );

  Widget _estimatesCard(SupportTicket ticket, SupportLabels labels) {
    final estimates = [..._estimates]
      ..sort((a, b) => a.version.compareTo(b.version));
    final latestId = estimates.isEmpty ? null : estimates.last.id;
    final canDecide =
        widget.staffView &&
        ticket.status == 'AWAITING_ESTIMATE_APPROVAL' &&
        latestId != null;
    return SupportCard(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Row(
            children: [
              Expanded(
                child: Text(
                  labels.estimates,
                  style: Theme.of(context).textTheme.titleLarge,
                ),
              ),
              if (widget.staffView)
                OutlinedButton.icon(
                  onPressed: _saving
                      ? null
                      : () => _createEstimate(ticket, labels),
                  icon: const Icon(Icons.request_quote_outlined),
                  label: Text(labels.newEstimate),
                ),
            ],
          ),
          const SizedBox(height: 10),
          if (estimates.isEmpty)
            Text(
              labels.pt ? 'Nenhum orçamento registrado.' : 'No estimates yet.',
            )
          else
            ...estimates.map(
              (estimate) => ListTile(
                contentPadding: EdgeInsets.zero,
                title: Text(
                  '${estimate.currency} ${estimate.amount.toStringAsFixed(2)} · v${estimate.version}',
                  style: const TextStyle(fontWeight: FontWeight.w700),
                ),
                subtitle: Text(estimate.description),
                trailing: canDecide && estimate.id == latestId
                    ? Wrap(
                        spacing: 4,
                        children: [
                          IconButton(
                            tooltip: labels.approve,
                            onPressed: _saving
                                ? null
                                : () => _decideEstimate(
                                    estimate,
                                    'APPROVED',
                                    labels,
                                  ),
                            icon: const Icon(Icons.check_circle_outline),
                          ),
                          IconButton(
                            tooltip: labels.reject,
                            onPressed: _saving
                                ? null
                                : () => _decideEstimate(
                                    estimate,
                                    'REJECTED',
                                    labels,
                                  ),
                            icon: const Icon(Icons.cancel_outlined),
                          ),
                        ],
                      )
                    : null,
              ),
            ),
        ],
      ),
    );
  }

  Future<void> _changeStatus(String status, SupportLabels labels) async {
    try {
      final api = ref.read(supportApiProvider);
      await (widget.staffView ? api.forErpSession() : api).updateStatus(
        widget.ticketId,
        status,
      );
      await _load();
    } catch (error) {
      _showError(error, labels);
    }
  }

  Future<void> _sendMessage(SupportTicket ticket, SupportLabels labels) async {
    final body = _messageController.text.trim();
    if (body.isEmpty && _attachments.isEmpty) return;
    setState(() {
      _saving = true;
      _error = null;
    });
    try {
      final api = ref.read(supportApiProvider);
      final scopedApi = widget.staffView || !widget.individualSession
          ? api.forErpSession()
          : api.forIndividualSession();
      final references = <SupportAttachmentReference>[];
      for (final file in _attachments) {
        final bytes = file.bytes;
        if (bytes.length > 10 * 1024 * 1024) {
          throw StateError(labels.uploadError);
        }
        references.add(
          await scopedApi.uploadAttachment(
            fileName: file.name,
            contentType: _contentType(file.name),
            bytes: bytes,
            ticketId: ticket.id,
          ),
        );
      }
      await scopedApi.sendMessage(
        ticketId: ticket.id,
        body: body.isEmpty
            ? (labels.pt ? 'Anexo enviado.' : 'Attachment sent.')
            : body,
        internal: _internal,
        attachmentIds: references.map((item) => item.id).toList(),
      );
      _messageController.clear();
      if (mounted) setState(() => _attachments = const []);
      await _load();
    } catch (error) {
      _showError(error, labels);
    } finally {
      if (mounted) setState(() => _saving = false);
    }
  }

  Future<void> _pickMessageAttachments() async {
    try {
      final result = await FilePicker.pickFiles(
        type: FileType.custom,
        allowedExtensions: const ['jpg', 'jpeg', 'png', 'webp', 'pdf', 'txt'],
      );
      if (result.isEmpty || !mounted) return;
      final selected = <SupportSelectedFile>[];
      for (final file in result) {
        final knownSize = file.lengthSync();
        if (knownSize != null && knownSize > 10 * 1024 * 1024) {
          continue;
        }
        final bytes = await file.readAsBytes();
        if (bytes.length <= 10 * 1024 * 1024 &&
            selected.length + _attachments.length < 10) {
          selected.add(SupportSelectedFile(name: file.name, bytes: bytes));
        }
      }
      setState(() {
        _attachments = [..._attachments, ...selected].take(10).toList();
      });
    } catch (error) {
      if (mounted) {
        _showError(error, SupportLabels(ref.read(appLanguageProvider)));
      }
    }
  }

  bool _isImage(String contentType) =>
      contentType == 'image/jpeg' ||
      contentType == 'image/png' ||
      contentType == 'image/webp';

  Future<List<int>> _loadAttachmentBytes(SupportAttachment attachment) {
    final baseApi = ref.read(supportApiProvider);
    final api = widget.staffView || !widget.individualSession
        ? baseApi.forErpSession()
        : baseApi.forIndividualSession();
    return api.downloadAttachment(attachment.id);
  }

  Future<void> _previewAttachment(
    SupportAttachment attachment,
    SupportLabels labels,
  ) async {
    try {
      final bytes = await _loadAttachmentBytes(attachment);
      if (!mounted) return;
      await showDialog<void>(
        context: context,
        builder: (context) => Dialog(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                Text(
                  attachment.fileName,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: Theme.of(context).textTheme.titleMedium,
                ),
                const SizedBox(height: 12),
                ConstrainedBox(
                  constraints: const BoxConstraints(
                    maxWidth: 720,
                    maxHeight: 600,
                  ),
                  child: Image.memory(
                    Uint8List.fromList(bytes),
                    fit: BoxFit.contain,
                  ),
                ),
              ],
            ),
          ),
        ),
      );
    } catch (error) {
      _showError(error, labels);
    }
  }

  Future<void> _downloadAttachment(
    SupportAttachment attachment,
    SupportLabels labels,
  ) async {
    setState(() => _saving = true);
    try {
      final bytes = await _loadAttachmentBytes(attachment);
      await FilePicker.saveFile(
        fileName: attachment.fileName,
        bytes: Uint8List.fromList(bytes),
        mimeType: attachment.contentType,
      );
    } catch (error) {
      _showError(error, labels);
    } finally {
      if (mounted) setState(() => _saving = false);
    }
  }

  Future<void> _createRepair(SupportTicket ticket, SupportLabels labels) async {
    final stage = TextEditingController();
    final description = TextEditingController();
    final parts = TextEditingController();
    final formKey = GlobalKey<FormState>();
    final result = await showDialog<List<String>>(
      context: context,
      builder: (context) => AlertDialog(
        title: Text(labels.addRepair),
        content: Form(
          key: formKey,
          child: SingleChildScrollView(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                TextFormField(
                  controller: stage,
                  maxLength: 40,
                  decoration: InputDecoration(labelText: labels.repairStage),
                  validator: _requiredValidator,
                ),
                TextFormField(
                  controller: description,
                  maxLength: 5000,
                  minLines: 2,
                  maxLines: 4,
                  decoration: InputDecoration(labelText: labels.description),
                  validator: _requiredValidator,
                ),
                TextFormField(
                  controller: parts,
                  maxLength: 500,
                  decoration: InputDecoration(labelText: labels.partsNote),
                ),
              ],
            ),
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: Text(labels.pt ? 'Cancelar' : 'Cancel'),
          ),
          FilledButton(
            onPressed: () {
              if (formKey.currentState!.validate()) {
                Navigator.pop(context, [
                  stage.text.trim(),
                  description.text.trim(),
                  parts.text.trim(),
                ]);
              }
            },
            child: Text(labels.addRepair),
          ),
        ],
      ),
    );
    final stageText = result?.firstOrNull;
    if (result != null && stageText != null && ticket.equipmentId != null) {
      try {
        await ref
            .read(supportApiProvider)
            .forErpSession()
            .createRepair(
              ticketId: ticket.id,
              equipmentId: ticket.equipmentId!,
              stage: result[0],
              description: result[1],
              partsNote: result[2].isEmpty ? null : result[2],
            );
        await _load();
      } catch (error) {
        _showError(error, labels);
      }
    }
    stage.dispose();
    description.dispose();
    parts.dispose();
  }

  Future<void> _createEstimate(
    SupportTicket ticket,
    SupportLabels labels,
  ) async {
    final description = TextEditingController();
    final amount = TextEditingController();
    final formKey = GlobalKey<FormState>();
    final result = await showDialog<List<String>>(
      context: context,
      builder: (context) => AlertDialog(
        title: Text(labels.newEstimate),
        content: Form(
          key: formKey,
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextFormField(
                controller: description,
                maxLength: 5000,
                minLines: 2,
                maxLines: 4,
                decoration: InputDecoration(labelText: labels.description),
                validator: _requiredValidator,
              ),
              TextFormField(
                controller: amount,
                keyboardType: const TextInputType.numberWithOptions(
                  decimal: true,
                ),
                decoration: const InputDecoration(labelText: 'BRL'),
                validator: (value) {
                  final parsed = num.tryParse(
                    (value ?? '').replaceAll(',', '.'),
                  );
                  return parsed == null || parsed < 0
                      ? (labels.pt
                            ? 'Informe um valor válido.'
                            : 'Enter a valid amount.')
                      : null;
                },
              ),
            ],
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: Text(labels.pt ? 'Cancelar' : 'Cancel'),
          ),
          FilledButton(
            onPressed: () {
              if (formKey.currentState!.validate()) {
                Navigator.pop(context, [
                  description.text.trim(),
                  amount.text.trim(),
                ]);
              }
            },
            child: Text(labels.newEstimate),
          ),
        ],
      ),
    );
    if (result != null) {
      try {
        await ref
            .read(supportApiProvider)
            .forErpSession()
            .createEstimate(
              ticketId: ticket.id,
              description: result[0],
              amount: result[1].replaceAll(',', '.'),
            );
        await _load();
      } catch (error) {
        _showError(error, labels);
      }
    }
    description.dispose();
    amount.dispose();
  }

  Future<void> _decideEstimate(
    SupportEstimate estimate,
    String decision,
    SupportLabels labels,
  ) async {
    final note = TextEditingController();
    final accepted = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: Text(decision == 'APPROVED' ? labels.approve : labels.reject),
        content: TextField(
          controller: note,
          maxLength: 500,
          maxLines: 3,
          decoration: InputDecoration(
            labelText: labels.pt ? 'Observação (opcional)' : 'Note (optional)',
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: Text(labels.pt ? 'Cancelar' : 'Cancel'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(context, true),
            child: Text(
              decision == 'APPROVED' ? labels.approve : labels.reject,
            ),
          ),
        ],
      ),
    );
    if (accepted == true) {
      try {
        final api = ref.read(supportApiProvider);
        final scopedApi = widget.staffView || !widget.individualSession
            ? api.forErpSession()
            : api.forIndividualSession();
        await scopedApi.decideEstimate(
          estimateId: estimate.id,
          decision: decision,
          note: note.text.trim().isEmpty ? null : note.text.trim(),
        );
        await _load();
      } catch (error) {
        _showError(error, labels);
      }
    }
    note.dispose();
  }

  String? _requiredValidator(String? value) =>
      value == null || value.trim().isEmpty ? 'Obrigatório' : null;

  String _contentType(String name) {
    switch (name.split('.').last.toLowerCase()) {
      case 'jpg':
      case 'jpeg':
        return 'image/jpeg';
      case 'png':
        return 'image/png';
      case 'webp':
        return 'image/webp';
      case 'pdf':
        return 'application/pdf';
      case 'txt':
        return 'text/plain';
      default:
        throw const FormatException('Tipo de arquivo não permitido.');
    }
  }

  void _showError(Object error, SupportLabels labels) {
    if (!mounted) return;
    setState(() => _error = error);
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(supportErrorMessage(error, labels.noPermission))),
    );
  }
}

class _MessageBubble extends StatelessWidget {
  const _MessageBubble({required this.message, required this.labels});

  final SupportMessage message;
  final SupportLabels labels;

  @override
  Widget build(BuildContext context) => Container(
    margin: const EdgeInsets.only(bottom: 10),
    padding: const EdgeInsets.all(14),
    decoration: BoxDecoration(
      color: message.isInternal
          ? const Color(0xFFFFF4E5)
          : const Color(0xFFF2F4F7),
      borderRadius: BorderRadius.circular(12),
    ),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Wrap(
          spacing: 8,
          children: [
            Text(
              message.actorKind,
              style: const TextStyle(fontWeight: FontWeight.w700),
            ),
            if (message.isInternal)
              Text(
                labels.internalNote,
                style: const TextStyle(fontWeight: FontWeight.w600),
              ),
            Text(
              supportDate(message.createdAt),
              style: Theme.of(context).textTheme.bodySmall,
            ),
          ],
        ),
        const SizedBox(height: 6),
        Text(message.body),
      ],
    ),
  );
}

class _TicketTag extends StatelessWidget {
  const _TicketTag(this.text);

  final String text;

  @override
  Widget build(BuildContext context) => DecoratedBox(
    decoration: BoxDecoration(
      color: const Color(0xFFF2F4F7),
      borderRadius: BorderRadius.circular(24),
    ),
    child: Padding(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
      child: Text(text, style: Theme.of(context).textTheme.labelSmall),
    ),
  );
}
