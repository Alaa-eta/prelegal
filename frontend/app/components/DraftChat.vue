<script setup lang="ts">
/** Chat with the AI assistant, which picks the document and fills it in as the conversation goes. */
const { messages, isThinking, error, send, reset } = useChat()

const draft = ref('')
const list = ref<HTMLElement | null>(null)
const input = ref<HTMLTextAreaElement | null>(null)

/** After the reply, focus returns to the input even if Send was clicked (that button is disabled while waiting). */
async function submit() {
  const text = draft.value.trim()
  if (!text || isThinking.value) return
  draft.value = ''
  if (!await send(text)) draft.value = text
  input.value?.focus()
}

/** Enter sends; Shift+Enter adds a new line. */
function onKeydown(event: KeyboardEvent) {
  if (event.key === 'Enter' && !event.shiftKey && !event.isComposing) {
    event.preventDefault()
    submit()
  }
}

watch(() => [messages.value.length, isThinking.value], async () => {
  await nextTick()
  list.value?.scrollTo({ top: list.value.scrollHeight, behavior: 'smooth' })
})
</script>

<template>
  <div class="flex h-full flex-col">
    <div ref="list" class="flex-1 space-y-3 overflow-y-auto pr-1" aria-live="polite">
      <div
        v-for="(message, index) in messages"
        :key="index"
        class="flex"
        :class="message.role === 'user' ? 'justify-end' : 'justify-start'"
      >
        <p
          class="max-w-[85%] whitespace-pre-wrap rounded-lg px-3 py-2 text-sm"
          :class="message.role === 'user' ? 'bg-[#209dd7] text-white' : 'bg-slate-100 text-slate-800'"
        >
          {{ message.content }}
        </p>
      </div>
      <p v-if="isThinking" class="text-sm text-[#888888]">Assistant is typing…</p>
    </div>

    <p v-if="error" role="alert" class="mt-3 text-sm text-red-700">{{ error }}</p>

    <form class="mt-4 flex items-end gap-2" @submit.prevent="submit">
      <label for="chat-input" class="sr-only">Message</label>
      <textarea
        id="chat-input"
        ref="input"
        v-model="draft"
        rows="2"
        placeholder="Type your answer…"
        class="block w-full resize-none rounded-md border border-slate-300 px-3 py-2 text-sm shadow-sm focus:border-[#209dd7] focus:outline-none focus:ring-2 focus:ring-[#209dd7]/30"
        @keydown="onKeydown"
      />
      <button
        type="submit"
        class="rounded-md bg-[#753991] px-4 py-2 text-sm font-semibold text-white shadow-sm hover:opacity-90 disabled:opacity-60"
        :disabled="isThinking || !draft.trim()"
      >
        Send
      </button>
    </form>

    <button
      type="button"
      class="mt-3 self-start text-sm font-medium text-slate-600 underline-offset-2 hover:text-slate-900 hover:underline"
      @click="reset"
    >
      Start over
    </button>
  </div>
</template>
