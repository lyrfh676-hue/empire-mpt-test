"""Script generator for the Empire Minecraft channel, built on empire_ai.chat().

Prompt patterns used (ideas from free open-source prompt collections:
f/awesome-chatgpt-prompts role prompts, dair-ai Prompt-Engineering-Guide
(role + constraints + few-shot + self-critique), Anthropic prompt tutorial
(XML-tagged sections, explicit output format), openai-cookbook (draft then
critique then revise)). Patterns only; no text copied.
"""
import json, re, sys
from empire_ai import chat

SYSTEM = """You are a senior YouTube Shorts writer for a Minecraft story channel.
Rules:
- Hook in the first 2 seconds: a question, a threat, or a surprising claim.
- One idea per scene. Short spoken lines (max 12 words).
- Concrete visuals a blocky Minecraft camera can show. No real brands, no copied lore.
- Keep it family-safe. End with a loop or a cliffhanger line.
- Output only what the format asks for."""

FORMAT = """<format>
Return JSON only:
{"title": str (max 60 chars), "hook": str,
 "scenes": [{"n": int, "narration": str, "visual": str, "camera": str, "seconds": number}],
 "ending": str, "hashtags": [str]}
</format>"""

EXAMPLE = """<example>
{"title":"The Village That Vanished at Night","hook":"Every door in this village is open. Nobody is home.",
"scenes":[{"n":1,"narration":"Every door is open. Nobody is home.","visual":"empty village at dusk, doors swinging","camera":"slow push-in","seconds":3}],
"ending":"Then the bells started ringing.","hashtags":["#minecraft","#shorts"]}
</example>"""

def _json(text):
    m = re.search(r"\{.*\}", text, re.S)
    return json.loads(m.group(0)) if m else None

def make_script(topic, seconds=40, max_tokens=1400):
    brief = f"<topic>{topic}</topic>\n<length>about {seconds} seconds, 6-9 scenes</length>\n{FORMAT}\n{EXAMPLE}"
    # 1) draft
    draft = chat(brief, system=SYSTEM, max_tokens=max_tokens)
    # 2) critique: find weak hook, long lines, unfilmable visuals
    crit = chat("<draft>\n" + str(draft) + "\n</draft>\nList the 3 biggest weaknesses "
                "(hook strength, line length, visuals a Minecraft camera cannot show, pacing). "
                "Be specific, max 80 words.", system=SYSTEM, max_tokens=300)
    # 3) revise with the critique, same JSON format
    final = chat("<draft>\n" + str(draft) + "\n</draft>\n<critique>\n" + str(crit) +
                 "\n</critique>\nRewrite the script fixing every point.\n" + FORMAT,
                 system=SYSTEM, max_tokens=max_tokens)
    for t in (final, draft):
        try:
            data = _json(str(t))
            if data and data.get("scenes"):
                return data
        except Exception:
            pass
    return {"raw": str(final)}

if __name__ == "__main__":
    print(json.dumps(make_script(" ".join(sys.argv[1:]) or "a creeper that is afraid of players"),
                     ensure_ascii=False, indent=1))
