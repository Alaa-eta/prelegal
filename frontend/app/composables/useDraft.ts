/** Shared, reactive state for the document being drafted. */
export function useDraft() {
  const draft = useState<Draft>('draft', emptyDraft)

  function reset() {
    draft.value = emptyDraft()
  }

  return { draft, reset }
}

export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
}

const GREETING: ChatMessage = {
  role: 'assistant',
  content: "Hi! I'll help you draft a legal agreement. What kind of agreement do you need, and who is it between?",
}

interface ChatTurn {
  reply: string
  question: string
  draft: Draft
}

/**
 * The AI conversation that picks the document and fills it in. Each turn sends the whole
 * history and the current draft; the backend returns a reply, the next question and the
 * updated draft.
 */
export function useChat() {
  const { draft, reset: resetDraft } = useDraft()
  const messages = useState<ChatMessage[]>('chat', () => [GREETING])
  const isThinking = ref(false)
  const error = ref<string | null>(null)

  /** Returns false if the request failed; the message is then removed so it can be resent. */
  async function send(text: string): Promise<boolean> {
    messages.value.push({ role: 'user', content: text })
    isThinking.value = true
    error.value = null
    try {
      const turn = await $fetch<ChatTurn>('/api/chat', {
        method: 'POST',
        body: { messages: messages.value, draft: draft.value },
      })
      draft.value = turn.draft
      const content = [turn.reply, turn.question].filter(Boolean).join('\n\n')
      messages.value.push({ role: 'assistant', content })
      return true
    }
    catch (e) {
      console.error('Chat request failed', e)
      messages.value.pop()
      error.value = 'Sorry, something went wrong. Please try sending that again.'
      return false
    }
    finally {
      isThinking.value = false
    }
  }

  function reset() {
    messages.value = [GREETING]
    resetDraft()
    error.value = null
  }

  return { messages, isThinking, error, send, reset }
}

/**
 * Renders an element to a PDF and downloads it. html2pdf.js is loaded on
 * demand because it touches the DOM and is only needed when the user downloads.
 */
export function usePdf() {
  const isGenerating = ref(false)
  const error = ref<string | null>(null)

  async function download(element: HTMLElement, filename: string) {
    isGenerating.value = true
    error.value = null
    try {
      const { default: html2pdf } = await import('html2pdf.js')
      // Built as a variable (not inline) because `pagebreak` is supported at
      // runtime but missing from html2pdf.js's published types.
      const options = {
        filename,
        margin: [15, 15, 15, 15] as [number, number, number, number],
        image: { type: 'jpeg' as const, quality: 0.98 },
        html2canvas: { scale: 2, useCORS: true },
        jsPDF: { unit: 'mm', format: 'letter', orientation: 'portrait' as const },
        pagebreak: { mode: ['css', 'legacy'], avoid: ['li', 'tr', 'h2', 'h3', '.signature-block'] },
      }
      await html2pdf().set(options).from(element).save()
    }
    catch (e) {
      console.error('PDF generation failed', e)
      error.value = 'Sorry, the PDF could not be generated. Please try again.'
    }
    finally {
      isGenerating.value = false
    }
  }

  return { download, isGenerating, error }
}
