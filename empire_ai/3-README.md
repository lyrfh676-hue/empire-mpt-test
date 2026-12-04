# Empire AI rotation (free tier only)

Call `chat()` from empire_ai.py. It tries each provider in order and moves to
the next key automatically when one hits its free limit (HTTP 429 / quota /
auth error). If every keyed provider fails, it falls back to Pollinations,
which needs no key at all. `image_url()` gives free image generation for
thumbnails and scene art (Pollinations, no key, no account).

## Provider chain (all free, no card)

| # | Provider | Key needed | Free allowance | Good for |
|---|----------|-----------|----------------|----------|
| 1 | GitHub Models | GITHUB_TOKEN (PAT, Models:read) | free daily quota per model | scripts, titles, descriptions |
| 2 | Gemini (AI Studio) | GEMINI_API_KEY | free tier, refills daily | scripts, ideas |
| 3 | Groq | GROQ_API_KEY | free tier | fast drafts |
| 4 | OpenRouter | OPENROUTER_API_KEY | free `:free` models | extra depth |
| 5 | Cerebras | CEREBRAS_API_KEY | needs payment method - SKIPPED | - |
| - | Pollinations | none | unlimited, keyless | last-resort text + images |

Only providers with a key in `.env` are used. To add one later: paste
`PROVIDER_API_KEY=...` into `.env` on one line. Nothing else to change.

## Script generator (script_gen.py)

`make_script("topic", seconds=40)` returns JSON: title, hook, scenes (narration,
visual, camera, seconds), ending, hashtags. It runs three calls through chat():
draft, critique, revise. Patterns used (ideas only, from free GitHub prompt
collections): role + hard rules (hook in 2 s, lines max 12 words, filmable
visuals), XML-tagged sections and a fixed JSON format (Anthropic tutorial),
one few-shot example (Prompt-Engineering-Guide), draft-critique-revise
(openai-cookbook). Run: `python3 script_gen.py "your topic"`.

## Current state (Dec 4, 2026)

- Groq (openai/gpt-oss-120b): live, tested from the sandbox.
- OpenRouter (nvidia/nemotron-3-ultra-550b-a55b:free): live, tested.
- Gemini key 5: saved, but every call returns 403 "Permission denied on the
  service", so it falls through. Not resolved.
- GitHub Models: token exists, but from the sandbox the endpoint answers a bare
  "OK" (not a model answer), so it is treated as a failure and skipped. Retest
  from the real server.
- Cerebras: needs a payment method, skipped. SambaNova and Hugging Face: skipped
  (need Google phone approvals).
- Keyless Pollinations is the last resort for text and images.
- Keys live only in `.env` (never commit it) and in the vault.
