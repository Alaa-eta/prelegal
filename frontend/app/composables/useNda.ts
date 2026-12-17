/** Shared, reactive state for the NDA being drafted. */
export function useNda() {
  const fields = useState<NdaFields>('nda-fields', defaultNdaFields)

  function reset() {
    fields.value = defaultNdaFields()
  }

  return { fields, reset }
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
