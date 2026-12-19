<script setup lang="ts">
/** The sign-in and sign-up form; `mode` picks which. */
const props = defineProps<{ mode: 'signin' | 'signup' }>()

const { signIn, signUp } = useUser()
const isSignUp = computed(() => props.mode === 'signup')

const email = ref('')
const password = ref('')
const isSubmitting = ref(false)
const error = ref<string | null>(null)

const MESSAGES: Record<number, string> = {
  401: 'Incorrect email or password.',
  409: 'An account with this email already exists. Sign in instead.',
  422: 'Please enter a valid email and a password of at least 8 characters.',
}

async function submit() {
  isSubmitting.value = true
  error.value = null
  try {
    await (isSignUp.value ? signUp : signIn)(email.value, password.value)
    await navigateTo('/documents')
  }
  catch (e) {
    error.value = MESSAGES[statusOf(e) ?? 0] ?? 'Something went wrong. Please try again.'
  }
  finally {
    isSubmitting.value = false
  }
}

const input =
  'mt-1.5 block w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm shadow-sm ' +
  'focus:border-[#209dd7] focus:outline-none focus:ring-2 focus:ring-[#209dd7]/30'
</script>

<template>
  <div>
    <h1 class="text-2xl font-bold text-[#032147]">{{ isSignUp ? 'Create your account' : 'Welcome back' }}</h1>
    <p class="mt-2 text-sm text-[#888888]">
      {{ isSignUp ? 'Start drafting agreements in minutes.' : 'Sign in to continue to your documents.' }}
    </p>

    <form class="mt-8 space-y-5" @submit.prevent="submit">
      <div>
        <label for="email" class="block text-sm font-medium text-slate-700">Email</label>
        <input id="email" v-model="email" type="email" required autocomplete="email" :class="input">
      </div>
      <div>
        <label for="password" class="block text-sm font-medium text-slate-700">Password</label>
        <input
          id="password"
          v-model="password"
          type="password"
          required
          minlength="8"
          :autocomplete="isSignUp ? 'new-password' : 'current-password'"
          :class="input"
        >
        <p v-if="isSignUp" class="mt-1.5 text-xs text-[#888888]">At least 8 characters.</p>
      </div>

      <p v-if="error" role="alert" class="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{{ error }}</p>

      <button
        type="submit"
        class="w-full rounded-lg bg-[#753991] px-4 py-2.5 text-sm font-semibold text-white shadow-sm hover:opacity-90 disabled:cursor-wait disabled:opacity-60"
        :disabled="isSubmitting"
      >
        <template v-if="isSubmitting">{{ isSignUp ? 'Creating account…' : 'Signing in…' }}</template>
        <template v-else>{{ isSignUp ? 'Create account' : 'Sign in' }}</template>
      </button>
    </form>

    <p class="mt-8 text-center text-sm text-slate-600">
      <template v-if="isSignUp">
        Already have an account?
        <NuxtLink to="/" class="font-semibold text-[#209dd7] hover:underline">Sign in</NuxtLink>
      </template>
      <template v-else>
        New to Prelegal?
        <NuxtLink to="/signup" class="font-semibold text-[#209dd7] hover:underline">Create an account</NuxtLink>
      </template>
    </p>
  </div>
</template>
