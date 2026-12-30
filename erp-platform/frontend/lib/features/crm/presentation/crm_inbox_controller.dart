import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../data/crm_inbox_remote_data_source.dart';
import '../domain/crm_inbox.dart';

final crmInboxControllerProvider =
    AsyncNotifierProvider<CrmInboxController, CrmInboxState>(
      CrmInboxController.new,
    );

class CrmInboxController extends AsyncNotifier<CrmInboxState> {
  CrmInboxRemoteDataSource get _source => ref.read(crmInboxDataSourceProvider);

  @override
  Future<CrmInboxState> build() async {
    final conversations = await _source.listConversations();
    final users = await ref.watch(crmInboxUsersProvider.future);
    return CrmInboxState(conversations: conversations, users: users);
  }

  Future<void> reload() async {
    final selectedId = state.value?.selectedConversationId;
    state = const AsyncLoading();
    state = await AsyncValue.guard(() async {
      final fresh = await build();
      if (selectedId == null) {
        return fresh;
      }
      return fresh.copyWith(selectedConversationId: selectedId);
    });
    if (selectedId != null && state.hasValue) {
      await selectConversation(selectedId);
    }
  }

  Future<void> selectConversation(String conversationId) async {
    final current = state.value;
    if (current == null) return;
    state = AsyncData(
      current.copyWith(
        selectedConversationId: conversationId,
        messages: const [],
        messagesLoading: true,
      ),
    );
    try {
      final messages = await _source.listMessages(conversationId);
      state = AsyncData(
        (state.value ?? current).copyWith(
          messages: messages,
          messagesLoading: false,
        ),
      );
    } catch (error, stackTrace) {
      state = AsyncError(error, stackTrace);
    }
  }

  Future<bool> send(String body, {required bool internalNote}) async {
    final current = state.value;
    final conversationId = current?.selectedConversationId;
    if (conversationId == null || body.trim().isEmpty) return false;
    try {
      final message = internalNote
          ? await _source.addNote(conversationId, body.trim())
          : await _source.sendMessage(conversationId, body.trim());
      final messages = [
        ...(current?.messages ?? const <CrmMessage>[]),
        message,
      ];
      state = AsyncData((state.value ?? current!).copyWith(messages: messages));
      await reload();
      return true;
    } catch (_) {
      return false;
    }
  }

  Future<bool> updateSelected({String? status, String? priority}) async {
    final conversation = state.value?.selectedConversation;
    if (conversation == null) return false;
    try {
      final updated = await _source.updateConversation(
        conversation.id,
        status: status,
        priority: priority,
      );
      final conversations = state.value!.conversations
          .map((item) => item.id == updated.id ? updated : item)
          .toList();
      state = AsyncData(state.value!.copyWith(conversations: conversations));
      return true;
    } catch (_) {
      return false;
    }
  }

  Future<bool> assign(String? userId) async {
    final conversation = state.value?.selectedConversation;
    if (conversation == null) return false;
    try {
      final updated = await _source.assignConversation(conversation.id, userId);
      final conversations = state.value!.conversations
          .map((item) => item.id == updated.id ? updated : item)
          .toList();
      state = AsyncData(state.value!.copyWith(conversations: conversations));
      return true;
    } catch (_) {
      return false;
    }
  }

  void clearSelection() {
    final current = state.value;
    if (current != null) {
      state = AsyncData(current.copyWith(clearSelection: true));
    }
  }
}
