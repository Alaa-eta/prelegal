/** Shared, reactive state for the NDA being drafted. */
export function useNda() {
  const fields = useState<NdaFields>('nda-fields', defaultNdaFields)

  function reset() {
    fields.value = defaultNdaFields()
  }

  return { fields, reset }
}

export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
}

const GREETING: ChatMessage = {
  role: 'assistant',
  content: "Hi! I'll help you draft a Mutual NDA. To start, who are the two parties, and what will you be sharing confidential information for?",
}

/**
 * The AI conversation that fills in the NDA. Each turn sends the whole history and the
 * current fields; the backend returns a reply and the complete updated fields.
 */
export function useNdaChat() {
  const { fields, reset: resetFields } = useNda()
  const messages = useState<ChatMessage[]>('nda-chat', () => [GREETING])
  const isThinking = ref(false)
  const error = ref<string | null>(null)

  /** Returns false if the request failed; the message is then removed so it can be resent. */
  async function send(text: string): Promise<boolean> {
    messages.value.push({ role: 'user', content: text })
    isThinking.value = true
    error.value = null
    try {
      const turn = await $fetch<{ reply: string, fields: NdaFields }>('/api/chat', {
        method: 'POST',
        body: { messages: messages.value, fields: fields.value },
      })
      fields.value = turn.fields
      messages.value.push({ role: 'assistant', content: turn.reply })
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
    resetFields()
    error.value = null
  }

  return { messages, isThinking, error, send, reset }
}

/**
 * Renders an element to a PDF and downloads it. html2pdf.js is loaded on
 * demand because it touches the DOM and is only needed when the user downloads.
 */
export function useNdaPdf() {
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
