<template>
  <div class="chat-page">
    <!-- Chat Main Area -->
    <div class="chat-main">
      <!-- Chat Header -->
      <header class="chat-header stagger-item" style="--delay: 0">
        <div class="chat-header-left">
          <h1 class="chat-title">Tanya Asisten AI</h1>
        </div>
        <div class="chat-header-right">
          <div class="header-avatar">
            <span>BS</span>
          </div>
        </div>
      </header>

      <!-- Messages Area -->
      <div class="messages-area" ref="messagesContainer" id="messages-area">
        <!-- Date separator -->
        <div v-if="messages.length > 0" class="date-separator">
          <span>{{ currentDate }}</span>
        </div>

        <TransitionGroup name="msg" tag="div" class="messages-list">
          <!-- AI Message -->
          <div v-for="msg in messages" :key="msg.id"
            :class="[
              'message-group',
              msg.role === 'ai' ? 'message-ai' : 'message-user'
            ]"
          >
            <!-- AI layout -->
            <template v-if="msg.role === 'ai'">
              <div class="ai-avatar">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                  <path d="M12 2L2 7L12 12L22 7L12 2Z" fill="white"/>
                  <path d="M2 17L12 22L22 17" stroke="white" stroke-width="2" stroke-linecap="round"/>
                  <path d="M2 12L12 17L22 12" stroke="white" stroke-width="2" stroke-linecap="round"/>
                </svg>
              </div>
              <div class="message-content-wrapper">
                <span class="message-sender-label">Asisten AI</span>
                <div class="message-bubble message-bubble--ai">
                  <div class="message-text" v-html="formatMessage(msg.content)"></div>
                </div>
              </div>
            </template>

            <!-- User layout -->
            <template v-else>
              <div class="message-content-wrapper message-content-wrapper--user">
                <span class="message-sender-label message-sender-label--user">Kamu</span>
                <div class="message-bubble message-bubble--user">
                  <p class="message-text">{{ msg.content }}</p>
                </div>
              </div>
              <div class="user-avatar-msg">
                <span>BS</span>
              </div>
            </template>
          </div>
        </TransitionGroup>

        <!-- Typing indicator -->
        <Transition name="typing-fade">
          <div v-if="isTyping" class="message-group message-ai" id="typing-indicator">
            <div class="ai-avatar">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M12 2L2 7L12 12L22 7L12 2Z" fill="white"/>
                <path d="M2 17L12 22L22 17" stroke="white" stroke-width="2" stroke-linecap="round"/>
                <path d="M2 12L12 17L22 12" stroke="white" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </div>
            <div class="message-content-wrapper">
              <span class="message-sender-label">Asisten AI</span>
              <div class="message-bubble message-bubble--ai typing-bubble">
                <span class="dot"></span>
                <span class="dot"></span>
                <span class="dot"></span>
              </div>
            </div>
          </div>
        </Transition>
      </div>

      <!-- Input Area -->
      <div class="input-area stagger-item" style="--delay: 1">
        <!-- Subject filter chips -->
        <div class="subject-chips">
          <button
            v-for="subj in subjects"
            :key="subj.id"
            class="chip"
            :class="{ 'chip--active': selectedSubject === subj.id }"
            :id="`chip-${subj.id}`"
            @click="selectSubject(subj.id)"
          >
            {{ subj.name }}
          </button>
        </div>

        <!-- Text Input -->
        <div class="input-box">
          <textarea
            v-model="inputText"
            class="chat-input"
            id="chat-input"
            placeholder="Tanyakan materi pelajaranmu di sini..."
            rows="1"
            @keydown.enter.exact.prevent="sendMessage"
            @input="autoResize"
            ref="inputRef"
          ></textarea>
          <button
            class="btn-send"
            id="btn-send"
            :disabled="!inputText.trim() || isTyping"
            @click="sendMessage"
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <line x1="22" y1="2" x2="11" y2="13"/>
              <polygon points="22 2 15 22 11 13 2 9 22 2"/>
            </svg>
          </button>
        </div>
      </div>
    </div>

    <!-- Sidebar Info -->
    <aside class="chat-sidebar">
      <!-- Quota Info -->
      <div class="quota-card stagger-item" style="--delay: 1">
        <p class="quota-title">Sisa Kuota Harian</p>
        <div class="quota-gauge">
          <svg class="quota-svg" viewBox="0 0 80 80">
            <circle class="quota-track" cx="40" cy="40" r="32"/>
            <circle
              class="quota-fill"
              cx="40" cy="40" r="32"
              :stroke-dasharray="quotaCircumference"
              :stroke-dashoffset="quotaDashOffset"
            />
          </svg>
          <div class="quota-center">
            <span class="quota-num">{{ chatLimit.remaining }}</span>
            <span class="quota-denom">/ {{ chatLimit.total }}</span>
          </div>
        </div>
        <p class="quota-desc">
          Kamu punya <strong>{{ chatLimit.remaining }} pertanyaan</strong> tersisa hari ini.
        </p>
      </div>

      <!-- Tips Card -->
      <div class="tips-card stagger-item" style="--delay: 2">
        <div class="tips-icon">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="10"/>
            <line x1="12" y1="8" x2="12" y2="12"/>
            <line x1="12" y1="16" x2="12.01" y2="16"/>
          </svg>
        </div>
        <div class="tips-text">
          <p class="tips-title">Tips</p>
          <p class="tips-desc">Pilih mata pelajaran sebelum bertanya agar AI memberikan jawaban yang lebih relevan.</p>
        </div>
      </div>
    </aside>
  </div>
</template>

<script setup>
import { ref, computed, nextTick, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import {
  listStudentSubjects,
  getChatLimit,
  createChatSession,
  getChatSession,
  sendMessage as sendApiMessage
} from '@/api/chat'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const messagesContainer = ref(null)
const inputRef = ref(null)
const inputText = ref('')
const isTyping = ref(false)
const loading = ref(false)

const currentDate = new Date().toLocaleDateString('id-ID', {
  weekday: 'long',
  year: 'numeric',
  month: 'long',
  day: 'numeric'
})

const chatLimit = ref({ remaining: 0, total: 0 })

const quotaCircumference = computed(() => 2 * Math.PI * 32)
const quotaDashOffset = computed(() => {
  const remaining = chatLimit.value.remaining ?? 0
  const total = chatLimit.value.total ?? 0
  const pct = total > 0 ? remaining / total : 0
  return quotaCircumference.value * (1 - pct)
})

const subjects = ref([])
const selectedSubject = ref(null)
const activeSessionId = ref(null)
const messages = ref([])

// Load session or welcome message
async function loadSessionOrWelcome() {
  loading.value = true
  try {
    if (route.query.session) {
      activeSessionId.value = Number(route.query.session)
      const session = await getChatSession(activeSessionId.value)
      selectedSubject.value = session.subject_id
      messages.value = (session.messages || []).map(m => ({
        id: m.id,
        role: m.sender_type === 'ai' ? 'ai' : 'user',
        content: m.message
      }))
    } else {
      activeSessionId.value = null
      if (route.query.subject) {
        const match = subjects.value.find(s => String(s.id) === String(route.query.subject) || s.name.toLowerCase() === String(route.query.subject).toLowerCase())
        selectedSubject.value = match ? match.id : (subjects.value[0]?.id || null)
      } else {
        selectedSubject.value = subjects.value[0]?.id || null
      }
      setInitialAIWelcome()
    }
  } catch (err) {
    console.error('Failed to load session:', err)
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

onMounted(async () => {
  loading.value = true
  try {
    // 1. Fetch subjects and limits
    const [subjectsData, limitData] = await Promise.all([
      listStudentSubjects().catch(() => []),
      getChatLimit().catch(() => null)
    ])
    subjects.value = subjectsData
    if (limitData) {
      chatLimit.value = {
        remaining: limitData.remaining ?? 0,
        total: limitData.limit_count ?? 0
      }
    }

    // 2. Determine subject & session
    await loadSessionOrWelcome()
  } catch (err) {
    console.error('Failed to load chat view:', err)
    messages.value.push({
      id: 'load-error',
      role: 'ai',
      content: `Maaf, terjadi masalah saat memuat chat: **${err.message || 'Gagal terhubung ke server'}**. Coba muat ulang halaman.`
    })
  } finally {
    loading.value = false
  }
})

// Watch for changes to the route session query parameter
watch(
  () => route.query.session,
  async (newSession) => {
    if (Number(newSession) !== activeSessionId.value) {
      await loadSessionOrWelcome()
    }
  }
)

function setInitialAIWelcome() {
  const currentSubjName = subjects.value.find(s => s.id === selectedSubject.value)?.name || 'materi'
  messages.value = [
    {
      id: 'welcome',
      role: 'ai',
      content: `Halo! Aku Asisten AI dari Arrafi. Ada materi **${currentSubjName}** yang bikin kamu bingung hari ini?`
    }
  ]
}

function formatMessage(text) {
  if (!text) return ''

  let html = text

  // ── Step 1: Strip LaTeX notation (fallback if AI still uses $...$) ──
  // Convert LaTeX commands to Unicode BEFORE stripping dollar signs
  html = html.replace(/\\times/g, '×')
  html = html.replace(/\\div/g, '÷')
  html = html.replace(/\\cdot/g, '·')
  html = html.replace(/\\pi/g, 'π')
  html = html.replace(/\\geq/g, '≥')
  html = html.replace(/\\leq/g, '≤')
  html = html.replace(/\\neq/g, '≠')
  html = html.replace(/\\approx/g, '≈')
  html = html.replace(/\\pm/g, '±')
  html = html.replace(/\\infty/g, '∞')
  html = html.replace(/\\sqrt\{([^}]*)\}/g, '√($1)')
  html = html.replace(/\\frac\{([^}]*)\}\{([^}]*)\}/g, '$1/$2')
  // Strip display-math $$...$$ first (greedy-safe via non-greedy match)
  html = html.replace(/\$\$([\s\S]*?)\$\$/g, '$1')
  // Strip inline-math $...$
  html = html.replace(/\$([^\$\n]+?)\$/g, '$1')
  // Clean leftover LaTeX braces from ^{} and _{}
  html = html.replace(/\^\{([^}]*)\}/g, '$1')
  html = html.replace(/_\{([^}]*)\}/g, '$1')

  // ── Step 2: Process block-level elements line by line ──
  const lines = html.split('\n')
  const outputLines = []
  let inOl = false
  let inUl = false

  for (let i = 0; i < lines.length; i++) {
    let line = lines[i]

    // Horizontal rule
    if (/^---+\s*$/.test(line.trim())) {
      if (inOl) { outputLines.push('</ol>'); inOl = false }
      if (inUl) { outputLines.push('</ul>'); inUl = false }
      outputLines.push('<hr class="msg-hr"/>')
      continue
    }

    // Headings (### , ## , #)
    const headingMatch = line.match(/^(#{1,4})\s+(.+)$/)
    if (headingMatch) {
      if (inOl) { outputLines.push('</ol>'); inOl = false }
      if (inUl) { outputLines.push('</ul>'); inUl = false }
      const level = headingMatch[1].length
      const headingText = formatInline(headingMatch[2])
      outputLines.push(`<h${level} class="msg-h${level}">${headingText}</h${level}>`)
      continue
    }

    // Ordered list (1. , 2. , etc.)
    const olMatch = line.match(/^(\d+)\.\s+(.+)$/)
    if (olMatch) {
      if (inUl) { outputLines.push('</ul>'); inUl = false }
      if (!inOl) { outputLines.push('<ol class="msg-ol">'); inOl = true }
      outputLines.push(`<li>${formatInline(olMatch[2])}</li>`)
      continue
    }

    // Unordered list (- item or * item)
    const ulMatch = line.match(/^[-*]\s+(.+)$/)
    if (ulMatch) {
      if (inOl) { outputLines.push('</ol>'); inOl = false }
      if (!inUl) { outputLines.push('<ul class="msg-ul">'); inUl = true }
      outputLines.push(`<li>${formatInline(ulMatch[1])}</li>`)
      continue
    }

    // Regular line — close any open lists
    if (inOl && line.trim() === '') { outputLines.push('</ol>'); inOl = false }
    if (inUl && line.trim() === '') { outputLines.push('</ul>'); inUl = false }

    // Empty line = paragraph break
    if (line.trim() === '') {
      outputLines.push('<div class="msg-spacer"></div>')
    } else {
      outputLines.push(formatInline(line))
    }
  }

  // Close any dangling lists
  if (inOl) outputLines.push('</ol>')
  if (inUl) outputLines.push('</ul>')

  return outputLines.join('<br/>')
    // Clean up double breaks around block elements
    .replace(/<br\/>\s*<(h[1-4]|hr|ol|ul|\/ol|\/ul|div)/g, '<$1')
    .replace(/<\/(h[1-4]|ol|ul|div)>\s*<br\/>/g, '</$1>')
}

/** Format inline elements: bold, italic, inline code */
function formatInline(text) {
  return text
    // Inline code `...`
    .replace(/`([^`]+?)`/g, '<code class="msg-code">$1</code>')
    // Bold **...**
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    // Italic *...* (but not inside already-processed tags)
    .replace(/(?<!\w)\*([^\*]+?)\*(?!\w)/g, '<em>$1</em>')
}

async function selectSubject(id) {
  if (selectedSubject.value === id) return
  selectedSubject.value = id
  activeSessionId.value = null
  
  // Clear routing params
  router.replace({ path: '/siswa/chat', query: { subject: id } })
  setInitialAIWelcome()
  await scrollToBottom()
}

function autoResize(e) {
  const el = e.target
  el.style.height = 'auto'
  el.style.height = Math.min(el.scrollHeight, 120) + 'px'
}

async function sendMessage() {
  const text = inputText.value.trim()
  if (!text || isTyping.value || chatLimit.value.remaining === 0) return

  // Add user message locally
  messages.value.push({ id: Date.now(), role: 'user', content: text })
  inputText.value = ''

  if (inputRef.value) {
    inputRef.value.style.height = 'auto'
  }

  await scrollToBottom()

  isTyping.value = true
  try {
    // If no active session, create one
    if (!activeSessionId.value) {
      const currentSubjName = subjects.value.find(s => s.id === selectedSubject.value)?.name || 'Sesi Belajar'
      const newSession = await createChatSession(selectedSubject.value)
      activeSessionId.value = newSession.id
      router.replace({ path: '/siswa/chat', query: { session: newSession.id } })
    }

    const res = await sendApiMessage(activeSessionId.value, text)
    if (res.answer) {
      messages.value.push({
        id: res.answer.id,
        role: 'ai',
        content: res.answer.message
      })
    }

    // Notify sidebar to refresh history (fetches the new session title!)
    window.dispatchEvent(new CustomEvent('chat-session-updated'))

    // Refresh limits
    const limitData = await getChatLimit().catch(() => null)
    if (limitData) {
      chatLimit.value = {
        remaining: limitData.remaining ?? 0,
        total: limitData.limit_count ?? 0
      }
    }
  } catch (err) {
    console.error(err)
    messages.value.push({
      id: Date.now() + 1,
      role: 'ai',
      content: `Maaf, terjadi kesalahan saat menghubungi asisten AI: **${err.message || 'Error'}**`
    })
  } finally {
    isTyping.value = false
    await scrollToBottom()
  }
}

function capitalize(str) {
  return str.charAt(0).toUpperCase() + str.slice(1)
}

async function scrollToBottom() {
  await nextTick()
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}
</script>

<style scoped>
.chat-page {
  display: flex;
  height: 100vh;
  overflow: hidden;
  animation: chatPageFade 0.35s cubic-bezier(0.25, 0.8, 0.25, 1) both;
}

@keyframes chatPageFade {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

@keyframes slideUpFade {
  from {
    opacity: 0;
    transform: translateY(14px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.stagger-item {
  animation: slideUpFade 0.4s cubic-bezier(0.22, 1, 0.36, 1) both;
  animation-delay: calc(var(--delay, 0) * 70ms);
  will-change: opacity, transform;
}

@media (prefers-reduced-motion: reduce) {
  .chat-page,
  .stagger-item {
    animation: none;
  }
}

/* ============================
   Chat Main Area
   ============================ */
.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
  background: #fafbfc;
}

/* Header */
.chat-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 28px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  flex-shrink: 0;
}

.chat-header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.chat-title {
  font-size: 17px;
  font-weight: 700;
  color: var(--text-primary);
}

.chat-header-right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.btn-icon-header {
  position: relative;
  background: transparent;
  color: var(--text-secondary);
  padding: 7px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background var(--transition), color var(--transition);
}

.btn-icon-header:hover {
  background: var(--bg);
  color: var(--text-primary);
}

.notif-dot {
  position: absolute;
  top: 5px;
  right: 5px;
  width: 7px;
  height: 7px;
  background: #e11d48;
  border-radius: 50%;
  border: 1.5px solid white;
}

.header-avatar {
  width: 34px;
  height: 34px;
  border-radius: var(--radius-full);
  background: var(--primary);
  color: white;
  font-size: 11px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}

/* Messages Area */
.messages-area {
  flex: 1;
  overflow-y: auto;
  padding: 24px 28px;
  display: flex;
  flex-direction: column;
  gap: 20px;
  scroll-behavior: smooth;
}

.date-separator {
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 4px 0;
}

.date-separator span {
  background: var(--border);
  color: var(--text-muted);
  font-size: 11.5px;
  font-weight: 500;
  padding: 4px 14px;
  border-radius: var(--radius-full);
}

/* Message Groups */
.message-group {
  display: flex;
  gap: 12px;
  align-items: flex-start;
}

.message-user {
  flex-direction: row-reverse;
}

.ai-avatar {
  width: 36px;
  height: 36px;
  border-radius: var(--radius-full);
  background: var(--primary);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 20px;
}

.user-avatar-msg {
  width: 36px;
  height: 36px;
  border-radius: var(--radius-full);
  background: var(--primary);
  color: white;
  font-size: 11px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 20px;
}

.message-content-wrapper {
  display: flex;
  flex-direction: column;
  gap: 4px;
  max-width: 68%;
}

.message-content-wrapper--user {
  align-items: flex-end;
}

.message-sender-label {
  font-size: 11.5px;
  font-weight: 600;
  color: var(--text-muted);
  padding: 0 4px;
}

.message-sender-label--user {
  text-align: right;
}

/* Message Bubbles */
.message-bubble {
  border-radius: 16px;
  padding: 14px 16px;
  font-size: 13.5px;
  line-height: 1.6;
}

.message-bubble--ai {
  background: var(--surface);
  border: 1px solid var(--border);
  border-top-left-radius: 4px;
  color: var(--text-primary);
  box-shadow: var(--shadow-sm);
}

.message-bubble--user {
  background: var(--primary);
  color: white;
  border-top-right-radius: 4px;
}

.message-text :deep(strong) {
  font-weight: 700;
}

.message-text :deep(em) {
  font-style: italic;
}

.message-text :deep(.msg-h1),
.message-text :deep(.msg-h2),
.message-text :deep(.msg-h3),
.message-text :deep(.msg-h4) {
  font-weight: 700;
  color: var(--text-primary);
  margin: 10px 0 4px;
  line-height: 1.4;
}

.message-text :deep(.msg-h1) { font-size: 1.2em; }
.message-text :deep(.msg-h2) { font-size: 1.1em; }
.message-text :deep(.msg-h3) { font-size: 1.0em; }
.message-text :deep(.msg-h4) { font-size: 0.95em; }

.message-text :deep(.msg-hr) {
  border: none;
  border-top: 1px solid var(--border);
  margin: 10px 0;
}

.message-text :deep(.msg-ol),
.message-text :deep(.msg-ul) {
  margin: 6px 0;
  padding-left: 22px;
}

.message-text :deep(.msg-ol) {
  list-style-type: decimal;
}

.message-text :deep(.msg-ul) {
  list-style-type: disc;
}

.message-text :deep(.msg-ol li),
.message-text :deep(.msg-ul li) {
  margin: 3px 0;
  line-height: 1.6;
}

.message-text :deep(.msg-code) {
  background: rgba(0, 0, 0, 0.06);
  padding: 1.5px 5px;
  border-radius: 4px;
  font-family: 'SF Mono', 'Fira Code', 'Consolas', monospace;
  font-size: 0.9em;
  color: var(--text-primary);
}

.message-text :deep(.msg-spacer) {
  height: 10px;
}

/* Typing indicator */
.typing-bubble {
  display: flex;
  align-items: center;
  gap: 5px;
  padding: 14px 18px;
}

.dot {
  width: 7px;
  height: 7px;
  background: var(--text-muted);
  border-radius: 50%;
  animation: bounce 1.2s infinite ease-in-out;
}

.dot:nth-child(1) { animation-delay: 0s; }
.dot:nth-child(2) { animation-delay: 0.2s; }
.dot:nth-child(3) { animation-delay: 0.4s; }

@keyframes bounce {
  0%, 80%, 100% { transform: translateY(0); opacity: 0.4; }
  40% { transform: translateY(-8px); opacity: 1; }
}

/* ============================
   Message Entrance Animations
   ============================ */
.messages-list {
  display: contents;
}

/* All messages: fade + slide up */
.msg-enter-active {
  transition: opacity 0.3s cubic-bezier(0.25, 0.8, 0.25, 1),
              transform 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
  will-change: opacity, transform;
}

.msg-leave-active {
  transition: opacity 0.15s ease;
  will-change: opacity;
}

.msg-enter-from {
  opacity: 0;
  transform: translateY(10px);
}

.msg-leave-to {
  opacity: 0;
}

/* AI messages slide in from the left slightly */
.message-ai.msg-enter-from {
  transform: translateY(10px) translateX(-4px);
}

/* User messages slide in from the right slightly */
.message-user.msg-enter-from {
  transform: translateY(10px) translateX(4px);
}

/* Typing indicator transition */
.typing-fade-enter-active {
  transition: opacity 0.25s ease, transform 0.25s cubic-bezier(0.25, 0.8, 0.25, 1);
  will-change: opacity, transform;
}

.typing-fade-leave-active {
  transition: opacity 0.15s ease;
}

.typing-fade-enter-from {
  opacity: 0;
  transform: translateY(6px);
}

.typing-fade-leave-to {
  opacity: 0;
}

@media (prefers-reduced-motion: reduce) {
  .msg-enter-active, .msg-leave-active {
    transition: opacity 0.1s ease;
  }
  .msg-enter-from {
    transform: none;
  }
  .message-ai.msg-enter-from,
  .message-user.msg-enter-from {
    transform: none;
  }
  .typing-fade-enter-active,
  .typing-fade-leave-active {
    transition: opacity 0.1s ease;
  }
  .typing-fade-enter-from {
    transform: none;
  }
}

/* Input Area */
.input-area {
  padding: 16px 28px 24px;
  background: var(--surface);
  border-top: 1px solid var(--border);
  flex-shrink: 0;
}

.subject-chips {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
  flex-wrap: wrap;
}

.chip {
  background: var(--bg);
  color: var(--text-secondary);
  border: 1px solid var(--border);
  border-radius: var(--radius-full);
  padding: 5px 14px;
  font-size: 12.5px;
  font-weight: 500;
  transition: all var(--transition);
  cursor: pointer;
}

.chip:hover {
  border-color: var(--primary-muted);
  color: var(--primary);
  background: var(--primary-light);
}

.chip--active {
  background: var(--primary);
  color: white;
  border-color: var(--primary);
}

.input-box {
  display: flex;
  align-items: center;
  gap: 10px;
  background: var(--bg);
  border: 1.5px solid var(--border);
  border-radius: var(--radius-xl);
  padding: 10px 10px 10px 18px;
  transition: border-color var(--transition);
}

.input-box:focus-within {
  border-color: var(--primary-muted);
}

.chat-input {
  flex: 1;
  background: transparent;
  border: none;
  outline: none;
  font-size: 13.5px;
  color: var(--text-primary);
  resize: none;
  line-height: 1.5;
  min-height: 21px;
  max-height: 120px;
  overflow-x: hidden;
  overflow-y: auto;
  padding: 2px 0;
}

/* Hide scrollbar track and keep thumb thin to prevent overlapping text */
.chat-input::-webkit-scrollbar {
  width: 4px;
}

.chat-input::-webkit-scrollbar-track {
  background: transparent;
}

.chat-input::-webkit-scrollbar-thumb {
  background: var(--text-muted);
  border-radius: var(--radius-full);
}

.chat-input::placeholder {
  color: var(--text-muted);
}

.btn-send {
  width: 38px;
  height: 38px;
  border-radius: var(--radius-full);
  background: var(--primary);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: background var(--transition), transform var(--transition);
}

.btn-send:hover:not(:disabled) {
  background: var(--primary-dark);
  transform: scale(1.05);
}

.btn-send:disabled {
  background: var(--border);
  color: var(--text-muted);
  cursor: not-allowed;
}

/* ============================
   Chat Sidebar
   ============================ */
.chat-sidebar {
  width: 240px;
  min-width: 240px;
  background: var(--surface);
  border-left: 1px solid var(--border);
  padding: 24px 16px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  overflow-y: auto;
}

/* Quota Card */
.quota-card {
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 20px 16px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  text-align: center;
}

.quota-title {
  font-size: 12.5px;
  font-weight: 700;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.quota-gauge {
  position: relative;
  width: 80px;
  height: 80px;
}

.quota-svg {
  width: 80px;
  height: 80px;
  transform: rotate(-90deg);
}

.quota-track {
  fill: none;
  stroke: var(--primary-muted);
  stroke-width: 7;
}

.quota-fill {
  fill: none;
  stroke: var(--primary);
  stroke-width: 7;
  stroke-linecap: round;
  transition: stroke-dashoffset 0.6s ease;
}

.quota-center {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.quota-num {
  font-size: 20px;
  font-weight: 800;
  color: var(--primary);
  line-height: 1;
}

.quota-denom {
  font-size: 10px;
  color: var(--text-muted);
  font-weight: 500;
}

.quota-desc {
  font-size: 12px;
  color: var(--text-secondary);
  line-height: 1.5;
}

.quota-desc strong {
  color: var(--primary);
  font-weight: 600;
}

/* Tips Card */
.tips-card {
  background: #fffbeb;
  border: 1px solid #fef3c7;
  border-radius: var(--radius-md);
  padding: 14px 14px;
  display: flex;
  gap: 10px;
  align-items: flex-start;
}

.tips-icon {
  color: #d97706;
  flex-shrink: 0;
  margin-top: 1px;
}

.tips-title {
  font-size: 12px;
  font-weight: 700;
  color: #92400e;
  margin-bottom: 3px;
}

.tips-desc {
  font-size: 11.5px;
  color: #78350f;
  line-height: 1.5;
}

/* ============================
   Responsive Styles
   ============================ */
@media (max-width: 900px) {
  .chat-sidebar {
    display: none;
  }
  .message-content-wrapper {
    max-width: 85%;
  }
}

@media (max-width: 768px) {
  .chat-header {
    padding: 12px 16px;
  }
  .messages-area {
    padding: 16px;
    gap: 16px;
  }
  .input-area {
    padding: 12px 16px 16px;
  }
  .input-box {
    padding: 8px 8px 8px 12px;
    border-radius: var(--radius-lg);
  }
  .message-bubble {
    padding: 11px 13px;
    font-size: 13px;
  }
  .ai-avatar, .user-avatar-msg {
    width: 32px;
    height: 32px;
    margin-top: 12px;
  }
}
</style>
