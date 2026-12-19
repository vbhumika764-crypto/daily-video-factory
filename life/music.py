"""
Calm background music (soft piano + warm pad), generated in code -> no copyright problems.
Plus two tiny sound effects (pop, swish).
"""
import numpy as np

SR = 24000

PROGS = [
    [(0, [0, 4, 7, 11]), (9, [0, 3, 7, 10]), (5, [0, 4, 7, 11]), (7, [0, 4, 7, 9])],    # I  vi  IV  V6
    [(9, [0, 3, 7, 10]), (5, [0, 4, 7, 11]), (0, [0, 4, 7, 11]), (7, [0, 4, 7, 10])],   # vi IV  I   V7
    [(0, [0, 4, 7, 14]), (4, [0, 3, 7, 10]), (5, [0, 4, 7, 11]), (5, [0, 3, 7, 10])],   # I  iii IV  iv
]


def _hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def _piano(f, dur, vel=0.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    tone = np.zeros(n, np.float32)
    for h, a in ((1, 1.0), (2, 0.45), (3, 0.18), (4, 0.08)):
        tone += a * np.sin(2 * np.pi * f * h * t * (1 + 0.0007 * h))
    env = np.exp(-t * (2.2 + f / 900)) * np.minimum(1, t / 0.006)
    return (tone * env * vel).astype(np.float32)


def _pad(freqs, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.zeros(n, np.float32)
    for f in freqs:
        for d in (-0.6, 0.6):
            s += np.sin(2 * np.pi * (f + d) * t + d)
    att = np.minimum(1, t / 1.2) * np.minimum(1, (dur - t) / 1.2)
    return (s * att / (len(freqs) * 2)).astype(np.float32)


def make_bed(seconds, seed=0):
    rng = np.random.default_rng(seed)
    key = int(rng.choice([0, 2, 3, 5, 7, 8, 10])) + 57          # around A3
    prog = PROGS[seed % len(PROGS)]
    bar = 4.8                                                    # slow: 50 bpm feel
    loop_len = bar * len(prog) * 2
    n = int(loop_len * SR)
    out = np.zeros(n + SR * 4, np.float32)
    pattern = [0, 2, 1, 3, 2, 1, 3, 2]
    for rep in range(2):
        for i, (root, ch) in enumerate(prog):
            t0 = (rep * len(prog) + i) * bar
            notes = [key + root + c for c in ch]
            p = _pad([_hz(m - 12) for m in notes[:3]], bar + 1.0) * 0.32
            s0 = int(t0 * SR)
            out[s0:s0 + len(p)] += p
            bass = _piano(_hz(key + root - 24), bar, 0.55)
            out[s0:s0 + len(bass)] += bass
            for k in range(8):
                if rng.random() < 0.18:
                    continue
                m = notes[pattern[k] % len(notes)] + (12 if (k == 5 and rng.random() < 0.5) else 0)
                tk = t0 + k * bar / 8 + rng.uniform(-0.01, 0.02)
                nt = _piano(_hz(m), 2.6, 0.22 + rng.uniform(0, 0.08))
                sk = max(0, int(tk * SR))
                if sk >= len(out):
                    continue
                seg = out[sk:sk + len(nt)]
                seg += nt[: len(seg)]
    # wrap tail into start so the loop is seamless
    tail = out[n:]
    out = out[:n]
    out[:len(tail)] += tail
    # soft "room" (simple echo)
    for d, g in ((0.23, 0.25), (0.41, 0.15), (0.67, 0.08)):
        k = int(d * SR)
        out[k:] += out[:-k] * g
    reps = int(np.ceil(seconds / loop_len)) + 1
    full = np.tile(out, reps)[: int(seconds * SR)]
    full /= (np.max(np.abs(full)) or 1)
    fade = int(3 * SR)
    full[-fade:] *= np.linspace(1, 0, fade)
    full[:SR] *= np.linspace(0, 1, SR)
    return full.astype(np.float32)


def sfx(kind):
    if kind == "pop":
        t = np.arange(int(0.09 * SR)) / SR
        f = 900 - 3500 * t
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 45) * 0.5).astype(np.float32)
    if kind == "swish":
        n = int(0.35 * SR)
        noise = np.random.default_rng(1).standard_normal(n).astype(np.float32)
        k = 40
        sm = np.convolve(noise, np.ones(k) / k, mode="same")
        env = np.sin(np.linspace(0, np.pi, n)) ** 2
        return (sm * env * 1.2).astype(np.float32)
    return np.zeros(10, np.float32)
