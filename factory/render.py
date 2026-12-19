"""
Turns an episode (story or song + voice files) into a finished MP4.

* Story episodes: intro, story scenes, quiz + moral, subscribe end card.
* Song episodes (ChuChu-TV style): short story setup, a rhyming lesson song
  with a group chorus, a karaoke "sing along" round, moral, end card.
* Shorts / Reels: the same engine in vertical 1080x1920, camera follows
  whoever is speaking, big hook text, "full story on our channel" ending.
"""
import math
import os
import subprocess
import wave

import cairocffi as cairo
import numpy as np

from . import music
from .characters import CAST, draw_character, rrect, fill_stroke, rgb
from .scenes import (W, H, GROUND_Y, LOCATIONS, draw_background, draw_ambient,
                     draw_prop, PROPS, FLOATING, to_lineart)
from .characters import STYLE
from .voice import stretch_to
from . import sing

FPS = 24
SR = music.SR
BGS = 1.5                  # backgrounds are pre-rendered 1.5x for sharp zooms
GAP = 0.55                 # breathing pause between lines (kids need time to follow)
TAIL = 0.9                 # hold at scene end
OUTRO_LEN = 16.0           # end card (YouTube end screen needs 5-20 s)
INTRO_LEN = 4.2
CHAR_SCALE = 1.3
SONG_BPM = 96
CHORUS_VOICES = ["golu", "mishti", "toto"]

ACTIONS = {"idle", "walk", "jump", "wave", "dance", "shake", "nod", "point", "sleep"}
EMOTIONS = {"happy", "sad", "surprised", "scared", "angry", "laughing", "thinking", "neutral"}
SUB_COL = {"golu": "&H00FFD08A&", "mishti": "&H00F5B8E0&", "toto": "&H0088F0A8&",
           "dadi": "&H0066C8FF&", "narrator": "&H00FFFFFF&", "all": "&H0033E6FF&",
           "papa": "&H00FFE0B0&", "mummy": "&H00C8A0FF&", "masterji": "&H00A0FFFF&", "lala": "&H0080C0FF&",
           "kisan": "&H0090E090&", "doctor": "&H00FFFFC0&", "chintu": "&H00FFC0A0&", "pinky": "&H00D0A0FF&",
           "bablu": "&H0070D0FF&", "moti": "&H00C0C0C0&"}   # BGR
KIDS = ("golu", "mishti", "toto", "chintu", "pinky", "bablu")


def ease(p):
    p = max(0.0, min(1.0, p))
    return p * p * (3 - 2 * p)


# ------------------------------------------------------------ scene lists
def _story_scene(sc):
    chars = [c for c in sc.get("characters", []) if c in CAST][:4]
    lines = []
    for ln in sc.get("lines", []):
        sp = str(ln.get("speaker", "narrator")).lower()
        if sp not in CAST and sp != "narrator":
            sp = "narrator"
        if sp in CAST and sp not in chars:
            chars.append(sp)
        if not str(ln.get("text", "")).strip():
            continue
        lines.append({"speaker": sp, "text": str(ln["text"]).strip(),
                      "emotion": ln.get("emotion") if ln.get("emotion") in EMOTIONS else "happy",
                      "action": ln.get("action") if ln.get("action") in ACTIONS else "idle"})
        if ln.get("ask_viewer"):
            lines.append({"pause": 2.6, "guess": True})      # kids get time to answer
    if not chars:
        chars = ["golu", "mishti"]
    return {"kind": "story",
            "location": sc.get("location") if sc.get("location") in LOCATIONS else "park",
            "time": sc.get("time") if sc.get("time") in ("day", "evening", "night") else "day",
            "weather": sc.get("weather") if sc.get("weather") in ("clear", "rain", "snow", "wind") else "clear",
            "characters": chars[:4],
            "props": [p for p in sc.get("props", []) if p in PROPS][:2],
            "mood": sc.get("mood") if sc.get("mood") in music.MOODS else "happy",
            "caption": str(sc.get("caption") or "").strip(),
            "lines": lines}


def _song_lines(song, sections):
    """sections: list like ['chorus', 0, 'chorus', 1, ...] (ints = verse index)."""
    lines = []
    verses = song.get("verses", [])
    for si, sec in enumerate(sections):
        if sec == "chorus":
            src, who = song["chorus"], "all"
        else:
            if sec >= len(verses):
                continue
            src = verses[sec].get("lines", [])
            who = verses[sec].get("singer", "golu")
            who = who if (who in CAST and who != "moti") else "golu"
        for k, txt in enumerate(src[:4]):
            ln = {"speaker": who, "text": str(txt).strip(), "emotion": "laughing" if k % 2 == 0 else "happy",
                  "action": "dance", "section": "chorus" if sec == "chorus" else "verse",
                  "sec_start": k == 0, "sec_index": si, "k": k,
                  "tune": "chorus" if sec == "chorus" else f"verse{sec}"}
            if who == "all":
                ln["parts"] = [{"speaker": v, "text": ln["text"]} for v in CHORUS_VOICES]
            lines.append(ln)
    return lines


def _song_scene(song, sections, singalong=False):
    return {"kind": "song", "singalong": singalong, "song_title": song.get("title", ""),
            "location": song.get("location") if song.get("location") in LOCATIONS else "playground",
            "time": song.get("time") if song.get("time") in ("day", "evening", "night") else "day",
            "weather": "clear", "characters": ["golu", "mishti", "toto", "dadi"],
            "props": ["star"] if singalong else ["balloon"], "mood": "song",
            "lines": _song_lines(song, sections)}


def song_sections(song, rounds=1):
    n = len(song.get("verses", []))
    base = ["chorus"]
    for v in range(n):
        base += [v, "chorus"]
    return base + ["chorus"] * (rounds - 1)


def _intro():
    return {"kind": "intro", "location": "park", "time": "day", "weather": "clear",
            "characters": ["golu", "mishti", "toto", "dadi"], "props": [], "mood": "happy", "lines": []}


def _outro(ep):
    return {"kind": "outro", "location": "playground", "time": "evening", "weather": "clear",
            "characters": ["golu", "mishti", "toto"], "props": ["balloon"], "mood": "happy",
            "lines": [{"speaker": "narrator", "text": ep["outro_line"], "emotion": "happy", "action": "wave"}]}


def build_scenes(ep, ui):
    """Episode JSON -> list of render scenes."""
    scenes = [_intro()] + [_story_scene(sc) for sc in ep["scenes"]]
    if ep.get("type") == "rhymes":
        rhymes = ep["rhymes"]
        for k, rh in enumerate(rhymes):
            sc = _song_scene(rh, song_sections(rh, 1))
            sc["props"] = [["balloon"], ["star"], ["kite"]][k % 3]
            scenes.append(sc)
        rounds = int(ep.get("song_rounds", 1))           # sing-along replays until 5+ minutes
        for r in range(rounds):
            rh = rhymes[r % len(rhymes)]
            scenes.append(_song_scene(rh, song_sections(rh, 1), singalong=1 if r == 0 else 2))
        if ep.get("moral_line"):
            scenes.append({"kind": "quiz", "location": "home", "time": "day", "weather": "clear",
                           "characters": ["golu", "dadi", "mishti", "toto"], "props": ["star"], "mood": "calm",
                           "lines": [{"speaker": "dadi", "text": ep["moral_line"], "emotion": "happy",
                                      "action": "wave", "sfx": "ding"}]})
        scenes.append(_outro(ep))
        return scenes
    if ep.get("type") == "song":
        song = ep["song"]
        rounds = int(ep.get("song_rounds", 2))          # extra sing-along rounds after the first
        scenes.append(_song_scene(song, song_sections(song, 1)))
        for r in range(rounds):
            scenes.append(_song_scene(song, song_sections(song, 1 if r < rounds - 1 else 2), singalong=r + 1))
        scenes.append({"kind": "quiz", "location": "home", "time": "day", "weather": "clear",
                       "characters": ["golu", "dadi", "mishti", "toto"], "props": ["star"], "mood": "calm",
                       "lines": [{"speaker": "dadi", "text": ep["moral_line"], "emotion": "happy", "action": "nod",
                                  "screen": ui["moral_label"] + " " + ep.get("moral", ""), "sfx": "ding"}]})
    else:
        q_lines = [{"speaker": "dadi", "text": ep["quiz_intro"], "emotion": "happy", "action": "wave"}]
        for q in ep.get("quiz", [])[:3]:
            who = q.get("answered_by", "mishti")
            who = who if who in KIDS else "mishti"
            q_lines.append({"speaker": "dadi", "text": q["question"], "emotion": "thinking", "action": "point",
                            "screen": q["question"]})
            q_lines.append({"pause": 3.0, "countdown": True, "screen": q["question"]})
            q_lines.append({"speaker": who, "text": q["answer"], "emotion": "happy", "action": "jump",
                            "sfx": "sparkle"})
        q_lines.append({"speaker": "dadi", "text": ep["moral_line"], "emotion": "happy", "action": "nod",
                        "screen": ui["moral_label"] + " " + ep.get("moral", ""), "sfx": "ding"})
        quiz_cast = ["golu", "dadi"] + [w for w in dict.fromkeys(
            ln["speaker"] for ln in q_lines if ln.get("speaker") in KIDS and ln["speaker"] != "golu")][:2]
        if len(quiz_cast) < 4:
            quiz_cast += [k for k in ("mishti", "toto") if k not in quiz_cast][: 4 - len(quiz_cast)]
        scenes.append({"kind": "quiz", "location": "home", "time": "day", "weather": "clear",
                       "characters": quiz_cast, "props": ["star"], "mood": "calm",
                       "lines": q_lines})
    scenes.append(_outro(ep))
    return scenes


def build_short_scenes(ep):
    """Vertical Short: standalone mini story, standalone rhyme, or (old) a clip of an episode."""
    if ep.get("type") == "mini":
        out = []
        for sc in ep["scenes"][:2]:
            s_ = _story_scene(sc)
            s_["characters"] = s_["characters"][:3]
            s_["lines"] = [ln for ln in s_["lines"] if "pause" in ln or ln["speaker"] in s_["characters"]
                           or ln["speaker"] == "narrator"]
            out.append(s_)
        return out
    if ep.get("type") == "rhyme":
        song = ep["song"]
        secs = ["chorus"] + sum(([v, "chorus"] for v in range(min(2, len(song.get("verses", []))))), [])
        sc = _song_scene(song, secs)
        sc["characters"] = ["golu", "mishti", "toto"]
        for v in song.get("verses", [])[:2]:
            if v.get("singer") in CAST and v["singer"] not in sc["characters"] and v["singer"] != "moti":
                sc["characters"][-1] = v["singer"]
        return [sc]
    if ep.get("type") == "song":
        sc = _song_scene(ep["song"], ["chorus", 0, "chorus"])
        sc["characters"] = ["golu", "mishti", "toto"]
        return [sc]
    short = ep.get("short") or {}
    scene = short.get("scene") or (ep["scenes"][0] if ep.get("scenes") else None)
    sc = _story_scene(scene)
    sc["characters"] = sc["characters"][:3]
    sc["lines"] = [ln for ln in sc["lines"] if ln["speaker"] in sc["characters"] or ln["speaker"] == "narrator"]
    return [sc]


def all_voice_lines(scenes):
    out = []
    for sc in scenes:
        for ln in sc["lines"]:
            if "parts" in ln:
                out.extend(ln["parts"])
            elif "text" in ln:
                out.append(ln)
    return out


def slots(n):
    return {1: [640], 2: [420, 860], 3: [300, 640, 980], 4: [220, 500, 780, 1060]}[n]


# ------------------------------------------------------------ lip-sync
def read_pcm(path):
    with wave.open(path) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def envelope_of(a):
    hop = SR // FPS
    n = max(1, len(a) // hop)
    rms = np.sqrt(np.mean(a[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-9)
    ref = np.percentile(rms, 90) + 1e-6
    v = np.clip(rms / ref * 1.05, 0, 1)
    v[rms < ref * 0.12] = 0
    out = np.zeros_like(v)
    prev = 0.0
    for i, x in enumerate(v):
        prev = x if x > prev else prev * 0.55 + x * 0.45
        out[i] = prev
    return out


# ------------------------------------------------------- emotion symbols
def draw_emote(c, x, top, emotion, t, facing, action):
    """Classic cartoon symbols above the head: ! ? sweat, tears, steam, sparkles, Zzz."""
    from .characters import line_col
    ink = line_col() if STYLE["mono"] else (0.15, 0.15, 0.22)
    col = lambda h: ink if STYLE["mono"] else rgb(h)
    c.save()
    c.set_line_cap(1)
    hx = x + facing * 10
    if action == "sleep":
        for k in range(3):
            ph = (t * 0.8 + k * 0.33) % 1
            c.save(); c.translate(hx + 40 + ph * 40, top - 10 - ph * 60); c.scale(0.6 + k * 0.2, 0.6 + k * 0.2)
            c.move_to(-8, -8); c.line_to(8, -8); c.line_to(-8, 8); c.line_to(8, 8)
            c.set_source_rgba(*ink, 1 - ph); c.set_line_width(3); c.stroke(); c.restore()
    elif emotion == "surprised":
        pop = 1 + 0.12 * math.sin(t * 12)
        for k, ang in enumerate((-0.35, 0.0, 0.35)):
            c.save(); c.translate(hx + ang * 120, top - 18); c.rotate(ang); c.scale(pop, pop)
            c.move_to(0, -34); c.line_to(0, -12)
            c.set_source_rgb(*col("#E8443A")); c.set_line_width(6); c.stroke()
            c.arc(0, -2, 3.5, 0, 2 * math.pi); c.fill(); c.restore()
    elif emotion == "thinking":
        b = math.sin(t * 3) * 4
        c.save(); c.translate(hx + facing * 55, top - 30 + b)
        c.move_to(-12, -14); c.curve_to(-12, -32, 14, -32, 14, -16); c.curve_to(14, -6, 2, -6, 2, 4)
        c.set_source_rgb(*col("#4D96FF")); c.set_line_width(6); c.stroke()
        c.arc(2, 16, 3.8, 0, 2 * math.pi); c.fill(); c.restore()
    elif emotion == "scared":
        for k in range(2):
            ph = (t * 1.5 + k * 0.5) % 1
            sx, sy = hx - facing * (48 + k * 14), top + 30 + ph * 30
            c.move_to(sx, sy - 12); c.curve_to(sx + 8, sy, sx + 6, sy + 8, sx, sy + 8)
            c.curve_to(sx - 6, sy + 8, sx - 8, sy, sx, sy - 12)
            c.set_source_rgba(*col("#7FD3FF"), 1 - ph * 0.5); c.fill_preserve()
            c.set_source_rgb(*ink); c.set_line_width(2); c.stroke()
        for k in range(3):                       # wobble lines
            c.move_to(hx - 60 + k * 4, top + 10 + k * 14); c.line_to(hx - 72 + k * 4, top + 14 + k * 14)
        c.set_source_rgb(*ink); c.set_line_width(2.5); c.stroke()
    elif emotion == "sad":
        ph = (t * 1.2) % 1
        tx_, ty_ = hx + facing * 18, top + 62 + ph * 26
        c.move_to(tx_, ty_ - 9); c.curve_to(tx_ + 6, ty_, tx_ + 5, ty_ + 6, tx_, ty_ + 6)
        c.curve_to(tx_ - 5, ty_ + 6, tx_ - 6, ty_, tx_, ty_ - 9)
        c.set_source_rgba(*col("#4D96FF"), 1 - ph); c.fill()
        c.save(); c.translate(hx, top - 40)              # little rain cloud
        for dx, r in ((-14, 12), (0, 16), (14, 12)):
            c.new_sub_path(); c.arc(dx, 0, r, 0, 2 * math.pi)
        c.set_source_rgb(*ink); c.set_line_width(4.5); c.stroke_preserve()
        from .characters import paper_col
        c.set_source_rgb(*(rgb("#C9D3DE") if not STYLE["mono"] else paper_col())); c.fill()
        c.restore()
    elif emotion == "angry":
        for k in range(2):
            ph = (t * 1.6 + k * 0.5) % 1
            c.new_sub_path(); c.arc(hx + (k * 2 - 1) * 34, top - 6 - ph * 30, 6 + ph * 8, 0, 2 * math.pi)
            c.set_source_rgba(*ink, 1 - ph); c.set_line_width(2.5); c.stroke()
        c.save(); c.translate(hx + facing * 40, top + 18)   # anger mark
        for a in range(4):
            c.rotate(math.pi / 2); c.move_to(4, 4); c.curve_to(10, 4, 4, 10, 4, 14)
        c.set_source_rgb(*col("#E8443A")); c.set_line_width(3.5); c.stroke(); c.restore()
    elif emotion == "laughing" or action in ("jump", "dance"):
        for k in range(4):
            a = t * 2 + k * math.pi / 2
            sx, sy = hx + math.cos(a) * 62, top + 20 + math.sin(a) * 30
            sz = 6 + 3 * math.sin(t * 8 + k)
            c.move_to(sx, sy - sz); c.line_to(sx + sz * 0.3, sy - sz * 0.3); c.line_to(sx + sz, sy)
            c.line_to(sx + sz * 0.3, sy + sz * 0.3); c.line_to(sx, sy + sz); c.line_to(sx - sz * 0.3, sy + sz * 0.3)
            c.line_to(sx - sz, sy); c.line_to(sx - sz * 0.3, sy - sz * 0.3); c.close_path()
            c.set_source_rgb(*col("#FFC93C")); c.fill_preserve()
            c.set_source_rgb(*ink); c.set_line_width(1.6); c.stroke()
    c.restore()


def draw_pencil(c, x, y):
    from .characters import line_col, paper_col
    c.save(); c.translate(x, y); c.rotate(-0.7)
    c.rectangle(-8, -90, 16, 80)
    c.set_source_rgb(*(paper_col() if STYLE["mono"] else rgb("#FFC93C"))); c.fill_preserve()
    c.set_source_rgb(*line_col()); c.set_line_width(2.5); c.stroke()
    c.move_to(-8, -10); c.line_to(8, -10); c.line_to(0, 8); c.close_path()
    c.set_source_rgb(*(paper_col() if STYLE["mono"] else rgb("#F3D9A4"))); c.fill_preserve()
    c.set_source_rgb(*line_col()); c.stroke()
    c.move_to(-3, 2); c.line_to(3, 2); c.line_to(0, 8); c.close_path(); c.fill()
    c.restore()


def draw_speed_lines(c, x, gy, scale, facing, st, height):
    """Motion lines for walking / jumping / dancing (classic stick-figure action feel)."""
    from .characters import line_col
    a = st.get("action")
    if a not in ("walk", "jump", "dance"):
        return
    c.save()
    c.set_source_rgba(*line_col(), 0.55)
    c.set_line_width(2.4)
    c.set_line_cap(1)
    h = height * scale
    if a == "walk":
        for k in range(3):
            yy = gy - h * (0.3 + k * 0.2)
            x0 = x - facing * (60 + k * 8) * scale
            c.move_to(x0, yy); c.line_to(x0 - facing * (40 + 10 * k) * scale, yy)
        c.stroke()
    elif a == "jump":
        p = (st.get("action_t", 0) % 1.1) / 1.1
        if 0.15 < p < 0.5:
            for k in (-1, 0, 1):
                c.move_to(x + k * 22 * scale, gy - 10); c.line_to(x + k * 22 * scale, gy + 20)
            c.stroke()
    c.restore()


SFX_WORDS = {
    "boing": ["boing", "boink", "jump", "उछल", "कूद"],
    "splash": ["splash", "chhapak", "छपाक", "छप", "paani", "पानी", "water", "rain", "बारिश"],
    "thud": ["thud", "dhadaam", "dhadam", "धड़ाम", "fell", "fall", "गिर", "crash", "bump"],
    "knock": ["knock", "khat khat", "खट", "ठक"],
    "whoosh": ["whoosh", "woosh", "swoosh", "zoom", "flew", "wind", "हवा", "फुर्र", "सर्र"],
    "pop": ["pop", "पॉप", "ping"],
    "ding": ["ding", "idea", "आइडिया", "tring", "bell", "घंटी"],
    "tada": ["hooray", "yay", "हुर्रे", "वाह", "tada"],
}


def sfx_for_text(text):
    low = text.lower()
    for name, keys in SFX_WORDS.items():
        if any(k in low for k in keys):
            return name
    return None


# ================================================================ render
class Renderer:
    def __init__(self, scenes, episode, ui, workdir, seed, vertical=False):
        self.sc = scenes
        self.ep = episode
        self.ui = ui
        self.work = workdir
        self.seed = seed
        self.vertical = vertical
        self.OW, self.OH = (1080, 1920) if vertical else (W, H)
        self.lead = 0.35 if vertical else 1.1
        self.bar = 60 / SONG_BPM * 4
        os.makedirs(workdir, exist_ok=True)
        self._prepare_song_vocals()
        self.total = self.layout()
        self.bg = {}
        for i, s in enumerate(scenes):
            for ln in s["lines"]:
                if "wav" in ln and "pcm" not in ln:
                    ln["pcm"] = read_pcm(ln["wav"])
                    ln["env"] = envelope_of(ln["pcm"])
            self._prep_scene(i, s)

    # -- songs: fit every sung line onto the beat
    def _prepare_song_vocals(self):
        """Sing every song line: syllables on the beat, on a melody, chorus = same tune each time."""
        cache = {}
        for s in self.sc:
            if s["kind"] != "song":
                continue
            title = s.get("song_title", "song")
            for ln in s["lines"]:
                key = (title, ln["speaker"], ln["text"], ln.get("tune"), ln.get("k"))
                if key in cache:
                    ln.update(cache[key]); continue
                parts = ln["parts"] if "parts" in ln else [ln]
                n0 = sing.count_syllables(parts[0]["wav"])
                bars = sing.plan_bars(n0)
                target = bars * self.bar - 0.12
                tune = lambda m, t=ln.get("tune"), k=ln.get("k", 0): sing.melody(m, title, t, k)
                pcs = []
                for j, p in enumerate(parts):
                    dst = os.path.join(self.work, f"sung_{sing._seed(*key)}_{j}.wav")
                    try:
                        sing.sing_file(p["wav"], dst, tune, target, eighths=8 * bars)
                    except Exception as e:              # never stop the video because of one line
                        print("   (singing fallback for one line:", str(e)[:80], ")")
                        stretch_to(p["wav"], target, dst)
                    pcs.append(read_pcm(dst))
                n = max(len(p) for p in pcs) + int(0.2 * SR)
                mix = np.zeros(n, np.float32)
                for j, p in enumerate(pcs):
                    off = int(j * 0.012 * SR)            # tiny offsets = choir feel
                    mix[off:off + len(p)] += p / (1 + 0.45 * (len(pcs) - 1))
                d = int(0.11 * SR)                       # light echo = "singing" feel
                echo = np.zeros_like(mix); echo[d:] = mix[:-d] * 0.2
                mix = mix + echo
                data = {"pcm": mix, "env": envelope_of(mix), "dur": min(len(mix) / SR, bars * self.bar),
                        "bars": bars}
                ln.update(data)
                cache[key] = data

    # -- timing
    def layout(self):
        t = 0.0
        for sc in self.sc:
            sc["t0"] = t
            if sc["kind"] == "intro":
                sc["t1"] = t + INTRO_LEN
                t = sc["t1"]
                continue
            if sc["kind"] == "song":
                cur = t + 2 * self.bar                    # 2 bars of beat first
                chords = [0, 3]
                for ln in sc["lines"]:
                    chords += [ln.get("k", 0) % 4] * ln["bars"]
                chords += [2, 3, 0]
                sc["chords"] = chords
                for ln in sc["lines"]:
                    if ln.get("sec_start") and ln is not sc["lines"][0] and ln["section"] == "chorus":
                        cur += self.bar * 0               # chorus starts right on the beat
                    ln["t0"] = cur
                    ln["t1"] = cur + ln["dur"]
                    cur += ln["bars"] * self.bar
                sc["t1"] = cur + 3 * self.bar
                t = sc["t1"]
                continue
            cur = t + (2.0 if sc["kind"] == "outro" else self.lead)
            for ln in sc["lines"]:
                ln["t0"] = cur
                d = ln.get("pause") if "pause" in ln else ln["dur"]
                ln["t1"] = cur + d
                extra = 0.0
                txt = ln.get("text", "").strip()
                if txt.endswith(("?", "!", "।")):
                    extra += 0.25              # let the moment land
                if ln.get("speaker") == "narrator":
                    extra += 0.2
                cur = ln["t1"] + GAP + extra
            end = cur + (1.6 if self.vertical else TAIL)
            if sc["kind"] == "outro":
                end = max(end, t + OUTRO_LEN)
            sc["t1"] = end
            t = end
        return t

    # -- static layers + camera plans
    def _prep_scene(self, i, s):
        key = (s["location"], s["time"], s["weather"])
        if key not in self.bg:
            surf = cairo.ImageSurface(cairo.FORMAT_RGB24, int(W * BGS), int(H * BGS))
            c = cairo.Context(surf)
            c.scale(BGS, BGS)
            draw_background(c, *key[:2], self.seed + i, key[2])
            if STYLE["mono"]:
                to_lineart(surf, night=(key[1] == "night"))
            self.bg[key] = surf
        n = len(s["characters"])
        s["x"] = dict(zip(s["characters"], slots(n)))
        mid = sum(s["x"].values()) / n
        cams = [(s["t0"], (1.0, 640 if not self.vertical else mid, 360))]
        for k, ln in enumerate(s["lines"]):
            sp = ln.get("speaker")
            if self.vertical:
                x = s["x"].get(sp, mid)
                if sp == "all" or sp == "narrator" or "pause" in ln:
                    x = cams[-1][1][1]               # stay where we are
                tgt = (1.0, x, 360)
            elif (s["kind"] == "story" and sp in s["x"] and ln.get("emotion") in ("surprised", "scared")
                  and "pause" not in ln):
                tgt = (1.5, s["x"][sp], GROUND_Y - 290)           # dramatic punch-in on the face
            elif s["kind"] in ("intro", "outro") or "pause" in ln or sp not in s["x"] or k % 3 == 0:
                tgt = (1.0, 640, 360)
            else:
                z = 1.42
                vh = H / z
                cy = GROUND_Y + 50 - vh / 2
                cx = min(max(s["x"][sp], W / z / 2), W - W / z / 2)
                tgt = (z, cx, cy)
            cams.append((ln["t0"] - 0.15, tgt))
        s["cams"] = cams

    def camera(self, s, t):
        cams = s["cams"]
        k = 0
        for i, (ts, _) in enumerate(cams):
            if ts <= t:
                k = i
        prev = cams[k - 1][1] if k > 0 else cams[0][1]
        cur = cams[k][1]
        p = ease((t - cams[k][0]) / (0.45 if self.vertical else 0.55))
        z = prev[0] + (cur[0] - prev[0]) * p
        cx = prev[1] + (cur[1] - prev[1]) * p
        cy = prev[2] + (cur[2] - prev[2]) * p
        z *= 1.0 + 0.012 * math.sin(t * 0.35)
        if s["kind"] == "song":
            z *= 1.0 + 0.015 * abs(math.sin(math.pi * t * SONG_BPM / 60))   # pulse on the beat
        k_out = self.OH / H if self.vertical else 1.0
        hw, hh = self.OW / (k_out * z) / 2, self.OH / (k_out * z) / 2
        cx = min(max(cx, hw), W - hw)
        cy = min(max(cy, hh), H - hh)
        return z * k_out, cx, cy

    def scene_at(self, t):
        for s in self.sc:
            if s["t0"] <= t < s["t1"]:
                return s
        return self.sc[-1]

    @staticmethod
    def current_line(s, t):
        cur = None
        for ln in s["lines"]:
            if ln["t0"] <= t:
                cur = ln
        return cur

    # -- one frame
    def draw(self, c, t):
        OW, OH = self.OW, self.OH
        s = self.scene_at(t)
        STYLE["night"] = STYLE["mono"] and s["time"] == "night"
        lt = t - s["t0"]
        z, cx, cy = self.camera(s, t)
        ln0 = self.current_line(s, t)
        if ln0 is not None and ln0.get("action") == "shake" and 0 <= t - ln0["t0"] < 0.6:
            cx += math.sin(t * 70) * 7 / z * (1 - (t - ln0["t0"]) / 0.6)     # camera shake
        c.save()
        c.translate(OW / 2, OH / 2)
        c.scale(z, z)
        c.translate(-cx, -cy)
        c.save()
        c.scale(1 / BGS, 1 / BGS)
        c.set_source_surface(self.bg[(s["location"], s["time"], s["weather"])], 0, 0)
        c.get_source().set_filter(cairo.FILTER_GOOD if z > 1.05 else cairo.FILTER_FAST)
        c.paint()
        c.restore()
        draw_ambient(c, s["location"], s["time"], s["weather"], t, self.seed)
        props = s["props"]
        for i, p in enumerate(props):
            px = 640 + (i - (len(props) - 1) / 2) * 170
            if s["kind"] == "outro":
                px = 980
            if self.vertical:
                px = cx + 110
            py = 250 if p in FLOATING else GROUND_Y - 5
            reveal = ease((lt - 0.3) / 1.0) if s["kind"] in ("story", "song", "quiz") else 1.0
            if reveal <= 0:
                continue
            if reveal < 1:                 # a pencil draws the prop on screen (doodle style)
                c.save()
                c.rectangle(px - 140, py - 260, 280 * reveal, 300)
                c.clip()
                draw_prop(c, p, px, py, t, 1.35)
                c.restore()
                draw_pencil(c, px - 140 + 280 * reveal, py - 120 + math.sin(lt * 25) * 40)
            else:
                draw_prop(c, p, px, py, t, 1.35)
        ln = self.current_line(s, t)
        speaker, talk = None, 0.0
        if ln is not None and "env" in ln and ln["t0"] <= t < ln["t1"]:
            speaker = ln["speaker"]
            env = ln["env"]
            talk = float(env[min(int((t - ln["t0"]) * FPS), len(env) - 1)])
        focus = speaker or (ln.get("speaker") if ln else None)
        order = sorted(s["characters"], key=lambda n: s["x"][n])
        for idx, name in enumerate(order):
            tx = s["x"][name]
            st = {"t": t + idx * 0.7, "talk": 0.0, "emotion": "happy", "action": "idle",
                  "action_t": 0.0, "look": 0.4}
            phase = (sum(map(ord, name)) % 100) / 100 * 3.0
            st["blink"] = ((t + phase) % 3.6) < 0.13
            x, scale = tx, CHAR_SCALE
            if s["kind"] == "intro":
                appear = 0.35 + idx * 0.35
                p = (lt - appear) / 0.35
                if p < 0:
                    continue
                scale = CHAR_SCALE * ((1.0 + 0.25 * math.sin(min(1, p) * math.pi)) if p < 1 else 1.0)
                scale *= ease(p * 1.5) if p < 0.66 else 1.0
                st["action"] = "jump" if lt - appear < 1.1 else "wave"
                st["action_t"] = lt - appear
                st["emotion"] = "laughing" if idx % 2 else "happy"
            elif lt < self.lead + 0.1 and s["kind"] not in ("outro", "song"):
                start = -150 if tx < 640 else W + 150
                p = ease(lt / self.lead)
                x = start + (tx - start) * p
                if p < 0.98:
                    st["action"] = "walk"
            facing = 1 if x < 640 else -1
            if focus and focus in s["x"] and focus != name:
                facing = 1 if s["x"][focus] > tx else -1
            if s["kind"] == "outro":
                st["action"] = "dance" if idx % 2 else "wave"
                st["action_t"] = lt
                facing = 1
            elif s["kind"] == "song":
                st["action"] = "dance"
                st["emotion"] = "laughing" if (int(t * SONG_BPM / 60) + idx) % 4 == 0 else "happy"
                facing = 1 if x < 640 else -1
                if speaker in (name, "all") and (name != "dadi" or speaker == name):
                    st["talk"] = talk
                    st["emotion"] = "happy"
                elif speaker and speaker != "all" and speaker in s["x"]:
                    facing = 1 if s["x"][speaker] > tx else -1
            if ln is not None and "env" in ln and st["action"] != "walk" and s["kind"] in ("story", "quiz", "outro"):
                if name == ln["speaker"]:
                    st["emotion"] = ln["emotion"]
                    if t < ln["t1"] + 0.3 and s["kind"] != "outro":
                        st["action"] = ln["action"]
                        st["action_t"] = t - ln["t0"]
                    st["talk"] = talk if name == speaker else 0.0
                    st["look"] = 0.0
                elif ln["emotion"] in ("laughing", "sad", "scared", "surprised"):
                    st["emotion"] = ln["emotion"]
            if st["action"] == "walk" and lt >= self.lead and s["kind"] == "story":
                x = tx + math.sin((t - ln["t0"]) * 2.5) * 25
            draw_character(c, name, x, GROUND_Y, scale, facing, st)
            draw_speed_lines(c, x, GROUND_Y, scale, facing, st, CAST[name]["height"])
            if s["kind"] in ("story", "quiz") and (name == speaker or st["emotion"] in ("scared", "surprised", "laughing", "sad")):
                if name == speaker or (ln is not None and "env" in ln and ln["t0"] <= t < ln["t1"] + 0.4):
                    top = GROUND_Y - CAST[name]["height"] * scale + (st.get("talk", 0) * 2)
                    draw_emote(c, x, top, st["emotion"], t, facing, st["action"])
        c.restore()
        # transitions
        if s["kind"] != "intro":
            p = min(ease(lt / 0.6), ease((s["t1"] - t) / 0.5))
            if self.vertical and s is self.sc[0]:
                p = min(1.0, ease((s["t1"] - t) / 0.5)) if lt > 0.3 else 1.0   # Shorts open instantly
            if p < 0.999:
                r = 30 + p * math.hypot(OW, OH) * 0.62
                c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
                c.rectangle(0, 0, OW, OH)
                c.arc(OW / 2, OH * 0.58, r, 0, 2 * math.pi)
                c.set_source_rgb(0.05, 0.05, 0.1)
                c.fill()
                c.set_fill_rule(cairo.FILL_RULE_WINDING)
        elif lt > INTRO_LEN - 0.5:
            c.rectangle(0, 0, OW, OH)
            c.set_source_rgba(0.05, 0.05, 0.1, ease((lt - (INTRO_LEN - 0.5)) / 0.5))
            c.fill()
        if s["kind"] == "outro":
            pulse = 1 + 0.05 * math.sin(t * 5)
            c.save(); c.translate(640, 110); c.scale(pulse, pulse)
            rrect(c, -230, -48, 460, 96, 48)
            fill_stroke(c, rgb("#FF0000"), lw=6)
            c.restore()
        if s["kind"] == "song" and not self.vertical:
            # bouncing music notes in the corners
            for k in range(3):
                bx = 60 + k * 50 if k < 2 else 1180
                by = 80 + abs(math.sin(math.pi * (t * SONG_BPM / 60) + k)) * -20
                c.set_source_rgb(*rgb(["#FF5A8A", "#FFC93C", "#4D96FF"][k]))
                c.arc(bx, by + 30, 11, 0, 2 * math.pi); c.fill()
                c.rectangle(bx + 8, by - 10, 5, 42); c.fill()

    # -- video
    def render_video(self, out_mp4, ass_path, wav_path):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, self.OW, self.OH)
        ctx = cairo.Context(surf)
        nframes = int(self.total * FPS)
        fontsdir = os.path.join(os.path.dirname(__file__), "..", "fonts")
        cmd = ["ffmpeg", "-y", "-loglevel", "error",
               "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{self.OW}x{self.OH}", "-r", str(FPS), "-i", "-",
               "-i", wav_path, "-vf", f"ass={ass_path}:fontsdir={fontsdir}",
               "-c:v", "libx264", "-preset", "veryfast", "-tune", "animation", "-crf", "26", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out_mp4]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for f in range(nframes):
            self.draw(ctx, f / FPS)
            surf.flush()
            proc.stdin.write(bytes(surf.get_data()))
            if f % (FPS * 60) == 0:
                print(f"   frame {f}/{nframes}", flush=True)
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError("ffmpeg failed")

    # -- audio
    def render_audio(self, wav_path):
        n = int((self.total + 1) * SR)
        voice = np.zeros(n, np.float32)
        mus = np.zeros(n, np.float32)
        fx = np.zeros(n, np.float32)
        nodk = np.zeros(n, bool)          # song sections: don't duck the music
        loops = {}
        for s in self.sc:
            if s["kind"] == "intro":
                j = music.jingle()[:int(INTRO_LEN * SR)]
                fade = int(0.6 * SR)
                j[-fade:] *= np.linspace(1, 0, fade)
                music.add(mus, j * 1.6, s["t0"])
                for k in range(4):
                    music.add(fx, music.sfx("pop"), s["t0"] + 0.35 + k * 0.35)
                continue
            if s["kind"] == "song":
                seq = [sing.PROG_NAMES[c] for c in s["chords"]]
                back = music.make_loop("song", bars=len(seq), seed=self.seed, bpm=SONG_BPM, chords=seq)
                seg_len = int((s["t1"] - s["t0"]) * SR)
                back = np.concatenate([back, np.zeros(max(0, seg_len - len(back)), np.float32)])[:seg_len]
                f = int(0.4 * SR)
                back[-f:] *= np.linspace(1, 0, f)
                music.add(mus, back * 1.25, s["t0"])
                nodk[int(s["t0"] * SR):int(s["t1"] * SR)] = True
                music.add(fx, music.sfx("whoosh"), max(0, s["t0"] - 0.2))
                for ln in s["lines"]:
                    if "pcm" in ln:
                        music.add(voice, ln["pcm"] * 0.95, ln["t0"])
                continue
            key = s["mood"]
            if key not in loops:
                loops[key] = music.make_loop(key, seed=self.seed + len(loops),
                                             bpm=SONG_BPM if key == "song" else None)
            lp = loops[key]
            seg_len = int((s["t1"] - s["t0"]) * SR)
            reps = np.tile(lp, seg_len // len(lp) + 1)[:seg_len].copy()
            f = int(0.3 * SR)
            if s["kind"] != "song":
                reps[:f] *= np.linspace(0, 1, f)
            reps[-f:] *= np.linspace(1, 0, f)
            music.add(mus, reps * (1.25 if s["kind"] == "song" else 1.0), s["t0"])
            if s["kind"] == "song":
                i0, i1 = int(s["t0"] * SR), int(s["t1"] * SR)
                nodk[i0:i1] = True
            if not (self.vertical and s is self.sc[0]):
                music.add(fx, music.sfx("whoosh"), max(0, s["t0"] - 0.2))
            for ln in s["lines"]:
                if "pcm" in ln:
                    music.add(voice, ln["pcm"] * 0.95, ln["t0"])
                if ln.get("action") == "jump":
                    music.add(fx, music.sfx("boing") * 0.7, ln["t0"] + 0.15)
                elif s["kind"] == "story" and "text" in ln:
                    w = sfx_for_text(ln["text"])
                    if w:
                        music.add(fx, music.sfx(w) * 0.75, ln["t0"] + min(0.6, ln["dur"] * 0.4))
                if ln.get("emotion") == "surprised" and s["kind"] == "story":
                    music.add(fx, music.sfx("pop") * 0.6, ln["t0"])
                if ln.get("guess"):
                    for k in range(2):
                        music.add(fx, music.sfx("tick") * 0.7, ln["t0"] + 0.6 + k * 0.9)
                if ln.get("sfx"):
                    music.add(fx, music.sfx(ln["sfx"]), ln["t0"] - 0.1)
                if ln.get("countdown"):
                    for k in range(3):
                        music.add(fx, music.sfx("tick"), ln["t0"] + k)
            if s["kind"] == "quiz":
                music.add(fx, music.sfx("tada"), s["t1"] - 1.6)
        k = int(0.25 * SR)
        env = np.convolve(np.abs(voice), np.ones(k) / k, "same")
        duck = 1 - 0.6 * np.clip(env * 25, 0, 1)
        duck[nodk] = 0.85
        mix = voice + mus * duck * 0.9 + fx * 0.8
        mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.89
        st = (np.stack([mix, mix], 1) * 32767).astype(np.int16)
        with wave.open(wav_path, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes(st.tobytes())

    # -- subtitles / on-screen text
    def render_ass(self, ass_path, short_meta=None):
        def ts(x):
            x = max(0, x)
            return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"

        def esc(s):
            return str(s).replace("{", "(").replace("}", ")").replace("\n", " ")
        ui = self.ui
        if self.vertical:
            styles = """Style: Sub,Poppins,66,&H00FFFFFF,&H00FFFFFF,&H00301818,&H80000000,-1,0,0,0,100,100,0,0,1,5,3,2,70,70,460,1
Style: Kara,Poppins,78,&H0033E6FF,&H00FFFFFF,&H00301818,&H80000000,-1,0,0,0,100,100,0,0,1,6,3,2,60,60,460,1
Style: Title,Poppins,92,&H0033D9FF,&H00FFFFFF,&H00301818,&H80000000,-1,0,0,0,100,100,0,0,1,8,4,8,60,60,230,1
Style: Top,Poppins,52,&H00FFFFFF,&H00FFFFFF,&H00602020,&H80000000,-1,0,0,0,100,100,0,0,3,16,0,8,80,80,150,1
Style: End,Poppins,84,&H00FFFFFF,&H00FFFFFF,&H000000E0,&H80000000,-1,0,0,0,100,100,0,0,3,24,0,5,80,80,0,1
Style: Big,Poppins,220,&H00FFFFFF,&H00FFFFFF,&H00301818,&H90000000,-1,0,0,0,100,100,0,0,1,12,4,5,40,40,40,1"""
        else:
            styles = """Style: Sub,Poppins,44,&H00FFFFFF,&H00FFFFFF,&H00301818,&H80000000,-1,0,0,0,100,100,0,0,1,3.5,2,2,80,80,24,1
Style: Kara,Poppins,60,&H0033E6FF,&H00FFFFFF,&H00301818,&H80000000,-1,0,0,0,100,100,0,0,1,5,3,2,60,60,30,1
Style: Title,Poppins,74,&H0033D9FF,&H00FFFFFF,&H00301818,&H80000000,-1,0,0,0,100,100,0,0,1,6,3,8,60,60,40,1
Style: Logo,Poppins,108,&H0033D9FF,&H00FFFFFF,&H00301818,&H90000000,-1,0,0,0,100,100,0,0,1,8,4,8,40,40,70,1
Style: Big,Poppins,190,&H00FFFFFF,&H00FFFFFF,&H00301818,&H90000000,-1,0,0,0,100,100,0,0,1,10,4,5,40,40,40,1
Style: Top,Poppins,44,&H00FFFFFF,&H00FFFFFF,&H00602020,&H80000000,-1,0,0,0,100,100,0,0,3,14,0,8,80,80,30,1
Style: Btn,Poppins,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,8,40,40,78,1"""
        hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {self.OW}
PlayResY: {self.OH}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
{styles}

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
        ev = []
        if self.sc[0]["kind"] == "intro":
            intro = self.sc[0]
            ev.append(f"Dialogue: 1,{ts(intro['t0'] + 0.25)},{ts(intro['t1'] - 0.3)},Logo,,0,0,0,,"
                      r"{\fad(200,250)\t(0,250,\fscx120\fscy120)\t(250,500,\fscx100\fscy100)}" + esc(ui["series"]))
            first = self.sc[1]
            ev.append(f"Dialogue: 1,{ts(first['t0'] + 0.5)},{ts(first['t0'] + 5.0)},Title,,0,0,0,,"
                      r"{\fad(300,400)}" + esc(self.ep["title"]))
        if short_meta:
            ev.append(f"Dialogue: 1,{ts(0)},{ts(min(4.5, self.total))},Title,,0,0,0,,"
                      r"{\t(0,200,\fscx115\fscy115)\t(200,400,\fscx100\fscy100)}" + esc(short_meta["hook_text"]))
            ev.append(f"Dialogue: 3,{ts(self.total - 2.6)},{ts(self.total)},End,,0,0,0,,"
                      r"{\fad(150,0)}" + esc(short_meta.get("end", ui["full_story"])))
        for s in self.sc:
            if s["kind"] == "song":
                sa = s.get("singalong")
                label = (ui["sing_along"] if sa == 1 else ui["again"]) if sa else esc(s.get("song_title", ""))
                if not short_meta:
                    ev.append(f"Dialogue: 1,{ts(s['t0'] + 0.2)},{ts(s['t0'] + 2 * self.bar + 1.5)},Title,,0,0,0,,"
                              r"{\fad(200,300)}" + esc(label))
                if s.get("singalong"):
                    ev.append(f"Dialogue: 1,{ts(s['t0'])},{ts(s['t1'])},Top,,0,0,0,,{esc(label)}")
                for ln in s["lines"]:
                    words = esc(ln["text"]).split()
                    if not words:
                        continue
                    span = max(0.5, ln["dur"] - 0.1)
                    cs = max(1, int(span * 100 / len(words)))
                    kara = "".join(r"{\k" + str(cs) + "}" + w + " " for w in words)
                    col = "" if ln["speaker"] == "all" else r"{\1c" + SUB_COL.get(ln["speaker"], "&H00FFFFFF&") + "}"
                    ev.append(f"Dialogue: 0,{ts(ln['t0'] - 0.25)},{ts(ln['t0'] + ln['bars'] * self.bar - 0.05)},"
                              f"Kara,,0,0,0,,{col}{kara.strip()}")
                continue
            if s.get("caption") and s is not self.sc[1] and not short_meta:
                ev.append(f"Dialogue: 1,{ts(s['t0'] + 0.35)},{ts(s['t0'] + 3.2)},Title,,0,0,0,,"
                          r"{\fad(250,300)\fs60}" + esc(s["caption"]))
            for li, ln in enumerate(s["lines"]):
                if ln.get("guess"):
                    pos = r"\pos(1130,190)" if not self.vertical else r"\pos(880,520)"
                    ev.append(f"Dialogue: 2,{ts(ln['t0'])},{ts(ln['t1'])},Big,,0,0,0,,"
                              r"{\an5" + pos + r"\fad(100,200)\t(0,300,\fscx125\fscy125)\t(300,600,\fscx100\fscy100)}?")
                if "text" in ln and s["kind"] != "intro":
                    col = SUB_COL.get(ln["speaker"], SUB_COL["narrator"])
                    ev.append(f"Dialogue: 0,{ts(ln['t0'])},{ts(ln['t1'] + 0.15)},Sub,,0,0,0,,"
                              r"{\c" + col + "}" + esc(ln["text"]))
                if ln.get("screen") and not ln.get("countdown"):
                    end = ln["t1"]
                    nxt = s["lines"][li + 1] if li + 1 < len(s["lines"]) else None
                    if nxt is not None and nxt.get("countdown"):
                        end = nxt["t1"]
                    ev.append(f"Dialogue: 1,{ts(ln['t0'])},{ts(end)},Top,,0,0,0,,{esc(ln['screen'])}")
                if ln.get("countdown"):
                    for k in range(3):
                        ev.append(f"Dialogue: 2,{ts(ln['t0'] + k)},{ts(ln['t0'] + k + 0.9)},Big,,0,0,0,,"
                                  r"{\fad(80,150)\t(0,200,\fscx130\fscy130)\t(200,400,\fscx100\fscy100)}" + str(3 - k))
            if s["kind"] == "outro":
                ev.append(f"Dialogue: 3,{ts(s['t0'] + 0.4)},{ts(s['t1'])},Btn,,0,0,0,,{esc(ui['subscribe'])}")
                ev.append(f"Dialogue: 1,{ts(s['t0'] + 1.0)},{ts(s['t1'])},Title,,0,0,172,,"
                          r"{\fs52}" + esc(ui["new_every_day"]))
        with open(ass_path, "w", encoding="utf-8") as f:
            f.write(hdr + "\n".join(ev) + "\n")

    def thumbnail_frame(self, png_path, main_char="golu"):
        """Big close-up of the hero on the first scene's background."""
        s = self.sc[1] if len(self.sc) > 1 else self.sc[0]
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(surf)
        c.save(); c.scale(1 / BGS, 1 / BGS)
        c.set_source_surface(self.bg[(s["location"], s["time"], s["weather"])], 0, 0); c.paint(); c.restore()
        draw_ambient(c, s["location"], s["time"], s["weather"], 2.0, self.seed)
        others = [n for n in ["mishti", "toto", "dadi", "golu"] if n != main_char]
        draw_character(c, others[0], 1000, 760, 1.55, -1, {"t": 0.4, "emotion": "laughing", "action": "idle"})
        draw_character(c, main_char, 330, 800, 2.25, 1, {"t": 0.2, "emotion": "surprised", "talk": 0.7,
                                                       "action": "idle"})
        if s["props"]:
            draw_prop(c, s["props"][0], 760, 560, 0.5, 2.0)
        surf.write_to_png(png_path)


def _finish(r, workdir, out_mp4, short_meta=None):
    wav = os.path.join(workdir, "mix.wav")
    ass = os.path.join(workdir, "subs.ass")
    r.render_audio(wav)
    r.render_ass(ass, short_meta)
    r.render_video(out_mp4, ass, wav)
    return r


def render_episode(ep, ui, voices_cfg, workdir, out_mp4, seed, synth):
    """synth(lines) must add 'wav'+'dur' to each voice line."""
    scenes = build_scenes(ep, ui)
    synth(all_voice_lines(scenes))
    return _finish(Renderer(scenes, ep, ui, workdir, seed), workdir, out_mp4)


def render_short(ep, ui, workdir, out_mp4, seed, synth, max_seconds=58):
    scenes = build_short_scenes(ep)
    synth(all_voice_lines(scenes))
    r = Renderer(scenes, ep, ui, workdir, seed, vertical=True)
    while r.total > max_seconds and len(scenes[-1]["lines"]) > 3:
        last = scenes[-1]
        if last["kind"] == "song":                      # drop the last full section of a rhyme
            cut = max(i for i, ln in enumerate(last["lines"]) if ln.get("sec_start"))
            last["lines"] = last["lines"][:cut] if cut > 0 else last["lines"][:-1]
        else:
            last["lines"].pop(-2)
        r = Renderer(scenes, ep, ui, workdir, seed, vertical=True)
    standalone = ep.get("type") in ("mini", "rhyme")
    meta = {"hook_text": ep.get("hook_text") or (ep.get("short") or {}).get("hook_text") or ep.get("thumbnail_text", ""),
            "end": ui["follow_more"] if standalone else ui["full_story"]}
    return _finish(r, workdir, out_mp4, meta)


def measure(ep, ui, synth, workdir="/tmp/measure"):
    """Total length in seconds (used to guarantee 5+ minutes before rendering)."""
    scenes = build_scenes(ep, ui)
    synth(all_voice_lines(scenes))
    return Renderer(scenes, ep, ui, workdir, 0).total
