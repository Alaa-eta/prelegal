/** Shared, reactive state for the document being drafted. */
export function useDraft() {
  const draft = useState<Draft>('draft', emptyDraft)
  return { draft }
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
  savedId: number | null
}

export interface SavedDocument {
  id: number
  draft: Draft
  messages: ChatMessage[]
}

/**
 * The AI conversation that picks the document and fills it in. Each turn sends the whole
 * history and the current draft; the backend returns a reply, the next question and the
 * updated draft, and saves the document once one is chosen (savedId).
 */
export function useChat() {
  const { draft } = useDraft()
  const messages = useState<ChatMessage[]>('chat', () => [GREETING])
  const savedId = useState<number | null>('saved-id', () => null)
  const isThinking = useState('chat-thinking', () => false)
  const error = useState<string | null>('chat-error', () => null)
  // Bumped by reset and open, so a reply to an abandoned conversation is ignored.
  const generation = useState('chat-generation', () => 0)

  /** Returns false if the request failed; the message is then removed so it can be resent. */
  async function send(text: string): Promise<boolean> {
    const current = generation.value
    messages.value.push({ role: 'user', content: text })
    isThinking.value = true
    error.value = null
    try {
      const turn = await $fetch<ChatTurn>('/api/chat', {
        method: 'POST',
        body: { messages: messages.value, draft: draft.value, savedId: savedId.value },
      })
      if (current !== generation.value) return true
      draft.value = turn.draft
      savedId.value = turn.savedId
      const content = [turn.reply, turn.question].filter(Boolean).join('\n\n')
      messages.value.push({ role: 'assistant', content })
      return true
    }
    catch (e) {
      if (current !== generation.value) return true
      console.error('Chat request failed', e)
      messages.value.pop()
      if (statusOf(e) === 401) {
        useUser().user.value = null
        await navigateTo('/')
      }
      error.value = 'Sorry, something went wrong. Please try sending that again.'
      return false
    }
    finally {
      if (current === generation.value) isThinking.value = false
    }
  }

  function startConversation(next: { messages: ChatMessage[], draft: Draft, savedId: number | null }) {
    generation.value++
    messages.value = next.messages
    draft.value = next.draft
    savedId.value = next.savedId
    isThinking.value = false
    error.value = null
  }

  /** A new, empty conversation. */
  function reset() {
    startConversation({ messages: [GREETING], draft: emptyDraft(), savedId: null })
  }

  /** Resume a saved document where it was left. */
  function open(saved: SavedDocument) {
    startConversation({ messages: saved.messages, draft: saved.draft, savedId: saved.id })
  }

  return { messages, savedId, isThinking, error, send, reset, open }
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
