<script setup lang="ts">
const { fields, reset } = useNda()

const partyLabels = ['Party 1', 'Party 2'] as const

const input =
  'mt-1 block w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm shadow-sm ' +
  'focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/30'
const label = 'block text-sm font-medium text-slate-700'
const hint = 'mt-1 text-xs text-slate-500'
</script>

<template>
  <form class="space-y-8" @submit.prevent>
    <section class="space-y-4">
      <h2 class="text-base font-semibold text-slate-900">Agreement terms</h2>

      <div>
        <label for="purpose" :class="label">Purpose</label>
        <textarea id="purpose" v-model="fields.purpose" rows="3" :class="input" />
        <p :class="hint">How Confidential Information may be used.</p>
      </div>

      <div>
        <label for="effective-date" :class="label">Effective date</label>
        <input id="effective-date" v-model="fields.effectiveDate" type="date" required :class="input">
      </div>

      <fieldset>
        <legend :class="label">MNDA term</legend>
        <p :class="hint">The length of this MNDA.</p>
        <div class="mt-2 space-y-2 text-sm text-slate-700">
          <label class="flex items-center gap-2">
            <input v-model="fields.mndaTerm.type" type="radio" value="expires">
            Expires
            <input
              v-model.number="fields.mndaTerm.years"
              @change="fields.mndaTerm.years = clampYears(fields.mndaTerm.years)"
              type="number" min="1" max="99"
              aria-label="MNDA term in years"
              :disabled="fields.mndaTerm.type !== 'expires'"
              class="w-16 rounded-md border border-slate-300 px-2 py-1 disabled:bg-slate-100"
            >
            year(s) from the effective date
          </label>
          <label class="flex items-center gap-2">
            <input v-model="fields.mndaTerm.type" type="radio" value="until-terminated">
            Continues until terminated
          </label>
        </div>
      </fieldset>

      <fieldset>
        <legend :class="label">Term of confidentiality</legend>
        <p :class="hint">How long Confidential Information is protected.</p>
        <div class="mt-2 space-y-2 text-sm text-slate-700">
          <label class="flex items-center gap-2">
            <input v-model="fields.confidentialityTerm.type" type="radio" value="years">
            <input
              v-model.number="fields.confidentialityTerm.years"
              @change="fields.confidentialityTerm.years = clampYears(fields.confidentialityTerm.years)"
              type="number" min="1" max="99"
              aria-label="Confidentiality term in years"
              :disabled="fields.confidentialityTerm.type !== 'years'"
              class="w-16 rounded-md border border-slate-300 px-2 py-1 disabled:bg-slate-100"
            >
            year(s) from the effective date (trade secrets protected while they remain trade secrets)
          </label>
          <label class="flex items-center gap-2">
            <input v-model="fields.confidentialityTerm.type" type="radio" value="perpetual">
            In perpetuity
          </label>
        </div>
      </fieldset>

      <div class="grid gap-4 sm:grid-cols-2">
        <div>
          <label for="governing-law" :class="label">Governing law (state)</label>
          <input id="governing-law" v-model="fields.governingLaw" type="text" placeholder="Delaware" :class="input">
        </div>
        <div>
          <label for="jurisdiction" :class="label">Jurisdiction</label>
          <input id="jurisdiction" v-model="fields.jurisdiction" type="text" placeholder="New Castle, DE" :class="input">
          <p :class="hint">City or county and state, shown as "courts located in …".</p>
        </div>
      </div>

      <div>
        <label for="modifications" :class="label">MNDA modifications</label>
        <textarea id="modifications" v-model="fields.modifications" rows="3" placeholder="None" :class="input" />
        <p :class="hint">Optional. Any changes to the Standard Terms.</p>
      </div>
    </section>

    <section v-for="(party, index) in fields.parties" :key="index" class="space-y-4">
      <h2 class="text-base font-semibold text-slate-900">{{ partyLabels[index] }}</h2>
      <div class="grid gap-4 sm:grid-cols-2">
        <div>
          <label :for="`party-${index}-company`" :class="label">Company</label>
          <input :id="`party-${index}-company`" v-model="party.company" type="text" :class="input">
        </div>
        <div>
          <label :for="`party-${index}-name`" :class="label">Signatory name</label>
          <input :id="`party-${index}-name`" v-model="party.name" type="text" :class="input">
        </div>
        <div>
          <label :for="`party-${index}-title`" :class="label">Title</label>
          <input :id="`party-${index}-title`" v-model="party.title" type="text" :class="input">
        </div>
        <div>
          <label :for="`party-${index}-address`" :class="label">Notice address</label>
          <input :id="`party-${index}-address`" v-model="party.noticeAddress" type="text" :class="input">
          <p :class="hint">Email or postal address.</p>
        </div>
      </div>
    </section>

    <button
      type="button"
      class="text-sm font-medium text-slate-600 underline-offset-2 hover:text-slate-900 hover:underline"
      @click="reset"
    >
      Reset form
    </button>
  </form>
</template>
