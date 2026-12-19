<script setup lang="ts">
definePageMeta({ layout: 'auth', middleware: 'guest' })
useHead({ title: 'Sign in · Prelegal' })
</script>

<template>
  <AuthForm mode="signin" />
</template>
