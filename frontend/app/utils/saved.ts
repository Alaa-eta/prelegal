/** One row of the My documents list, as GET /api/saved returns it. */
export interface SavedSummary {
  id: number
  documentName: string
  parties: string[]
  createdAt: string
  updatedAt: string
}

/** "Acme Inc and Globex", or a hint while no company is known yet. */
export function partiesLabel(parties: string[]): string {
  return parties.length ? parties.join(' and ') : 'Parties not named yet'
}

/** A short "last edited" label: time today, otherwise the date. */
export function editedLabel(iso: string, now = new Date()): string {
  const date = new Date(iso)
  const sameDay = date.toDateString() === now.toDateString()
  return sameDay
    ? `Today at ${date.toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' })}`
    : date.toLocaleDateString(undefined, { year: 'numeric', month: 'short', day: 'numeric' })
}
