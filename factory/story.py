"""
Writes a brand-new episode with the free Google Gemini API
(optional backup: Groq). Returns a dict the renderer understands.
"""
import json
import os
import re
import time

import requests

CHARACTER_BIBLE = """
SERIES: "Golu & Friends" - gentle, funny animated stories and songs for children aged 2-8,
set in a happy little Indian town called "Khushipur".

CHARACTERS (always use these ids exactly). Everyone lives in the village of Khushipur.
MAIN FAMILY (Golu should be in almost every episode):
- golu   : cheerful 7-year-old BOY, red cap, star T-shirt. Curious, brave, a bit impatient, loves laddoos
           and cricket. Catchphrase: Hindi "Golu hai na!" / English "Golu is here!"
- mishti : Golu's clever 6-year-old cousin, GIRL with curly pigtails and bows, dotted frock. Always has a plan.
           Catchphrase: Hindi "Mere paas ek idea hai!" / English "I have an idea!"
- toto   : Golu's funny 3-year-old little BROTHER. Talks fast and REPEATS words twice ("Yes yes! Look look!").
- dadi   : loving GRANDMOTHER in a saree, glasses, white bun, walking stick. Wise, warm, tells the lesson.
- papa   : Golu's father, tall, mustache, kurta. Works hard, tells silly jokes, sometimes forgetful.
- mummy  : Golu's mother, long plait, saree. Caring but strict about good habits; amazing cook.
VILLAGERS:
- masterji : the village school TEACHER, bald with round glasses and a bow tie. Loves puzzles, says
             "Very good, very good!" (Hindi "Shabaash!").
- lala     : LALA UNCLE, the round, jolly village SHOPKEEPER with a big mustache and a cap. Counts everything,
             a little greedy but kind at heart.
- kisan    : KISAN CHACHA, the FARMER with a turban (pagdi) and a beard. Knows everything about plants,
             rain and animals.
- doctor   : DOCTOR DIDI, the village doctor in a white coat with a ponytail and stethoscope. Gentle and calm,
             explains health simply.
- chintu   : Golu's best friend, a BOY with big glasses. Smart, a bit scared of everything.
- pinky    : Golu's friend, a sporty GIRL with a high ponytail. Fast runner, very bold.
- bablu    : Golu's friend, a chubby BOY who is always hungry and very funny.
- moti     : Golu's pet DOG (can bark "Bhow bhow!" but cannot talk in words).
- narrator : warm storyteller voice that describes what happens.
Use 2-4 characters per scene (max 4 on screen). Pick the villagers who fit the topic (doctor for health,
masterji for learning, kisan for nature, lala for money/sharing/market...). Keep everyone's personality
consistent in every episode.
No other characters can appear on screen. Others (birds, cows, other people) may be MENTIONED only.
Nobody can fly or do magic unless the story is clearly a dream.
"""

LOCATIONS = "village_square, farm, pond, shop, clinic, home, bedroom, school, village, park, garden, playground, market, forest, river, beach, mountain"
PROPS = "ball, kite, balloon, mango, apple, book, umbrella, cake, gift, flower, star, treasure, diya, lunchbox, toothbrush, map"

LANG_RULES = {
    "hi": """LANGUAGE: Write ALL spoken text (lines, quiz, moral_line, outro_line, quiz_intro, title)
in simple, everyday spoken HINDI using DEVANAGARI script (like Indian kids' cartoons).
Very common English words kids use (school, ball, sorry, thank you, okay) can stay, written in Devanagari.
youtube_title must be Hindi in Devanagari + a few searchable Roman words, e.g.
"गोलू की उड़ती पतंग 🪁 | Golu Aur Dost | Hindi Kahani | Moral Stories for Kids".""",
    "en": """LANGUAGE: Write ALL spoken text in simple, clear ENGLISH for small children
(short sentences, easy words, Indian setting and names are welcome).
youtube_title example: "Golu and the Runaway Kite 🪁 | Golu & Friends | Moral Story for Kids".""",
}

SCHEMA = """Return ONLY one JSON object with exactly these keys:
{
 "title": "short episode title (spoken language)",
 "theme": "the topic in 2-5 English words",
 "moral": "one short sentence lesson (spoken language)",
 "youtube_title": "max 95 characters, catchy + searchable, 1 emoji",
 "description": "3-5 sentence YouTube/Facebook description in the spoken language, then a line of 5 hashtags",
 "tags": ["12-18 search tags, mix of spoken language and English"],
 "thumbnail_text": "2-4 WORD punchy text for the thumbnail, e.g. 'KITE GONE?!' / 'पतंग गायब!'",
 "hero": "the main character id of this episode",
 "scenes": [
   {"location": "one of: LOCS", "time": "day|evening|night", "weather": "clear|rain|wind|snow",
    "mood": "happy|adventure|calm|night|funny|sad|spooky|inspire",
    "characters": ["2-4 character ids on screen"],
    "props": ["0-2 of: PROPS"],
    "caption": "optional short scene caption shown on screen, e.g. 'The next morning...' / 'अगली सुबह...' (or empty)",
    "lines": [ {"speaker": "narrator or a character id", "text": "...", "ask_viewer": false,
                "emotion": "happy|sad|surprised|scared|angry|laughing|thinking|neutral",
                "action": "idle|walk|jump|wave|dance|shake|nod|point|sleep"} ]
   }
 ],
 "quiz_intro": "Dadi invites kids to answer 3 questions (spoken language)",
 "quiz": [ {"question": "...", "answer": "...", "answered_by": "golu|mishti|toto|chintu|pinky|bablu"} ],
 "moral_line": "Dadi explains the lesson warmly in 2-3 sentences",
 "outro_line": "narrator asks kids to subscribe/follow and come back tomorrow for a new story, ends with bye bye",
 "short": {
   "title": "max 80 chars, catchy, for YouTube Shorts / Facebook Reels, 1 emoji",
   "hook_text": "2-5 WORD on-screen hook (spoken language)",
   "scene": {ONE funny or surprising mini-skit from this episode, same scene format as above, 2-3 characters
             (not narrator-heavy), 5-8 lines, MAX 80 spoken words. First line = instant hook.
             The last line is a cliffhanger, e.g. Toto: "What happens next? Watch the full story!"}
 }
}""".replace("LOCS", LOCATIONS).replace("PROPS", PROPS)

SONG_SCHEMA = """Return ONLY one JSON object with exactly these keys:
{
 "title": "short song-episode title (spoken language)",
 "theme": "topic in 2-5 English words",
 "moral": "one short sentence lesson",
 "youtube_title": "max 95 chars, e.g. 'Brush Your Teeth Song 🪥 | Golu & Friends | Kids Songs & Nursery Rhymes', 1 emoji",
 "description": "3-5 sentences + a line of 5 hashtags",
 "tags": ["12-18 search tags: kids songs, nursery rhymes, the topic, both languages"],
 "thumbnail_text": "2-4 WORD punchy thumbnail text",
 "hero": "main character id",
 "scenes": [ 1 or 2 short story scenes (same scene format as story episodes: location, time, weather, mood,
             characters, props, lines with speaker/text/emotion/action) that set up the problem in a funny way,
             total 150-230 spoken words, ending with a character saying "Let's sing a song about it!" ],
 "song": {
   "title": "song title",
   "location": "one of: LOCS",
   "time": "day|evening|night",
   "chorus": ["4 short rhyming lines, 4-7 words each, very catchy and repetitive, includes the lesson"],
   "verses": [ {"singer": "any character id except moti", "lines": ["4 short rhyming lines, 4-8 words each"]},
               {"singer": "...", "lines": [...]}, {"singer": "...", "lines": [...]} ]
 },
 "moral_line": "Dadi explains the lesson warmly in 2-3 sentences",
 "outro_line": "narrator asks kids to subscribe and come back tomorrow for a new song or story, ends with bye bye",
 "short": {"title": "max 80 chars for Shorts/Reels, 1 emoji", "hook_text": "2-5 WORD on-screen hook"}
}
SONG RULES: Like the best preschool channels: simple words, strong rhythm, rhymes at line ends,
repetition, actions kids can copy (clap, jump, brush up and down). Original lyrics only - never copy
or parody an existing song. 3 verses, each by a different singer. 100% kid-safe.""".replace("LOCS", LOCATIONS)

GENRES = {
    "funny": """GENRE: FUNNY / COMEDY. Make kids laugh out loud: silly misunderstandings, slapstick
(slipping on a banana peel, funny chases - nobody gets hurt), funny voices, Toto copying everyone,
Bablu's hunger, a big ridiculous plan that goes wrong in a funny way, a punchline ending.
Use mood "funny" for most scenes.""",
    "spooky": """GENRE: KID-FRIENDLY SPOOKY (like a gentle Halloween cartoon - never truly scary).
A mysterious sound, a shadow, a "ghost" or a creaky door at night makes the kids nervous,
they bravely investigate together (with a torch, holding hands), and it ALWAYS turns out to be
something harmless and funny (Moti under a bedsheet, Dadi's saree on the clothesline, an owl,
Papa snoring). Spooky-fun words: "Ooooo!", "creak creak", "whoooo". NO real monsters, NO danger,
NO blood, NO death, NO jump-scare screaming, NO evil spirits or black magic. End with lights on,
laughter and a lesson about bravery / not believing rumours. Use mood "spooky" for the
mysterious scenes and "happy" for the ending; time "night" or "evening" for spooky scenes.""",
    "motivational": """GENRE: MOTIVATIONAL / INSPIRING. A character faces something hard (learning to ride
a cycle, losing a race, failing a test, being afraid on stage), feels like giving up, gets
encouragement from family/friends (Dadi, Papa, Masterji), practises again and again, and finally
succeeds. Show effort, patience and self-belief; include a short, memorable motivational line kids
can repeat ("Try, try, try again - I can do it!"). Warm, uplifting ending. Use mood "inspire"
for the practice and success scenes.""",
}


def genre_text(genre):
    return GENRES.get(genre or "", "")


STORY_RULES = """STORY RULES (very important):
1. HOOK: the very first line must grab attention in 5 seconds (a surprise, a funny problem, a question).
2. Structure: fun start -> a clear problem -> 2-3 attempts (first fails, funny moment with Toto) ->
   teamwork/clever idea solves it -> happy, warm ending. 5 or 6 scenes.
3. LENGTH: total spoken words across all scene lines must be AT LEAST {min_words} words
   (about 9-14 lines per scene, lines 8-30 words). This is required for a 5+ minute video.
4. Include each character's catchphrase at least once, a fun repeated chant or sound kids can copy
   (e.g. "Hop hop hop!", "Chhap chhap chhap!"), and lots of emotion and actions.
5. Make it ORIGINAL - not a retelling of a famous story, no brand or copyrighted characters.
6. 100% kid-safe: no violence, no scary monsters, no bad words, no body-shaming, no romance.
   Do NOT show risky behaviour children might copy (climbing high, playing near deep water, fire,
   roads, talking to strangers, putting things in mouth) unless the lesson is about safety
   and a grown-up character (dadi, papa, mummy, doctor, masterji) guides them safely.
7. Speaker "narrator" lines should describe action so viewers can follow without pictures.
STORYTELLING CRAFT (what makes kids keep watching):
 a. Curiosity gap: open with a mystery or a big "what?!" moment and only explain it later.
 b. Rule of three: the hero tries 3 times; each attempt funnier, the third one works.
 c. A running gag (e.g. Toto copying everyone, Bablu always hungry, Chintu scared of a butterfly).
 d. Talk to the viewer 2-3 times: the narrator or a character asks the kids a question
    ("Can you guess what Golu found?", "Can you count with us? One, two, three!") - set "ask_viewer": true
    on that line so the video pauses for kids to answer.
 e. Sound words kids love to copy: "Whoosh!", "Dhadaam!", "Chhapak!", "Knock knock!", "Ding!".
 f. One small emotional moment (someone feels sad or left out) and a warm, kind resolution.
 g. A surprise twist near the end that kids did not expect, but which makes sense.
 h. Short, punchy lines; vary emotions every line (surprised, laughing, scared, thinking...).
 i. Use "caption" for time jumps ("That night...", "Meanwhile at Lala Uncle's shop...").
 j. Visual comedy that works even with the sound off (like the top stick-figure channels):
    exaggerated actions (jump, shake, dance), funny chases, a prop that keeps causing trouble,
    and at least one silent gag moment described by the narrator.
8. Do not use emojis or stage directions inside "text" (the text is read aloud).
9. quiz: exactly 3 easy questions about the story.
10. Every scene's characters list must include every non-narrator speaker in that scene."""


def _clean_json(text):
    text = text.strip()
    text = re.sub(r"^```(?:json)?", "", text).strip()
    text = re.sub(r"```$", "", text).strip()
    i, j = text.find("{"), text.rfind("}")
    return json.loads(text[i:j + 1])


def _gemini(prompt, models, key):
    last = None
    tried = list(models)
    for attempt in range(2):
        for m in tried:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"
            body = {"contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {"temperature": 1.0, "responseMimeType": "application/json",
                                         "maxOutputTokens": 24000}}
            for k in range(3):
                try:
                    r = requests.post(url, json=body, headers={"x-goog-api-key": key}, timeout=240)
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
                break       # 404 / 400 -> try next model
        # all failed: discover available flash models and retry once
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
                      json={"model": model, "temperature": 0.95, "max_tokens": 8000,
                            "response_format": {"type": "json_object"},
                            "messages": [{"role": "user", "content": prompt}]}, timeout=240)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


def ask_llm(prompt, cfg):
    errs = []
    if os.environ.get("GEMINI_API_KEY"):
        try:
            return _clean_json(_gemini(prompt, cfg["story_ai"]["gemini_models"], os.environ["GEMINI_API_KEY"]))
        except Exception as e:
            errs.append(str(e))
    if os.environ.get("GROQ_API_KEY"):
        try:
            return _clean_json(_groq(prompt, cfg["story_ai"]["groq_model"], os.environ["GROQ_API_KEY"]))
        except Exception as e:
            errs.append(str(e))
    raise RuntimeError("No story AI worked. Set GEMINI_API_KEY. Errors: " + " | ".join(errs))


def spoken_words(ep):
    return sum(len(ln.get("text", "").split()) for sc in ep.get("scenes", []) for ln in sc.get("lines", []))


def validate(ep):
    need = ["title", "scenes", "moral_line", "outro_line"]
    if ep.get("type") != "song":
        need += ["quiz", "quiz_intro"]
    for k in need:
        if not ep.get(k):
            raise ValueError(f"missing {k}")
    if len(ep["scenes"]) < (1 if ep.get("type") == "song" else 3):
        raise ValueError("too few scenes")
    ep.setdefault("youtube_title", ep["title"])
    ep.setdefault("description", ep.get("moral", ""))
    ep.setdefault("tags", [])
    ep.setdefault("thumbnail_text", ep["title"][:20])
    ep.setdefault("moral", "")
    if ep.get("type") == "song":
        song = ep.get("song") or {}
        if len(song.get("chorus", [])) < 2 or len(song.get("verses", [])) < 2:
            raise ValueError("song incomplete")
    if ep.get("hero") not in ("golu", "mishti", "toto", "dadi"):
        ep["hero"] = "golu"
    ep["youtube_title"] = ep["youtube_title"][:100]
    return ep


def write_episode(lang, topic, recent_titles, cfg, min_words=None, history=None, today_items=None, genre=None):
    min_words = min_words or (950 if lang == "en" else 900)
    cat, t = topic
    prompt = f"""You are the head writer of a hit YouTube kids' cartoon channel.
{CHARACTER_BIBLE}
{LANG_RULES[lang]}

TODAY'S EPISODE TOPIC ({cat}): {t}
{genre_text(genre)}

Recent episode titles (do NOT repeat these ideas): {json.dumps(recent_titles[-40:], ensure_ascii=False)}

{STORY_RULES.format(min_words=min_words)}

{SCHEMA}"""
    best = None
    for attempt in range(3):
        ep = validate(ask_llm(prompt, cfg))
        words = spoken_words(ep)
        print(f"   story attempt {attempt + 1}: '{ep['title']}' - {words} words")
        if history is not None and is_duplicate(ep, history, today_items or []):
            print("   too similar to an old episode - rewriting")
            prompt += f"\n\nThe idea '{ep['title']}' is ALREADY TAKEN. Write a completely different story."
            continue
        if best is None or words > spoken_words(best):
            best = ep
        if words >= min_words * 0.9:
            break
        prompt += f"\n\nYOUR LAST DRAFT HAD ONLY {words} WORDS. Write a LONGER story: at least {min_words} words."
    if best is None:
        raise RuntimeError("could not write a unique story")
    best["topic"] = t
    best["lang"] = lang
    return best


def extend_episode(ep, seconds_short, cfg):
    """Ask for extra scenes (inserted before the last scene) when the video is too short."""
    lang = ep["lang"]
    need_words = int(seconds_short * 2.3) + 120
    prompt = f"""{CHARACTER_BIBLE}
{LANG_RULES[lang]}
Here is a kids' cartoon episode as JSON:
{json.dumps({"title": ep["title"], "scenes": ep["scenes"]}, ensure_ascii=False)}

It is too short. Write 1 or 2 NEW scenes that fit naturally just BEFORE the final scene
(for example another funny attempt, a song-like chant, or a helpful detour), with at least
{need_words} spoken words in total, following the same style and kid-safety rules.
Return ONLY JSON: {{"extra_scenes": [ ...same scene format as above... ]}}"""
    extra = ask_llm(prompt, cfg).get("extra_scenes", [])
    if extra:
        ep["scenes"] = ep["scenes"][:-1] + extra + ep["scenes"][-1:]
    return ep


def write_song_episode(lang, topic, recent_titles, cfg, history=None, today_items=None):
    cat, t = topic
    prompt = f"""You are the head songwriter of a hit YouTube preschool channel (songs + stories).
{CHARACTER_BIBLE}
{LANG_RULES[lang]}

TODAY'S SONG TOPIC ({cat}): {t}

Recent episode titles (do NOT repeat these ideas): {json.dumps(recent_titles[-40:], ensure_ascii=False)}

{SONG_SCHEMA}"""
    last = None
    for attempt in range(3):
        try:
            raw = ask_llm(prompt, cfg)
            raw["type"] = "song"
            ep = validate(raw)
            print(f"   song attempt {attempt + 1}: '{ep['title']}'")
            if history is not None and is_duplicate(ep, history, today_items or []):
                prompt += f"\n\nThe idea '{ep['title']}' is ALREADY TAKEN. Write a completely different song."
                continue
            ep["topic"] = t
            ep["lang"] = lang
            return ep
        except ValueError as e:
            last = e
            prompt += f"\n\nYour last answer was invalid ({e}). Follow the JSON format exactly."
    raise RuntimeError(f"song writing failed: {last}")


# ====================================================== rhymes & shorts
RHYME_RULES = """RHYME RULES: write like the best preschool nursery-rhyme channels - counting rhymes
("Five little mangoes..."), animal-sound rhymes, action rhymes ("Clap clap, jump jump"), vehicles,
fruits, colours, body parts, weather, bedtime. Strong steady rhythm, rhyming line ends, lots of
repetition, 4-7 words per line, actions kids can copy. 100% ORIGINAL lyrics - never copy, translate
or parody an existing rhyme or song (no Twinkle Twinkle, Johny Johny, Machli Jal Ki Rani, Chanda Mama,
Wheels on the Bus, Old MacDonald, etc.). Kid-safe."""

ONE_RHYME = """{"title": "rhyme title", "location": "one of: LOCS", "time": "day|evening|night",
   "chorus": ["4 catchy repeating lines"],
   "verses": [ {"singer": "a kid character id (golu, mishti, toto, chintu, pinky, bablu) or dadi/papa/mummy",
                "lines": ["4 rhyming lines"]}, ... 2 or 3 verses ] }""".replace("LOCS", LOCATIONS)

COMMON_META = """ "youtube_title": "max 95 chars, catchy + searchable, 1 emoji",
 "description": "3-5 sentences in the spoken language + a line of 5 hashtags",
 "tags": ["12-18 search tags in both languages"],
 "thumbnail_text": "2-4 WORD punchy thumbnail text",
 "hero": "main character id","""


def _norm(t):
    return re.sub(r"[^\w\s]", "", str(t).lower()).strip()


def is_duplicate(ep, history, today_items):
    """True if this title/lyrics is too close to anything already made."""
    import difflib
    keys = [_norm(ep.get("title", ""))]
    for song in ([ep.get("song")] if ep.get("song") else []) + list(ep.get("rhymes", [])):
        if song and song.get("chorus"):
            keys.append(_norm(song["chorus"][0]))
    seen = [_norm(h.get("title", "")) for h in history] + [_norm(x) for h in history for x in h.get("hooks", [])]
    seen += [_norm(t.get("title", "")) for t in today_items] + [_norm(x) for t in today_items for x in t.get("hooks", [])]
    for k in keys:
        if not k:
            continue
        for s in seen:
            if s and difflib.SequenceMatcher(None, k, s).ratio() > 0.82:
                return True
    return False


def hooks_of(ep):
    out = []
    for song in ([ep.get("song")] if ep.get("song") else []) + list(ep.get("rhymes", [])):
        if song and song.get("chorus"):
            out.append(song["chorus"][0])
    return out


def _write_unique(kind, lang, prompt, cfg, history, today_items, check):
    avoid = []
    for attempt in range(4):
        p = prompt
        if avoid:
            p += "\n\nThese ideas are ALREADY TAKEN - write something completely different: " + \
                 json.dumps(avoid, ensure_ascii=False)
        try:
            ep = ask_llm(p, cfg)
            ep["type"] = kind
            check(ep)
        except ValueError as e:
            print(f"   {kind} attempt {attempt + 1} invalid: {e}")
            continue
        if is_duplicate(ep, history, today_items):
            print(f"   {kind} attempt {attempt + 1} too similar to an old one: '{ep.get('title')}' - rewriting")
            avoid.append(ep.get("title", ""))
            continue
        ep["lang"] = lang
        ep.setdefault("youtube_title", ep.get("title", ""))
        ep["youtube_title"] = ep["youtube_title"][:100]
        ep.setdefault("tags", [])
        ep.setdefault("description", "")
        ep.setdefault("hero", "golu")
        print(f"   {kind}: '{ep.get('title')}'")
        return ep
    raise RuntimeError(f"could not write a unique {kind}")


def _recent(history, today_items):
    return [h.get("title") for h in history[-120:]] + [t.get("title") for t in today_items]


def write_rhymes_episode(lang, topic, history, today_items, cfg):
    """Long video: compilation of 3 original rhymes on one theme."""
    cat, t = topic
    prompt = f"""You are the head songwriter of a hit preschool nursery-rhyme YouTube channel.
{CHARACTER_BIBLE}
{LANG_RULES[lang]}
TODAY'S RHYME-TIME THEME ({cat}): {t}
Do NOT repeat these existing titles/ideas: {json.dumps(_recent(history, today_items)[-80:], ensure_ascii=False)}
{RHYME_RULES}
Return ONLY one JSON object:
{{ "title": "compilation title, e.g. 'Fruit Rhymes with Golu & Friends'",
 "theme": "2-5 English words",
 "moral": "one short sentence",
{COMMON_META}
 "scenes": [ one short intro scene (same scene format: location, time, weather, mood, characters, props,
             lines with speaker/text/emotion/action), 50-90 spoken words, a character invites kids to sing 3 new rhymes ],
 "rhymes": [ {ONE_RHYME}, {ONE_RHYME}, {ONE_RHYME} ],
 "moral_line": "Dadi says a warm 1-2 sentence goodbye message",
 "outro_line": "narrator asks kids to subscribe and come back tomorrow for new rhymes and stories, bye bye"
}}"""

    def check(ep):
        if len(ep.get("rhymes", [])) < 2 or any(len(r.get("chorus", [])) < 2 for r in ep["rhymes"]):
            raise ValueError("rhymes incomplete")
        if not ep.get("scenes") or not ep.get("outro_line"):
            raise ValueError("missing scenes/outro")
        ep.setdefault("moral_line", "")
    ep = _write_unique("rhymes", lang, prompt, cfg, history, today_items, check)
    ep["topic"] = t
    return ep


def write_mini_story(lang, topic, history, today_items, cfg, genre=None):
    """Standalone Short: a complete tiny story (beginning, problem, funny twist, ending)."""
    cat, t = topic
    prompt = f"""You write viral YouTube Shorts / Facebook Reels for little kids.
{CHARACTER_BIBLE}
{LANG_RULES[lang]}
TOPIC ({cat}): {t}
{genre_text(genre)}
Do NOT repeat these existing titles/ideas: {json.dumps(_recent(history, today_items)[-80:], ensure_ascii=False)}
Write ONE complete MINI STORY for a vertical Short (40-60 seconds): instant hook in the first line,
a funny problem, a surprising twist, a happy ending with a one-line lesson or punchline.
Return ONLY one JSON object:
{{ "title": "mini story title",
 "theme": "2-5 English words",
 "moral": "one short sentence",
{COMMON_META}
 "hook_text": "2-5 WORD on-screen hook",
 "scenes": [ 1 or 2 scenes (same scene format: location, time, weather, mood, characters (2-3), props,
             lines with speaker/text/emotion/action), 6-10 lines in total, 70-110 spoken words in total ] }}"""

    def check(ep):
        lines = [ln for sc in ep.get("scenes", []) for ln in sc.get("lines", [])]
        if len(lines) < 4:
            raise ValueError("mini story too short")
    ep = _write_unique("mini", lang, prompt, cfg, history, today_items, check)
    ep["topic"] = t
    return ep


def write_rhyme_short(lang, topic, history, today_items, cfg):
    """Standalone Short: one brand-new short rhyme (chorus + 2 verses)."""
    cat, t = topic
    prompt = f"""You write viral nursery-rhyme Shorts for little kids.
{CHARACTER_BIBLE}
{LANG_RULES[lang]}
RHYME THEME ({cat}): {t}
Do NOT repeat these existing titles/ideas: {json.dumps(_recent(history, today_items)[-80:], ensure_ascii=False)}
{RHYME_RULES}
Return ONLY one JSON object:
{{ "title": "rhyme title",
 "theme": "2-5 English words",
{COMMON_META}
 "hook_text": "2-5 WORD on-screen hook",
 "song": {ONE_RHYME.replace("2 or 3 verses", "exactly 2 verses")} }}"""

    def check(ep):
        s = ep.get("song") or {}
        if len(s.get("chorus", [])) < 2 or not s.get("verses"):
            raise ValueError("rhyme incomplete")
    ep = _write_unique("rhyme", lang, prompt, cfg, history, today_items, check)
    ep["topic"] = t
    return ep
