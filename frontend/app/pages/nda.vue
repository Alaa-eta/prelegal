<script setup lang="ts">
definePageMeta({ middleware: 'auth' })

const { user, signOut } = useUser()
const { fields } = useNda()

async function logout() {
  signOut()
  await navigateTo('/')
}
const { download, isGenerating, error } = useNdaPdf()

const documentRef = ref<{ root: HTMLElement | null } | null>(null)

async function downloadPdf() {
  const element = documentRef.value?.root
  if (element) await download(element, ndaFilename(fields.value))
}
</script>

<template>
  <div class="min-h-screen bg-slate-100">
    <header class="border-b border-slate-200 bg-white">
      <div class="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
        <div>
          <p class="text-sm font-semibold tracking-wide text-indigo-600">Prelegal</p>
          <h1 class="text-xl font-bold text-slate-900">Mutual NDA Creator</h1>
        </div>
        <div class="flex items-center gap-4">
          <span class="hidden text-sm text-slate-600 sm:inline">{{ user?.email }}</span>
          <button type="button" class="text-sm font-medium text-slate-600 hover:text-slate-900" @click="logout">
            Sign out
          </button>
          <button
            type="button"
            class="rounded-md bg-indigo-600 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-indigo-500 disabled:cursor-wait disabled:opacity-60"
            :disabled="isGenerating"
            @click="downloadPdf"
          >
            {{ isGenerating ? 'Generating PDF…' : 'Download PDF' }}
          </button>
        </div>
      </div>
    </header>

    <p v-if="error" role="alert" class="mx-auto mt-4 max-w-7xl px-6 text-sm text-red-700">
      {{ error }}
    </p>

    <main class="mx-auto grid max-w-7xl gap-6 px-6 py-6 lg:grid-cols-[minmax(0,2fr)_minmax(0,3fr)]">
      <div class="flex h-[70vh] flex-col rounded-lg bg-white p-6 shadow-sm lg:sticky lg:top-6 lg:h-[calc(100vh-3rem)]">
        <p class="mb-4 text-sm text-slate-600">
          Chat with the assistant. The agreement on the right fills in as you answer.
        </p>
        <NdaChat class="min-h-0 flex-1" />
      </div>

      <div class="rounded-lg bg-white p-8 shadow-sm sm:p-12">
        <NdaDocument ref="documentRef" :fields="fields" />
      </div>
    </main>

    <footer class="mx-auto max-w-7xl px-6 pb-8 text-xs text-slate-500">
      Based on the Common Paper Mutual NDA, used under CC BY 4.0. Prelegal does not provide legal advice.
    </footer>
  </div>
</template>
