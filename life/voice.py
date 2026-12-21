"""
Narrator voice - free.
1st choice: Microsoft Edge neural voice "Andrew" (edge-tts) - the most human-sounding free voice.
2nd choice: Kokoro (open-source neural voice, runs offline).
Last resort: espeak-ng (robotic, but the pipeline never stops).
"""
import asyncio
import hashlib
import os
import subprocess
import time
import wave

import numpy as np

SR = 24000
KOKORO_DIR = os.path.expanduser(os.environ.get("KOKORO_DIR", "~/.cache/kokoro"))
KOKORO_URLS = {
    "model.onnx": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx",
    "voices.bin": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin",
}
_kokoro = None


def _hash(*p):
    return hashlib.md5("|".join(map(str, p)).encode()).hexdigest()[:16]


def wav_duration(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


def write_wav(path, pcm, sr=SR):
    data = (np.clip(pcm, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(data.tobytes())


def read_wav(path):
    with wave.open(path) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32767
        return a, w.getframerate()


def _get_kokoro():
    global _kokoro
    if _kokoro is None:
        from kokoro_onnx import Kokoro
        os.makedirs(KOKORO_DIR, exist_ok=True)
        for fn, url in KOKORO_URLS.items():
            p = os.path.join(KOKORO_DIR, fn)
            if not os.path.exists(p) or os.path.getsize(p) < 1_000_000:
                print(f"   downloading voice model {fn} ...")
                subprocess.run(["curl", "-sSL", "-o", p, url], check=True)
        _kokoro = Kokoro(os.path.join(KOKORO_DIR, "model.onnx"), os.path.join(KOKORO_DIR, "voices.bin"))
    return _kokoro


def _trim(pcm, thr=0.008):
    idx = np.where(np.abs(pcm) > thr)[0]
    if len(idx) == 0:
        return pcm
    return pcm[max(0, idx[0] - 240): idx[-1] + 960]


def _kokoro_say(text, vc, out):
    k = _get_kokoro()
    pcm, sr = k.create(text, voice=vc.get("kokoro_voice", "am_michael"),
                       speed=vc.get("kokoro_speed", 0.94), lang="en-us")
    pcm = _trim(np.asarray(pcm, np.float32))
    if sr != SR:
        x = np.linspace(0, len(pcm) - 1, int(len(pcm) * SR / sr))
        pcm = np.interp(x, np.arange(len(pcm)), pcm).astype(np.float32)
    peak = np.max(np.abs(pcm)) or 1
    write_wav(out, pcm / peak * 0.9)


def _to_wav(src, dst):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af",
                    "silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
                    "silenceremove=start_periods=1:start_threshold=-50dB,areverse",
                    "-ar", str(SR), "-ac", "1", dst], check=True)


def _edge_say(text, vc, out):
    import edge_tts

    async def go():
        c = edge_tts.Communicate(text, vc.get("edge_voice", "en-US-AndrewNeural"),
                                 rate=vc.get("edge_rate", "-6%"), pitch="+0Hz")
        await c.save(out + ".mp3")
    asyncio.run(go())
    _to_wav(out + ".mp3", out)
    os.remove(out + ".mp3")


def _espeak_say(text, out):
    tmp = out + ".raw.wav"
    subprocess.run(["espeak-ng", "-v", "en-us+m3", "-s", "150", "-w", tmp, text], check=True,
                   capture_output=True)
    _to_wav(tmp, out)
    os.remove(tmp)


def _add_pause(path, say):
    """Human-like pauses: a little longer after a question, a '...' or a short punchy line."""
    s = say.strip()
    extra = 0.0
    if s.endswith("?"):
        extra += 0.35
    if s.endswith("...") or s.endswith("…"):
        extra += 0.3
    if 0 < len(s.split()) <= 6:
        extra += 0.25
    if extra:
        pcm, sr = read_wav(path)
        write_wav(path, np.concatenate([pcm, np.zeros(int(sr * extra), np.float32)]), sr)


def _say(eng, t, vc, p):
    if eng == "kokoro":
        _kokoro_say(t, vc, p)
    elif eng == "edge":
        last = None
        for k in range(3):                      # Microsoft sometimes refuses a request for a moment
            try:
                _edge_say(t, vc, p); return
            except Exception as e:
                last = e; time.sleep(3 * (k + 1))
        raise last
    else:
        _espeak_say(t, p)


def synthesize(texts, vc, cache_dir, engine=None):
    """texts -> list of (wav_path, seconds). engine: 'kokoro' | 'edge' | 'espeak' (None = config order).
    One video always uses ONE voice: if an engine fails on any line, the whole video is redone
    with the next engine, so the voice never changes halfway through."""
    os.makedirs(cache_dir, exist_ok=True)
    order = [engine] if engine else vc.get("engines", ["edge", "kokoro", "espeak"])
    for eng in order:
        vid = vc.get("edge_voice") if eng == "edge" else vc.get("kokoro_voice") if eng == "kokoro" else "espeak"
        out = []
        try:
            for i, t in enumerate(texts):
                p = os.path.join(cache_dir, _hash(t, eng, vid, vc.get("kokoro_speed"), vc.get("edge_rate")) + ".wav")
                if not os.path.exists(p):
                    _say(eng, t, vc, p)
                    _add_pause(p, t)
                out.append((p, wav_duration(p)))
                if (i + 1) % 20 == 0:
                    print(f"   voice {i + 1}/{len(texts)} ({eng})")
            return out
        except Exception as e:
            print(f"   voice engine {eng} failed: {str(e)[:150]} - using the next voice for the whole video")
    return [(_espeak_fallback(t, cache_dir)) for t in texts]


def _espeak_fallback(t, cache_dir):
    p = os.path.join(cache_dir, _hash(t, "espeak-final") + ".wav")
    if not os.path.exists(p):
        _espeak_say(t, p)
    return p, wav_duration(p)
