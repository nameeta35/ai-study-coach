# Study Coach article library

Use Node.js 24. Start the [backend](../backend/README.md) on port 8000 with the
local learner configured and the database migrated. From this directory run:

```sh
npm ci
npm test
npm run build
npm run dev
```

Open the Vite URL and select **Kubernetes health checks**. The source opens in
a new tab. Vite proxies `/articles` to the local API during development.
