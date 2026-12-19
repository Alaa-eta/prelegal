<script setup lang="ts">
/** The Prelegal wordmark. `light` is for dark backgrounds. */
defineProps<{ light?: boolean }>()
</script>

<template>
  <span class="inline-flex items-center gap-2">
    <span class="flex size-8 items-center justify-center rounded-lg bg-[#ecad0a] text-base font-bold text-[#032147]">P</span>
    <span class="text-lg font-bold tracking-tight" :class="light ? 'text-white' : 'text-[#032147]'">Prelegal</span>
  </span>
</template>
