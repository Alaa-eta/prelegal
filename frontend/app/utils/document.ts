import { marked } from 'marked'
import catalog from '#catalog'

export interface Party {
  role: string
  company: string
  name: string
  title: string
  noticeAddress: string
}

/** The document being drafted. The backend fills it in; the frontend only renders it. */
export interface Draft {
  documentId: string | null
  terms: Record<string, string>
  parties: Party[]
}

export const emptyDraft = (): Draft => ({ documentId: null, terms: {}, parties: [] })

/** Every template, read at build time from the repository's templates/ directory. */
const templates = import.meta.glob<string>('#templates/*.md', { query: '?raw', import: 'default', eager: true })

const fileStem = (filename: string) => filename.split('/').at(-1)!.replace(/\.md$/, '')

/** Catalog entry for a document id (the template's file name without extension). */
export function documentInfo(documentId: string) {
  const entry = catalog.templates.find(t => fileStem(t.filename) === documentId)!
  const markdown = Object.entries(templates).find(([path]) => fileStem(path) === documentId)![1]
  return {
    name: entry.name.replace(/ - Standard Terms$/, ''),
    // Trusted repository content; user input is never passed through marked.
    standardTermsHtml: marked.parse(markdown, { async: false }),
  }
}

export const attribution = `Based on templates from ${catalog.source}, used under ${catalog.license}.`

/**
 * A filesystem-friendly PDF name, e.g. Pilot-Agreement-Acme-Inc-Globex.pdf.
 * Letters and digits from any script are kept, so non-Latin names survive.
 */
export function documentFilename(draft: Draft): string {
  const slug = (value: string) =>
    value.normalize('NFC').replace(/[^\p{L}\p{N}]+/gu, '-').slice(0, 40).replace(/^-+|-+$/g, '')
  const name = draft.documentId ? documentInfo(draft.documentId).name : 'Document'
  const companies = draft.parties.map(p => slug(p.company)).filter(Boolean)
  return [slug(name), ...companies].join('-') + '.pdf'
}
