import { describe, expect, it } from 'vitest'
import { editedLabel, partiesLabel } from '../app/utils/saved'

describe('partiesLabel', () => {
  it('joins the known companies', () => {
    expect(partiesLabel(['Acme Inc', 'Globex'])).toBe('Acme Inc and Globex')
    expect(partiesLabel(['Acme Inc'])).toBe('Acme Inc')
  })

  it('says when no company is known yet', () => {
    expect(partiesLabel([])).toBe('Parties not named yet')
  })
})

describe('editedLabel', () => {
  const now = new Date('2026-12-19T15:00:00Z')

  it('shows the time for a document edited today', () => {
    expect(editedLabel('2026-12-19T14:30:00.000Z', now)).toMatch(/^Today at /)
  })

  it('shows the date for an older document', () => {
    expect(editedLabel('2026-11-02T09:00:00.000Z', now)).toMatch(/2026/)
  })
})
