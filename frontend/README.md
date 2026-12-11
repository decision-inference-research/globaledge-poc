# GlobalEdge Market Assistant: broker Q&A frontend (HQ#83)

A small broker-facing page for the GlobalEdge POC. A broker types a plain-English question (or picks one of the five required demo questions from HQ#77), and the page shows the answer returned by the n8n agent workflow, with its sources, calculations, tools used and any missing-data notice.

- **Owner:** Tamicia Sylvester (@tsylvester2)
- **Task:** [HQ#83](https://github.com/decision-inference-research/HQ/issues/83)
- **Interface it follows:** `docs/component-interfaces-draft.md` §4 (Answer Record, HQ#74/HQ#69). It is a frontend only: no backend, database, login or API keys.

## Status

| Item | State |
|---|---|
| Layout, question input, 5 example questions | Done |
| Answer card: status badge, sources, calculations, tools used, missing-data notice | Done |
| Loading, error with retry (question kept), empty-input and double-submit guards | Done |
| Keyboard labels/focus, laptop and narrow-screen layouts | Done |
| **Demo mode** with clearly labeled sample answers | Done. **Sample data, not evidence of live integration** |
| Live connection to `GE · agent query` Chat Trigger | **Not yet tested.** Waiting on HQ#74/HQ#75 and Leo's endpoint |

## Run it locally

You need Node.js 20 or newer.

```sh
cd frontend
npm install        # .npmrc sets legacy-peer-deps; if npm still errors, run: npm install --legacy-peer-deps
npm run dev        # open http://localhost:3000
```

Other commands: `npm test` (11 unit tests), `npm run build` then `node .output/server/index.mjs` (production build, also on port 3000).

## Demo mode vs. live mode

The page reads one setting, `VITE_N8N_CHAT_URL`.

- **Empty or missing:** demo mode. A yellow "Demo mode — sample answers, not live data" banner shows, and every sample answer ends with "(sample)". The Apple example returns an `ok` sample, Netflix returns `insufficient_evidence`, and any question containing the word "error" simulates a network failure.
- **Set:** live mode. The banner disappears and questions go to n8n.

To go live, set the chat URL in the repository-root `.env` file. Use the root `.env.example` as a template if needed.

```dotenv
VITE_N8N_CHAT_URL=http://localhost:5679/webhook/<chat-trigger-id>/chat
```

Restart `npm run dev` after changing it. Git ignores the root `.env` file.

## Request and response mapping

**Request** (POST, JSON) to the Chat Trigger URL, using the n8n chat format:

```json
{ "action": "sendMessage", "sessionId": "<random per page load>", "chatInput": "<broker question>" }
```

**Response** expected from `Return Broker Answer` (`output` plus the Answer Record fields):

| Field | Shown as |
|---|---|
| `answer` (falls back to `output`) | Answer text, rendered as **plain text** (never as HTML) |
| `status` | Badge: `ok` Answered · `insufficient_evidence` Not enough data · `unsupported` Outside available data · `ambiguous` Needs clarification · `error` Error. Non-`ok` statuses also show a notice box |
| `citations` | Numbered source chips. `filing:<page>:<n>` shows as "SEC 10-Q, page N", `news:*` as "News article"; the raw id is shown too |
| `calculations` | Table of ticker / operation / value / unit |
| `tools_called` | Chips: News search, SEC filing search, Price data |
| `evidence_status` | Read, not displayed separately |

Missing fields are simply not shown. The page never invents citations, prices, dates or calculations. Unknown fields are ignored, and unexpected types are dropped.

## Needs confirming with Leo (HQ#74 / HQ#75)

1. The final Chat Trigger URL and where the live test runs (n8n is local/loopback on Leo's machine; the page must run where it can reach it, or on the shared server).
2. **CORS:** the Chat Trigger's *Allowed Origins (CORS)* option must allow the page's origin (e.g. `http://localhost:3000`).
3. That `Return Broker Answer` returns the Answer Record fields at the top level of the JSON (not only `output`), so sources and calculations can be shown. Publication dates and reporting periods are shown only if the backend adds them to the response.
4. Response mode stays `When Last Node Finishes` (not streaming), as `ARCHITECTURE.md` §6.2 specifies.

## Origin and stack

Generated with Lovable, then made independent of it: the Lovable build-config package, the Lovable error-reporting hook and the `.lovable/` folder were removed, and `vite.config.ts` was replaced with a standard TanStack Start + Vite + Nitro (`node-server`) config. It does not depend on Lovable's hosting, database, login or AI gateway. The only external request besides the n8n endpoint is Google Fonts.

Stack: React 19, TanStack Start/Router, Tailwind CSS 4, shadcn/ui components, lucide-react icons, Vitest.
