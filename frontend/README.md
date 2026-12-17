# Study Coach article library

Use Node.js 24. Start the [backend](../backend/README.md) on port 8000 with the
local learner configured and the database migrated. From this directory run:

```sh
npm ci
npm run lint
npm run format:check
npm test
npm run build
npm run dev
```

Open the Vite URL and select **Kubernetes health checks**. The source opens in
a new tab. Vite proxies `/articles` to the local API during development.

## Source layout

Keep feature code and tests together under `src/features/`. In `library/`,
`articlesApi.ts` validates the response and article URLs. `Library.tsx` manages
loading, retries, and rendering. Run `npm run format` to apply Prettier.
The build checks strict TypeScript before bundling.

## Start and resume

Keep FastAPI running on port 8000. Vite proxies both `/articles` and `/sessions`.
Select **Start Study** on the Kubernetes starter. The URL ends in
`#session=<uuid>`. Refresh to reload the same three probe explanations.
The browser sends a GET on refresh. A failed start can be retried with the
same idempotency key while the button remains mounted.
