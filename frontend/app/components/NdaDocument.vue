<script setup lang="ts">
/**
 * The completed Mutual NDA: a cover page filled in from the form, followed by
 * the Common Paper Standard Terms rendered from templates/Mutual-NDA.md.
 *
 * Only trusted template HTML is rendered with v-html; every user-entered value
 * goes through normal text interpolation, so it is always escaped.
 */
const props = defineProps<{ fields: NdaFields }>()

const root = ref<HTMLElement | null>(null)
defineExpose({ root })

/** Shows a fill-in blank when the user has not entered a value yet. */
const orBlank = (value: string) => value.trim() || '________________'

const mndaTermOptions = computed(() => [
  {
    checked: props.fields.mndaTerm.type === 'expires',
    text: `Expires ${formatYears(props.fields.mndaTerm.years)} from Effective Date.`,
  },
  {
    checked: props.fields.mndaTerm.type === 'until-terminated',
    text: 'Continues until terminated in accordance with the terms of the MNDA.',
  },
])

const confidentialityOptions = computed(() => [
  {
    checked: props.fields.confidentialityTerm.type === 'years',
    text: `${formatYears(props.fields.confidentialityTerm.years)} from Effective Date, but in the case of trade secrets until Confidential Information is no longer considered a trade secret under applicable laws.`,
  },
  {
    checked: props.fields.confidentialityTerm.type === 'perpetual',
    text: 'In perpetuity.',
  },
])

const signatureRows = computed(() => {
  const [p1, p2] = props.fields.parties
  return [
    { label: 'Signature', values: ['', ''] },
    { label: 'Print Name', values: [p1.name, p2.name] },
    { label: 'Title', values: [p1.title, p2.title] },
    { label: 'Company', values: [p1.company, p2.company] },
    {
      label: 'Notice Address',
      hint: 'Use either email or postal address',
      values: [p1.noticeAddress, p2.noticeAddress],
    },
    { label: 'Date', values: ['', ''] },
  ]
})
</script>

<template>
  <article ref="root" class="nda-doc">
    <h1>Mutual Non-Disclosure Agreement</h1>

    <h2>Using this Mutual Non-Disclosure Agreement</h2>
    <div v-html="ndaTemplateHtml.coverPageIntro" />

    <h3>Purpose</h3>
    <p class="field">{{ orBlank(fields.purpose) }}</p>

    <h3>Effective Date</h3>
    <p class="field">{{ orBlank(formatDate(fields.effectiveDate)) }}</p>

    <h3>MNDA Term</h3>
    <ul class="options">
      <li v-for="option in mndaTermOptions" :key="option.text">
        <span class="box">{{ option.checked ? '☒' : '☐' }}</span>{{ option.text }}
      </li>
    </ul>

    <h3>Term of Confidentiality</h3>
    <ul class="options">
      <li v-for="option in confidentialityOptions" :key="option.text">
        <span class="box">{{ option.checked ? '☒' : '☐' }}</span>{{ option.text }}
      </li>
    </ul>

    <h3>Governing Law &amp; Jurisdiction</h3>
    <p>Governing Law: <span class="field">{{ orBlank(fields.governingLaw) }}</span></p>
    <p>
      Jurisdiction:
      <span class="field">{{ fields.jurisdiction.trim() ? `courts located in ${fields.jurisdiction.trim()}` : orBlank('') }}</span>
    </p>

    <h3>MNDA Modifications</h3>
    <p class="field">{{ fields.modifications.trim() || 'None.' }}</p>

    <div class="signature-block">
      <p>By signing this Cover Page, each party agrees to enter into this MNDA as of the Effective Date.</p>

      <table>
        <thead>
          <tr>
            <th />
            <th>Party 1</th>
            <th>Party 2</th>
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

    <p class="attribution" v-html="ndaTemplateHtml.coverPageAttribution" />

    <section class="standard-terms" v-html="ndaTemplateHtml.standardTerms" />
  </article>
</template>

<style scoped>
/* Plain hex colors and simple rules keep the on-screen preview and the PDF identical. */
.nda-doc {
  font-family: Georgia, 'Times New Roman', serif;
  font-size: 13px;
  line-height: 1.6;
  color: #111827;
  background: #ffffff;
}
.nda-doc h1 {
  font-size: 22px;
  font-weight: 700;
  text-align: center;
  margin-bottom: 16px;
}
.nda-doc h2 {
  font-size: 15px;
  font-weight: 700;
  text-transform: uppercase;
  margin: 14px 0 6px;
}
.nda-doc h3 {
  font-size: 14px;
  font-weight: 700;
  margin: 12px 0 2px;
}
.nda-doc p {
  margin: 2px 0 6px;
}
.nda-doc .field {
  white-space: pre-wrap;
}
.nda-doc .options li {
  display: flex;
  gap: 8px;
  margin: 2px 0;
}
.nda-doc .box {
  flex-shrink: 0;
}
.nda-doc table {
  width: 100%;
  border-collapse: collapse;
  margin: 12px 0;
}
.nda-doc th,
.nda-doc td {
  border: 1px solid #9ca3af;
  padding: 4px 8px;
  text-align: left;
  vertical-align: top;
}
.nda-doc thead th {
  text-align: center;
  background: #f3f4f6;
}
.nda-doc tbody td {
  height: 30px;
  width: 38%;
}
.nda-doc .signature-block {
  break-inside: avoid;
}
.nda-doc .hint {
  display: block;
  font-size: 10px;
  font-weight: 400;
  color: #4b5563;
}
.nda-doc .attribution {
  font-size: 11px;
  color: #4b5563;
}
.nda-doc .standard-terms {
  break-before: page;
  margin-top: 24px;
}
.nda-doc :deep(a) {
  color: #1d4ed8;
  text-decoration: underline;
}
.nda-doc :deep(.standard-terms h1) {
  font-size: 18px;
  text-align: center;
}
.nda-doc :deep(.standard-terms ol) {
  list-style: decimal;
  padding-left: 22px;
}
.nda-doc :deep(.standard-terms li) {
  margin-bottom: 8px;
  text-align: justify;
}
/* Terms defined on the cover page (Purpose, Effective Date, ...). */
.nda-doc :deep(.coverpage_link) {
  font-weight: 600;
}
</style>
