"""Urdu Qaida for kids (the AI Adventure Kids channel, now in Urdu): one letter per round,
"الف سے انگور" with a picture. 5 letters per Short, in order, then it starts again.

Only simple, unambiguous words that begin with the letter. Letters that never start a word
(ڑ ں ء ھ ے) are left out on purpose, so nothing on screen is wrong.
Urdu is drawn with Pango/HarfBuzz (same engine as the Islamic channel) or the video is not made.
"""
import math
import random

from PIL import Image, ImageDraw

import deen
import kids

VOICE = "ur-PK-UzmaNeural"

# (letter, letter name for the voice, word in Urdu, word in Roman Urdu, emoji, English)
LETTERS = [
    ("ا", "الف", "انگور", "Angoor", "1f347", "grapes"),
    ("ب", "بے", "بلی", "Billi", "1f431", "cat"),
    ("پ", "پے", "پتنگ", "Patang", "1fa81", "kite"),
    ("ت", "تے", "تتلی", "Titli", "1f98b", "butterfly"),
    ("ٹ", "ٹے", "ٹماٹر", "Tamatar", "1f345", "tomato"),
    ("ث", "ثے", "ثانیہ", "Saniya", "23f1", "a second (of time)"),
    ("ج", "جیم", "جہاز", "Jahaz", "2708", "aeroplane"),
    ("چ", "چے", "چڑیا", "Chiriya", "1f426", "sparrow"),
    ("ح", "حے", "حلوہ", "Halwa", "1f963", "halwa (sweet dish)"),
    ("خ", "خے", "خرگوش", "Khargosh", "1f407", "rabbit"),
    ("د", "دال", "دروازہ", "Darwaza", "1f6aa", "door"),
    ("ڈ", "ڈال", "ڈبہ", "Dabba", "1f4e6", "box"),
    ("ذ", "ذال", "ذہن", "Zehan", "1f9e0", "mind"),
    ("ر", "رے", "ریل", "Rail", "1f682", "train"),
    ("ز", "زے", "زرافہ", "Zarafa", "1f992", "giraffe"),
    ("ژ", "ژے", "ژالہ", "Zhala", "1f328", "hail"),
    ("س", "سین", "سیب", "Saib", "1f34e", "apple"),
    ("ش", "شین", "شیر", "Sher", "1f981", "lion"),
    ("ص", "صاد", "صابن", "Sabun", "1f9fc", "soap"),
    ("ض", "ضاد", "ضرب", "Zarb", "2716", "multiplication"),
    ("ط", "طوئے", "طوطا", "Tota", "1f99c", "parrot"),
    ("ظ", "ظوئے", "ظرف", "Zarf", "1fad9", "container"),
    ("ع", "عین", "عینک", "Ainak", "1f453", "glasses"),
    ("غ", "غین", "غبارہ", "Ghubara", "1f388", "balloon"),
    ("ف", "فے", "فٹ بال", "Football", "26bd", "football"),
    ("ق", "قاف", "قلم", "Qalam", "1f58a", "pen"),
    ("ک", "کاف", "کتاب", "Kitab", "1f4d6", "book"),
    ("گ", "گاف", "گائے", "Gaye", "1f404", "cow"),
    ("ل", "لام", "لیموں", "Lemon", "1f34b", "lemon"),
    ("م", "میم", "مچھلی", "Machhli", "1f41f", "fish"),
    ("ن", "نون", "ناشپاتی", "Nashpati", "1f350", "pear"),
    ("و", "واؤ", "وہیل", "Whale", "1f40b", "whale"),
    ("ہ", "ہے", "ہاتھی", "Hathi", "1f418", "elephant"),
    ("ی", "یے", "یو یو", "Yo-yo", "1fa80", "yo-yo"),
]

PALETTES = [  # bright, kid friendly: top, bottom, accent
    ((255, 183, 77), (255, 112, 67), (255, 255, 255)),
    ((129, 212, 250), (41, 121, 255), (255, 235, 59)),
    ((174, 213, 129), (56, 142, 60), (255, 235, 59)),
    ((206, 147, 216), (123, 31, 162), (255, 235, 59)),
]
COLORS = [(239, 68, 68), (249, 115, 22), (34, 197, 94), (59, 130, 246), (168, 85, 247), (236, 72, 153)]

LONG_INFO = {
    "qaida": (["URDU", "QAIDA!"], "آئیے اردو کے حروف سیکھتے ہیں!", ["Urdu Qaida for Kids 📖"]),
}
M = None


def make(main_module):
    global M
    M = main_module
    kids.M = main_module
    deen.M = main_module
    kids.STYLE.update(voice=VOICE, palettes=PALETTES, long_info=LONG_INFO, play="SHURU KAREIN!", round_lines=True,
                      footer="\n\nRoz naye Urdu seekhne wale videos bachon ke liye. Channel subscribe karein! 🔔\n\n"
                             "#urduqaida #urdualphabet #kidslearning #urdu #shorts")
    kids.ROUND_SECONDS = 11.0
    return pick


def _next_index(used):
    done = [i for i in range(len(LETTERS)) if f"qaida:{i}" in used]
    for i in range(len(LETTERS)):
        if f"qaida:{i}" not in used:
            return i
    return len(done) % len(LETTERS)  # all done once: start again


def qaida(workdir, final, used):
    i = _next_index(used)
    letter, name, word, roman, code, en = LETTERS[i]
    pal = kids.FORCE_PAL or random.choice(PALETTES)
    sc = kids.Scene(workdir, pal)
    col = random.choice(COLORS)

    title = kids.text_banner("URDU QAIDA", M.S(140), (255, 255, 255), (30, 30, 60))
    # big letter in a white circle
    R = M.S(560)
    circ = Image.new("RGBA", (2 * R + M.S(60), 2 * R + M.S(60)), (0, 0, 0, 0))
    ImageDraw.Draw(circ).ellipse([M.S(30), M.S(30), 2 * R + M.S(30), 2 * R + M.S(30)], fill=(255, 255, 255),
                                 outline=col, width=M.S(40))
    let = deen.arabic_block(letter, M.S(900), M.S(820), M.S(620), col)
    circ.paste(let, ((circ.width - let.width) // 2, (circ.height - let.height) // 2), let)
    art = kids.shadowed(kids.emoji(code, M.S(950), workdir), blur=M.S(20), offset=M.S(20))
    w_ur = deen.arabic_block(word, M.S(1700), M.S(380), M.S(260), (255, 255, 255))
    w_card, pad = M.rounded_card(w_ur.width + M.S(160), w_ur.height + M.S(80), M.S(60), (30, 30, 60, 200))
    w_card.paste(w_ur, (pad + M.S(80), pad + M.S(40)), w_ur)
    w_ro = kids.big_text(roman, M.S(130), color=(255, 255, 255), stroke=M.S(10))

    sc.fx_at("pop", 0.4)
    sc.say(name, 0.5, "l", 1.6, vol=2.0)
    sc.fx_at("pop", 2.4)
    sc.say(f"{name} سے {word}", 2.6, "w", 3.2, vol=2.0)
    sc.say(f"{word}!", 6.6, "r", 1.8, vol=1.8)
    sc.fx_at("yay", 6.6, 0.5)
    conf = kids.Confetti(M.W / 2, M.S(1350), 6.6, n=100, seed=i + 7)

    def draw(t):
        f, d = sc.base_frame(t)
        sc.paste(f, title, M.W / 2, M.S(-200) + M.S(620) * M.ease_out_back(t / 0.5))
        pulse = 1 + 0.04 * math.sin(t * 6) if t > 1 else 1
        sc.paste(f, circ, M.W / 2, M.S(1350), M.ease_out_back((t - 0.35) / 0.45) * pulse)
        if t >= 2.4:
            sc.paste(f, art, M.W / 2, M.S(2450), M.ease_out_back((t - 2.4) / 0.4) * (1 + 0.03 * math.sin(t * 5)),
                     angle=math.sin(t * 4) * 4)
            sc.paste(f, w_card, M.W / 2, M.S(3180), M.ease_out_back((t - 2.6) / 0.35))
            sc.paste(f, w_ro, M.W / 2, M.S(3530), alpha=M.ease_out((t - 2.9) / 0.4))
        conf.draw(ImageDraw.Draw(f), t)
        return f

    sc.encode(draw, final)
    return {"format": "qaida", "key": f"qaida:{i}", "line": f"{letter} سے {word} ({roman} - {en})",
            "title": "", "description": "Urdu Qaida for kids 📖 Urdu haroof-e-tahaji tasveeron ke saath!",
            "tags": ["urdu qaida", "urdu alphabet", "urdu haroof", "alif bay pay", "urdu for kids",
                     "learn urdu for kids", "urdu huroof e tahaji", "kids urdu learning", "qaida for kids"]}


def pick(workdir, final, history, force_format=None):
    meta = kids.pick_long(workdir, final, history, qaida, rounds=5)
    idx = [int(k.split(":")[1]) for k in meta["keys"] if k.startswith("qaida:")]
    first, last = LETTERS[idx[0]], LETTERS[idx[-1]]
    meta["title"] = random.choice([
        f"Urdu Qaida for Kids 📖 {first[0]} se {first[2]} | Urdu Haroof {idx[0] + 1}-{idx[-1] + 1} #shorts",
        f"Alif Bay Pay 📖 {first[3]} se {last[3]} tak | Urdu Alphabet for Kids #shorts",
        f"Urdu Haroof-e-Tahaji 📖 {first[0]} {first[2]} | Bachon ka Urdu Qaida #shorts",
    ])[:100]
    meta.update(made_for_kids=True, channel="qaida", lang="ur", format="qaida_long")
    return meta
