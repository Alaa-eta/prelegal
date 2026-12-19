import { describe, expect, it } from 'vitest'
import catalog from '#catalog'
import { documentFilename, documentInfo, emptyDraft } from '../app/utils/document'

const documentIds = catalog.templates
  .map(t => t.filename.split('/').at(-1)!.replace(/\.md$/, ''))
  .filter(id => !id.endsWith('-coverpage'))

describe('documentInfo', () => {
  it('finds a name and renders standard terms for every catalog document', () => {
    expect(documentIds).toHaveLength(11)
    for (const id of documentIds) {
      const info = documentInfo(id)
      expect(info.name).not.toBe('')
      expect(info.standardTermsHtml.length).toBeGreaterThan(500)
    }
  })

  it('drops the " - Standard Terms" suffix from the NDA name', () => {
    expect(documentInfo('Mutual-NDA').name).toBe('Mutual Non-Disclosure Agreement')
  })
})

describe('documentFilename', () => {
  it('uses the document name and both companies', () => {
    const draft = {
      documentId: 'Pilot-Agreement',
      terms: {},
      parties: [
        { role: 'Provider', company: 'Acme, Inc.', name: '', title: '', noticeAddress: '' },
        { role: 'Customer', company: 'Globex', name: '', title: '', noticeAddress: '' },
      ],
    }
    expect(documentFilename(draft)).toBe('Pilot-Agreement-Acme-Inc-Globex.pdf')
  })

  it('falls back to a generic name before a document is chosen', () => {
    expect(documentFilename(emptyDraft())).toBe('Document.pdf')
  })
})
