// https://nuxt.com/docs/api/configuration/nuxt-config
import { fileURLToPath } from 'node:url'
import tailwindcss from '@tailwindcss/vite'

export default defineNuxtConfig({
  compatibilityDate: '2025-07-15',
  devtools: { enabled: true },

  // The app is a client-side document builder; no server rendering needed.
  ssr: false,

  app: {
    head: {
      title: 'Prelegal',
      htmlAttrs: { lang: 'en' },
    },
  },

  css: ['~/assets/css/main.css'],

  // In development, forward API calls to the FastAPI backend.
  nitro: {
    devProxy: {
      '/api': { target: 'http://localhost:8000/api', changeOrigin: true },
    },
  },

  alias: {
    // Legal templates live in the repository root (single source of truth).
    '#templates': fileURLToPath(new URL('../templates', import.meta.url)),
    '#catalog': fileURLToPath(new URL('../catalog.json', import.meta.url)),
  },

  vite: {
    plugins: [tailwindcss()],
    resolve: {
      alias: {
        // html2pdf.js depends on html2canvas, which cannot parse the oklch()
        // colors used by Tailwind v4. html2canvas-pro is a drop-in fork that can.
        html2canvas: 'html2canvas-pro',
      },
    },
  },
})
