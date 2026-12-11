# Halcyon card desk

A browser voice agent for a fictional card issuer. Press **Talk**, speak, and Nia answers out loud. She can match a sample card, explain fees, rewards, and eligibility, handle objections, and save a callback or a sample application. **Calls** shows a score and the customer details for each conversation in this browser.

Halcyon is not a real bank. Approval is never guaranteed. Do not enter a Social Security number or a real account number.

## Run

```bash
npm install
npm run dev
```

Open http://localhost:3000. The first talk downloads the speech models into the browser. Chrome or Edge is the most reliable, and a browser with WebGPU speaks faster than CPU-only fallback. Headphones keep the microphone from hearing the reply.

```bash
npm test
npm run build
npm start
```

`npm start` serves the production build. `npm run dev` stores conversations in `.pglite/`. A production process without `DATABASE_URL` keeps them in memory until it stops. With `DATABASE_URL`, the app uses Postgres and `npm run build` applies `migrations/`.

## Open-source speech

These run in the browser. No closed speech API is used.

| Step | Library | Model |
| --- | --- | --- |
| End-of-speech detection | `@ricky0123/vad-web` | Silero VAD |
| Speech to text | `@huggingface/transformers` | `Xenova/whisper-tiny.en` |
| Text to speech | `kokoro-js` | `onnx-community/Kokoro-82M-v1.0-ONNX`, voice `af_heart` |

## Environment variables

Set these in the environment. Do not commit values.

| Name | Purpose |
| --- | --- |
| `LLM_API_KEY` | Key for an OpenAI-compatible chat completions API. Omit it to use the built-in card guide. |
| `LLM_BASE_URL` | Optional. Defaults to `https://api.openai.com/v1`. |
| `LLM_MODEL` | Optional. Defaults to `gpt-4o-mini`. |
| `DATABASE_URL` | Optional Postgres connection for a hosted deploy. |

When `LLM_API_KEY` is set, replies are written by that model and must stay inside the card guide. Ending a call with at least two things you said also asks the model for a one-sentence review. The quality score on **Calls** stays a fixed rubric either way. The key is read only on the server.

Without a key, the speak button, Whisper, Kokoro, the card guide, saved calls, and the Calls desk all still run. Model-written replies and the end-of-call model review do not.
