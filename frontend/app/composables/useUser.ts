export interface User {
  id: number
  email: string
}

const STORAGE_KEY = 'prelegal-user'

/**
 * The signed-in user, kept in localStorage so it survives reloads.
 * Sign-in is a placeholder: the backend accepts any email (PL-4).
 */
export function useUser() {
  const user = useState<User | null>('user', () => {
    const saved = localStorage.getItem(STORAGE_KEY)
    return saved ? JSON.parse(saved) as User : null
  })

  async function signIn(email: string, password: string) {
    user.value = await $fetch<User>('/api/login', { method: 'POST', body: { email, password } })
    localStorage.setItem(STORAGE_KEY, JSON.stringify(user.value))
  }

  function signOut() {
    user.value = null
    localStorage.removeItem(STORAGE_KEY)
  }

  return { user, signIn, signOut }
}
