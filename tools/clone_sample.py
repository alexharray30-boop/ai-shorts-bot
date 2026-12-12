"""Before/after sample: the same sentences in the AI voice, then in the clone voice (for the owner to judge)."""
import asyncio
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "bot"))
os.environ["CLONE_VOICE"] = "1"
import edge_tts  # noqa: E402
import main as M  # noqa: E402
import clone_voice  # noqa: E402

out = M.OUT / "sample"
out.mkdir(parents=True, exist_ok=True)
lines = ["پاکستان کا سب سے اونچا پہاڑ کے ٹو ہے۔", "یہ ویڈیو اپنے دوستوں کے ساتھ ضرور شیئر کریں۔"]
parts = []
for k, t in enumerate(lines):
    ai = out / f"ai_{k}.mp3"
    asyncio.run(edge_tts.Communicate(t, "ur-PK-AsadNeural").save(str(ai)))
    cl = out / f"clone_{k}.mp3"
    M.run([M.FFMPEG, "-y", "-i", str(ai), str(cl)])
    ok = clone_voice.convert(M, cl, "ur-PK-AsadNeural")
    print("clone", k, "ok" if ok else "FAILED")
    parts += [ai, cl]
lst = out / "list.txt"
gap = out / "gap.mp3"
M.run([M.FFMPEG, "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", "1.2", str(gap)])
seq = []
for k in range(len(lines)):
    seq += [parts[2 * k], gap, parts[2 * k + 1], gap]
norm = []
for i, p in enumerate(seq):
    q = out / f"n{i}.wav"
    M.run([M.FFMPEG, "-y", "-i", str(p), "-ar", "24000", "-ac", "1", str(q)])
    norm.append(q)
lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in norm), encoding="utf-8")
M.run([M.FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c:a", "libmp3lame", "-b:a", "160k",
       str(M.OUT / "AI_phir_CLONE_awaaz.mp3")])
print("sample ready")
