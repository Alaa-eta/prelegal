import { describe, expect, it } from 'vitest'
import { clampYears, defaultNdaFields, formatDate, formatYears, ndaFilename, ndaTemplateHtml } from '../app/utils/nda'

describe('clampYears', () => {
  it('keeps whole years between 1 and 99', () => {
    expect(clampYears(3)).toBe(3)
    expect(clampYears(2.7)).toBe(2)
    expect(clampYears(0)).toBe(1)
    expect(clampYears(150)).toBe(99)
    expect(clampYears('')).toBe(1)
  })
})

describe('formatYears', () => {
  it('pluralises', () => {
    expect(formatYears(1)).toBe('1 year')
    expect(formatYears(5)).toBe('5 years')
  })
})

describe('formatDate', () => {
  it('formats an ISO date in long US form', () => {
    expect(formatDate('2026-12-18')).toBe('December 18, 2026')
  })

  it('returns an empty string for no date', () => {
    expect(formatDate('')).toBe('')
  })
})

describe('ndaFilename', () => {
  it('includes both company names', () => {
    const fields = defaultNdaFields()
    fields.parties[0].company = 'Acme, Inc.'
    fields.parties[1].company = 'Globex'
    expect(ndaFilename(fields)).toBe('Mutual-NDA-Acme-Inc-Globex.pdf')
  })

  it('falls back to a generic name without companies', () => {
    expect(ndaFilename(defaultNdaFields())).toBe('Mutual-NDA.pdf')
  })
})

describe('ndaTemplateHtml', () => {
  it('renders the templates from the repository', () => {
    expect(ndaTemplateHtml.standardTerms).toContain('<')
    expect(ndaTemplateHtml.standardTerms.length).toBeGreaterThan(1000)
    expect(ndaTemplateHtml.coverPageIntro.length).toBeGreaterThan(0)
  })
})
