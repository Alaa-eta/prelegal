<script setup lang="ts">
definePageMeta({ middleware: 'auth' })
useHead({ title: 'My documents · Prelegal' })

const { data: documents, status, error } = await useFetch<SavedSummary[]>('/api/saved')
</script>

<template>
  <main class="mx-auto max-w-5xl px-6 py-10">
    <div class="flex flex-wrap items-end justify-between gap-4">
      <div>
        <h1 class="text-2xl font-bold text-[#032147]">My documents</h1>
        <p class="mt-1 text-sm text-[#888888]">Every agreement you draft is saved here automatically.</p>
      </div>
      <NuxtLink
        to="/draft"
        class="rounded-lg bg-[#753991] px-4 py-2.5 text-sm font-semibold text-white shadow-sm hover:opacity-90"
      >
        New document
      </NuxtLink>
    </div>

    <p v-if="status === 'pending'" class="mt-10 text-sm text-[#888888]">Loading your documents…</p>
    <p v-else-if="error" role="alert" class="mt-10 rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">
      Your documents could not be loaded. Please refresh the page.
    </p>

    <div
      v-else-if="!documents?.length"
      class="mt-10 rounded-xl border-2 border-dashed border-slate-300 bg-white px-6 py-16 text-center"
    >
      <h2 class="text-lg font-semibold text-[#032147]">No documents yet</h2>
      <p class="mx-auto mt-2 max-w-md text-sm text-[#888888]">
        Tell the assistant what you need, such as an NDA or a cloud service agreement, and it will draft it with you.
      </p>
      <NuxtLink to="/draft" class="mt-6 inline-block text-sm font-semibold text-[#209dd7] hover:underline">
        Create your first document →
      </NuxtLink>
    </div>

    <ul v-else class="mt-8 divide-y divide-slate-200 overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
      <li v-for="doc in documents" :key="doc.id">
        <NuxtLink
          :to="{ path: '/draft', query: { id: doc.id } }"
          class="flex items-center justify-between gap-4 px-6 py-4 transition-colors hover:bg-slate-50"
        >
          <div class="flex min-w-0 items-center gap-4">
            <span class="flex size-10 shrink-0 items-center justify-center rounded-lg bg-[#209dd7]/10 text-sm font-bold text-[#209dd7]">
              {{ doc.documentName.charAt(0) }}
            </span>
            <div class="min-w-0">
              <p class="truncate font-semibold text-[#032147]">{{ doc.documentName }}</p>
              <p class="truncate text-sm text-[#888888]">{{ partiesLabel(doc.parties) }}</p>
            </div>
          </div>
          <div class="flex shrink-0 items-center gap-4">
            <span class="hidden text-sm text-[#888888] sm:inline">{{ editedLabel(doc.updatedAt) }}</span>
            <span class="text-sm font-semibold text-[#209dd7]">Open →</span>
          </div>
        </NuxtLink>
      </li>
    </ul>
  </main>
</template>
