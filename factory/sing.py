"""
Turns spoken voice lines into SUNG lines (free, no singer needed):
each syllable is moved onto a note of a catchy melody (PSOLA pitch editing),
long notes get a gentle vibrato. Repeated chorus lines always get the same
tune, and the backing chords follow the melody.
"""
import hashlib
import math
import random

import numpy as np

# chord per line position inside a 4-line section (semitones from the song key C)
PROG = [("C", [0, 4, 7]), ("Am", [-3, 0, 4]), ("F", [-7, -3, 0]), ("G", [-5, -1, 2])]
PROG_NAMES = [("C", 0), ("A", 1), ("F", 0), ("G", 0)]       # for the music module (root, minor?)
PENTA = [-5, -3, 0, 2, 4, 7, 9, 12]                           # C major pentatonic around the root


def _seed(*parts):
    return int(hashlib.md5("|".join(map(str, parts)).encode()).hexdigest()[:8], 16)


def melody(n, song_title, section, k, second_bar=False):
    """n notes (semitones from key root) for line k of a section. Same inputs -> same tune."""
    rnd = random.Random(_seed(song_title, section, k))
    chord = PROG[k % 4][1]
    shape = rnd.choice(["up", "down", "arch", "valley", "wave"])
    center = rnd.choice([3, 4])                      # index in PENTA (E or G area)
    amp = rnd.choice([1.5, 2.0, 2.5])
    notes = []
    for i in range(n):
        p = i / max(1, n - 1)
        c = {"up": 2 * p - 1, "down": 1 - 2 * p, "arch": math.sin(math.pi * p) * 2 - 1,
             "valley": 1 - math.sin(math.pi * p) * 2, "wave": math.sin(2 * math.pi * p)}[shape]
        idx = int(round(center + amp * c + rnd.choice([0, 0, 0, 1, -1])))
        notes.append(PENTA[int(np.clip(idx, 1, len(PENTA) - 1))])
    if n > 1:                                        # land on a chord tone near the last note
        notes[-1] = min([c for c in chord if -5 <= c <= 12], key=lambda c: abs(c - notes[-2]))
    return notes


def syllables(snd):
    """Find syllable chunks (start, end) from loudness peaks."""
    import parselmouth
    inten = snd.to_intensity(minimum_pitch=100, time_step=0.01)
    vals = inten.values[0]
    times = np.array([inten.get_time_from_frame_number(i + 1) for i in range(len(vals))])
    if len(vals) < 5:
        return [(0.0, snd.duration)]
    top = np.percentile(vals, 95)
    thr = top - 22
    sm = np.convolve(vals, np.ones(3) / 3, "same")
    peaks = [i for i in range(1, len(sm) - 1) if sm[i] > thr and sm[i] >= sm[i - 1] and sm[i] > sm[i + 1]]
    # merge peaks without a real dip between them
    merged = []
    for p in peaks:
        if merged and (times[p] - times[merged[-1]] < 0.12 or min(sm[merged[-1]:p + 1]) > min(sm[merged[-1]], sm[p]) - 2):
            if sm[p] > sm[merged[-1]]:
                merged[-1] = p
            continue
        merged.append(p)
    if not merged:
        return [(0.0, snd.duration)]
    bounds = [0.0]
    for a, b in zip(merged, merged[1:]):
        j = a + int(np.argmin(sm[a:b + 1]))
        bounds.append(float(times[j]))
    bounds.append(snd.duration)
    return list(zip(bounds[:-1], bounds[1:]))


def plan_bars(n_syll):
    return 1 if n_syll <= 7 else 2


def sing_file(src, dst, notes_fn, target_len, key_hz=261.63, shift=0, eighths=None):
    """
    Sing src: syllables land on an 8th-note grid that fills target_len seconds,
    each syllable on a melody note (notes_fn(n) -> semitones). Returns syllable count.
    """
    import parselmouth
    from parselmouth.praat import call
    snd = parselmouth.Sound(src)
    pitch = snd.to_pitch(time_step=0.01, pitch_floor=75, pitch_ceiling=600)
    med = call(pitch, "Get quantile", 0, 0, 0.5, "Hertz")
    sy = syllables(snd)
    n = len(sy)
    if not med or math.isnan(med):
        med = 200.0
    center = key_hz * 2 ** (4 / 12)
    root = key_hz * 2 ** round(math.log2(med / center)) * 2 ** (shift / 12)
    notes = notes_fn(n)
    # ---- rhythm: give each syllable a whole number of 8th notes
    E = max(eighths or 8, n + 1)                  # very wordy lines use faster notes
    dur = [b - a for a, b in sy]
    tot = sum(dur)
    slots = [max(1, int(round(d / tot * (E - 1)))) for d in dur]
    while sum(slots) > E - 1 and max(slots) > 1:
        slots[slots.index(max(slots))] -= 1
    slots[-1] += max(0, E - sum(slots))            # last syllable is held (sounds sung)
    unit = target_len / E
    man = call(snd, "To Manipulation", 0.01, 75, 600)
    dtier = call(man, "Extract duration tier")
    ptier = call(man, "Extract pitch tier")
    call(ptier, "Remove points between", 0, snd.duration)
    for (a, b), nt, sl in zip(sy, notes, slots):
        d = max(0.02, b - a)
        factor = float(np.clip(sl * unit / d, 0.5, 4.0))
        call(dtier, "Add point", a + 0.001, factor)
        call(dtier, "Add point", b - 0.001, factor)
        f = root * 2 ** (nt / 12)
        glide = min(0.025, d * 0.2)
        call(ptier, "Add point", a + glide * 0.5, f)
        if sl * unit > 0.3:                          # vibrato on held notes
            t = a + d * 0.45
            while t < b - 0.01:
                ph = (t - a) * factor
                call(ptier, "Add point", t, f * 2 ** (0.3 * math.sin(2 * math.pi * 5.5 * ph) / 12))
                t += 0.015
        call(ptier, "Add point", max(a + glide, b - glide), f)
    call([ptier, man], "Replace pitch tier")
    call([dtier, man], "Replace duration tier")
    out = call(man, "Get resynthesis (overlap-add)")
    out.save(dst, "WAV")
    return n


def count_syllables(src):
    import parselmouth
    return len(syllables(parselmouth.Sound(src)))
