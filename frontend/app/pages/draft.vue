<script setup lang="ts">
definePageMeta({ middleware: 'auth' })

const route = useRoute()
const router = useRouter()
const { draft } = useDraft()
const { savedId, reset, open } = useChat()
const { download, isGenerating, error } = usePdf()
const loadError = ref<string | null>(null)

const title = computed(() => draft.value.documentId ? documentInfo(draft.value.documentId).name : 'New document')
useHead({ title: () => `${title.value} · Prelegal` })

/** The URL says which document is open: ?id=N resumes a saved one, no id starts a new one. */
async function syncWithUrl() {
  const id = Number(route.query.id) || null
  if (id === savedId.value) return
  loadError.value = null
  if (id === null) return reset()
  try {
    open(await $fetch<SavedDocument>(`/api/saved/${id}`))
  }
  catch {
    reset()
    loadError.value = 'That document could not be found.'
  }
}

await syncWithUrl()
watch(() => route.query.id, syncWithUrl)
// Keep the URL on the open document: the first save adds its id, Start over removes it.
watch(savedId, (id) => {
  if ((Number(route.query.id) || null) !== id) router.replace({ query: id ? { id } : {} })
})

const documentRef = ref<{ root: HTMLElement | null } | null>(null)

async function downloadPdf() {
  const element = documentRef.value?.root
  if (element) await download(element, documentFilename(draft.value))
}
</script>

<template>
  <main class="mx-auto flex max-w-7xl flex-col px-6 py-6 lg:h-[calc(100vh-4rem)]">
    <div class="flex flex-wrap items-center justify-between gap-4">
      <div class="min-w-0">
        <NuxtLink to="/documents" class="text-sm font-medium text-[#209dd7] hover:underline">← My documents</NuxtLink>
        <h1 class="mt-1 truncate text-2xl font-bold text-[#032147]">{{ title }}</h1>
      </div>
      <div class="flex items-center gap-4">
        <span v-if="savedId" class="flex items-center gap-1.5 text-sm text-[#888888]">
          <span class="size-2 rounded-full bg-emerald-500" /> Saved
        </span>
        <button
          type="button"
          class="rounded-lg bg-[#209dd7] px-4 py-2.5 text-sm font-semibold text-white shadow-sm hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50"
          :disabled="isGenerating || !draft.documentId"
          @click="downloadPdf"
        >
          {{ isGenerating ? 'Generating PDF…' : 'Download PDF' }}
        </button>
      </div>
    </div>

    <div role="note" class="mt-4 flex gap-3 rounded-lg border border-[#ecad0a]/40 bg-[#ecad0a]/10 px-4 py-3 text-sm text-[#032147]">
      <span class="font-bold text-[#ecad0a]" aria-hidden="true">!</span>
      <p>
        <strong>Draft only.</strong> Documents created with Prelegal are drafts and are subject to review by a
        qualified lawyer before you sign or rely on them.
      </p>
    </div>

    <p v-if="loadError || error" role="alert" class="mt-4 rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">
      {{ loadError || error }}
    </p>

    <div class="mt-6 grid gap-6 lg:min-h-0 lg:flex-1 lg:grid-cols-[minmax(0,2fr)_minmax(0,3fr)] lg:grid-rows-1">
      <section
        aria-label="Chat with the assistant"
        class="flex h-[70vh] flex-col rounded-xl border border-slate-200 bg-white p-6 shadow-sm lg:h-full"
      >
        <p class="mb-4 text-sm text-[#888888]">
          Chat with the assistant. The agreement fills in as you answer.
        </p>
        <DraftChat class="min-h-0 flex-1" />
      </section>

      <section
        aria-label="Document preview"
        class="rounded-xl border border-slate-200 bg-white p-8 shadow-sm sm:p-12 lg:overflow-y-auto"
      >
        <DocumentPreview ref="documentRef" :draft="draft" />
      </section>
    </div>
  </main>
</template>
