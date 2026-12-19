# Prelegal Frontend

A [Nuxt 4](https://nuxt.com) app for drafting legal agreements. Users chat with an AI
assistant, which picks one of the 11 Common Paper documents in `../catalog.json` and fills
it in; the document preview updates after every reply and can be downloaded as a PDF.
Users sign in first at `/` (a placeholder sign-in) and draft at `/draft`.

## Requirements

- Node.js `^22.22.3`, `^24.15.0` or `>=26` (Nuxt's supported versions)
- npm

## Getting started

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000. Start the backend too (see the root README) so sign-in works.

## Scripts

| Command             | What it does                          |
| ------------------- | ------------------------------------- |
| `npm run dev`       | Start the dev server with hot reload  |
| `npm run build`     | Build for production                  |
| `npm run preview`   | Preview the production build locally  |
| `npm run generate`  | Build a static site into `.output/public` |
| `npm test`          | Run the Vitest unit tests             |
| `npx nuxt typecheck`| Type-check the project                |

## How it works

```
app/
  pages/index.vue            Placeholder sign-in page
  pages/draft.vue                 Chat and live preview side by side, plus the Download PDF button
  middleware/auth.ts              Sends signed-out visitors back to the sign-in page
  composables/useUser.ts          Signed-in user (kept in localStorage), signIn and signOut
  components/DraftChat.vue        Chat with the AI assistant
  components/DocumentPreview.vue  Cover page (key terms, signatures) + the template's Standard Terms
  composables/useDraft.ts         Draft state (useDraft), the conversation (useChat), PDF download (usePdf)
  utils/document.ts               Draft types, catalog lookup, template loading, PDF file name
```

- **Templates**: the legal text is read at build time from the repository's
  `templates/` directory (via the `#templates` alias in `nuxt.config.ts`), so that
  directory stays the single source of truth. The backend decides which fields each
  document has; the frontend renders whatever draft it returns.
- **Safety**: only the trusted template HTML is rendered with `v-html`. Everything the
  user types is shown with normal text interpolation, so it is always escaped.
- **PDF**: generated in the browser with [html2pdf.js](https://github.com/eKoopmans/html2pdf.js),
  which captures the preview exactly as shown. `html2canvas` is aliased to
  `html2canvas-pro` because the original cannot parse Tailwind v4's `oklch()` colors.
  The PDF is image-based, so its text is not selectable.
- **Rendering**: the app runs client-side only (`ssr: false`). In production it is built
  with `npm run generate` and served by the FastAPI backend. In development, `/api` is
  proxied to the backend at http://localhost:8000.

## License

The legal text is from Common Paper's standard agreements, used under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See `../templates/LICENSE.txt`.
Documents produced by Prelegal are not legal advice.
