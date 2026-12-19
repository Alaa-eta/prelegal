export interface User {
  id: number
  email: string
}

/** HTTP status of a failed $fetch call, if any. */
export function statusOf(error: unknown): number | undefined {
  return (error as { statusCode?: number }).statusCode
}

/**
 * The signed-in user. The session is an HttpOnly cookie the browser sends automatically,
 * so the user is loaded from /api/me once per page load.
 */
export function useUser() {
  const user = useState<User | null>('user', () => null)
  const loaded = useState('user-loaded', () => false)

  async function load() {
    if (loaded.value) return
    try {
      user.value = await $fetch<User>('/api/me')
    }
    catch {
      user.value = null
    }
    loaded.value = true
  }

  async function signIn(email: string, password: string) {
    user.value = await $fetch<User>('/api/signin', { method: 'POST', body: { email, password } })
  }

  async function signUp(email: string, password: string) {
    user.value = await $fetch<User>('/api/signup', { method: 'POST', body: { email, password } })
  }

  async function signOut() {
    await $fetch('/api/signout', { method: 'POST' })
    user.value = null
  }

  return { user, load, signIn, signUp, signOut }
}
