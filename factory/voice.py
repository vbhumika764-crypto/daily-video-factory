"""
Free voices: Microsoft Edge neural voices via the `edge-tts` package.
Each character gets its own voice + pitch + speed so kids recognise them.
Fallback (no internet / edge-tts down): espeak-ng, so the pipeline never stops.
"""
import asyncio
import hashlib
import os
import subprocess
import wave

SR = 44100


def _hash(*parts):
    return hashlib.md5("|".join(parts).encode()).hexdigest()[:16]


def wav_duration(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


def _to_wav(src, dst, tempo=1.0):
    af = f"atempo={tempo}," if abs(tempo - 1) > 0.01 else ""
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src,
                    "-af", f"{af}silenceremove=start_periods=1:start_threshold=-50dB,"
                           f"areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse",
                    "-ar", str(SR), "-ac", "1", dst], check=True)


async def _edge_one(text, voice, rate, pitch, out_mp3, tries=4):
    import edge_tts
    last = None
    for i in range(tries):
        try:
            comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
            await comm.save(out_mp3)
            if os.path.getsize(out_mp3) > 500:
                return True
        except Exception as e:           # network hiccup -> retry
            last = e
        await asyncio.sleep(1.5 * (i + 1))
    print(f"   edge-tts failed for voice {voice}: {last}")
    return False


def _espeak(text, lang, pitch_hz, rate, out_wav):
    # rough mapping of the character pitch onto espeak's 0-99 scale
    p = max(10, min(90, 50 + int(pitch_hz / 2)))
    speed = int(125 * (1 + rate / 100))
    voice = "hi" if lang == "hi" else "en-us"
    tmp = out_wav + ".raw.wav"
    subprocess.run(["espeak-ng", "-v", voice + "+f3", "-p", str(p), "-s", str(speed),
                    "-w", tmp, text], check=True, capture_output=True)
    _to_wav(tmp, out_wav)
    os.remove(tmp)


def synthesize_lines(lines, lang, voices_cfg, cache_dir, force_offline=False):
    """
    lines: list of dicts with 'speaker' and 'text'.
    Adds 'wav' and 'dur' to each line. Returns lines.
    """
    os.makedirs(cache_dir, exist_ok=True)
    jobs = []
    for ln in lines:
        if ln["speaker"] == "moti":           # the dog barks instead of talking
            ln["wav"] = os.path.join(cache_dir, _hash("moti", ln["text"]) + ".wav")
            if not os.path.exists(ln["wav"]):
                _bark(ln["text"], ln["wav"])
            continue
        v = voices_cfg[lang].get(ln["speaker"], voices_cfg[lang]["narrator"])
        key = _hash(lang, ln["speaker"], ln["text"], v["voice"], str(v.get("pitch")), str(v.get("rate")))
        ln["wav"] = os.path.join(cache_dir, key + ".wav")
        if not os.path.exists(ln["wav"]):
            jobs.append((ln, v))

    async def run_all():
        sem = asyncio.Semaphore(4)

        async def one(ln, v):
            async with sem:
                mp3 = ln["wav"][:-4] + ".mp3"
                pitch = f"{int(v.get('pitch', 0)):+d}Hz"
                rate = f"{int(v.get('rate', 0)):+d}%"
                ok = await _edge_one(ln["text"], v["voice"], rate, pitch, mp3)
                if ok:
                    _to_wav(mp3, ln["wav"])
                    os.remove(mp3)
                return ok
        return await asyncio.gather(*[one(ln, v) for ln, v in jobs])

    results = []
    if jobs and not force_offline:
        try:
            results = asyncio.run(run_all())
        except Exception as e:
            print("   edge-tts unavailable:", e)
            results = [False] * len(jobs)
    else:
        results = [False] * len(jobs)
    for (ln, v), ok in zip(jobs, results):
        if not ok:
            _espeak(ln["text"], lang, v.get("pitch", 0), v.get("rate", 0), ln["wav"])
    for ln in lines:
        ln["dur"] = wav_duration(ln["wav"])
    return lines


def stretch_to(src, target, dst):
    """Speed a voice line up (max 1.6x) so it fits the song beat."""
    d = wav_duration(src)
    f = d / target
    if f <= 1.02:
        if src != dst:
            import shutil
            shutil.copy(src, dst)
        return d
    f = min(f, 1.6)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af", f"atempo={f:.4f}",
                    "-ar", str(SR), "-ac", "1", dst], check=True)
    return wav_duration(dst)


def _bark(text, out_wav):
    import numpy as np
    from .music import sfx
    n = max(1, min(4, len(text.split())))
    b = sfx("bark")
    gap = int(0.12 * SR)
    pcm = np.concatenate([np.concatenate([b, np.zeros(gap, np.float32)]) for _ in range(n)])
    data = (np.clip(pcm, -1, 1) * 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(data.tobytes())
