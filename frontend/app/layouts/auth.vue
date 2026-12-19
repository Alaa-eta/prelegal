<script setup lang="ts">
/** Sign-in and sign-up screens: a brand panel beside the form. */
const highlights = [
  '11 Common Paper agreements, from NDAs to cloud service terms',
  'Answer a few questions in chat; the document fills in as you go',
  'Pick up any document where you left off and download a PDF',
]
</script>

<template>
  <div class="grid min-h-screen lg:grid-cols-2">
    <aside class="hidden flex-col justify-between bg-[#032147] p-12 text-white lg:flex">
      <AppLogo light />
      <div>
        <h2 class="text-4xl font-bold leading-tight">Draft legal agreements<br>in minutes, not days.</h2>
        <ul class="mt-8 space-y-4 text-slate-200">
          <li v-for="item in highlights" :key="item" class="flex gap-3">
            <span class="mt-1.5 size-2 shrink-0 rounded-full bg-[#ecad0a]" />
            {{ item }}
          </li>
        </ul>
      </div>
      <p class="text-xs text-slate-400">{{ attribution }}</p>
    </aside>

    <main class="flex items-center justify-center bg-slate-50 px-6 py-12">
      <div class="w-full max-w-sm">
        <AppLogo class="mb-8 lg:hidden" />
        <slot />
      </div>
    </main>
  </div>
</template>
