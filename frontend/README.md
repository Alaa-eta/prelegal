# Prelegal Frontend

A [Nuxt 4](https://nuxt.com) app for drafting legal agreements. The first feature is the
**Mutual NDA Creator** (Jira PL-3): fill in a form, see the completed Mutual NDA update
live, and download it as a PDF. Users sign in first at `/` (a placeholder sign-in, PL-4)
and the creator lives at `/nda`.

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
  pages/nda.vue              Form and live preview side by side, plus the Download PDF button
  middleware/auth.ts         Sends signed-out visitors back to the sign-in page
  composables/useUser.ts     Signed-in user (kept in localStorage), signIn and signOut
  components/NdaForm.vue     All Mutual NDA cover page fields
  components/NdaDocument.vue The completed NDA: filled-in cover page + Standard Terms
  composables/useNda.ts      Shared form state (useNda) and PDF download (useNdaPdf)
  utils/nda.ts               Field types, defaults, formatting, and template loading
```

- **Templates**: the legal text is read at build time from the repository's
  `templates/` directory (via the `#templates` alias in `nuxt.config.ts`), so that
  directory stays the single source of truth. The cover page intro and the Standard
  Terms come from `Mutual-NDA-coverpage.md` and `Mutual-NDA.md`.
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

The NDA text is from Common Paper's Mutual NDA, used under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See `../templates/LICENSE.txt`.
Documents produced by Prelegal are not legal advice.
