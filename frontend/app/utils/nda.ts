import { marked } from 'marked'
import coverPageMarkdown from '#templates/Mutual-NDA-coverpage.md?raw'
import standardTermsMarkdown from '#templates/Mutual-NDA.md?raw'

export interface NdaParty {
  name: string
  title: string
  company: string
  noticeAddress: string
}

export interface NdaFields {
  purpose: string
  /** ISO date, YYYY-MM-DD */
  effectiveDate: string
  mndaTerm: { type: 'expires' | 'until-terminated', years: number }
  confidentialityTerm: { type: 'years' | 'perpetual', years: number }
  governingLaw: string
  jurisdiction: string
  modifications: string
  parties: [NdaParty, NdaParty]
}

const emptyParty = (): NdaParty => ({ name: '', title: '', company: '', noticeAddress: '' })

export function todayIso(): string {
  const now = new Date()
  const local = new Date(now.getTime() - now.getTimezoneOffset() * 60_000)
  return local.toISOString().slice(0, 10)
}

/** Defaults mirror the suggestions in templates/Mutual-NDA-coverpage.md. */
export function defaultNdaFields(): NdaFields {
  return {
    purpose: 'Evaluating whether to enter into a business relationship with the other party.',
    effectiveDate: todayIso(),
    mndaTerm: { type: 'expires', years: 1 },
    confidentialityTerm: { type: 'years', years: 1 },
    governingLaw: '',
    jurisdiction: '',
    modifications: '',
    parties: [emptyParty(), emptyParty()],
  }
}

export function formatDate(iso: string): string {
  if (!iso) return ''
  const [year, month, day] = iso.split('-').map(Number)
  return new Date(year!, month! - 1, day!).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  })
}

/**
 * Normalises a term length to a whole number of years between 1 and 99.
 * Handles the '' that v-model.number yields for an emptied input.
 */
export function clampYears(years: number | string): number {
  return Math.min(99, Math.max(1, Math.trunc(Number(years)) || 1))
}

export function formatYears(years: number | string): string {
  const n = clampYears(years)
  return `${n} year${n === 1 ? '' : 's'}`
}

/**
 * Returns the body text that follows a markdown heading, up to the next heading.
 * Used to reuse the template's own legal wording instead of duplicating it.
 */
function extractSection(markdown: string, heading: string): string {
  const lines = markdown.split('\n')
  const start = lines.findIndex(line => line.replace(/^#+\s*/, '').trim() === heading)
  if (start === -1) return ''
  const end = lines.findIndex((line, i) => i > start && line.startsWith('#'))
  return lines.slice(start + 1, end === -1 ? undefined : end).join('\n').trim()
}

const lastLine = (markdown: string) => markdown.trim().split('\n').at(-1) ?? ''

/**
 * Static template HTML. These come only from the repository's templates/
 * directory (trusted content); user input is never passed through marked.
 */
export const ndaTemplateHtml = {
  coverPageIntro: marked.parse(
    extractSection(coverPageMarkdown, 'USING THIS MUTUAL NON-DISCLOSURE AGREEMENT'),
    { async: false },
  ),
  coverPageAttribution: marked.parseInline(lastLine(coverPageMarkdown), { async: false }),
  standardTerms: marked.parse(standardTermsMarkdown, { async: false }),
}

/**
 * A filesystem-friendly PDF name, e.g. Mutual-NDA-Acme-Inc-Globex.pdf.
 * Letters and digits from any script are kept, so non-Latin names survive.
 */
export function ndaFilename(fields: NdaFields): string {
  const slug = (value: string) =>
    value.normalize('NFC').replace(/[^\p{L}\p{N}]+/gu, '-').slice(0, 40).replace(/^-+|-+$/g, '')
  const companies = fields.parties.map(p => slug(p.company)).filter(Boolean)
  return ['Mutual-NDA', ...companies].join('-') + '.pdf'
}
