/** Sends visitors who have not signed in back to the login page. */
export default defineNuxtRouteMiddleware(() => {
  if (!useUser().user.value) return navigateTo('/')
})
