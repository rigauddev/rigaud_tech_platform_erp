import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../app/router/app_routes.dart';
import '../../../core/api/api_error.dart';
import '../../../core/localization/app_language.dart';
import '../data/support_api.dart';
import '../domain/support_selected_file.dart';
import '../domain/support_models.dart';
import 'support_labels.dart';
import 'support_widgets.dart';

class SupportTicketCreateScreen extends ConsumerStatefulWidget {
  const SupportTicketCreateScreen({
    this.individualSession = false,
    this.initialCategoryId,
    super.key,
  });

  final bool individualSession;
  final String? initialCategoryId;

  @override
  ConsumerState<SupportTicketCreateScreen> createState() =>
      _SupportTicketCreateScreenState();
}

class _SupportTicketCreateScreenState
    extends ConsumerState<SupportTicketCreateScreen> {
  final _formKey = GlobalKey<FormState>();
  final _title = TextEditingController();
  final _description = TextEditingController();
  final _impact = TextEditingController();
  final _area = TextEditingController();
  List<SupportCategory> _categories = const [];
  List<SupportEquipment> _equipment = const [];
  List<SupportSelectedFile> _files = const [];
  String? _categoryId;
  String? _equipmentId;
  String _priority = 'NORMAL';
  Object? _categoryError;
  Object? _equipmentError;
  bool _loading = true;
  bool _submitting = false;
  String? _error;
  SupportTicket? _createdTicket;

  @override
  void initState() {
    super.initState();
    _loadOptions();
  }

  @override
  void dispose() {
    _title.dispose();
    _description.dispose();
    _impact.dispose();
    _area.dispose();
    super.dispose();
  }

  Future<void> _loadOptions() async {
    setState(() {
      _loading = true;
      _categoryError = null;
      _equipmentError = null;
    });
    final baseApi = ref.read(supportApiProvider);
    final api = widget.individualSession
        ? baseApi.forIndividualSession()
        : baseApi.forErpSession();
    SupportActor? actor;
    try {
      actor = await api.getMe();
    } catch (error) {
      _categoryError = error;
    }
    try {
      _categories = await api.listCategories();
      if (_categories.any((item) => item.id == widget.initialCategoryId)) {
        _categoryId = widget.initialCategoryId;
      } else if (_categories.isNotEmpty) {
        _categoryId = _categories.first.id;
      }
    } catch (error) {
      _categoryError = error;
    }
    if (actor != null &&
        const {
          'individual',
          'business_requester',
          'business_admin',
          'business_manager',
        }.contains(actor.role)) {
      try {
        _equipment = await api.listEquipment();
      } catch (error) {
        _equipmentError = error;
      }
    }
    if (mounted) setState(() => _loading = false);
  }

  @override
  Widget build(BuildContext context) {
    final labels = SupportLabels(ref.watch(appLanguageProvider));
    return SupportScaffold(
      title: labels.newTicket,
      erpNavigation: !widget.individualSession,
      onBack: () => context.go(
        widget.individualSession
            ? AppRoutes.supportIndividualPortal
            : AppRoutes.supportPortal,
      ),
      body: SupportContent(
        child: _loading
            ? supportBusy()
            : Form(
                key: _formKey,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Text(
                      labels.newTicket,
                      style: Theme.of(context).textTheme.headlineSmall
                          ?.copyWith(fontWeight: FontWeight.w700),
                    ),
                    Text(
                      labels.ticketEstimateInfo,
                      style: Theme.of(context).textTheme.bodyMedium,
                    ),
                    const SizedBox(height: 18),
                    if (_categoryError != null)
                      SupportError(
                        message: supportErrorMessage(
                          _categoryError!,
                          labels.unknownError,
                        ),
                        onRetry: _loadOptions,
                      )
                    else if (_categories.isEmpty)
                      SupportCard(child: Text(labels.noCategories))
                    else
                      SupportCard(
                        child: Column(
                          children: [
                            TextFormField(
                              controller: _title,
                              maxLength: 180,
                              decoration: InputDecoration(
                                labelText: labels.ticketTitle,
                              ),
                              validator: (value) => _required(value, labels),
                            ),
                            const SizedBox(height: 12),
                            DropdownButtonFormField<String>(
                              initialValue: _categoryId,
                              decoration: InputDecoration(
                                labelText: labels.category,
                              ),
                              items: _categories
                                  .map(
                                    (category) => DropdownMenuItem(
                                      value: category.id,
                                      child: Text(category.name),
                                    ),
                                  )
                                  .toList(),
                              onChanged: (value) =>
                                  setState(() => _categoryId = value),
                              validator: (value) =>
                                  value == null ? labels.noCategories : null,
                            ),
                            const SizedBox(height: 12),
                            DropdownButtonFormField<String>(
                              initialValue: _priority,
                              decoration: InputDecoration(
                                labelText: labels.priority,
                              ),
                              items: const ['LOW', 'NORMAL', 'HIGH', 'URGENT']
                                  .map(
                                    (priority) => DropdownMenuItem(
                                      value: priority,
                                      child: Text(
                                        labels.priorityLabel(priority),
                                      ),
                                    ),
                                  )
                                  .toList(),
                              onChanged: (value) {
                                if (value != null) {
                                  setState(() => _priority = value);
                                }
                              },
                            ),
                            const SizedBox(height: 12),
                            TextFormField(
                              controller: _impact,
                              maxLength: 500,
                              maxLines: 2,
                              decoration: InputDecoration(
                                labelText: labels.impact,
                                hintText: labels.pt
                                    ? 'Quem ou o que foi afetado?'
                                    : 'Who or what is affected?',
                              ),
                            ),
                            const SizedBox(height: 12),
                            TextFormField(
                              controller: _description,
                              maxLength: 10000,
                              minLines: 4,
                              maxLines: 8,
                              decoration: InputDecoration(
                                labelText: labels.description,
                              ),
                              validator: (value) => _required(value, labels),
                            ),
                            const SizedBox(height: 12),
                            TextFormField(
                              controller: _area,
                              maxLength: 120,
                              decoration: InputDecoration(
                                labelText: labels.area,
                                hintText: labels.pt
                                    ? 'Ex.: Estoque, Financeiro, Caixa'
                                    : 'e.g. Inventory, Finance, Cashier',
                              ),
                            ),
                            const SizedBox(height: 12),
                            DropdownButtonFormField<String?>(
                              initialValue: _equipmentId,
                              decoration: InputDecoration(
                                labelText: labels.equipment,
                              ),
                              items: [
                                DropdownMenuItem<String?>(
                                  value: null,
                                  child: Text(labels.noEquipment),
                                ),
                                ..._equipment.map(
                                  (item) => DropdownMenuItem<String?>(
                                    value: item.id,
                                    child: Text(
                                      item.serialNumber == null
                                          ? item.description
                                          : '${item.description} · ${item.serialNumber}',
                                      overflow: TextOverflow.ellipsis,
                                    ),
                                  ),
                                ),
                              ],
                              onChanged: (value) =>
                                  setState(() => _equipmentId = value),
                            ),
                            if (_equipmentError != null) ...[
                              const SizedBox(height: 6),
                              Align(
                                alignment: Alignment.centerLeft,
                                child: Text(
                                  _equipmentError is ApiError &&
                                          (_equipmentError as ApiError)
                                                  .statusCode ==
                                              403
                                      ? labels.noEquipmentAccess
                                      : supportErrorMessage(
                                          _equipmentError!,
                                          labels.unknownError,
                                        ),
                                  style: Theme.of(context).textTheme.bodySmall,
                                ),
                              ),
                            ],
                          ],
                        ),
                      ),
                    const SizedBox(height: 14),
                    SupportCard(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            labels.attachments,
                            style: Theme.of(context).textTheme.titleMedium,
                          ),
                          const SizedBox(height: 10),
                          OutlinedButton.icon(
                            onPressed: _submitting ? null : _pickFiles,
                            icon: const Icon(Icons.attach_file),
                            label: Text(labels.addFiles),
                          ),
                          if (_files.isNotEmpty) ...[
                            const SizedBox(height: 8),
                            ..._files.map(
                              (file) => ListTile(
                                dense: true,
                                contentPadding: EdgeInsets.zero,
                                leading: const Icon(
                                  Icons.insert_drive_file_outlined,
                                ),
                                title: Text(
                                  file.name,
                                  overflow: TextOverflow.ellipsis,
                                ),
                                subtitle: Text(
                                  '${(file.size / 1024).ceil()} KB',
                                ),
                                trailing: IconButton(
                                  tooltip: labels.pt ? 'Remover' : 'Remove',
                                  onPressed: _submitting
                                      ? null
                                      : () => setState(
                                          () => _files = _files
                                              .where(
                                                (item) =>
                                                    item.name != file.name,
                                              )
                                              .toList(),
                                        ),
                                  icon: const Icon(Icons.close),
                                ),
                              ),
                            ),
                          ],
                        ],
                      ),
                    ),
                    if (_error != null) ...[
                      const SizedBox(height: 12),
                      SupportError(message: _error!),
                    ],
                    if (_createdTicket != null) ...[
                      const SizedBox(height: 12),
                      FilledButton.tonal(
                        onPressed: () => context.go(
                          AppRoutes.supportTicket(
                            _createdTicket!.id,
                            individual: widget.individualSession,
                          ),
                        ),
                        child: Text(
                          labels.pt
                              ? 'Abrir chamado ${_createdTicket!.id.substring(0, 8)}'
                              : 'Open ticket ${_createdTicket!.id.substring(0, 8)}',
                        ),
                      ),
                    ],
                    const SizedBox(height: 16),
                    FilledButton.icon(
                      onPressed: _submitting || _categories.isEmpty
                          ? null
                          : () => _submit(labels),
                      icon: _submitting
                          ? const SizedBox.square(
                              dimension: 18,
                              child: CircularProgressIndicator(strokeWidth: 2),
                            )
                          : const Icon(Icons.send_outlined),
                      label: Text(labels.createTicket),
                    ),
                  ],
                ),
              ),
      ),
    );
  }

  String? _required(String? value, SupportLabels labels) =>
      value == null || value.trim().isEmpty
      ? (labels.pt ? 'Obrigatório' : 'Required')
      : null;

  Future<void> _pickFiles() async {
    try {
      final result = await FilePicker.pickFiles(
        type: FileType.custom,
        allowedExtensions: const ['jpg', 'jpeg', 'png', 'webp', 'pdf', 'txt'],
      );
      if (result.isEmpty || !mounted) return;
      final supported = <SupportSelectedFile>[];
      var invalid = false;
      for (final file in result) {
        final knownSize = file.lengthSync();
        if (knownSize != null && knownSize > 10 * 1024 * 1024) {
          invalid = true;
          continue;
        }
        final bytes = await file.readAsBytes();
        if (bytes.length > 10 * 1024 * 1024) {
          invalid = true;
          continue;
        }
        if (supported.length + _files.length < 10) {
          supported.add(SupportSelectedFile(name: file.name, bytes: bytes));
        } else {
          invalid = true;
        }
      }
      setState(() {
        _files = [..._files, ...supported].take(10).toList();
        _error = !invalid
            ? null
            : (ref.read(appLanguageProvider) == AppLanguage.portuguese
                  ? 'Cada anexo deve ter até 10 MB e conter bytes disponíveis.'
                  : 'Each attachment must be at most 10 MB with readable bytes.');
      });
    } catch (error) {
      if (mounted) {
        setState(
          () => _error = supportErrorMessage(
            error,
            SupportLabels(ref.read(appLanguageProvider)).unknownError,
          ),
        );
      }
    }
  }

  Future<void> _submit(SupportLabels labels) async {
    if (!_formKey.currentState!.validate() || _categoryId == null) return;
    setState(() {
      _submitting = true;
      _error = null;
      _createdTicket = null;
    });
    SupportTicket? created;
    try {
      final baseApi = ref.read(supportApiProvider);
      final api = widget.individualSession
          ? baseApi.forIndividualSession()
          : baseApi.forErpSession();
      created = await api.createTicket({
        'category_id': _categoryId,
        'title': _title.text.trim(),
        'description': _description.text.trim(),
        'priority': _priority,
        'impact': _nullable(_impact.text),
        'system_area': _nullable(_area.text),
        'equipment_id': _equipmentId,
      });
      if (_files.isNotEmpty) {
        final attachments = <SupportAttachmentReference>[];
        for (final file in _files) {
          attachments.add(
            await api.uploadAttachment(
              fileName: file.name,
              contentType: _contentType(file.name),
              bytes: file.bytes,
              ticketId: created.id,
            ),
          );
        }
        await api.sendMessage(
          ticketId: created.id,
          body: labels.pt
              ? 'Anexos do chamado inicial.'
              : 'Initial ticket attachments.',
          attachmentIds: attachments.map((item) => item.id).toList(),
        );
      }
      if (mounted) {
        context.go(
          AppRoutes.supportTicket(
            created.id,
            individual: widget.individualSession,
          ),
        );
      }
    } catch (error) {
      if (mounted) {
        setState(() {
          _createdTicket = created;
          _error = supportErrorMessage(
            error,
            created == null ? labels.unknownError : labels.uploadError,
          );
        });
      }
    } finally {
      if (mounted) setState(() => _submitting = false);
    }
  }

  String? _nullable(String value) => value.trim().isEmpty ? null : value.trim();

  String _contentType(String fileName) {
    switch (fileName.split('.').last.toLowerCase()) {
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
}
