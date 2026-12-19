<script setup lang="ts">
const { user, signIn } = useUser()

if (user.value) await navigateTo('/draft')

const email = ref('')
const password = ref('')
const isSubmitting = ref(false)
const error = ref<string | null>(null)

async function submit() {
  isSubmitting.value = true
  error.value = null
  try {
    await signIn(email.value, password.value)
    await navigateTo('/draft')
  }
  catch {
    error.value = 'Sign in failed. Please check your email and try again.'
  }
  finally {
    isSubmitting.value = false
  }
}

const input =
  'mt-1 block w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm shadow-sm ' +
  'focus:border-[#209dd7] focus:outline-none focus:ring-2 focus:ring-[#209dd7]/30'
</script>

<template>
  <div class="flex min-h-screen items-center justify-center bg-slate-100 px-6">
    <div class="w-full max-w-sm rounded-lg bg-white p-8 shadow-sm">
      <p class="text-sm font-semibold tracking-wide text-[#ecad0a]">Prelegal</p>
      <h1 class="mt-1 text-2xl font-bold text-[#032147]">Sign in</h1>
      <p class="mt-2 text-sm text-[#888888]">Draft common legal agreements in minutes.</p>

      <form class="mt-6 space-y-4" @submit.prevent="submit">
        <div>
          <label for="email" class="block text-sm font-medium text-slate-700">Email</label>
          <input id="email" v-model="email" type="email" required autocomplete="email" :class="input">
        </div>
        <div>
          <label for="password" class="block text-sm font-medium text-slate-700">Password</label>
          <input id="password" v-model="password" type="password" autocomplete="current-password" :class="input">
        </div>

        <p v-if="error" role="alert" class="text-sm text-red-700">{{ error }}</p>

        <button
          type="submit"
          class="w-full rounded-md bg-[#753991] px-4 py-2 text-sm font-semibold text-white shadow-sm hover:opacity-90 disabled:cursor-wait disabled:opacity-60"
          :disabled="isSubmitting"
        >
          {{ isSubmitting ? 'Signing in…' : 'Sign in' }}
        </button>
      </form>

      <p class="mt-6 text-xs text-[#888888]">
        Preview build: any email signs you in. Accounts and passwords are coming soon.
      </p>
    </div>
  </div>
</template>
