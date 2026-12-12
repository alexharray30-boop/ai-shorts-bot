"""Offline tests for bot/lafzi.py and tools/qaida_switch.py (no network, no pango, no ffmpeg).

run: python -m unittest discover -s tests -v
The whole-Quran check against the live sources is tools/check_lafzi.py.
"""
import json
import os
import pathlib
import sys
import tempfile
import types
import unittest

os.environ.setdefault("RENDER_SCALE", "0.5")
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "bot"))
sys.path.insert(0, str(ROOT / "tools"))

from PIL import Image  # noqa: E402

import deen  # noqa: E402
import lafzi  # noqa: E402
import main  # noqa: E402

# a tiny Quran: real text of these ayat (quran.com Imlaei + Jalandhari), plus made-up broken cases
AR_1_1 = "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ"
UR_1_1 = "شروع الله کا نام لے کر جو بڑا مہربان نہایت رحم والا ہے"
W_1_1 = [("بِسْمِ", "ساتھ نام"), ("اللَّهِ", "اللہ کے"), ("الرَّحْمَٰنِ", "جو بے حد مہربان ہے"),
         ("الرَّحِيمِ", "بار بار رحم فرمانے والا ہے")]
AR_1_2 = "الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ"
UR_1_2 = "سب طرح کی تعریف خدا ہی کو (سزاوار ہے) جو تمام مخلوقات کا پروردگار ہے"
W_1_2 = [("الْحَمْدُ", "سب تعریف"), ("لِلَّهِ", "اللہ کے لیے ہے"), ("رَبِّ", "جو رب ہے"), ("الْعَالَمِينَ", "تمام جہانوں کا")]
UR_SAW = "اور جو کتاب (اے محمدﷺ) تم پر نازل ہوئی اس پر ایمان لاتے ہیں"
UR_SHADDA = "کہو اِنَّا لِلّٰہِ اور ہم اسی کی طرف لوٹ کر جانے والے ہیں"
UR_DIGIT = "اور ہم نے 40 راتوں کا وعدہ کیا"


def fake_quran():
    ayat = {(1, 1): (AR_1_1, UR_1_1), (1, 2): (AR_1_2, UR_1_2), (1, 3): (AR_1_2, UR_SAW),
            (1, 4): (AR_1_2, UR_SHADDA), (1, 5): (AR_1_2, UR_DIGIT), (1, 6): (AR_1_2, UR_1_2),
            (1, 7): (" ".join([AR_1_2] * 4), UR_1_2)}  # 16 words: too long
    return {"ayat": ayat, "names": {1: "Al-Fatihah"}, "counts": {1: 7}}


WORDS = {(1, 1): W_1_1, (1, 2): W_1_2, (1, 3): W_1_2, (1, 4): W_1_2, (1, 5): W_1_2,
         (1, 6): [("الْحَمْدُ", "سب تعریف"), ("لِلَّهِ", "x"), ("رَبِّ", "y"), ("الْعَالَمِينَ", "z")],
         (1, 7): W_1_2 * 4}


class Base(unittest.TestCase):
    def setUp(self):
        q = fake_quran()
        lafzi.M = types.SimpleNamespace(log=lambda *a: None, OUT=pathlib.Path("out"))
        lafzi._quran = lambda: q
        lafzi._WORDS.clear()
        lafzi._WORDS.update(WORDS)


class VoiceTests(Base):
    def all_voice(self, it, cta):
        return [t for _, t in lafzi.voice_lines(it, cta)]

    def test_voice_is_plain_urdu(self):
        for cta in lafzi.LAFZI_CTA:
            for k in ((1, 1), (1, 2), (1, 3)):
                for line in self.all_voice(lafzi.ayat(*k), cta):
                    self.assertIsNone(lafzi.FORBIDDEN.search(line), line)
                    self.assertTrue(all(c in lafzi.VOICE_OK for c in line), line)
                    # no Arabic word of the ayat is ever spoken
                    for a, _ in lafzi.ayat(*k)["words"]:
                        self.assertNotIn(a, line)

    def test_fixed_lines_are_plain_urdu(self):
        lafzi.assert_voice_ok(lafzi.LAFZI_CTA + [lafzi.LAFZI_LONG_MID, lafzi.LAFZI_LONG_INTRO, lafzi.INTRO,
                                                  lafzi.WORDS_HEAD, lafzi.FULL_HEAD])
        for n in (1, 9, 19, 99, 100, 114, 286):
            lafzi.assert_voice_ok([lafzi.urdu_num(n)])

    def test_saw_and_allah(self):
        v = lafzi.ayat(1, 3)["voice_urdu"]
        self.assertIn("صلی اللہ علیہ وسلم", v)
        self.assertNotIn("ﷺ", v)
        self.assertIn("اللہ", lafzi.ayat(1, 1)["voice_urdu"])  # "الله" (Arabic heh) -> Urdu spelling

    def test_screen_text_is_exact(self):
        it = lafzi.ayat(1, 3)
        self.assertEqual(it["urdu"], UR_SAW)  # screen keeps the source exactly
        self.assertEqual(it["arabic"], AR_1_2)
        self.assertEqual(it["words"], W_1_2)

    def test_skip_rules(self):
        self.assertIsNone(lafzi.ayat(1, 4))  # shadda / superscript alef: Arabic phrase inside the Urdu
        self.assertIsNone(lafzi.ayat(1, 5))  # digits
        self.assertIsNone(lafzi.ayat(1, 7))  # more than 12 words
        self.assertIsNone(lafzi.voice_text("موسیٰ"))
        self.assertEqual(lafzi.voice_text("کلامِ خدا"), "کلام خدا")

    def test_numbers_are_words(self):
        line = lafzi.voice_lines(lafzi.ayat(1, 2))[0][1]
        self.assertIn("سورہ نمبر ایک", line)
        self.assertIn("آیت نمبر دو", line)

    def test_mismatch_raises(self):
        lafzi._WORDS[(1, 2)] = [("الْحَمْدُ", "سب تعریف"), ("رَبِّ", "جو رب ہے")]
        with self.assertRaises(RuntimeError):
            lafzi.ayat(1, 2)

    def test_missing_quran_data_raises(self):
        with self.assertRaises(RuntimeError):
            lafzi.ayat(2, 1)

    def test_next_ayat_in_order(self):
        self.assertEqual(lafzi.next_ayat([])["n"], 1)
        self.assertEqual(lafzi.next_ayat([{"key": "lafzi:1:1"}])["n"], 2)
        self.assertEqual(lafzi.next_ayat([{"key": "lafzi:1:2"}])["n"], 3)
        # after the last one it starts again with what was never posted, then from the top
        self.assertEqual(lafzi.next_ayat([{"key": "lafzi:1:6"}])["n"], 1)

    def test_next_ayat_skips_broken_data(self):
        lafzi._WORDS[(1, 1)] = [("بِسْمِ", "ساتھ نام")]
        self.assertEqual(lafzi.next_ayat([])["n"], 2)

    def test_every_video_ends_with_share_subscribe(self):
        lines = lafzi.voice_lines(lafzi.ayat(1, 1), lafzi.LAFZI_CTA[2])
        self.assertEqual(lines[-1][0], "cta")
        for c in lafzi.LAFZI_CTA + [lafzi.LAFZI_LONG_MID]:
            self.assertIn("سبسکرائب", c)
            self.assertTrue("شیئر" in c or "بھیج" in c)


class FakeScene(lafzi.LafziScene):
    def __init__(self, workdir, pal):
        self.workdir, self.pal, self.events = workdir, pal, []
        FakeScene.said = []

    def say(self, text, at, name, max_len=40.0, vol=1.9):
        FakeScene.said.append(text)
        return 0.5 + len(text) / 14

    def base_frame(self, t):
        f = Image.new("RGBA", (main.W, main.H), (10, 40, 30, 255))
        return f, None

    def encode(self, draw_fn, final_path):
        for t in (0.0, 1.0, 3.0, main.D / 2, main.D - 3, main.D - 0.5):
            self.assertframe(draw_fn(t))

    @staticmethod
    def assertframe(f):
        assert f.size == (main.W, main.H)


def fake_block(text, w, h, start, color):
    lines = max(1, len(text) // 18 + 1)
    return Image.new("RGBA", (min(w, max(40, len(text) * start // 3)), min(h, int(start * 1.6) * lines)),
                     tuple(color[:3]) + (255,))


class RenderTests(Base):
    def setUp(self):
        super().setUp()
        lafzi.make(main)
        lafzi._quran = lambda: fake_quran()
        self._saved = (deen.arabic_block, deen.header, lafzi.LafziScene)
        deen.arabic_block = fake_block
        deen.header = lambda text, icon, workdir: deen.latin_block(text, main.S(1200), main.S(200), main.S(110),
                                                                   (255, 255, 255))
        lafzi.LafziScene = FakeScene

    def tearDown(self):
        deen.arabic_block, deen.header, lafzi.LafziScene = self._saved

    def test_short_renders_and_meta(self):
        with tempfile.TemporaryDirectory() as td:
            meta = lafzi.pick(pathlib.Path(td), pathlib.Path(td) / "x.mp4", [{"key": "lafzi:1:2"}])
        self.assertEqual(meta["key"], "lafzi:1:3")
        self.assertFalse(meta["made_for_kids"])
        self.assertEqual((meta["channel"], meta["lang"], meta["format"]), ("qaida", "ur", "lafzi"))
        self.assertIn(UR_SAW, meta["description"])
        self.assertLessEqual(len(meta["title"]), 100)
        lafzi.assert_voice_ok(FakeScene.said)
        self.assertIn(FakeScene.said[-1], lafzi.LAFZI_CTA)

    def test_long_voice_plan(self):
        # long video with stubbed media: 12+ suitable ayat needed, mid + end share lines, voice plain Urdu
        q = fake_quran()
        for n in range(8, 30):
            q["ayat"][(1, n)] = (AR_1_2, UR_1_2)
            lafzi._WORDS[(1, n)] = W_1_2
        lafzi._quran = lambda: q
        said = []
        lafzi.measure = lambda line, workdir, k: said.append(line) or 3.0
        calls = []
        lafzi.render = lambda wd, clip, it, lines, **kw: calls.append((it, lines, kw))
        main_stub = types.SimpleNamespace(log=lambda *a: None, run=lambda *a, **k: None, FFMPEG="ffmpeg",
                                          probe_duration=lambda p: 25.0, OUT=pathlib.Path("out"))
        import kids
        saved_tl, saved_th, saved_make = kids.to_landscape, lafzi.thumbnail, lafzi.make
        kids.to_landscape = lambda a, b: None
        lafzi.thumbnail = lambda *a: None
        lafzi.make = lambda m: setattr(lafzi, "M", m)
        try:
            with tempfile.TemporaryDirectory() as td:
                meta = lafzi.make_long(main_stub, pathlib.Path(td), pathlib.Path(td) / "l.mp4", [])
        finally:
            kids.to_landscape, lafzi.thumbnail, lafzi.make = saved_tl, saved_th, saved_make
            import importlib
            importlib.reload(lafzi)
        self.assertEqual(meta["format"], "lafzi_long")
        self.assertTrue(meta["long"])
        self.assertFalse(meta["made_for_kids"])
        self.assertGreaterEqual(len(calls), 12)
        lafzi.assert_voice_ok(said)
        self.assertIn(lafzi.LAFZI_LONG_MID, said)
        self.assertTrue(calls[-1][1][-1][1].startswith(tuple(lafzi.LAFZI_CTA)))
        self.assertTrue(calls[-1][2]["cta"])


class SwitchTests(unittest.TestCase):
    def test_decision(self):
        import qaida_switch as qs
        self.assertEqual(qs.decide(49, 500), "lafzi")
        self.assertEqual(qs.decide(500, 99.9), "lafzi")
        self.assertEqual(qs.decide(50, 100), "qaida")
        self.assertEqual(qs.decide(10000, 2000), "qaida")

    def test_not_before_15_jan(self):
        import datetime as dt
        import qaida_switch as qs
        self.assertFalse(qs.due(dt.date(2027, 1, 14)))
        self.assertTrue(qs.due(dt.date(2027, 1, 15)))
        self.assertTrue(qs.due(dt.date(2027, 3, 1)))

    def test_writes_state_once(self):
        import qaida_switch as qs
        with tempfile.TemporaryDirectory() as td:
            p = pathlib.Path(td) / "qaida_mode.json"
            stats = lambda: (12, 40.0)  # noqa: E731
            import datetime as dt
            self.assertEqual(qs.run(p, dt.date(2027, 1, 10), stats), None)
            self.assertFalse(p.exists())
            self.assertEqual(qs.run(p, dt.date(2027, 1, 15), stats), "lafzi")
            d = json.loads(p.read_text(encoding="utf-8"))
            self.assertEqual((d["mode"], d["subs"], d["avg_views"], d["date"]), ("lafzi", 12, 40.0, "2027-01-15"))
            self.assertEqual(qs.run(p, dt.date(2027, 1, 16), lambda: (9999, 9999.0)), None)  # decided once only
            self.assertEqual(json.loads(p.read_text(encoding="utf-8"))["mode"], "lafzi")


if __name__ == "__main__":
    unittest.main()
