import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vitest/config'

export default defineConfig({
  resolve: {
    alias: {
      '#templates': fileURLToPath(new URL('../templates', import.meta.url)),
      '#catalog': fileURLToPath(new URL('../catalog.json', import.meta.url)),
    },
  },
  test: {
    include: ['test/**/*.test.ts'],
  },
})
