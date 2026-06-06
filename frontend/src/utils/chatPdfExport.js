/**
 * chatPdfExport.js
 * Utility untuk generate PDF riwayat percakapan chat yang rapi dan profesional.
 * Menggunakan jsPDF (client-side) dengan state-based approach agar page break aman.
 */
import { jsPDF } from 'jspdf'

// ─── Color Palette ───
const COLORS = {
  primary: [26, 107, 69],
  primaryLight: [234, 245, 239],
  accent: [37, 99, 163],
  accentLight: [235, 243, 252],
  textDark: [30, 30, 30],
  textMuted: [130, 130, 130],
  border: [210, 215, 220],
  white: [255, 255, 255],
}

// ─── Page Setup ───
const PAGE = {
  marginLeft: 24,
  marginRight: 24,
  marginTop: 32,
  marginBottom: 28,
  width: 210,
  height: 297,
}
PAGE.contentWidth = PAGE.width - PAGE.marginLeft - PAGE.marginRight
PAGE.usableBottom = PAGE.height - PAGE.marginBottom

/**
 * Strips markdown for cleaner PDF output.
 */
function stripMarkdown(text) {
  if (!text) return ''
  return text
    .replace(/#{1,6}\s+/g, '')
    .replace(/\*\*(.+?)\*\*/g, '$1')
    .replace(/\*(.+?)\*/g, '$1')
    .replace(/`(.+?)`/g, '$1')
    .replace(/^\s*[-*+]\s+/gm, '  - ')
    .replace(/^\s*\d+\.\s+/gm, '  - ')
    .replace(/\n{3,}/g, '\n\n')
}

function formatTime(isoString) {
  if (!isoString) return ''
  try {
    const d = new Date(isoString)
    if (isNaN(d.getTime())) return ''
    return d.toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit' })
  } catch {
    return ''
  }
}

/**
 * PDF state manager — mutable object shared across all draw functions.
 * Solves the closure-based page break bug.
 */
function createPdfState(doc) {
  return {
    doc,
    y: PAGE.marginTop,
    pageNum: 1,

    ensureSpace(needed) {
      if (this.y + needed > PAGE.usableBottom) {
        this.drawFooter()
        this.doc.addPage()
        this.pageNum++
        this.y = PAGE.marginTop
      }
    },

    drawFooter() {
      const fy = PAGE.height - 18

      this.doc.setDrawColor(...COLORS.border)
      this.doc.setLineWidth(0.3)
      this.doc.line(PAGE.marginLeft, fy, PAGE.width - PAGE.marginRight, fy)

      this.doc.setFont('helvetica', 'normal')
      this.doc.setFontSize(8)
      this.doc.setTextColor(...COLORS.textMuted)
      const pageText = `Halaman ${this.pageNum}`
      const pw = this.doc.getTextWidth(pageText)
      this.doc.text(pageText, (PAGE.width - pw) / 2, fy + 5)

      const now = new Date()
      const gen = `Dicetak: ${now.toLocaleDateString('id-ID', { day: 'numeric', month: 'long', year: 'numeric' })} ${now.toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit' })}`
      this.doc.setFontSize(7)
      this.doc.text(gen, PAGE.marginLeft, fy + 5)
    },
  }
}

/**
 * Generate PDF from chat session data.
 */
export function generateChatPdf({ subject, topic, date: sessionDate, messages, studentName }) {
  const doc = new jsPDF({ unit: 'mm', format: 'a4' })
  const s = createPdfState(doc)

  // ═══ HEADER ═══
  drawHeader(s, { subject, topic, date: sessionDate, studentName })

  // ═══ MESSAGES ═══
  if (!messages || messages.length === 0) {
    s.ensureSpace(12)
    doc.setFontSize(11)
    doc.setTextColor(...COLORS.textMuted)
    doc.text('Belum ada pesan dalam sesi ini.', PAGE.marginLeft, s.y)
    s.y += 12
  } else {
    const sorted = [...messages].sort((a, b) => {
      const tA = a.created_at || ''
      const tB = b.created_at || ''
      return tA < tB ? -1 : tA > tB ? 1 : 0
    })

    for (let i = 0; i < sorted.length; i++) {
      drawMessageBubble(s, sorted[i])
      s.y += 3
    }
  }

  // ═══ FOOTER on last page ═══
  s.drawFooter()

  // ═══ SAVE ═══
  const safeTopic = (topic || 'chat')
    .replace(/[^a-zA-Z0-9 ]/g, '')
    .trim()
    .replace(/\s+/g, '_')
    .substring(0, 40) || 'chat'

  const filename = `Riwayat_Chat_${safeTopic}.pdf`

  try {
    doc.save(filename)
  } catch (saveErr) {
    console.error('PDF save failed:', saveErr)
    alert('Gagal mengunduh PDF: ' + saveErr.message)
  }
}


// ═══════════════════════════════════════════════
// Draw Functions — all receive mutable state `s`
// ═══════════════════════════════════════════════

function drawHeader(s, { subject, topic, date, studentName }) {
  const { doc } = s

  // Green accent bar
  doc.setFillColor(...COLORS.primary)
  doc.rect(0, 0, PAGE.width, 5, 'F')

  // Title
  doc.setFont('helvetica', 'bold')
  doc.setFontSize(18)
  doc.setTextColor(...COLORS.primary)
  doc.text('Learning Arrafi', PAGE.marginLeft, s.y)

  // Subtitle
  doc.setFont('helvetica', 'normal')
  doc.setFontSize(9)
  doc.setTextColor(...COLORS.textMuted)
  doc.text('Riwayat Percakapan - Chatbot Pembelajaran', PAGE.marginLeft, s.y + 7)

  // Line separator
  doc.setDrawColor(...COLORS.border)
  doc.setLineWidth(0.4)
  doc.line(PAGE.marginLeft, s.y + 12, PAGE.width - PAGE.marginRight, s.y + 12)

  s.y += 20

  // ─── Session info card ───
  const hasStudentName = studentName && studentName.trim()
  const cardHeight = hasStudentName ? 36 : 28
  doc.setFillColor(...COLORS.primaryLight)
  doc.roundedRect(PAGE.marginLeft, s.y, PAGE.contentWidth, cardHeight, 2, 2, 'F')
  doc.setDrawColor(...COLORS.border)
  doc.setLineWidth(0.2)
  doc.roundedRect(PAGE.marginLeft, s.y, PAGE.contentWidth, cardHeight, 2, 2, 'S')

  let infoY = s.y + 7

  // Subject badge
  doc.setFillColor(...COLORS.primary)
  const badgeText = subject || 'Mata Pelajaran'
  doc.setFont('helvetica', 'bold')
  doc.setFontSize(7.5)
  const badgeW = doc.getTextWidth(badgeText) + 7
  doc.roundedRect(PAGE.marginLeft + 6, infoY - 3.5, badgeW, 6.5, 1.5, 1.5, 'F')
  doc.setTextColor(...COLORS.white)
  doc.text(badgeText, PAGE.marginLeft + 9.5, infoY + 0.5)

  // Topic
  doc.setFont('helvetica', 'bold')
  doc.setFontSize(11)
  doc.setTextColor(...COLORS.textDark)
  const topicX = PAGE.marginLeft + 6 + badgeW + 5
  const topicText = (topic || 'Sesi Chat').substring(0, 60)
  doc.text(topicText, topicX, infoY + 0.5)

  infoY += 9

  // Date
  doc.setFont('helvetica', 'normal')
  doc.setFontSize(8.5)
  doc.setTextColor(...COLORS.textMuted)
  doc.text('Tanggal: ' + (date || '-'), PAGE.marginLeft + 8, infoY)

  if (hasStudentName) {
    infoY += 7
    doc.text('Siswa: ' + studentName, PAGE.marginLeft + 8, infoY)
  }

  s.y += cardHeight + 8
}

function drawMessageBubble(s, msg) {
  const { doc } = s
  const isStudent = msg.sender_type === 'student'
  const cleaned = stripMarkdown(msg.message || '')
  if (!cleaned.trim()) return

  const textPadding = 6
  const textMaxWidth = PAGE.contentWidth - textPadding * 2 - 4
  const lineHeight = 4.2

  // Pre-calculate text lines and total height
  doc.setFontSize(9)
  const lines = doc.splitTextToSize(cleaned, textMaxWidth)
  const labelHeight = 5.5
  const textHeight = lines.length * lineHeight
  const bubbleHeight = textHeight + textPadding * 2 + 1
  const totalHeight = labelHeight + bubbleHeight + 1

  // Page break check — if not enough room, start new page
  s.ensureSpace(Math.min(totalHeight, PAGE.usableBottom - PAGE.marginTop))

  // ─── Sender label ───
  doc.setFont('helvetica', 'bold')
  doc.setFontSize(8.5)

  if (isStudent) {
    doc.setTextColor(...COLORS.primary)
    doc.text('Kamu', PAGE.marginLeft + 2, s.y + 3.5)
  } else {
    doc.setTextColor(...COLORS.accent)
    doc.text('Asisten AI', PAGE.marginLeft + 2, s.y + 3.5)
  }

  // Timestamp
  const timeStr = formatTime(msg.created_at)
  if (timeStr) {
    doc.setFont('helvetica', 'normal')
    doc.setFontSize(7)
    doc.setTextColor(...COLORS.textMuted)
    const tw = doc.getTextWidth(timeStr)
    doc.text(timeStr, PAGE.width - PAGE.marginRight - tw, s.y + 3.5)
  }

  s.y += labelHeight + 1

  // ─── Bubble background ───
  const bgColor = isStudent ? COLORS.primaryLight : COLORS.accentLight
  doc.setFillColor(...bgColor)
  doc.roundedRect(PAGE.marginLeft, s.y, PAGE.contentWidth, bubbleHeight, 2, 2, 'F')

  // Left accent bar
  const accentColor = isStudent ? COLORS.primary : COLORS.accent
  doc.setFillColor(...accentColor)
  doc.rect(PAGE.marginLeft, s.y + 1.5, 1, bubbleHeight - 3, 'F')

  // ─── Message text ───
  doc.setFont('helvetica', 'normal')
  doc.setFontSize(9)
  doc.setTextColor(...COLORS.textDark)

  let textY = s.y + textPadding + 1

  for (let i = 0; i < lines.length; i++) {
    // If this line would go past the usable area, break to new page
    if (textY + lineHeight > PAGE.usableBottom) {
      s.drawFooter()
      doc.addPage()
      s.pageNum++
      s.y = PAGE.marginTop
      textY = s.y

      // Re-draw partial bubble background on new page
      const remainingLines = lines.length - i
      const remainingHeight = remainingLines * lineHeight + textPadding + 1
      doc.setFillColor(...bgColor)
      doc.roundedRect(PAGE.marginLeft, s.y, PAGE.contentWidth, remainingHeight, 2, 2, 'F')
      doc.setFillColor(...accentColor)
      doc.rect(PAGE.marginLeft, s.y + 1.5, 1, remainingHeight - 3, 'F')

      doc.setFont('helvetica', 'normal')
      doc.setFontSize(9)
      doc.setTextColor(...COLORS.textDark)
      textY = s.y + textPadding
    }

    doc.text(lines[i], PAGE.marginLeft + textPadding + 2, textY)
    textY += lineHeight
  }

  s.y = textY + textPadding - 2
}
