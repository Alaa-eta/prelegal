/** Sends visitors who have not signed in to the sign-in page. */
export default defineNuxtRouteMiddleware(async () => {
  const { user, load } = useUser()
  await load()
  if (!user.value) return navigateTo('/')
})
