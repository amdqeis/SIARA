<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal chat-detail-modal" id="chat-detail-modal">
      <div class="modal-header">
        <div class="chat-detail-header-info">
          <div class="student-avatar" :style="{ background: chat.student_color }">
            {{ chat.student_initials }}
          </div>
          <div>
            <h3>{{ chat.student_name }}</h3>
            <span class="chat-meta">{{ chat.class_name }} · {{ chat.subject_name }} · {{ chat.date }}</span>
          </div>
        </div>
        <button class="btn-icon btn-ghost" @click="$emit('close')" aria-label="Tutup">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
        </button>
      </div>
      <div class="modal-body chat-messages">
        <div
          v-for="(msg, idx) in chat.messages"
          :key="idx"
          class="chat-message"
          :class="`message-${msg.sender}`"
        >
          <div class="message-avatar" v-if="msg.sender === 'student'" :style="{ background: chat.student_color }">
            {{ chat.student_initials }}
          </div>
          <div class="message-avatar ai-avatar" v-else>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2">
              <circle cx="12" cy="12" r="3"/><path d="M12 1v4M12 19v4M4.22 4.22l2.83 2.83M16.95 16.95l2.83 2.83M1 12h4M19 12h4M4.22 19.78l2.83-2.83M16.95 7.05l2.83-2.83"/>
            </svg>
          </div>
          <div class="message-bubble">
            <p class="message-text">{{ msg.text }}</p>
            <span class="message-time">{{ msg.time }}</span>
          </div>
        </div>
      </div>
      <div class="modal-footer">
        <SentimentBadge :sentiment="chat.sentiment" />
        <span class="chat-topic">Topik: {{ chat.topic }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import SentimentBadge from './SentimentBadge.vue'

defineProps({
  chat: { type: Object, required: true }
})
defineEmits(['close'])
</script>

<style scoped>
.chat-detail-modal {
  max-width: 640px;
  max-height: 85vh;
  display: flex;
  flex-direction: column;
}

.chat-detail-header-info {
  display: flex;
  align-items: center;
  gap: var(--space-3);
}

.student-avatar {
  width: 40px;
  height: 40px;
  border-radius: var(--radius-full);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-bold);
  flex-shrink: 0;
}

.chat-meta {
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
  padding: var(--space-5) var(--space-6);
}

.chat-message {
  display: flex;
  gap: var(--space-3);
  max-width: 90%;
}

.message-student {
  align-self: flex-end;
  flex-direction: row-reverse;
}

.message-ai {
  align-self: flex-start;
}

.message-avatar {
  flex-shrink: 0;
  width: 32px;
  height: 32px;
  border-radius: var(--radius-full);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 11px;
  font-weight: var(--font-weight-bold);
}

.ai-avatar {
  background: linear-gradient(135deg, var(--color-primary-600), var(--color-primary-800));
}

.message-bubble {
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-lg);
  max-width: 100%;
}

.message-student .message-bubble {
  background: var(--color-primary-50);
  border-bottom-right-radius: var(--radius-sm);
}

.message-ai .message-bubble {
  background: var(--color-gray-100);
  border-bottom-left-radius: var(--radius-sm);
}

.message-text {
  font-size: var(--font-size-sm);
  line-height: var(--line-height-relaxed);
  color: var(--text-primary);
}

.message-time {
  font-size: 10px;
  color: var(--text-tertiary);
  margin-top: 4px;
  display: block;
}

.modal-footer {
  justify-content: space-between;
}

.chat-topic {
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
}
</style>
