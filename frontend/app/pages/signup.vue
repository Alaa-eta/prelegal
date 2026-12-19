<script setup lang="ts">
definePageMeta({ layout: 'auth', middleware: 'guest' })
useHead({ title: 'Create account · Prelegal' })
</script>

<template>
  <AuthForm mode="signup" />
</template>
