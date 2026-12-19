"""
Narrator voice - free.
1st choice: Kokoro (open-source neural voice, runs offline, very natural).
2nd choice: Microsoft Edge neural voice (edge-tts, needs internet).
Last resort: espeak-ng (robotic, but the pipeline never stops).
"""
import asyncio
import hashlib
import os
import subprocess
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


def synthesize(texts, vc, cache_dir, engine=None):
    """texts -> list of (wav_path, seconds). engine: 'kokoro' | 'edge' | 'espeak' (None = config order)."""
    os.makedirs(cache_dir, exist_ok=True)
    order = [engine] if engine else vc.get("engines", ["kokoro", "edge", "espeak"])
    out = []
    for i, t in enumerate(texts):
        p = os.path.join(cache_dir, _hash(t, vc.get("kokoro_voice"), vc.get("kokoro_speed"), order[0]) + ".wav")
        if not os.path.exists(p):
            done = False
            for eng in order:
                try:
                    if eng == "kokoro":
                        _kokoro_say(t, vc, p)
                    elif eng == "edge":
                        _edge_say(t, vc, p)
                    else:
                        _espeak_say(t, p)
                    done = True
                    break
                except Exception as e:
                    print(f"   voice engine {eng} failed: {str(e)[:120]}")
            if not done:
                _espeak_say(t, p)
        out.append((p, wav_duration(p)))
        if (i + 1) % 20 == 0:
            print(f"   voice {i + 1}/{len(texts)}")
    return out
