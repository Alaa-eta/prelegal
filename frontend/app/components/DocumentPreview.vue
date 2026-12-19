<script setup lang="ts">
/**
 * The document being drafted: a cover page of key terms and signatures, filled in from the
 * chat, followed by the template's Standard Terms.
 *
 * Only trusted template HTML is rendered with v-html; every user-entered value
 * goes through normal text interpolation, so it is always escaped.
 */
const props = defineProps<{ draft: Draft }>()

const root = ref<HTMLElement | null>(null)
defineExpose({ root })

const info = computed(() => props.draft.documentId ? documentInfo(props.draft.documentId) : null)

/** Shows a fill-in blank when the value has not been given yet. */
const orBlank = (value: string) => value.trim() || '________________'

const signatureRows = computed(() => {
  const value = (field: keyof Party) => props.draft.parties.map(p => p[field])
  const blanks = props.draft.parties.map(() => '')
  return [
    { label: 'Signature', values: blanks },
    { label: 'Print Name', values: value('name') },
    { label: 'Title', values: value('title') },
    { label: 'Company', values: value('company') },
    { label: 'Notice Address', hint: 'Use either email or postal address', values: value('noticeAddress') },
    { label: 'Date', values: blanks },
  ]
})
</script>

<template>
  <div v-if="!info" class="flex h-full min-h-64 items-center justify-center text-center text-sm text-[#888888]">
    Your document will appear here once you tell the assistant what you need.
  </div>

  <article v-else ref="root" class="legal-doc">
    <h1>{{ info.name }}</h1>

    <h2>Cover Page</h2>
    <table class="key-terms">
      <tbody>
        <tr v-for="(value, term) in draft.terms" :key="term">
          <th scope="row">{{ term }}</th>
          <td class="field">{{ orBlank(value) }}</td>
        </tr>
      </tbody>
    </table>

    <div class="signature-block">
      <p>By signing this Cover Page, each party agrees to enter into this agreement as of the Effective Date.</p>

      <table>
        <thead>
          <tr>
            <th />
            <th v-for="party in draft.parties" :key="party.role">{{ party.role }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in signatureRows" :key="row.label">
            <th scope="row">
              {{ row.label }}
              <span v-if="row.hint" class="hint">{{ row.hint }}</span>
            </th>
            <td v-for="(value, i) in row.values" :key="i" class="field">{{ value }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <p class="attribution">{{ attribution }}</p>

    <section class="standard-terms" v-html="info.standardTermsHtml" />
  </article>
</template>

<style scoped>
/* Plain hex colors and simple rules keep the on-screen preview and the PDF identical. */
.legal-doc {
  font-family: Georgia, 'Times New Roman', serif;
  font-size: 13px;
  line-height: 1.6;
  color: #111827;
  background: #ffffff;
}
.legal-doc h1 {
  font-size: 22px;
  font-weight: 700;
  text-align: center;
  margin-bottom: 16px;
}
.legal-doc h2 {
  font-size: 15px;
  font-weight: 700;
  text-transform: uppercase;
  margin: 14px 0 6px;
}
.legal-doc p {
  margin: 2px 0 6px;
}
.legal-doc .field {
  white-space: pre-wrap;
}
.legal-doc table {
  width: 100%;
  border-collapse: collapse;
  margin: 12px 0;
}
.legal-doc th,
.legal-doc td {
  border: 1px solid #9ca3af;
  padding: 4px 8px;
  text-align: left;
  vertical-align: top;
}
.legal-doc .key-terms th {
  width: 35%;
  background: #f3f4f6;
}
.legal-doc thead th {
  text-align: center;
  background: #f3f4f6;
}
.legal-doc .signature-block tbody td {
  height: 30px;
  width: 38%;
}
.legal-doc .signature-block {
  break-inside: avoid;
}
.legal-doc .hint {
  display: block;
  font-size: 10px;
  font-weight: 400;
  color: #4b5563;
}
.legal-doc .attribution {
  font-size: 11px;
  color: #4b5563;
}
.legal-doc .standard-terms {
  break-before: page;
  margin-top: 24px;
}
.legal-doc :deep(a) {
  color: #1d4ed8;
  text-decoration: underline;
}
.legal-doc :deep(.standard-terms h1) {
  font-size: 18px;
  text-align: center;
}
.legal-doc :deep(.standard-terms ol) {
  list-style: decimal;
  padding-left: 22px;
}
.legal-doc :deep(.standard-terms li) {
  margin-bottom: 8px;
  text-align: justify;
}
/* Terms defined on the cover page, order form or key terms (Customer, Effective Date, ...). */
.legal-doc :deep([class$='_link']) {
  font-weight: 600;
}
</style>
