/** Sends signed-in users from the sign-in and sign-up pages to their documents. */
export default defineNuxtRouteMiddleware(async () => {
  const { user, load } = useUser()
  await load()
  if (user.value) return navigateTo('/documents')
})
