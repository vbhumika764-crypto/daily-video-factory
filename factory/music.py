"""
Copyright-free music & sound effects, generated with maths (numpy).
No downloads, no Content ID claims.
"""
import math
import numpy as np

SR = 44100
NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def freq(name, octave):
    return 440.0 * 2 ** ((NOTE[name] + 12 * (octave + 1) - 69) / 12)


def tone(f, dur, kind="marimba", vol=0.3):
    n = int(dur * SR)
    t = np.arange(n) / SR
    if kind == "marimba":
        env = np.exp(-t * 7)
        w = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 20)
    elif kind == "bell":
        env = np.exp(-t * 3.5)
        w = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)
    elif kind == "bass":
        env = np.minimum(1, t * 60) * np.exp(-t * 3)
        w = np.sin(2 * np.pi * f * t) + 0.2 * np.sin(2 * np.pi * f * 2 * t)
    elif kind == "pad":
        env = np.minimum(1, t * 3) * np.minimum(1, (dur - t) * 3 + 0.01)
        w = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.003 * t + 1)
             + 0.3 * np.sin(2 * np.pi * f * 2 * t))
    else:  # pluck
        env = np.exp(-t * 5)
        w = np.sign(np.sin(2 * np.pi * f * t)) * 0.3 + np.sin(2 * np.pi * f * t)
    return (w * env * vol).astype(np.float32)


def add(buf, sig, at):
    i = int(at * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[:j - i]


MOODS = {
    #           bpm  scale-root  chords (root, minor?)                         lead   swing
    "happy":     (112, ("C", 4), [("C", 0), ("G", 0), ("A", 1), ("F", 0)], "marimba"),
    "adventure": (124, ("D", 4), [("D", 1), ("A#", 0), ("F", 0), ("C", 0)], "pluck"),
    "calm":      (84,  ("F", 4), [("F", 0), ("D", 1), ("A#", 0), ("C", 0)], "bell"),
    "night":     (70,  ("A", 3), [("A", 1), ("F", 0), ("C", 0), ("G", 0)], "bell"),
    "funny":     (132, ("G", 4), [("G", 0), ("E", 1), ("C", 0), ("D", 0)], "marimba"),
    "sad":       (72,  ("E", 4), [("E", 1), ("C", 0), ("G", 0), ("D", 0)], "bell"),
    "song":      (96,  ("C", 4), [("C", 0), ("A", 1), ("F", 0), ("G", 0)], "marimba"),
    "spooky":    (84,  ("A", 3), [("A", 1), ("F", 0), ("D", 1), ("E", 0)], "pluck"),
    "inspire":   (100, ("D", 4), [("D", 0), ("A", 0), ("B", 1), ("G", 0)], "bell"),
}


def drum(kind):
    if kind == "kick":
        d = 0.25; t = np.arange(int(d * SR)) / SR
        f = 50 + 110 * np.exp(-t * 30)
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * 0.55).astype(np.float32)
    n = int((0.16 if kind == "clap" else 0.04) * SR)
    t = np.arange(n) / SR
    noise = np.random.default_rng(9 if kind == "clap" else 4).standard_normal(n)
    if kind == "clap":
        return (noise * np.exp(-t * 28) * 0.22).astype(np.float32)
    return (np.diff(noise, prepend=0) * np.exp(-t * 120) * 0.05).astype(np.float32)
NAMES = list(NOTE.keys())


def chord_notes(root, minor, octave):
    r = NOTE[root]
    ints = (0, 3, 7) if minor else (0, 4, 7)
    out = []
    for i in ints:
        k = r + i
        out.append((NAMES[k % 12], octave + k // 12))
    return out


def make_loop(mood="happy", bars=8, seed=1, bpm=None, chords=None):
    bpm0, (key, oc), chords0, lead = MOODS.get(mood, MOODS["happy"])
    bpm = bpm or bpm0
    chords = chords or chords0
    rnd = np.random.default_rng(seed)
    beat = 60 / bpm
    dur = bars * 4 * beat
    buf = np.zeros(int(dur * SR) + SR, np.float32)
    # pentatonic over the key for the melody
    k = NOTE[key]
    pent = [(NAMES[(k + i) % 12], oc + 1 + (k + i) // 12) for i in (0, 2, 4, 7, 9, 12)]
    idx = 2
    for b in range(bars):
        root, minor = chords[b % len(chords)]
        t0 = b * 4 * beat
        # pad chord
        for (n, o) in chord_notes(root, minor, 3):
            add(buf, tone(freq(n, o), 4 * beat, "pad", 0.045), t0)
        # bass on beats 1 and 3
        for q in (0, 2):
            add(buf, tone(freq(root, 2), beat * 1.8, "bass", 0.22), t0 + q * beat)
        # arpeggio / melody in 8ths
        cn = chord_notes(root, minor, 4)
        for e in range(8):
            if mood in ("night", "calm", "sad", "spooky") and e % 2:
                continue
            if rnd.random() < 0.5:
                n, o = cn[e % 3]
            else:
                idx = int(np.clip(idx + rnd.integers(-2, 3), 0, len(pent) - 1))
                n, o = pent[idx]
            sw = 0.08 * beat if e % 2 else 0
            add(buf, tone(freq(n, o), beat * 1.2, lead, 0.11 if lead != "pluck" else 0.06), t0 + e * beat / 2 + sw)
        if mood == "song":            # steady kids-song beat
            for q in range(4):
                add(buf, drum("kick" if q % 2 == 0 else "clap"), t0 + q * beat)
            for e in range(8):
                add(buf, drum("hat"), t0 + e * beat / 2)
        # soft shaker for upbeat moods
        if mood in ("happy", "adventure", "funny", "inspire"):
            for e in range(8):
                n = int(0.05 * SR)
                noise = rnd.standard_normal(n).astype(np.float32) * np.exp(-np.arange(n) / SR * 80) * 0.03
                add(buf, noise, t0 + e * beat / 2)
    buf = buf[:int(dur * SR)]
    # smooth loop ends
    f = int(0.05 * SR)
    buf[:f] *= np.linspace(0, 1, f)
    buf[-f:] *= np.linspace(1, 0, f)
    return buf


def jingle():
    """The fixed series theme - the same every episode (brand recognition)."""
    beat = 60 / 140
    mel = [("C", 5, 0.5), ("E", 5, 0.5), ("G", 5, 0.5), ("C", 6, 1.0), ("A", 5, 0.5), ("G", 5, 0.5),
           ("E", 5, 0.5), ("G", 5, 1.5), ("F", 5, 0.5), ("E", 5, 0.5), ("D", 5, 0.5), ("E", 5, 0.5),
           ("C", 5, 2.0)]
    total = sum(m[2] for m in mel) * beat + 1.5
    buf = np.zeros(int(total * SR), np.float32)
    t = 0.0
    for n, o, d in mel:
        add(buf, tone(freq(n, o), d * beat + 0.4, "marimba", 0.25), t)
        add(buf, tone(freq(n, o - 1), d * beat + 0.4, "bell", 0.08), t)
        t += d * beat
    for i, (r, mi) in enumerate([("C", 0), ("A", 1), ("F", 0), ("G", 0)]):
        for (n, o) in chord_notes(r, mi, 3):
            add(buf, tone(freq(n, o), 2 * beat * 1.6, "pad", 0.05), i * 2 * beat * 1.55)
        add(buf, tone(freq(r, 2), 2 * beat, "bass", 0.2), i * 2 * beat * 1.55)
    return buf


# ------------------------------------------------------------------ SFX
def sfx(name):
    if name == "boing":
        d = 0.45; t = np.arange(int(d * SR)) / SR
        f = 180 + 420 * np.exp(-t * 6) * (1 + 0.3 * np.sin(t * 60))
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) * 0.35).astype(np.float32)
    if name == "whoosh":
        d = 0.6; n = int(d * SR); t = np.arange(n) / SR
        noise = np.random.default_rng(3).standard_normal(n)
        sm = np.convolve(noise, np.ones(30) / 30, "same")
        return (sm * np.sin(np.pi * t / d) * 0.5).astype(np.float32)
    if name == "pop":
        d = 0.12; t = np.arange(int(d * SR)) / SR
        return (np.sin(2 * np.pi * (600 - 3000 * t) * t) * np.exp(-t * 40) * 0.4).astype(np.float32)
    if name == "sparkle":
        out = np.zeros(int(0.9 * SR), np.float32)
        for i, n in enumerate(["C", "E", "G", "C", "E"]):
            add(out, tone(freq(n, 6 + (i > 2)), 0.5, "bell", 0.12), i * 0.08)
        return out
    if name == "bark":
        d = 0.28; t = np.arange(int(d * SR)) / SR
        f = 420 + 380 * np.exp(-t * 18) - 120 * t
        tone_ = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + np.sin(2 * np.pi * np.cumsum(f) / SR)
        noise = np.random.default_rng(7).standard_normal(len(t)) * 0.3
        env = np.minimum(1, t * 120) * np.exp(-t * 11)
        return ((tone_ + noise) * env * 0.35).astype(np.float32)
    if name == "thud":
        d = 0.35; t = np.arange(int(d * SR)) / SR
        return (np.sin(2 * np.pi * (90 - 60 * t) * t) * np.exp(-t * 12) * 0.6).astype(np.float32)
    if name == "splash":
        d = 0.7; n = int(d * SR); t = np.arange(n) / SR
        noise = np.random.default_rng(5).standard_normal(n)
        return (np.convolve(noise, np.ones(6) / 6, "same") * np.exp(-t * 5) * 0.35).astype(np.float32)
    if name == "knock":
        out = np.zeros(int(0.7 * SR), np.float32)
        for k in range(3):
            add(out, sfx("thud")[: int(0.12 * SR)] * 0.8, k * 0.18)
        return out
    if name == "tick":
        d = 0.05; t = np.arange(int(d * SR)) / SR
        return (np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 90) * 0.3).astype(np.float32)
    if name == "ding":
        return tone(freq("A", 5), 1.2, "bell", 0.3)
    if name == "tada":
        out = np.zeros(int(1.4 * SR), np.float32)
        for n, o, at in (("C", 5, 0), ("C", 5, 0.12), ("G", 5, 0.24)):
            for (cn, co) in chord_notes(n, 0, o):
                add(out, tone(freq(cn, co), 1.0, "marimba", 0.12), at)
        return out
    return np.zeros(1, np.float32)
