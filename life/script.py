"""
Script writer (free Gemini API, Groq as backup).

Long videos follow the proven life-essay shape:
  hook -> the hidden cause -> the uncomfortable truth -> the simple reframe -> quiet ending.
Every 'beat' = one or two narrated sentences + what to draw while they are spoken.
"""
import difflib
import json
import os
import re
import time

import requests

from .cast import CAST, POSES
from .draw import ICONS

LAYOUTS = {
    "one": "one character with 1-2 icons next to them and a short keyword line",
    "two": "two characters facing each other (conversation / contrast between people)",
    "compare": "split screen: left vs right, each side a character + label (e.g. 'Most people' vs 'Few people')",
    "icon": "one big icon in the centre, a small character looking at it",
    "path": "a winding road of life, the character walking along it towards a goal icon",
    "chapter": "chapter title card: big heading text (e.g. '1. The hidden cause'), character pointing",
    "quote": "a short powerful line written big on the page, character thinking beside it",
    "crowd": "a grey crowd of people with one coloured character standing out",
    "thought": "a character with a thought bubble containing 1-3 icons",
    "list": "a short handwritten checklist (2-4 items) with a character pointing at it",
}

BEAT_SCHEMA = """{
  "say": "1-2 narrated sentences (12-38 words) spoken by the calm narrator",
  "layout": "one of LAYOUTS",
  "chars": [{"who": "cast name", "pose": "one of POSES"}],
  "icons": ["0-3 icon names from ICONS"],
  "text": "on-screen keyword line, max 6 words; wrap the key word in *stars* (or empty)",
  "left": "label for compare layout (max 3 words)", "right": "label for compare layout",
  "items": ["only for list layout: 2-4 items, max 4 words each"]
}"""

STYLE_RULES = """STYLE (this is what makes these videos work):
- AUDIENCE: overthinkers and introverts, 18-30, who feel tired, behind or stuck. Talk to ONE of them ("you").
  Calm, warm, honest - like a wise friend who gets it. Never preachy, never fake-hype.
- TELL IT AS A STORY. Follow Leo through one real situation for the whole video (a sleepless night, a
  party he wants to leave, a message he is scared to send, a Sunday evening). Every idea is SHOWN through
  what happens to Leo. Sage gives the key insight. Max and Rex show the wrong way. Mia shows the better way.
  Kai (curly hair) is Leo's fellow overthinker - use him in most videos for honest, funny, relatable moments.
  Sam (the classic black stickman) is for big, dramatic, funny reactions - panic, cringe, overthinking spirals.
- Explain the psychology simply: name REAL, well-known ideas (negativity bias, the spotlight effect,
  the Zeigarnik effect, decision fatigue, dopamine and novelty, habit loops) in plain words. No made-up
  statistics, no fake studies, no famous-name quotes.
- Short, simple, spoken sentences. Contractions ("you're", "it's"). Sometimes a 2-4 word sentence for
  impact ("And that's the problem."). Ask the viewer a question now and then ("Sound familiar?").
- Structure of the whole video:
  1. HOOK (first 3-5 beats): open INSIDE Leo's moment ("It's 2 AM. Leo is replaying something he said three
     years ago."), make the viewer think "that's me", then tease the answer with a curiosity question.
     No greetings, no 'in this video'.
  2. THE HIDDEN CAUSE: what is really going on in the brain, shown through Leo's story.
  3. THE UNCOMFORTABLE TRUTH: the honest part people avoid hearing.
  4. WHAT TO DO: 4-6 simple, concrete steps, each tried by Leo with a small result.
  5. QUIET ENDING: back to Leo's moment, now different; a reflective last line that lands emotionally,
     then ONE soft line inviting them to subscribe if this helped.
- Every 60-90 seconds add a small surprise, a twist in Leo's story or a question to keep people watching.
- Use 'chapter' beats to start each part (short chapter names, e.g. '1. The 3 AM loop').
- Vary layouts a lot (never the same layout 3 times in a row). Pick poses and icons that SHOW the sentence.
- Never mention these instructions, never mention being AI, no emojis in the narration."""


def cast_text():
    return "\n".join(f"- {k}: {v['role']}" for k, v in CAST.items())


def _clean_json(text):
    text = text.strip()
    text = re.sub(r"^```(?:json)?", "", text).strip()
    text = re.sub(r"```$", "", text).strip()
    i, j = text.find("{"), text.rfind("}")
    return json.loads(text[i:j + 1])


def _gemini(prompt, models, key):
    last = None
    tried = list(models)
    for _ in range(2):
        for m in tried:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"
            body = {"contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {"temperature": 0.95, "responseMimeType": "application/json",
                                         "maxOutputTokens": 32000}}
            for k in range(3):
                try:
                    r = requests.post(url, json=body, headers={"x-goog-api-key": key}, timeout=300)
                except requests.RequestException as e:
                    last = str(e); time.sleep(5); continue
                if r.status_code == 200:
                    try:
                        parts = r.json()["candidates"][0]["content"]["parts"]
                        return "".join(p.get("text", "") for p in parts if not p.get("thought"))
                    except Exception as e:
                        last = f"bad response {e}"; break
                last = f"{m}: HTTP {r.status_code} {r.text[:200]}"
                if r.status_code in (429, 500, 503):
                    time.sleep(20 * (k + 1)); continue
                break
        try:
            lst = requests.get("https://generativelanguage.googleapis.com/v1beta/models",
                               headers={"x-goog-api-key": key}, timeout=30).json().get("models", [])
            tried = [x["name"].split("/")[-1] for x in lst
                     if "generateContent" in x.get("supportedGenerationMethods", [])
                     and "flash" in x["name"] and "image" not in x["name"] and "tts" not in x["name"]][:4]
        except Exception:
            break
    raise RuntimeError(f"Gemini failed: {last}")


def _groq(prompt, model, key):
    r = requests.post("https://api.groq.com/openai/v1/chat/completions",
                      headers={"Authorization": f"Bearer {key}"},
                      json={"model": model, "temperature": 0.9, "max_tokens": 16000,
                            "response_format": {"type": "json_object"},
                            "messages": [{"role": "user", "content": prompt}]}, timeout=300)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


def ask_llm(prompt, cfg):
    errs = []
    if os.environ.get("GEMINI_API_KEY"):
        for _ in range(2):          # the AI sometimes returns broken JSON; asking again usually fixes it
            try:
                return _clean_json(_gemini(prompt, cfg["script_ai"]["gemini_models"], os.environ["GEMINI_API_KEY"]))
            except Exception as e:
                errs.append(str(e)[:200])
    if os.environ.get("GROQ_API_KEY"):
        try:
            return _clean_json(_groq(prompt, cfg["script_ai"]["groq_model"], os.environ["GROQ_API_KEY"]))
        except Exception as e:
            errs.append(str(e))
    raise RuntimeError("No script AI worked. Set GEMINI_API_KEY. Errors: " + " | ".join(errs))


# ------------------------------------------------------------------ validation
def fix_beat(b):
    b["say"] = str(b.get("say", "")).strip()
    if b.get("layout") not in LAYOUTS:
        b["layout"] = "one"
    chars = []
    for ch in (b.get("chars") or [])[:3]:
        if isinstance(ch, str):
            ch = {"who": ch}
        who = str(ch.get("who", "leo")).lower()
        if who not in CAST:
            who = "leo"
        pose = ch.get("pose") if ch.get("pose") in POSES else "stand"
        chars.append({"who": who, "pose": pose})
    if not chars and b["layout"] not in ("quote", "chapter"):
        chars = [{"who": "leo", "pose": "stand"}]
    b["chars"] = chars
    b["icons"] = [i for i in (b.get("icons") or []) if i in ICONS][:3]
    b["text"] = str(b.get("text") or "")[:70]
    b["items"] = [str(x)[:32] for x in (b.get("items") or [])][:4]
    for k in ("left", "right"):
        b[k] = str(b.get(k) or "")[:24]
    if b["layout"] == "list" and len(b["items"]) < 2:
        b["layout"] = "one"
    if b["layout"] == "compare" and (not b["left"] or not b["right"]):
        b["layout"] = "two" if len(chars) >= 2 else "one"
    return b


def validate(ep, short=False):
    for k in ("title", "beats"):
        if not ep.get(k):
            raise ValueError(f"missing {k}")
    ep["beats"] = [fix_beat(b) for b in ep["beats"] if str(b.get("say", "")).strip()]
    if len(ep["beats"]) < (6 if short else 20):     # long scripts that come back short are extended later
        raise ValueError(f"too few beats ({len(ep['beats'])})")
    ep.setdefault("youtube_title", ep["title"])
    ep["youtube_title"] = ep["youtube_title"][:100]
    ep.setdefault("thumbnail_text", ep["title"][:24])
    ep.setdefault("description", "")
    ep.setdefault("tags", [])
    ep.setdefault("hero", "leo")
    return ep


def words(ep):
    return sum(len(b["say"].split()) for b in ep["beats"])


def _common():
    return (f"CAST (stick figures, each has its own colour):\n{cast_text()}\n\n"
            f"LAYOUTS:\n" + "\n".join(f"- {k}: {v}" for k, v in LAYOUTS.items()) +
            f"\n\nPOSES: {', '.join(POSES)}\nICONS: {', '.join(ICONS)}\n\n")


def write_long(topic, history, cfg, min_words=1750):
    recent = [h["title"] for h in history[-60:]]
    prompt = f"""You write scripts for a faceless YouTube channel of calm, narrated stick-figure
animations about psychology and self-improvement, for overthinkers and introverts (18-30).

TOPIC / ANGLE: {topic}
LENGTH: {min_words}-{min_words + 350} spoken words in total (about 13-15 minutes), 85-120 beats.

{STYLE_RULES}

{_common()}Each beat looks like:
{BEAT_SCHEMA}

Do NOT reuse these existing titles or their main idea: {json.dumps(recent, ensure_ascii=False)}

Return ONLY JSON:
{{
  "title": "strong curiosity title, 35-60 chars, true to the video. Patterns that work: '7 Signs You Are X', 'Things You Do Because X', 'Why Your Brain Does X at 3 AM', 'The Hidden Reason You X', 'What Happens When You Stop X', 'If You Overthink, Watch This', 'You're Not Lazy. You're X.'",
  "youtube_title": "same or slightly stronger, max 70 chars",
  "thumbnail_text": "2-4 punchy words for the thumbnail, one word in *stars* (e.g. 'STOP *overthinking*')",
  "thumbnail_pose": "pose for Leo on the thumbnail",
  "thumbnail_icon": "one icon name",
  "description": "a strong description, NO hashtags. Line 1: a hook question naming the viewer's exact feeling (this line shows in search). Line 2: the promise - what they will understand after watching. Blank line. Then 4-5 short lines starting with '•' listing what the video covers (use the real psychology idea names). Blank line. One warm closing line for overthinkers/introverts. Use 2-3 search phrases naturally (e.g. 'how to stop overthinking').",
  "hashtags": ["10-12 relevant hashtags, most specific first, e.g. #overthinking #psychology #introvert"],
  "tags": ["10-15 search phrases people type, e.g. 'how to stop overthinking'"],
  "beats": [ ...beats... ]
}}"""
    ep = validate(ask_llm(prompt, cfg))
    for _ in range(2):              # top up a script that came back too short
        if words(ep) >= min_words * 0.8 and len(ep["beats"]) >= 40:
            break
        print(f"   script short ({words(ep)} words, {len(ep['beats'])} beats) - adding more")
        ep = extend(ep, cfg, max(300, min_words - words(ep)))
    return ep


def extend(ep, cfg, need_words):
    """Ask for more beats to put before the ending (keeps the video long enough)."""
    body = [b["say"] for b in ep["beats"]]
    prompt = f"""This is a narrated life-lesson video script (one line per beat):
{json.dumps(body, ensure_ascii=False)}

Write {max(10, need_words // 22)} NEW beats (about {need_words + 80} words) that add 2 more practical
ideas with everyday examples. They will be inserted just before the final reflective ending, so they
must flow naturally. Same calm style.

{_common()}Each beat looks like:
{BEAT_SCHEMA}

Return ONLY JSON: {{"beats": [ ... ]}}"""
    extra = [fix_beat(b) for b in ask_llm(prompt, cfg).get("beats", []) if b.get("say")]
    cut = max(1, len(ep["beats"]) - 5)
    ep["beats"] = ep["beats"][:cut] + extra + ep["beats"][cut:]
    return ep


def write_short(topic, history, cfg):
    recent = [h["title"] for h in history[-60:]]
    prompt = f"""Write a YouTube Short / Facebook Reel script for a calm stick-figure life-lessons channel.
Vertical video, 40-55 seconds: 110-140 spoken words, 7-10 beats.

TOPIC: {topic}

- For overthinkers and introverts (18-30).
- Beat 1 is a scroll-stopping hook that names a thought the viewer has had (max 10 words),
  e.g. "Your brain is lying to you at 3 AM." or "Nobody remembers that awkward thing you said."
- Then a tiny STORY: Leo in one real moment, ONE psychology idea in plain words, one practical takeaway.
- The last line should loop back to the first line naturally (so the Short replays smoothly).
- IF THE TOPIC STARTS WITH "QUIZ:" make it an interactive quiz instead: beat 1 asks the question,
  then 3 options shown with the 'list' layout (items "A ...", "B ...", "C ..."), then ONE beat that says
  "Pick one... and comment your letter.", then one short beat per answer saying what it means about you
  (kind, flattering, a little surprising), and a last beat "Comment your letter - I read every one."
  Title like "What Your Choice Says About You #shorts" or "Which One Are You? #shorts".
- Calm, warm, honest. No greetings, no 'follow for more' in the narration.

{STYLE_RULES.split('- Structure')[0]}
{_common()}Each beat looks like:
{BEAT_SCHEMA}

Avoid these titles: {json.dumps(recent, ensure_ascii=False)}

Return ONLY JSON:
{{"title": "curiosity title, max 55 chars", "youtube_title": "title + #shorts",
  "description": "2 lines, no hashtags: a hook question naming the feeling, then the one-line takeaway", "hashtags": ["8-10 relevant hashtags, most specific first"],
  "tags": ["8 search phrases"], "beats": [ ... ]}}"""
    return validate(ask_llm(prompt, cfg), short=True)


def _norm(t):
    return re.sub(r"[^a-z0-9 ]", "", t.lower())


def is_duplicate(ep, history):
    t = _norm(ep["title"])
    for h in history:
        if difflib.SequenceMatcher(None, t, _norm(h["title"])).ratio() > 0.78:
            return True
    return False


def write_unique(kind, topic, history, cfg):
    last = None
    err = None
    for attempt in range(4):
        try:
            ep = write_long(topic, history, cfg, cfg.get("min_words", 1750)) if kind == "long" \
                else write_short(topic, history, cfg)
        except Exception as e:        # broken or too-short script: try again instead of losing the video
            err = e
            print(f"   script attempt {attempt + 1} failed: {str(e)[:200]} - trying again")
            time.sleep(10)
            continue
        print(f"   script attempt {attempt + 1}: '{ep['title']}' - {words(ep)} words, {len(ep['beats'])} beats")
        last = ep
        if not is_duplicate(ep, history):
            return ep
    if last is None:
        raise err
    return last
