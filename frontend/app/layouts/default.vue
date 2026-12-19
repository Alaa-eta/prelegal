<script setup lang="ts">
/** The signed-in app: header with navigation and account, page content, footer. */
const { user, signOut } = useUser()
const { reset } = useChat()
const route = useRoute()

/** Clears the conversation too, so the next person to sign in on this browser starts fresh. */
async function logout() {
  await signOut()
  reset()
  await navigateTo('/')
}

const navLink = (active: boolean) => [
  'rounded-md px-3 py-2 text-sm font-medium transition-colors',
  active ? 'bg-[#209dd7]/10 text-[#032147]' : 'text-slate-600 hover:bg-slate-100 hover:text-[#032147]',
]
</script>

<template>
  <div class="flex min-h-screen flex-col bg-slate-50">
    <header class="sticky top-0 z-10 border-b border-slate-200 bg-white/90 backdrop-blur">
      <div class="mx-auto flex h-16 max-w-7xl items-center justify-between gap-4 px-6">
        <div class="flex items-center gap-8">
          <NuxtLink to="/documents" aria-label="Prelegal home"><AppLogo /></NuxtLink>
          <nav class="hidden items-center gap-1 sm:flex">
            <NuxtLink to="/documents" :class="navLink(route.path.startsWith('/documents'))">My documents</NuxtLink>
            <NuxtLink to="/draft" :class="navLink(route.path.startsWith('/draft') && !route.query.id)">New document</NuxtLink>
          </nav>
        </div>
        <div class="flex items-center gap-3">
          <span class="hidden items-center gap-2 text-sm text-slate-600 md:flex">
            <span class="flex size-7 items-center justify-center rounded-full bg-[#032147] text-xs font-semibold uppercase text-white">
              {{ user?.email.charAt(0) }}
            </span>
            {{ user?.email }}
          </span>
          <button
            type="button"
            class="rounded-md border border-slate-300 px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-100"
            @click="logout"
          >
            Sign out
          </button>
        </div>
      </div>
    </header>

    <div class="flex-1">
      <slot />
    </div>

    <footer class="border-t border-slate-200 bg-white">
      <div class="mx-auto flex max-w-7xl flex-col gap-1 px-6 py-4 text-xs text-[#888888] sm:flex-row sm:justify-between">
        <span>{{ attribution }}</span>
        <span>Prelegal does not provide legal advice.</span>
      </div>
    </footer>
  </div>
</template>
