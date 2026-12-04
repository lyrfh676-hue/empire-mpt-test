#!/usr/bin/env python3
"""
empire_ai.py - free-AI rotation client for the Empire channel pipeline.

One function call tries each free provider in order; when one runs out of
tokens / rate limit / credits, the next key is used automatically.
All providers are free, no card needed. Keys live in .env next to this file
(never commit .env anywhere).

Usage:
    from empire_ai import chat, image_url
    text = chat("Write a 60-second Minecraft narration script about Bob.")
    img  = image_url("minecraft castle at sunset, pixel art")

Self-test (real call per configured provider):
    python3 empire_ai.py --test
"""
import json, os, sys, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))

def _load_env():
    env = {}
    p = os.path.join(HERE, ".env")
    if os.path.exists(p):
        for line in open(p):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip()
    for k in ("GITHUB_TOKEN", "GEMINI_API_KEY", "GROQ_API_KEY",
              "OPENROUTER_API_KEY", "CEREBRAS_API_KEY"):
        if os.environ.get(k):
            env[k] = os.environ[k]
    return env

# OpenAI-compatible endpoints, best free model first.
PROVIDERS = [
    {"name": "github-models", "env": "GITHUB_TOKEN",
     "url": "https://models.github.ai/inference/chat/completions",
     "model": "openai/gpt-4o-mini"},
    {"name": "gemini", "env": "GEMINI_API_KEY",
     "url": "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
     "model": "gemini-2.5-flash"},
    {"name": "groq", "env": "GROQ_API_KEY",
     "url": "https://api.groq.com/openai/v1/chat/completions",
     "model": "openai/gpt-oss-120b"},
    {"name": "openrouter", "env": "OPENROUTER_API_KEY",
     "url": "https://openrouter.ai/api/v1/chat/completions",
     "model": "nvidia/nemotron-3-ultra-550b-a55b:free"},
    {"name": "cerebras", "env": "CEREBRAS_API_KEY",
     "url": "https://api.cerebras.ai/v1/chat/completions",
     "model": "llama-3.3-70b"},
]

LAST_USED = None

def _post(url, headers, payload, timeout=40):
    h = {"User-Agent": "empire-ai/1.0"}
    h.update(headers)
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                 headers=h, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        body = r.read().decode()
    try:
        return json.loads(body)
    except ValueError:
        # some free endpoints answer 200 with plain text instead of JSON
        if len(body.strip()) > 20:  # a bare 'OK' is not an answer
            return {"choices": [{"message": {"content": body.strip()}}]}
        raise

def chat(prompt, system=None, max_tokens=800, providers=None):
    """Try each configured provider in order; return the first answer.
    Raises RuntimeError listing every failure if none answers."""
    global LAST_USED
    env = _load_env()
    msgs = ([{"role": "system", "content": system}] if system else []) + \
           [{"role": "user", "content": prompt}]
    errors = []
    for p in (providers or PROVIDERS):
        key = env.get(p["env"], "")
        if not key:
            continue  # provider not configured; silently skip
        try:
            out = _post(p["url"],
                        {"Authorization": "Bearer " + key,
                         "Content-Type": "application/json",
                         "Accept": "application/json"},
                        {"model": p["model"], "messages": msgs,
                         "max_tokens": max_tokens})
            LAST_USED = p["name"]
            return out["choices"][0]["message"]["content"].strip()
        except urllib.error.HTTPError as e:
            errors.append("%s: HTTP %s" % (p["name"], e.code))
        except Exception as e:
            errors.append("%s: %s" % (p["name"], e))
    # keyless last resort: Pollinations text endpoint (free, no account)
    try:
        url = "https://text.pollinations.ai/" + urllib.parse.quote(prompt[:1500])
        with urllib.request.urlopen(url, timeout=40) as r:
            LAST_USED = "pollinations"
            return r.read().decode().strip()
    except Exception as e:
        errors.append("pollinations: %s" % e)
    raise RuntimeError("all providers failed -> " + " | ".join(errors))

def image_url(prompt, width=1080, height=1920):
    """Free image generation (Pollinations, no key). Download the URL to use it."""
    return ("https://image.pollinations.ai/prompt/%s?width=%d&height=%d&nologo=true"
            % (urllib.parse.quote(prompt), width, height))

if __name__ == "__main__":
    import urllib.parse
    if "--test" in sys.argv:
        env = _load_env()
        configured = [p["name"] for p in PROVIDERS if env.get(p["env"])]
        print("configured providers:", ", ".join(configured) or "none")
        try:
            ans = chat("Reply with the single word: OK", max_tokens=10)
            print("chain works, answered by:", LAST_USED, "->", ans[:60])
        except RuntimeError as e:
            print("FAILED:", e)
    else:
        print(__doc__)
else:
    import urllib.parse
