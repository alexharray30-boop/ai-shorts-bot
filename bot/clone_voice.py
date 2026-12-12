"""Optional: make the AI voice sound like the owner (OpenVoice v2 tone-colour converter, MIT licence).

Only the colour of the voice changes - the words and pronunciation stay exactly what the AI voice said, so
this adds no new risk of saying something wrong. Switched on with CLONE_VOICE=1. Anything that goes wrong
(model missing, out of memory, odd output) keeps the normal AI voice, so a video is never lost.
The owner's own recordings in voice/ are the reference.
"""
import os
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]
CKPT = pathlib.Path(os.getenv("OPENVOICE_DIR", ROOT / "models" / "openvoice"))
_STATE = {}


def enabled():
    return os.getenv("CLONE_VOICE") == "1"


def _wav(M, src, dst, sr=22050):
    M.run([M.FFMPEG, "-y", "-i", str(src), "-ac", "1", "-ar", str(sr), str(dst)])
    return dst


def _setup(M, work):
    if "conv" in _STATE:
        return _STATE["conv"] is not None
    _STATE["conv"] = None
    try:
        from openvoice.api import ToneColorConverter
        conv = ToneColorConverter(str(CKPT / "config.json"), device="cpu", enable_watermark=False)
        conv.load_ckpt(str(CKPT / "checkpoint.pth"))
        work.mkdir(parents=True, exist_ok=True)
        refs = [_wav(M, p, work / f"ref_{p.stem}.wav") for p in sorted((ROOT / "voice").glob("*.mp3"))]
        if len(refs) < 3:
            raise RuntimeError("need at least 3 recordings of the owner")
        _STATE["tgt"] = conv.extract_se([str(r) for r in refs])
        _STATE["src"] = {}
        _STATE["conv"] = conv
        M.log(f"clone voice ready ({len(refs)} recordings of the owner)")
        return True
    except Exception as e:
        M.log("clone voice not available, using the AI voice:", e)
        return False


def _source_se(M, voice, work):
    """Voice print of the AI voice itself (a few plain sentences), once per AI voice."""
    if voice not in _STATE["src"]:
        import asyncio
        import edge_tts
        lines = ["آج ہم کچھ نئی اور دلچسپ باتیں سیکھیں گے۔", "یہ ویڈیو آخر تک ضرور دیکھیں۔",
                 "پاکستان ایک خوبصورت ملک ہے جس کے پہاڑ، دریا اور میدان بہت مشہور ہیں۔"]
        wavs = []
        for k, t in enumerate(lines):
            mp3 = work / f"src_{k}.mp3"
            asyncio.run(edge_tts.Communicate(t, voice).save(str(mp3)))
            wavs.append(str(_wav(M, mp3, work / f"src_{k}.wav")))
        _STATE["src"][voice] = _STATE["conv"].extract_se(wavs)
    return _STATE["src"][voice]


def convert(M, path, voice):
    """Re-voice the file at `path` (in place). Returns True if it was changed."""
    if not enabled() or not voice.startswith("ur-"):
        return False
    work = M.OUT / "clone_work"
    if not _setup(M, work):
        return False
    try:
        src = _wav(M, path, work / "in.wav")
        out = work / "out.wav"
        _STATE["conv"].convert(str(src), _source_se(M, voice, work), _STATE["tgt"], str(out),
                               tau=float(os.getenv("CLONE_TAU", "0.3")))
        old, new = M.probe_duration(path), M.probe_duration(out)
        if not new or abs(new - old) > 0.3:
            raise RuntimeError(f"length changed {old:.2f} -> {new:.2f}")
        tmp = pathlib.Path(str(path) + ".clone.mp3")
        M.run([M.FFMPEG, "-y", "-i", str(out), "-af", "loudnorm=I=-23:TP=-3:LRA=11", "-ar", "24000",
               "-ac", "1", str(tmp)])
        os.replace(tmp, path)
        return True
    except Exception as e:
        M.log("clone voice failed for one line, keeping the AI voice:", e)
        return False
