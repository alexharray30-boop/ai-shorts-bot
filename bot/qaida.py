"""Urdu Qaida for kids (the AI Adventure Kids channel, now in Urdu). Each Short teaches 5 items of one
kind in order (letters most often; also Urdu counting, colours, animals, fruit, vegetables), ends with
"subscribe + share", and 2 a week a 8+ minute landscape video with a thumbnail.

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


# Other kids formats (simple everyday words, picture shows exactly that thing)
GINTI = [  # (number, urdu word, roman, urdu numeral)
    (1, "ایک", "Ek", "۱"), (2, "دو", "Do", "۲"), (3, "تین", "Teen", "۳"), (4, "چار", "Char", "۴"),
    (5, "پانچ", "Panch", "۵"), (6, "چھ", "Chhe", "۶"), (7, "سات", "Saat", "۷"), (8, "آٹھ", "Aath", "۸"),
    (9, "نو", "Nau", "۹"), (10, "دس", "Das", "۱۰"),
]
RANG = [  # (urdu, roman, rgb, example emoji that really has this colour)
    ("لال", "Laal", (220, 38, 38), "1f34e"), ("پیلا", "Peela", (250, 204, 21), "1f34c"),
    ("ہرا", "Hara", (22, 163, 74), "1f343"), ("نیلا", "Neela", (37, 99, 235), "1fad0"),
    ("نارنجی", "Naranji", (249, 115, 22), "1f34a"), ("گلابی", "Gulabi", (236, 72, 153), "1f338"),
    ("جامنی", "Jamni", (126, 34, 206), "1f347"), ("بھورا", "Bhoora", (120, 72, 40), "1f43b"),
    ("کالا", "Kala", (20, 20, 20), "1f3b1"), ("سفید", "Safaid", (255, 255, 255), "2601"),
]
JANWAR = [  # (urdu, roman, emoji)
    ("شیر", "Sher", "1f981"), ("ہاتھی", "Hathi", "1f418"), ("بلی", "Billi", "1f431"), ("کتا", "Kutta", "1f415"),
    ("گائے", "Gaye", "1f404"), ("بکری", "Bakri", "1f410"), ("گھوڑا", "Ghora", "1f40e"),
    ("خرگوش", "Khargosh", "1f407"), ("بندر", "Bandar", "1f412"), ("اونٹ", "Oont", "1f42a"),
    ("مرغی", "Murghi", "1f414"), ("بطخ", "Batakh", "1f986"), ("طوطا", "Tota", "1f99c"),
    ("مچھلی", "Machhli", "1f41f"), ("زرافہ", "Zarafa", "1f992"),
]
PHAL = [
    ("سیب", "Saib", "1f34e"), ("کیلا", "Kela", "1f34c"), ("آم", "Aam", "1f96d"), ("انگور", "Angoor", "1f347"),
    ("سنگترہ", "Sangtara", "1f34a"), ("تربوز", "Tarbooz", "1f349"), ("ناشپاتی", "Nashpati", "1f350"),
    ("اسٹرابیری", "Strawberry", "1f353"), ("آڑو", "Aaru", "1f351"), ("انناس", "Ananas", "1f34d"),
]
SABZI = [
    ("آلو", "Aloo", "1f954"), ("ٹماٹر", "Tamatar", "1f345"), ("گاجر", "Gajar", "1f955"), ("پیاز", "Pyaz", "1f9c5"),
    ("کھیرا", "Kheera", "1f952"), ("بینگن", "Baingan", "1f346"), ("مکئی", "Makai", "1f33d"),
    ("مرچ", "Mirch", "1f336"), ("لہسن", "Lehsan", "1f9c4"),
]
# Round 3 (Dec 2026): new words for the 8+ minute videos (simple, everyday Urdu; emoji shows the real thing)
JISM = [  # body parts
    ("آنکھ", "Aankh", "1f441"), ("ناک", "Naak", "1f443"), ("کان", "Kaan", "1f442"), ("منہ", "Munh", "1f444"),
    ("دانت", "Daant", "1f9b7"), ("زبان", "Zaban", "1f445"), ("ہاتھ", "Haath", "270b"), ("انگلی", "Ungli", "261d"),
    ("بازو", "Baazu", "1f4aa"), ("ٹانگ", "Taang", "1f9b5"), ("پاؤں", "Paon", "1f9b6"), ("دماغ", "Dimagh", "1f9e0"),
    ("دل", "Dil", "1fac0"), ("ہڈی", "Haddi", "1f9b4"),
]
SAWARI = [  # vehicles
    ("گاڑی", "Gaari", "1f697"), ("بس", "Bus", "1f68c"), ("ریل گاڑی", "Rail Gaari", "1f686"),
    ("ہوائی جہاز", "Hawai Jahaz", "2708"), ("کشتی", "Kashti", "26f5"), ("سائیکل", "Cycle", "1f6b2"),
    ("موٹر سائیکل", "Motor Cycle", "1f3cd"), ("رکشہ", "Rickshaw", "1f6fa"), ("ٹرک", "Truck", "1f69a"),
    ("ہیلی کاپٹر", "Helicopter", "1f681"), ("ٹریکٹر", "Tractor", "1f69c"), ("ایمبولینس", "Ambulance", "1f691"),
]
JANWAR2 = [  # more animals and birds (none of them is in JANWAR)
    ("چڑیا", "Chiriya", "1f426"), ("کبوتر", "Kabootar", "1f54a"), ("مور", "Mor", "1f99a"), ("الو", "Ullu", "1f989"),
    ("عقاب", "Uqaab", "1f985"), ("ہنس", "Hans", "1f9a2"), ("پینگوئن", "Penguin", "1f427"), ("ریچھ", "Reechh", "1f43b"),
    ("لومڑی", "Lomri", "1f98a"), ("بھیڑیا", "Bheriya", "1f43a"), ("ہرن", "Hiran", "1f98c"), ("زیبرا", "Zebra", "1f993"),
    ("گینڈا", "Gainda", "1f98f"), ("پانڈا", "Panda", "1f43c"), ("کینگرو", "Kangaroo", "1f998"),
    ("مینڈک", "Maindak", "1f438"), ("سانپ", "Saanp", "1f40d"), ("کچھوا", "Kachhua", "1f422"),
    ("مگرمچھ", "Magarmachh", "1f40a"), ("تتلی", "Titli", "1f98b"), ("شہد کی مکھی", "Shehad ki Makhi", "1f41d"),
    ("چیونٹی", "Chyunti", "1f41c"),
]
# Round 4 (Dec 2026): more words for two more 8+ minute videos (singular words so "yeh ... hai" is correct)
GINTI2 = [(11, "گیارہ", "Gyarah", "۱۱"), (12, "بارہ", "Barah", "۱۲"), (13, "تیرہ", "Terah", "۱۳"),
          (14, "چودہ", "Chaudah", "۱۴"), (15, "پندرہ", "Pandrah", "۱۵"), (16, "سولہ", "Solah", "۱۶"),
          (17, "سترہ", "Satrah", "۱۷"), (18, "اٹھارہ", "Atharah", "۱۸"), (19, "انیس", "Unnees", "۱۹"),
          (20, "بیس", "Bees", "۲۰")]
QUDRAT = [  # nature
    ("سورج", "Sooraj", "2600"), ("چاند", "Chand", "1f319"), ("ستارہ", "Sitara", "2b50"), ("بادل", "Badal", "2601"),
    ("بارش", "Barish", "1f327"), ("برف", "Barf", "2744"), ("درخت", "Darakht", "1f333"), ("پھول", "Phool", "1f33a"),
    ("پہاڑ", "Pahar", "26f0"), ("سمندر", "Samundar", "1f30a"), ("آگ", "Aag", "1f525"), ("بجلی", "Bijli", "26a1"),
]
GHAR = [  # things at home
    ("کرسی", "Kursi", "1fa91"), ("بستر", "Bistar", "1f6cf"), ("دروازہ", "Darwaza", "1f6aa"), ("کھڑکی", "Khirki", "1fa9f"),
    ("گھڑی", "Ghari", "23f0"), ("چابی", "Chabi", "1f511"), ("کتاب", "Kitab", "1f4d5"), ("قلم", "Qalam", "1f58a"),
    ("بلب", "Bulb", "1f4a1"), ("ٹی وی", "TV", "1f4fa"), ("چھتری", "Chhatri", "2602"), ("جھاڑو", "Jharu", "1f9f9"),
]
KHILONE = [  # toys and games
    ("فٹ بال", "Football", "26bd"), ("کرکٹ", "Cricket", "1f3cf"), ("پتنگ", "Patang", "1fa81"), ("غبارہ", "Ghubara", "1f388"),
    ("ٹیڈی بیئر", "Teddy Bear", "1f9f8"), ("ڈھول", "Dhol", "1f941"), ("پزل", "Puzzle", "1f9e9"), ("یو یو", "Yo-yo", "1fa80"),
    ("اسکوٹر", "Scooter", "1f6f4"), ("باجا", "Baaja", "1f3ba"),
]
KHANA = [  # food and drink
    ("روٹی", "Roti", "1fad3"), ("ڈبل روٹی", "Double Roti", "1f35e"), ("دودھ", "Doodh", "1f95b"), ("انڈا", "Anda", "1f95a"),
    ("پانی", "Pani", "1f4a7"), ("شہد", "Shehad", "1f36f"), ("کیک", "Cake", "1f370"), ("آئس کریم", "Ice Cream", "1f366"),
    ("بسکٹ", "Biscuit", "1f36a"), ("چائے", "Chai", "2615"), ("ٹافی", "Toffee", "1f36c"), ("مکھن", "Makhan", "1f9c8"),
    ("پیزا", "Pizza", "1f355"),
]
KAPRE = [  # clothes
    ("قمیض", "Qameez", "1f455"), ("پتلون", "Patloon", "1f456"), ("فراک", "Frock", "1f457"), ("جوتا", "Joota", "1f45f"),
    ("ٹوپی", "Topi", "1f9e2"), ("جراب", "Jurab", "1f9e6"), ("دستانہ", "Dastana", "1f9e4"), ("مفلر", "Muffler", "1f9e3"),
]
SHAKAL = [("دائرہ", "Daira", "1f534"), ("چوکور", "Chaukor", "1f7e6"), ("تکون", "Tikon", "1f53a")]  # shapes
# Islami alfaaz for kids: (words as written in Urdu, roman, emoji, when we say them) - everyday adab, nothing disputed
ISLAMI = [
    ("بسم اللہ", "Bismillah", "1f37d", "ہر اچھا کام شروع کرتے وقت"),
    ("السلام علیکم", "Assalam-o-Alaikum", "1f44b", "کسی سے ملتے وقت"),
    ("وعلیکم السلام", "Wa Alaikum Assalam", "1f91d", "سلام کا جواب دیتے وقت"),
    ("الحمد للہ", "Alhamdulillah", "1f60a", "اللہ کا شکر ادا کرتے وقت"),
    ("سبحان اللہ", "SubhanAllah", "1f308", "اللہ کی بنائی ہوئی خوبصورت چیز دیکھ کر"),
    ("ماشاء اللہ", "MashaAllah", "1f31f", "کسی کی اچھی چیز دیکھ کر"),
    ("ان شاء اللہ", "InshaAllah", "1f4c5", "آنے والے کسی کام کا ارادہ کرتے وقت"),
    ("جزاک اللہ", "JazakAllah", "1f381", "کسی کا شکریہ ادا کرتے وقت"),
    ("استغفر اللہ", "Astaghfirullah", "1f932", "غلطی ہو جائے تو اللہ سے معافی مانگتے وقت"),
    ("اللہ اکبر", "Allahu Akbar", "1f54c", "اذان اور نماز میں"),
]
# Round 5 (Dec 2026): three more 8+ minute videos. Every word and every picture is new (none of them is
# in a list above), singular so "yeh ... hai" is correct.
KEERE = [  # sea animals and small creatures
    ("کیکڑا", "Kekra", "1f980"), ("جھینگا", "Jhinga", "1f990"), ("آکٹوپس", "Octopus", "1f419"),
    ("شارک", "Shark", "1f988"), ("ڈولفن", "Dolphin", "1f42c"), ("گھونگا", "Ghonga", "1f40c"),
    ("مکڑی", "Makri", "1f577"), ("مچھر", "Machhar", "1f99f"), ("کیڑا", "Keera", "1f41b"),
    ("بچھو", "Bichhu", "1f982"), ("کینچوا", "Kenchua", "1fab1"), ("مکھی", "Makhi", "1fab0"),
    ("ٹڈا", "Tidda", "1f997"),
]
MAWESHI = [  # more animals
    ("گدھا", "Gadha", "1facf"), ("بھینس", "Bhains", "1f403"), ("بھیڑ", "Bher", "1f411"), ("مرغا", "Murgha", "1f413"),
    ("چوزہ", "Chooza", "1f425"), ("چوہا", "Chooha", "1f401"), ("گلہری", "Gilehri", "1f43f"),
    ("چمگادڑ", "Chamgadar", "1f987"), ("گوریلا", "Gorilla", "1f98d"),
]
PHAL2 = [  # more fruit and vegetables
    ("چیری", "Cherry", "1f352"), ("ناریل", "Nariyal", "1f965"), ("کیوی", "Kiwi", "1f95d"),
    ("خربوزہ", "Kharbooza", "1f348"), ("زیتون", "Zaitoon", "1fad2"), ("شملہ مرچ", "Shimla Mirch", "1fad1"),
    ("بروکلی", "Broccoli", "1f966"), ("مونگ پھلی", "Moong Phali", "1f95c"), ("ادرک", "Adrak", "1fada"),
    ("مٹر", "Matar", "1fadb"), ("شکر قندی", "Shakar Qandi", "1f360"), ("ساگ", "Saag", "1f96c"),
]
AUZAAR = [  # tools and everyday things at home
    ("ہتھوڑا", "Hathora", "1f528"), ("آری", "Aari", "1fa9a"), ("پیچ کس", "Pech Kas", "1fa9b"),
    ("سیڑھی", "Seerhi", "1fa9c"), ("بالٹی", "Balti", "1faa3"), ("کلہاڑی", "Kulhari", "1fa93"),
    ("تالا", "Tala", "1f512"), ("چمچ", "Chamach", "1f944"), ("پیالی", "Piyali", "1f375"),
    ("ہانڈی", "Handi", "1f372"), ("کیتلی", "Ketli", "1fad6"), ("موم بتی", "Mom Batti", "1f56f"),
    ("آئینہ", "Aaina", "1fa9e"), ("ٹوتھ برش", "Tooth Brush", "1faa5"), ("ٹوکری", "Tokri", "1f9fa"),
    ("رسی", "Rassi", "1faa2"), ("چراغ", "Chiragh", "1fa94"), ("ٹارچ", "Torch", "1f526"),
    ("سوئی", "Sui", "1faa1"), ("دھاگا", "Dhaga", "1f9f5"), ("سوٹ کیس", "Suitcase", "1f9f3"),
]
KHANA2 = [  # more food and drink
    ("برگر", "Burger", "1f354"), ("پاپ کارن", "Popcorn", "1f37f"), ("چاکلیٹ", "Chocolate", "1f36b"),
    ("لالی پاپ", "Lollipop", "1f36d"), ("ڈونٹ", "Donut", "1f369"), ("سینڈوچ", "Sandwich", "1f96a"),
    ("پنیر", "Paneer", "1f9c0"), ("آملیٹ", "Omelette", "1f373"), ("جوس", "Juice", "1f9c3"),
    ("کپ کیک", "Cupcake", "1f9c1"), ("نمک", "Namak", "1f9c2"), ("شوارما", "Shawarma", "1f959"),
    ("گوشت", "Gosht", "1f356"),
]
SCHOOL = [  # school things
    ("بستہ", "Basta", "1f392"), ("پنسل", "Pencil", "270f"), ("قینچی", "Qainchi", "2702"), ("فٹا", "Futta", "1f4cf"),
    ("کاپی", "Copy", "1f4d3"), ("پینٹ برش", "Paint Brush", "1f58c"), ("کریون", "Crayon", "1f58d"),
    ("گھنٹی", "Ghanti", "1f514"), ("لفافہ", "Lifafa", "2709"), ("مقناطیس", "Maqnatees", "1f9f2"),
]
MASHEEN = [  # machines
    ("بیٹری", "Battery", "1f50b"), ("موبائل", "Mobile", "1f4f1"), ("کیمرا", "Camera", "1f4f7"),
    ("ریڈیو", "Radio", "1f4fb"), ("کمپیوٹر", "Computer", "1f4bb"), ("ٹیلی فون", "Telephone", "260e"),
]
SAAZ = [  # musical instruments
    ("گٹار", "Guitar", "1f3b8"), ("پیانو", "Piano", "1f3b9"), ("وائلن", "Violin", "1f3bb"), ("بانسری", "Bansuri", "1fa88"),
]
KHEL = [  # sports and play
    ("ٹینس بال", "Tennis Ball", "1f3be"), ("باسکٹ بال", "Basketball", "1f3c0"), ("والی بال", "Volleyball", "1f3d0"),
    ("ہاکی", "Hockey", "1f3d1"), ("بیڈمنٹن", "Badminton", "1f3f8"), ("تیر کمان", "Teer Kamaan", "1f3f9"),
    ("ٹرافی", "Trophy", "1f3c6"), ("تمغہ", "Tamgha", "1f947"), ("اسکیٹ بورڈ", "Skateboard", "1f6f9"),
    ("پانسہ", "Pansa", "1f3b2"), ("پھسلن", "Phislan", "1f6dd"), ("ویڈیو گیم", "Video Game", "1f3ae"),
    ("روبوٹ", "Robot", "1f916"), ("راکٹ", "Rocket", "1f680"),
]
ITEMS = {"harf": LETTERS, "ginti": GINTI, "rang": RANG, "janwar": JANWAR, "phal": PHAL, "sabzi": SABZI,
         "jism": JISM, "sawari": SAWARI, "janwar2": JANWAR2, "ginti2": GINTI2, "qudrat": QUDRAT, "ghar": GHAR,
         "khilone": KHILONE, "khana": KHANA, "kapre": KAPRE, "shakal": SHAKAL, "islami": ISLAMI,
         "keere": KEERE, "maweshi": MAWESHI, "phal2": PHAL2, "auzaar": AUZAAR, "khana2": KHANA2,
         "school": SCHOOL, "masheen": MASHEEN, "saaz": SAAZ, "khel": KHEL}
# what each Short teaches, in turn (letters most often)
SCHEDULE = ["harf", "janwar", "harf", "phal", "islami", "ginti", "harf", "rang", "harf", "sabzi"]
INFO = {  # banner on screen, intro lines, intro voice, title words
    "harf": ("URDU QAIDA", ["URDU", "QAIDA!"], "السلام علیکم بچو! آئیے اردو کے حروف سیکھتے ہیں!", "Urdu Qaida"),
    "ginti": ("URDU GINTI", ["URDU", "GINTI!"], "السلام علیکم بچو! آئیے اردو میں گنتی سیکھتے ہیں!", "Urdu Ginti"),
    "rang": ("RANG", ["RANG", "SEEKHEIN!"], "السلام علیکم بچو! آئیے رنگوں کے نام سیکھتے ہیں!", "Rangon ke Naam"),
    "janwar": ("JANWAR", ["JANWARON", "KE NAAM!"], "السلام علیکم بچو! آئیے جانوروں کے نام سیکھتے ہیں!", "Janwaron ke Naam"),
    "phal": ("PHAL", ["PHALON", "KE NAAM!"], "السلام علیکم بچو! آئیے پھلوں کے نام سیکھتے ہیں!", "Phalon ke Naam"),
    "sabzi": ("SABZIYAN", ["SABZIYON", "KE NAAM!"], "السلام علیکم بچو! آئیے سبزیوں کے نام سیکھتے ہیں!", "Sabziyon ke Naam"),
    "jism": ("JISM", ["JISM KE", "HISSE!"], "السلام علیکم بچو! آئیے جسم کے حصوں کے نام سیکھتے ہیں!", "Jism ke Hisse"),
    "sawari": ("SAWARIYAN", ["SAWARIYON", "KE NAAM!"], "السلام علیکم بچو! آئیے سواریوں کے نام سیکھتے ہیں!", "Sawariyon ke Naam"),
    "janwar2": ("JANWAR", ["JANWAR", "AUR PARINDE!"], "السلام علیکم بچو! آئیے جانوروں اور پرندوں کے نام سیکھتے ہیں!", "Janwar aur Parinde"),
    "ginti2": ("URDU GINTI", ["URDU", "GINTI!"], "السلام علیکم بچو! آئیے گیارہ سے بیس تک گنتی سیکھتے ہیں!", "Urdu Ginti 11-20"),
    "qudrat": ("QUDRAT", ["QUDRAT KI", "CHEEZEIN!"], "السلام علیکم بچو! آئیے قدرت کی چیزوں کے نام سیکھتے ہیں!", "Qudrat ki Cheezein"),
    "ghar": ("GHAR", ["GHAR KI", "CHEEZEIN!"], "السلام علیکم بچو! آئیے گھر کی چیزوں کے نام سیکھتے ہیں!", "Ghar ki Cheezein"),
    "khilone": ("KHILONE", ["KHILONON", "KE NAAM!"], "السلام علیکم بچو! آئیے کھلونوں کے نام سیکھتے ہیں!", "Khilonon ke Naam"),
    "khana": ("KHANA", ["KHANE KI", "CHEEZEIN!"], "السلام علیکم بچو! آئیے کھانے پینے کی چیزوں کے نام سیکھتے ہیں!", "Khane ki Cheezein"),
    "kapre": ("KAPRE", ["KAPRON", "KE NAAM!"], "السلام علیکم بچو! آئیے کپڑوں کے نام سیکھتے ہیں!", "Kapron ke Naam"),
    "shakal": ("SHAKLEIN", ["SHAKLON", "KE NAAM!"], "السلام علیکم بچو! آئیے شکلوں کے نام سیکھتے ہیں!", "Shaklon ke Naam"),
    "islami": ("ISLAMI ALFAAZ", ["ISLAMI", "ALFAAZ!"], "السلام علیکم بچو! آئیے اچھے اسلامی الفاظ سیکھتے ہیں!",
               "Islami Alfaaz"),
    "keere": ("KEERE MAKORE", ["SAMANDARI JANWAR", "AUR KEERE!"], "السلام علیکم بچو! آئیے سمندری جانوروں اور کیڑوں کے نام سیکھتے ہیں!", "Samandari Janwar aur Keere"),
    "maweshi": ("JANWAR", ["AUR", "JANWAR!"], "السلام علیکم بچو! آئیے کچھ اور جانوروں کے نام سیکھتے ہیں!", "Aur Janwar"),
    "phal2": ("PHAL • SABZI", ["PHAL AUR", "SABZIYAN!"], "السلام علیکم بچو! آئیے کچھ اور پھلوں اور سبزیوں کے نام سیکھتے ہیں!", "Phal aur Sabziyan"),
    "auzaar": ("GHAR KI CHEEZEIN", ["AUZAAR AUR", "BARTAN!"], "السلام علیکم بچو! آئیے اوزاروں اور گھر کی چیزوں کے نام سیکھتے ہیں!", "Auzaar aur Ghar ki Cheezein"),
    "khana2": ("KHANA", ["MAZEDAR", "KHANE!"], "السلام علیکم بچو! آئیے مزیدار کھانوں کے نام سیکھتے ہیں!", "Mazedar Khane"),
    "school": ("SCHOOL", ["SCHOOL KI", "CHEEZEIN!"], "السلام علیکم بچو! آئیے اسکول کی چیزوں کے نام سیکھتے ہیں!", "School ki Cheezein"),
    "masheen": ("MASHEENEIN", ["MASHEENON", "KE NAAM!"], "السلام علیکم بچو! آئیے مشینوں کے نام سیکھتے ہیں!", "Masheenon ke Naam"),
    "saaz": ("SAAZ", ["SAAZON", "KE NAAM!"], "السلام علیکم بچو! آئیے سازوں کے نام سیکھتے ہیں!", "Saazon ke Naam"),
    "khel": ("KHEL", ["KHEL", "KOOD!"], "السلام علیکم بچو! آئیے کھیلوں کی چیزوں کے نام سیکھتے ہیں!", "Khel ki Cheezein"),
}
OUTRO = (["SUBSCRIBE", "& SHARE!"], "امی ابو، اگر آپ کے بچے نے آج کچھ نیا سیکھا، تو یہ ویڈیو دوسرے بچوں کے امی ابو کو بھی بھیجیں، اور چینل سبسکرائب کریں۔ اللہ حافظ!",
         "SUBSCRIBE  •  SHARE")

PALETTES = [  # bright, kid friendly: top, bottom, accent
    ((255, 183, 77), (255, 112, 67), (255, 255, 255)),
    ((129, 212, 250), (41, 121, 255), (255, 235, 59)),
    ((174, 213, 129), (56, 142, 60), (255, 235, 59)),
    ((206, 147, 216), (123, 31, 162), (255, 235, 59)),
]
COLORS = [(239, 68, 68), (249, 115, 22), (34, 197, 94), (59, 130, 246), (168, 85, 247), (236, 72, 153)]
M = None
_queue = []  # item indexes for the video being made, in order


def make(main_module):
    global M
    M = main_module
    kids.M = main_module
    deen.M = main_module
    kids.STYLE.update(voice=VOICE, palettes=PALETTES, play="SHURU KAREIN!", round_lines=True, outro=OUTRO,
                      footer="\n\nRoz naye Urdu seekhne wale videos bachon ke liye.\n"
                             "Channel subscribe karein aur doston ke saath share karein! 🔔\n\n"
                             "#urduqaida #urdualphabet #kidslearning #urdu #shorts")
    kids.ROUND_SECONDS = 11.0
    return pick


def _start(history, kind):
    """Where to continue: count every item of this kind ever shown (so the order loops correctly)."""
    prefixes = (kind + ":",) + (("qaida:",) if kind == "harf" else ())  # "qaida:" = letters, first week
    n = sum(1 for h in history for k in [h.get("key", "")] + h.get("keys", []) if k.startswith(prefixes))
    return n % len(ITEMS[kind])


def _circle(layer, col):
    R = M.S(560)
    circ = Image.new("RGBA", (2 * R + M.S(60), 2 * R + M.S(60)), (0, 0, 0, 0))
    ImageDraw.Draw(circ).ellipse([M.S(30), M.S(30), 2 * R + M.S(30), 2 * R + M.S(30)], fill=(255, 255, 255),
                                 outline=col, width=M.S(40))
    circ.paste(layer, ((circ.width - layer.width) // 2, (circ.height - layer.height) // 2), layer)
    return circ


def _render(workdir, final, banner, top, art, word_ur, roman, lines, seed):
    """Shared layout: banner, big top picture, second picture, Urdu word card, Roman word; Urdu voice."""
    pal = kids.FORCE_PAL or random.choice(PALETTES)
    sc = kids.Scene(workdir, pal)
    title = kids.text_banner(banner, M.S(140), (255, 255, 255), (30, 30, 60))
    w_ur = deen.arabic_block(word_ur, M.S(1700), M.S(380), M.S(260), (255, 255, 255))
    w_card, pad = M.rounded_card(w_ur.width + M.S(160), w_ur.height + M.S(80), M.S(60), (30, 30, 60, 200))
    w_card.paste(w_ur, (pad + M.S(80), pad + M.S(40)), w_ur)
    w_ro = kids.big_text(roman, M.S(130), color=(255, 255, 255), stroke=M.S(10))
    t = 0.5
    starts = []
    for k, line in enumerate(lines):  # (text, gap after)
        starts.append(t)
        d = sc.say(line, t, f"v{k}", 3.4, vol=2.0) or 1.5
        sc.fx_at("pop", t)
        t += d + 0.8
    show = starts[1] if len(starts) > 1 else 1.5
    end = min(t, M.D - 1.0)
    sc.fx_at("yay", end - 0.5, 0.5)
    conf = kids.Confetti(M.W / 2, M.S(1350), end - 0.5, n=100, seed=seed)

    def draw(tt):
        f, d = sc.base_frame(tt)
        sc.paste(f, title, M.W / 2, M.S(-200) + M.S(620) * M.ease_out_back(tt / 0.5))
        pulse = 1 + 0.04 * math.sin(tt * 6) if tt > 1 else 1
        sc.paste(f, top, M.W / 2, M.S(1350), M.ease_out_back((tt - 0.35) / 0.45) * pulse)
        if tt >= show and art is not None:
            sc.paste(f, art, M.W / 2, M.S(2450), M.ease_out_back((tt - show) / 0.4) * (1 + 0.03 * math.sin(tt * 5)),
                     angle=math.sin(tt * 4) * 4)
        if tt >= show:
            sc.paste(f, w_card, M.W / 2, M.S(3180), M.ease_out_back((tt - show - 0.2) / 0.35))
            sc.paste(f, w_ro, M.W / 2, M.S(3530), alpha=M.ease_out((tt - show - 0.5) / 0.4))
        conf.draw(ImageDraw.Draw(f), tt)
        return f

    sc.encode(draw, final)


def _long_round():
    return M.D >= 13  # long videos give each item more time: say it once more


def harf(workdir, final, used):
    i = _queue.pop(0)
    letter, name, word, roman, code, en = LETTERS[i]
    col = random.choice(COLORS)
    top = _circle(deen.arabic_block(letter, M.S(900), M.S(820), M.S(620), col), col)
    art = kids.shadowed(kids.emoji(code, M.S(950), workdir), blur=M.S(20), offset=M.S(20))
    lines = [name, f"{name} سے {word}", f"{word}!"] + ([f"{name} سے {word}"] if _long_round() else [])
    _render(workdir, final, "URDU QAIDA", top, art, word, roman, lines, i + 7)
    return {"format": "harf", "key": f"harf:{i}", "line": f"{letter} سے {word} ({roman} - {en})", "title": "",
            "description": "Urdu Qaida for kids 📖 Urdu haroof-e-tahaji tasveeron ke saath!", "tags": TAGS}


def ginti(workdir, final, used, table=None, kind="ginti"):
    i = _queue.pop(0)
    n, word, roman, numeral = (table or GINTI)[i]
    col = random.choice(COLORS)
    top = _circle(kids.big_text(str(n), M.S(620), color=col, stroke=M.S(14)), col)  # 1, 2, 3 as taught in schools
    size = M.S(420 if n <= 3 else 330 if n <= 6 else 260 if n <= 10 else 190)
    per_row = 3 if n <= 6 else 5
    em = kids.emoji("1f34e", size, workdir)
    rows = (n + per_row - 1) // per_row
    art = Image.new("RGBA", (per_row * (size + M.S(20)), rows * (size + M.S(20))), (0, 0, 0, 0))
    for k in range(n):
        r, c = divmod(k, per_row)
        in_row = min(per_row, n - r * per_row)
        x0 = (art.width - in_row * (size + M.S(20))) // 2
        art.paste(em, (x0 + c * (size + M.S(20)), r * (size + M.S(20))), em)
    lines = [word, f"گنیں: {word}", f"{word}!"] + ([word] if _long_round() else [])
    _render(workdir, final, "URDU GINTI", top, art, word, f"{n} - {roman}", lines, n + 31)
    return {"format": kind, "key": f"{kind}:{i}", "line": f"{n} {word} ({roman})", "title": "",
            "description": "Urdu ginti bachon ke liye 🔢", "tags": TAGS}


def rang(workdir, final, used):
    i = _queue.pop(0)
    word, roman, rgb, code = RANG[i]
    blob = Image.new("RGBA", (M.S(900), M.S(900)), (0, 0, 0, 0))
    ImageDraw.Draw(blob).ellipse([0, 0, M.S(900), M.S(900)], fill=rgb + (255,),
                                 outline=(30, 30, 60), width=M.S(16))
    top = _circle(blob.resize((M.S(860), M.S(860))), rgb if rgb != (255, 255, 255) else (200, 200, 200))
    art = kids.shadowed(kids.emoji(code, M.S(800), workdir), blur=M.S(20), offset=M.S(20))
    lines = [f"یہ {word} رنگ ہے", f"{word}!"] + ([f"{word} رنگ"] if _long_round() else [])
    lines = [f"{word} رنگ"] + lines
    _render(workdir, final, "RANG", top, art, word, roman, lines, i + 51)
    return {"format": "rang", "key": f"rang:{i}", "line": f"{word} ({roman})", "title": "",
            "description": "Rangon ke naam Urdu mein 🌈", "tags": TAGS}


def _thing(kind, banner):
    def fn(workdir, final, used):
        i = _queue.pop(0)
        word, roman, code = ITEMS[kind][i]
        col = random.choice(COLORS)
        top = _circle(kids.emoji(code, M.S(820), workdir), col)
        lines = [word, f"یہ {word} ہے", f"{word}!"] + ([word] if _long_round() else [])
        _render(workdir, final, banner, top, None, word, roman, lines, i + 71)
        return {"format": kind, "key": f"{kind}:{i}", "line": f"{word} ({roman})", "title": "",
                "description": f"{INFO[kind][3]} Urdu mein 📖", "tags": TAGS}
    fn.__name__ = kind
    return fn


janwar, phal, sabzi = _thing("janwar", "JANWAR"), _thing("phal", "PHAL"), _thing("sabzi", "SABZIYAN")
jism, sawari, janwar2 = _thing("jism", "JISM"), _thing("sawari", "SAWARIYAN"), _thing("janwar2", "JANWAR")
qudrat, ghar, khilone = _thing("qudrat", "QUDRAT"), _thing("ghar", "GHAR"), _thing("khilone", "KHILONE")
khana, kapre, shakal = _thing("khana", "KHANA"), _thing("kapre", "KAPRE"), _thing("shakal", "SHAKLEIN")
keere, maweshi, phal2 = _thing("keere", "KEERE MAKORE"), _thing("maweshi", "JANWAR"), _thing("phal2", "PHAL • SABZI")
auzaar, khana2 = _thing("auzaar", "GHAR KI CHEEZEIN"), _thing("khana2", "KHANA")
school, masheen, saaz, khel = _thing("school", "SCHOOL"), _thing("masheen", "MASHEENEIN"), _thing("saaz", "SAAZ"), _thing("khel", "KHEL")


def islami(workdir, final, used):
    i = _queue.pop(0)
    word, roman, code, when = ISLAMI[i]
    col = random.choice(COLORS)
    top = _circle(kids.emoji(code, M.S(820), workdir), col)
    lines = [word, f"{when} ہم کہتے ہیں: {word}", f"{word}!"] + ([word] if _long_round() else [])
    _render(workdir, final, "ISLAMI ALFAAZ", top, None, word, roman, lines, i + 91)
    return {"format": "islami", "key": f"islami:{i}", "line": f"{word} ({roman}) - {when}", "title": "",
            "description": "Bachon ke liye Islami alfaaz aur unka sahi istemal 🕌", "tags": TAGS}


def ginti2(workdir, final, used):
    return ginti(workdir, final, used, table=GINTI2, kind="ginti2")
FN = {"harf": harf, "ginti": ginti, "rang": rang, "janwar": janwar, "phal": phal, "sabzi": sabzi,
      "jism": jism, "sawari": sawari, "janwar2": janwar2, "ginti2": ginti2, "qudrat": qudrat, "ghar": ghar,
      "khilone": khilone, "khana": khana, "kapre": kapre, "shakal": shakal, "islami": islami,
      "keere": keere, "maweshi": maweshi, "phal2": phal2, "auzaar": auzaar, "khana2": khana2,
      "school": school, "masheen": masheen, "saaz": saaz, "khel": khel}
TAGS = ["urdu qaida", "urdu qaida for kids", "alif bay pay", "urdu haroof e tahaji", "urdu for kids",
        "learn urdu for kids", "urdu alphabet", "kids urdu learning", "nursery urdu", "urdu ginti",
        "rangon ke naam", "janwaron ke naam", "phalon ke naam urdu"]


def _set_info(kind, rounds):
    banner, lines, voice, words = INFO[kind]
    kids.STYLE["long_info"] = {kind: (lines, voice, [words])}


def pick(workdir, final, history, force_format=None):
    global _queue
    import os
    pos = int(os.getenv("BANK_POS", "0"))  # bank: make the pos-th Short after the ones already uploaded
    n_shorts = sum(1 for h in history if str(h.get("format", "")).startswith("qaida") and "long" not in h.get("format", ""))
    before = [SCHEDULE[(n_shorts + j) % len(SCHEDULE)] for j in range(pos)]
    kind = force_format if force_format in FN else SCHEDULE[(n_shorts + pos) % len(SCHEDULE)]
    items = ITEMS[kind]
    start = (_start(history, kind) + 5 * before.count(kind)) % len(items)
    _queue = [(start + k) % len(items) for k in range(5)]
    _set_info(kind, 5)
    meta = kids.pick_long(workdir, final, [], FN[kind], rounds=5)
    idx = [int(k.split(":")[1]) for k in meta["keys"] if k.startswith(kind + ":")]
    words = INFO[kind][3]
    if kind == "harf":
        a, b = LETTERS[idx[0]], LETTERS[idx[-1]]
        title = random.choice([
            f"Urdu Qaida for Kids 📖 {a[3]} se {b[3]} | Urdu Haroof {idx[0] + 1}-{idx[-1] + 1}",
            f"Alif Bay Pay 📖 {a[1]} se {a[3]} | Bachon ka Urdu Qaida",
            f"Urdu Haroof-e-Tahaji 📖 {a[3]}, {LETTERS[idx[1]][3]}... | Urdu Qaida Nursery",
        ])
    else:
        names = ", ".join(ITEMS[kind][i][2 if kind == "ginti" else 1] for i in idx[:3])
        title = random.choice([f"{words} 📖 {names}... | Bachon ke Liye Urdu",
                               f"Bachon ke Liye {words} 📖 {names} | Kids Urdu Learning"])
    meta["title"] = (title + " #shorts")[:100]
    meta.update(made_for_kids=True, channel="qaida", lang="ur", format=f"qaida_{kind}")
    return meta


# ------------------------------------------------------------------ 8+ minute landscape videos
def make_long(main_module, workdir, final, history):
    """In turn: the whole Qaida (34 letters); janwar + phal + sabzi (34); ginti + rang + jism (34);
    janwar aur parinde + sawariyan (34); ... ; then the Round 5 mixes kp, ak, sk (34 each). Each about 8.4 minutes.
    New kinds only ever go at the END of the list, so videos already made or banked keep their place."""
    global _queue
    make(main_module)
    kids.ROUND_SECONDS = 14.5  # 34 x 14.5 s + intro + outro = about 8.4 minutes
    done = sum(1 for h in history if str(h.get("format", "")).startswith("qaida_long8"))
    rotation = ["harf", "mix", "gr", "js", "qg", "gk", "kp", "ak", "sk"]
    kind = rotation[done % len(rotation)]
    if kind == "harf":
        _queue = list(range(len(LETTERS)))
        _set_info("harf", len(LETTERS))
        fn, n = harf, len(LETTERS)
        title = "Urdu Qaida for Kids 📖 Alif se Yay tak Poora Qaida | Urdu Haroof-e-Tahaji | Alif Bay Pay"
        desc_top = "Poora Urdu Qaida ek video mein! Alif se Yay tak har harf, aasaan lafz aur tasveer ke saath."
    else:
        MIXES = {
            "mix": (["janwar", "phal", "sabzi"], ["JANWAR", "PHAL • SABZI"], "السلام علیکم بچو! آئیے جانوروں، پھلوں اور سبزیوں کے نام سیکھتے ہیں!",
                    "Janwar, Phal aur Sabziyon ke Naam Urdu Mein 📖 Bachon ke Liye | Kids Urdu Learning",
                    "Janwaron, phalon aur sabziyon ke naam Urdu mein, tasveeron aur saaf awaaz ke saath."),
            "gr": (["ginti", "rang", "jism"], ["GINTI • RANG", "JISM KE HISSE"], "السلام علیکم بچو! آئیے گنتی، رنگ اور جسم کے حصوں کے نام سیکھتے ہیں!",
                   "Urdu Ginti, Rang aur Jism ke Hisse 📖 Bachon ke Liye | Kids Urdu Learning",
                   "Urdu ginti 1 se 10, rangon ke naam aur jism ke hisson ke naam, tasveeron aur saaf awaaz ke saath."),
            "js": (["janwar2", "sawari"], ["JANWAR", "SAWARIYAN"], "السلام علیکم بچو! آئیے جانوروں، پرندوں اور سواریوں کے نام سیکھتے ہیں!",
                   "Janwar, Parinde aur Sawariyan Urdu Mein 📖 Bachon ke Liye | Kids Urdu Learning",
                   "Janwaron, parindon aur sawariyon ke naam Urdu mein, tasveeron aur saaf awaaz ke saath."),
            "qg": (["qudrat", "ghar", "khilone"], ["QUDRAT • GHAR", "KHILONE"],
                   "السلام علیکم بچو! آئیے قدرت کی چیزوں، گھر کی چیزوں اور کھلونوں کے نام سیکھتے ہیں!",
                   "Qudrat, Ghar ki Cheezein aur Khilone Urdu Mein 📖 Bachon ke Liye | Kids Urdu Learning",
                   "Sooraj, chand, ghar ki cheezon aur khilonon ke naam Urdu mein, tasveeron aur saaf awaaz ke saath."),
            "gk": (["ginti2", "khana", "kapre", "shakal"], ["GINTI 11-20", "KHANA • KAPRE"],
                   "السلام علیکم بچو! آئیے گیارہ سے بیس تک گنتی، کھانے کی چیزیں، کپڑے اور شکلیں سیکھتے ہیں!",
                   "Urdu Ginti 11 se 20, Khana, Kapre aur Shaklein 📖 Bachon ke Liye | Kids Urdu Learning",
                   "Urdu ginti 11 se 20, khane ki cheezon, kapron aur shaklon ke naam Urdu mein, tasveeron ke saath."),
            "kp": (["keere", "maweshi", "phal2"], ["JANWAR • KEERE", "PHAL • SABZI"],
                   "السلام علیکم بچو! آئیے سمندری جانوروں، کیڑوں، جانوروں، پھلوں اور سبزیوں کے نام سیکھتے ہیں!",
                   "Samandari Janwar, Keere, Janwar aur Phal Sabziyan Urdu Mein 📖 Bachon ke Liye | Kids Urdu Learning",
                   "Kekra, shark, makri jaise samandari janwar aur keere, gadha aur bhains jaise janwar, aur naye phal aur sabziyan Urdu mein, tasveeron aur saaf awaaz ke saath."),
            "ak": (["auzaar", "khana2"], ["AUZAAR • BARTAN", "MAZEDAR KHANE"],
                   "السلام علیکم بچو! آئیے اوزاروں، گھر کی چیزوں اور مزیدار کھانوں کے نام سیکھتے ہیں!",
                   "Auzaar, Ghar ki Cheezein aur Mazedar Khane Urdu Mein 📖 Bachon ke Liye | Kids Urdu Learning",
                   "Hathora, seerhi, chamach jaisi ghar ki cheezon aur burger, donut jaise khanon ke naam Urdu mein, tasveeron aur saaf awaaz ke saath."),
            "sk": (["school", "masheen", "saaz", "khel"], ["SCHOOL • SAAZ", "KHEL KOOD"],
                   "السلام علیکم بچو! آئیے اسکول کی چیزوں، مشینوں، سازوں اور کھیلوں کے نام سیکھتے ہیں!",
                   "School ki Cheezein, Masheenein, Saaz aur Khel Urdu Mein 📖 Bachon ke Liye | Kids Urdu Learning",
                   "Basta, pencil, computer, guitar aur hockey jaisi cheezon ke naam Urdu mein, tasveeron aur saaf awaaz ke saath."),
        }
        kinds, banner, voice, title, desc_top = MIXES[kind]
        order = [(k, i) for k in kinds for i in range(len(ITEMS[k]))]

        def mix(workdir_, final_, used):
            k, i = order.pop(0)
            _queue.insert(0, i)
            return FN[k](workdir_, final_, used)
        _queue = []
        kids.STYLE["long_info"] = {"mix": (banner, voice, ["mix"])}
        fn, n = mix, len(order)
    vertical = workdir / "vertical.mp4"
    meta = kids.pick_long(workdir, vertical, [], fn, rounds=n)
    kids.to_landscape(vertical, final)
    thumbnail(final.with_suffix(".jpg"), kind)
    lines = "\n".join(l for l in meta["description"].splitlines() if " (" in l and ")" in l)
    meta.update(
        format=f"qaida_long8_{kind}", long=True, made_for_kids=True, channel="qaida", lang="ur", keys=[],
        title=title[:100],
        description=(f"{desc_top} ({round(M.probe_duration(final) / 60)} minute)\n\n{lines}\n\n"
                     "Ammi Abbu, channel subscribe karein aur doston ke saath share karein! 🔔\n\n"
                     "#urduqaida #alifbaypay #urduforkids #kidslearning #urdu"),
    )
    return meta


def thumbnail(path, kind):
    """1280x720 for the long video. Urdu letters drawn one by one (isolated), so no shaping is needed."""
    from PIL import ImageFilter, ImageFont
    w, h = 1280, 720
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    top, bot = (129, 212, 250), (41, 121, 255)
    for y in range(h):
        k = y / h
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] * (1 - k) + bot[i] * k) for i in range(3)))
    img = img.convert("RGBA")
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, w - 10, h - 10], outline=(255, 235, 59), width=12)
    tmp = path.parent / "thumb_emoji"
    tmp.mkdir(exist_ok=True)
    codes = {"harf": ["1f4d6", "1f347", "1f431"], "mix": ["1f981", "1f34e", "1f955"],
             "gr": ["1f522", "1f308", "1f442"], "js": ["1f99a", "1f697", "2708"],
             "qg": ["2600", "1fa91", "1fa81"], "gk": ["1f522", "1f36a", "1f455"],
             "kp": ["1f980", "1f411", "1f965"], "ak": ["1f528", "1f354", "1fad6"], "sk": ["1f392", "1f3b8", "1f3c0"]}[kind]
    for k, code in enumerate(codes):
        try:
            em = kids.emoji(code, 230, tmp)
            img.alpha_composite(em, (w - 300, 60 + k * 210))
        except Exception as e:
            M.log("thumbnail emoji skipped:", e)
    if kind == "harf":
        try:  # letter tiles, right to left
            import os
            f = ImageFont.truetype(next(p for p in deen.AR_FONTS if p and os.path.exists(p)), 120)
            for k, L in enumerate(["ا", "ب", "پ", "ت"]):
                x = 640 - k * 170
                d.rounded_rectangle([x, 470, x + 150, 620], 30, fill=(255, 255, 255), outline=COLORS[k], width=10)
                d.text((x + 75, 535), L, font=f, fill=COLORS[k], anchor="mm")
        except Exception as e:
            M.log("thumbnail letters skipped:", e)
        lines = [("URDU QAIDA", 120, (255, 255, 255)), ("Alif se Yay", 80, (255, 235, 59))]
    else:
        words = {"mix": ("JANWAR", "PHAL • SABZI"), "gr": ("GINTI • RANG", "JISM KE HISSE"),
                 "js": ("JANWAR", "SAWARIYAN"), "qg": ("QUDRAT • GHAR", "KHILONE"),
                 "gk": ("GINTI 11-20", "KHANA • KAPRE"), "kp": ("JANWAR • KEERE", "PHAL • SABZI"),
                 "ak": ("AUZAAR • BARTAN", "MAZEDAR KHANE"), "sk": ("SCHOOL • SAAZ", "KHEL KOOD")}[kind]
        lines = [(words[0], 110, (255, 255, 255)), (words[1], 90, (255, 235, 59)), ("Urdu Mein", 70, (255, 255, 255))]
    y = 80
    for text, size, col in lines:
        fnt, wl, sz = M.fit_text(text, 820, 200, size, "Black")
        for word in wl:
            d.text((60, y), word, font=fnt, fill=col, stroke_width=max(4, sz // 12), stroke_fill=(30, 30, 60))
            y += int(sz * 1.1)
        y += 10
    img.convert("RGB").save(path, quality=92)
