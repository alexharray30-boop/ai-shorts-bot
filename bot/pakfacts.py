"""Pakistan ki Dilchasp Maloomat (the former Kismat Kahaniyan channel): 5 facts per Short, 4K,
Roman Urdu on screen, Urdu voice.

Only well-established facts that every standard reference agrees on (Government of Pakistan,
UNESCO, Encyclopaedia Britannica). Disputed or changing things (population numbers, "national
game", rankings that differ between sources) are left out on purpose.
"""
import math
import random

from PIL import ImageDraw

import kids

VOICE = "ur-PK-AsadNeural"

# (roman urdu on screen, urdu for the voice, emoji)
FACTS = [
    ("Pakistan 14 August 1947 ko azad hua.", "پاکستان چودہ اگست انیس سو سینتالیس کو آزاد ہوا۔", "1f1f5_1f1f0"),
    ("Quaid-e-Azam Muhammad Ali Jinnah 25 December 1876 ko Karachi mein paida huay.",
     "قائداعظم محمد علی جناح پچیس دسمبر اٹھارہ سو چھہتر کو کراچی میں پیدا ہوئے۔", "1f4c5"),
    ("Quaid-e-Azam Pakistan ke pehle Governor General thay.", "قائداعظم پاکستان کے پہلے گورنر جنرل تھے۔", "1f464"),
    ("Allama Iqbal 9 November 1877 ko Sialkot mein paida huay.",
     "علامہ اقبال نو نومبر اٹھارہ سو ستتر کو سیالکوٹ میں پیدا ہوئے۔", "1f4dc"),
    ("Allama Iqbal ko 'Shair-e-Mashriq' kaha jata hai.", "علامہ اقبال کو شاعرِ مشرق کہا جاتا ہے۔", "1f4dc"),
    ("Pakistan ka qaumi tarana Hafeez Jalandhari ne likha.", "پاکستان کا قومی ترانہ حفیظ جالندھری نے لکھا۔", "1f3b5"),
    ("23 March 1940 ko Lahore mein Qarardad-e-Pakistan manzoor hui. Wahan aaj Minar-e-Pakistan hai.",
     "تئیس مارچ انیس سو چالیس کو لاہور میں قراردادِ پاکستان منظور ہوئی۔ وہاں آج مینارِ پاکستان ہے۔", "1f5fc"),
    ("Islamabad Pakistan ka darul hukumat hai.", "اسلام آباد پاکستان کا دارالحکومت ہے۔", "1f3db"),
    ("Karachi Pakistan ka sab se bara shehar hai.", "کراچی پاکستان کا سب سے بڑا شہر ہے۔", "1f3d9"),
    ("Pakistan ki qaumi zaban Urdu hai.", "پاکستان کی قومی زبان اردو ہے۔", "1f4dc"),
    ("Pakistan ka qaumi janwar Markhor hai.", "پاکستان کا قومی جانور مارخور ہے۔", "1f410"),
    ("Pakistan ka qaumi parinda Chakor hai.", "پاکستان کا قومی پرندہ چکور ہے۔", "1f426"),
    ("Pakistan ka qaumi phool Chambeli hai.", "پاکستان کا قومی پھول چنبیلی ہے۔", "1f33c"),
    ("Pakistan ka qaumi darakht Deodar hai.", "پاکستان کا قومی درخت دیودار ہے۔", "1f332"),
    ("Pakistan ka qaumi phal Aam hai.", "پاکستان کا قومی پھل آم ہے۔", "1f96d"),
    ("K2 duniya ka doosra sab se ooncha pahar hai: 8,611 meter.",
     "کے ٹو دنیا کا دوسرا سب سے اونچا پہاڑ ہے، آٹھ ہزار چھ سو گیارہ میٹر۔", "26f0"),
    ("Nanga Parbat duniya ka 9wan sab se ooncha pahar hai: 8,126 meter.",
     "نانگا پربت دنیا کا نواں سب سے اونچا پہاڑ ہے، آٹھ ہزار ایک سو چھبیس میٹر۔", "1f3d4"),
    ("Pakistan mein 8,000 meter se oonchi 5 chotiyan hain, K2 in mein sab se oonchi hai.",
     "پاکستان میں آٹھ ہزار میٹر سے اونچی پانچ چوٹیاں ہیں، کے ٹو ان میں سب سے اونچی ہے۔", "26f0"),
    ("Darya-e-Sindh Pakistan ka sab se lamba darya hai.", "دریائے سندھ پاکستان کا سب سے لمبا دریا ہے۔", "1f30a"),
    ("Tarbela Dam Darya-e-Sindh par bana hai.", "تربیلا ڈیم دریائے سندھ پر بنا ہے۔", "1f30a"),
    ("Khewra ki namak ki kaan Jhelum zila mein hai, yeh duniya ki sab se bari namak ki kaanon mein se ek hai.",
     "کھیوڑہ کی نمک کی کان ضلع جہلم میں ہے، یہ دنیا کی سب سے بڑی نمک کی کانوں میں سے ایک ہے۔", "1f9c2"),
    ("Karakoram Highway Pakistan ko China se jorti hai.", "قراقرم ہائی وے پاکستان کو چین سے جوڑتی ہے۔", "1f6e3"),
    ("Badshahi Masjid Lahore mein hai. Mughal badshah Aurangzeb ne isay 1673 mein mukammal karwaya.",
     "بادشاہی مسجد لاہور میں ہے۔ مغل بادشاہ اورنگزیب نے اسے سولہ سو تہتر میں مکمل کروایا۔", "1f54c"),
    ("Faisal Masjid Islamabad mein hai, yeh 1986 mein mukammal hui.",
     "فیصل مسجد اسلام آباد میں ہے، یہ انیس سو چھیاسی میں مکمل ہوئی۔", "1f54c"),
    ("Lahore ka Shahi Qila aur Shalimar Bagh UNESCO World Heritage Site hain.",
     "لاہور کا شاہی قلعہ اور شالامار باغ یونیسکو کے عالمی ورثے میں شامل ہیں۔", "1f3f0"),
    ("Mohenjo-daro Sindh mein hai. Yeh Wadi-e-Sindh ki qadeem tehzeeb ka shehar tha.",
     "موہنجو داڑو سندھ میں ہے۔ یہ وادیٔ سندھ کی قدیم تہذیب کا شہر تھا۔", "1f3fa"),
    ("Shandur Polo Ground ko duniya ka sab se ooncha polo ground kaha jata hai.",
     "شندور پولو گراؤنڈ کو دنیا کا سب سے اونچا پولو گراؤنڈ کہا جاتا ہے۔", "1f40e"),
    ("Pakistan ne 1992 ka Cricket World Cup jeeta. Kaptaan Imran Khan thay.",
     "پاکستان نے انیس سو بانوے کا کرکٹ ورلڈ کپ جیتا۔ کپتان عمران خان تھے۔", "1f3c6"),
    ("Pakistan ne 2009 ka T20 World Cup jeeta. Kaptaan Younis Khan thay.",
     "پاکستان نے دو ہزار نو کا ٹی ٹوئنٹی ورلڈ کپ جیتا۔ کپتان یونس خان تھے۔", "1f3c6"),
    ("Pakistan ne Hockey World Cup 4 baar jeeta: 1971, 1978, 1982 aur 1994.",
     "پاکستان نے ہاکی ورلڈ کپ چار بار جیتا، انیس سو اکہتر، اٹھہتر، بیاسی اور چورانوے میں۔", "1f3d1"),
    ("Raqbe ke lehaaz se Balochistan Pakistan ka sab se bara soba hai.",
     "رقبے کے لحاظ سے بلوچستان پاکستان کا سب سے بڑا صوبہ ہے۔", "1f5fa"),
    ("Aabadi ke lehaaz se Punjab Pakistan ka sab se bara soba hai.",
     "آبادی کے لحاظ سے پنجاب پاکستان کا سب سے بڑا صوبہ ہے۔", "1f5fa"),
    ("Gwadar ki bandargah Balochistan mein hai.", "گوادر کی بندرگاہ بلوچستان میں ہے۔", "2693"),
    ("Pakistan ki currency Rupay hai.", "پاکستان کی کرنسی روپیہ ہے۔", "1f4b5"),
    ("Pakistani parcham mein sabz aur safed rang, aur chand sitara hai.",
     "پاکستانی پرچم میں سبز اور سفید رنگ، اور چاند ستارہ ہے۔", "1f1f5_1f1f0"),
]

PALETTES = [  # deep green / navy, gold accent
    ((6, 95, 70), (2, 44, 34), (250, 204, 21)),
    ((15, 52, 96), (5, 18, 40), (250, 204, 21)),
    ((20, 83, 45), (5, 30, 18), (255, 255, 255)),
]
LONG_INFO = {
    "fact": (["PAKISTAN", "FACTS!"], "پاکستان کے بارے میں پانچ دلچسپ باتیں!", ["Pakistan Facts 🇵🇰"]),
}
M = None


def make(main_module):
    global M
    M = main_module
    kids.M = main_module
    kids.STYLE.update(voice=VOICE, palettes=PALETTES, long_info=LONG_INFO, play="SUNIYE!", round_lines=True,
                      footer="\n\nRoz Pakistan ke baare mein nayi maloomat. Channel subscribe karein! 🔔\n"
                             "Maloomat ke hawale: Hukumat-e-Pakistan, UNESCO, Encyclopaedia Britannica.\n\n"
                             "#pakistan #pakistanfacts #urdu #gkurdu #shorts")
    kids.ROUND_SECONDS = 12.0
    return pick


def fact(workdir, final, used):
    fresh = [i for i in range(len(FACTS)) if f"pkfact:{i}" not in used]
    i = fresh[0] if fresh else random.randrange(len(FACTS))
    roman, urdu, code = FACTS[i]
    pal = kids.FORCE_PAL or random.choice(PALETTES)
    acc = pal[2] if pal[2] != (255, 255, 255) else (250, 204, 21)
    sc = kids.Scene(workdir, pal)
    head = kids.text_banner("PAKISTAN FACTS", M.S(130), (255, 255, 255), (20, 60, 40))
    art = kids.shadowed(kids.emoji(code, M.S(1000), workdir), blur=M.S(26), offset=M.S(26))
    f, lines, size = M.fit_text(roman, M.S(1750), M.S(1000), M.S(150))
    card, pad = M.rounded_card(M.S(1900), int(len(lines) * size * 1.18) + M.S(160), M.S(70), (255, 255, 255, 240))
    M.draw_center_lines(card, lines, f, size, pad + M.S(80), (17, 24, 39))
    sc.fx_at("whoosh", 0, 0.6)
    sc.fx_at("pop", 0.4)
    dur = sc.say(urdu, 0.6, "f", max_len=M.D - 1.4) or 4.0
    sc.fx_at("ding", min(0.6 + dur + 0.2, M.D - 1.0), 0.6)

    def draw(t):
        fr, d = sc.base_frame(t)
        sc.paste(fr, head, M.W / 2, M.S(-200) + M.S(560) * M.ease_out_back(t / 0.5))
        sc.paste(fr, art, M.W / 2, M.S(1350), M.ease_out_back((t - 0.3) / 0.5) * (1 + 0.03 * math.sin(t * 4)),
                 angle=math.sin(t * 2.5) * 3)
        sc.paste(fr, card, M.W / 2, M.S(2650), M.ease_out_back((t - 0.5) / 0.45))
        return fr

    sc.encode(draw, final)
    return {"format": "fact", "key": f"pkfact:{i}", "line": f"🇵🇰 {roman}", "title": "",
            "description": "Pakistan ki dilchasp maloomat 🇵🇰",
            "tags": ["pakistan facts", "pakistan facts in urdu", "pakistan general knowledge", "gk urdu",
                     "pakistan ki maloomat", "pakistan gk", "interesting facts urdu", "pakistan history urdu"]}


def pick(workdir, final, history, force_format=None):
    meta = kids.pick_long(workdir, final, history, fact, rounds=5)
    n = sum(1 for h in history if h.get("format") == "pkfacts") + 1
    meta["title"] = random.choice([
        f"Pakistan ke Baare mein 5 Dilchasp Baatein 🇵🇰 (Part {n}) #shorts",
        f"Kya Aap Jante Hain? 🇵🇰 Pakistan Facts in Urdu (Part {n}) #shorts",
        f"Pakistan GK 🇵🇰 5 Maloomat Jo Har Pakistani Ko Pata Honi Chahiyen (Part {n}) #shorts",
    ])[:100]
    meta.update(made_for_kids=False, channel="story", lang="ur", format="pkfacts")
    return meta
