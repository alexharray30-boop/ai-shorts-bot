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


FACTS += [
    ("Quaid-e-Azam ka mazaar (Mazar-e-Quaid) Karachi mein hai.", "قائداعظم کا مزار کراچی میں ہے۔", "1f3db"),
    ("Quaid-e-Azam ka inteqal 11 September 1948 ko hua.", "قائداعظم کا انتقال گیارہ ستمبر انیس سو اڑتالیس کو ہوا۔", "1f4c5"),
    ("Allama Iqbal ka mazaar Lahore mein Badshahi Masjid ke qareeb hai.",
     "علامہ اقبال کا مزار لاہور میں بادشاہی مسجد کے قریب ہے۔", "1f54c"),
    ("Liaquat Ali Khan Pakistan ke pehle Wazir-e-Azam thay.", "لیاقت علی خان پاکستان کے پہلے وزیراعظم تھے۔", "1f464"),
    ("Liaquat Ali Khan ko 'Quaid-e-Millat' kaha jata hai.", "لیاقت علی خان کو قائدِ ملت کہا جاتا ہے۔", "1f464"),
    ("Fatima Jinnah ko 'Madar-e-Millat' kaha jata hai.", "فاطمہ جناح کو مادرِ ملت کہا جاتا ہے۔", "1f464"),
    ("Qaumi tarane ki dhun Ahmed Ghulam Ali Chagla ne banayi.", "قومی ترانے کی دھن احمد غلام علی چھاگلہ نے بنائی۔", "1f3b5"),
    ("Pakistan ka qaumi parcham 11 August 1947 ko manzoor hua.", "پاکستان کا قومی پرچم گیارہ اگست انیس سو سینتالیس کو منظور ہوا۔", "1f1f5_1f1f0"),
    ("Pakistan ka pehla darul hukumat Karachi tha.", "پاکستان کا پہلا دارالحکومت کراچی تھا۔", "1f3d9"),
    ("Pakistan ka maujooda aaeen (dastoor) 1973 mein bana.", "پاکستان کا موجودہ آئین انیس سو تہتر میں بنا۔", "1f4dc"),
    ("23 March 1956 ko Pakistan Islami Jamhuriya bana.", "تئیس مارچ انیس سو چھپن کو پاکستان اسلامی جمہوریہ بنا۔", "1f4dc"),
    ("Pakistan ke chaar sobay hain: Punjab, Sindh, Khyber Pakhtunkhwa aur Balochistan.",
     "پاکستان کے چار صوبے ہیں، پنجاب، سندھ، خیبر پختونخوا اور بلوچستان۔", "1f5fa"),
    ("Punjab ka darul hukumat Lahore hai.", "پنجاب کا دارالحکومت لاہور ہے۔", "1f3f0"),
    ("Sindh ka darul hukumat Karachi hai.", "سندھ کا دارالحکومت کراچی ہے۔", "1f3d9"),
    ("Khyber Pakhtunkhwa ka darul hukumat Peshawar hai.", "خیبر پختونخوا کا دارالحکومت پشاور ہے۔", "1f3db"),
    ("Balochistan ka darul hukumat Quetta hai.", "بلوچستان کا دارالحکومت کوئٹہ ہے۔", "1f3d4"),
    ("Gilgit-Baltistan ka darul hukumat Gilgit hai.", "گلگت بلتستان کا دارالحکومت گلگت ہے۔", "26f0"),
    ("Lahore Pakistan ka doosra sab se bara shehar hai.", "لاہور پاکستان کا دوسرا سب سے بڑا شہر ہے۔", "1f3f0"),
    ("Faisalabad ko kapre ki sanat ki wajah se 'Pakistan ka Manchester' kaha jata hai.",
     "فیصل آباد کو کپڑے کی صنعت کی وجہ سے پاکستان کا مانچسٹر کہا جاتا ہے۔", "1f3ed"),
    ("Sialkot khel ka saman, khaas taur par football banane ke liye mashhoor hai.",
     "سیالکوٹ کھیلوں کا سامان، خاص طور پر فٹ بال بنانے کے لیے مشہور ہے۔", "26bd"),
    ("Multan ko 'Madinat-ul-Auliya' yani auliya ka shehar kaha jata hai.",
     "ملتان کو مدینۃ الاولیاء یعنی اولیاء کا شہر کہا جاتا ہے۔", "1f54c"),
    ("Swat ko 'Pakistan ka Switzerland' kaha jata hai.", "سوات کو پاکستان کا سوئٹزرلینڈ کہا جاتا ہے۔", "1f3d4"),
    ("Hunza Valley Gilgit-Baltistan mein hai.", "ہنزہ ویلی گلگت بلتستان میں ہے۔", "1f3d4"),
    ("Jheel Saif-ul-Malook Kaghan Valley mein Naran ke qareeb hai.",
     "جھیل سیف الملوک وادیٔ کاغان میں ناران کے قریب ہے۔", "1f30a"),
    ("Sindh mein Thar ka registan hai.", "سندھ میں تھر کا ریگستان ہے۔", "1f3dc"),
    ("Khunjerab Pass Pakistan aur China ki sarhad par hai.", "خنجراب پاس پاکستان اور چین کی سرحد پر ہے۔", "1f6e3"),
    ("Darya-e-Sindh Tibet se nikalta hai aur Bahira-e-Arab mein girta hai.",
     "دریائے سندھ تبت سے نکلتا ہے اور بحیرۂ عرب میں گرتا ہے۔", "1f30a"),
    ("Pakistan ke junoob mein Bahira-e-Arab hai.", "پاکستان کے جنوب میں بحیرۂ عرب ہے۔", "2693"),
    ("Mangla Dam Darya-e-Jhelum par bana hai.", "منگلا ڈیم دریائے جہلم پر بنا ہے۔", "1f30a"),
    ("Pakistan mein UNESCO ki 6 World Heritage Sites hain.", "پاکستان میں یونیسکو کے چھ عالمی ورثے ہیں۔", "1f3f0"),
    ("Taxila ke khandarat UNESCO World Heritage Site hain.", "ٹیکسلا کے کھنڈرات یونیسکو کا عالمی ورثہ ہیں۔", "1f3fa"),
    ("Takht-i-Bahi ke khandarat Mardan ke qareeb hain aur UNESCO World Heritage Site hain.",
     "تختِ بائی کے کھنڈرات مردان کے قریب ہیں اور یونیسکو کا عالمی ورثہ ہیں۔", "1f3fa"),
    ("Makli ka qabristan Thatta, Sindh mein hai aur UNESCO World Heritage Site hai.",
     "مکلی کا قبرستان ٹھٹھہ، سندھ میں ہے اور یونیسکو کا عالمی ورثہ ہے۔", "1f3fa"),
    ("Qila Rohtas Jhelum ke qareeb hai. Isay Sher Shah Suri ne banwaya.",
     "قلعہ روہتاس جہلم کے قریب ہے۔ اسے شیر شاہ سوری نے بنوایا۔", "1f3f0"),
    ("Lahore ka Shalimar Bagh Mughal badshah Shah Jahan ne banwaya.",
     "لاہور کا شالامار باغ مغل بادشاہ شاہ جہاں نے بنوایا۔", "1f333"),
    ("Hiran Minar Sheikhupura mein hai. Isay Mughal badshah Jahangir ne banwaya.",
     "ہرن مینار شیخوپورہ میں ہے۔ اسے مغل بادشاہ جہانگیر نے بنوایا۔", "1f5fc"),
    ("Sir Syed Ahmad Khan ne 1875 mein Aligarh mein MAO College qaim kiya.",
     "سر سید احمد خان نے اٹھارہ سو پچہتر میں علی گڑھ میں ایم اے او کالج قائم کیا۔", "1f3eb"),
    ("Dr Abdus Salam ne 1979 mein Physics ka Nobel Prize jeeta.",
     "ڈاکٹر عبدالسلام نے انیس سو اناسی میں فزکس کا نوبیل انعام جیتا۔", "1f52c"),
    ("Abdul Sattar Edhi ne Edhi Foundation qaim ki.", "عبدالستار ایدھی نے ایدھی فاؤنڈیشن قائم کی۔", "1f691"),
    ("Pakistan hockey team ne Olympics mein 3 gold medal jeete: 1960, 1968 aur 1984.",
     "پاکستان ہاکی ٹیم نے اولمپکس میں تین گولڈ میڈل جیتے، انیس سو ساٹھ، اڑسٹھ اور چوراسی میں۔", "1f947"),
    ("Arshad Nadeem ne Paris Olympics 2024 mein javelin throw ka gold medal jeeta.",
     "ارشد ندیم نے پیرس اولمپکس دو ہزار چوبیس میں جیولن تھرو کا گولڈ میڈل جیتا۔", "1f947"),
    ("Pakistan ne 2017 ki Champions Trophy jeeti. Kaptaan Sarfaraz Ahmed thay.",
     "پاکستان نے دو ہزار سترہ کی چیمپئنز ٹرافی جیتی۔ کپتان سرفراز احمد تھے۔", "1f3c6"),
    ("Jahangir Khan squash ke mashhoor khiladi hain. Woh lagatar 555 match jeete.",
     "جہانگیر خان اسکواش کے مشہور کھلاڑی ہیں۔ وہ لگاتار پانچ سو پچپن میچ جیتے۔", "1f3c6"),
    ("Jansher Khan ne squash ka World Open 8 baar jeeta.", "جان شیر خان نے اسکواش کا ورلڈ اوپن آٹھ بار جیتا۔", "1f3c6"),
    ("28 May ko Pakistan mein Youm-e-Takbeer manaya jata hai.", "اٹھائیس مئی کو پاکستان میں یومِ تکبیر منایا جاتا ہے۔", "1f4c5"),
    ("6 September ko Pakistan mein Youm-e-Difa manaya jata hai.", "چھ ستمبر کو پاکستان میں یومِ دفاع منایا جاتا ہے۔", "1f4c5"),
    ("Allama Iqbal ko Pakistan ka qaumi shair mana jata hai.", "علامہ اقبال کو پاکستان کا قومی شاعر مانا جاتا ہے۔", "1f4dc"),
    ("Pakistan ka qaumi tarana 'Pak sarzameen shad baad' se shuru hota hai.",
     "پاکستان کا قومی ترانہ پاک سرزمین شاد باد سے شروع ہوتا ہے۔", "1f3b5"),
]

# Round 2 (Dec 2026): more facts, same rule - only things every standard reference agrees on.
FACTS += [
    ("Punjab ka naam 'paanch daryaon' ki wajah se pada: Jhelum, Chenab, Ravi, Sutlej aur Beas.",
     "پنجاب کا نام پانچ دریاؤں کی وجہ سے پڑا، جہلم، چناب، راوی، ستلج اور بیاس۔", "1f30a"),
    ("Darya-e-Ravi Lahore ke qareeb behta hai.", "دریائے راوی لاہور کے قریب بہتا ہے۔", "1f30a"),
    ("Karachi ko 'Roshniyon ka Shehar' kaha jata hai.", "کراچی کو روشنیوں کا شہر کہا جاتا ہے۔", "1f3d9"),
    ("Peshawar ko 'Phoolon ka Shehar' kaha jata hai.", "پشاور کو پھولوں کا شہر کہا جاتا ہے۔", "1f33c"),
    ("Lahore ko 'Pakistan ka Dil' kaha jata hai.", "لاہور کو پاکستان کا دل کہا جاتا ہے۔", "1f3f0"),
    ("Quetta ko 'Pakistan ka Phalon ka Bagh' kaha jata hai.", "کوئٹہ کو پاکستان کا پھلوں کا باغ کہا جاتا ہے۔", "1f34e"),
    ("Islamabad Margalla ki pahariyon ke daaman mein basa hai.", "اسلام آباد مارگلہ کی پہاڑیوں کے دامن میں بسا ہے۔", "1f3d4"),
    ("Faisalabad ka purana naam Lyallpur tha.", "فیصل آباد کا پرانا نام لائل پور تھا۔", "1f3d9"),
    ("Sahiwal ka purana naam Montgomery tha.", "ساہیوال کا پرانا نام منٹگمری تھا۔", "1f3d9"),
    ("Faisal Masjid ka naam Saudi Arab ke badshah Shah Faisal ke naam par rakha gaya.",
     "فیصل مسجد کا نام سعودی عرب کے بادشاہ شاہ فیصل کے نام پر رکھا گیا۔", "1f54c"),
    ("Mazar-e-Quaid ka design mashhoor mamar Yahya Merchant ne banaya.",
     "مزارِ قائد کا ڈیزائن مشہور معمار یحییٰ مرچنٹ نے بنایا۔", "1f3db"),
    ("Minar-e-Pakistan 1968 mein mukammal hua.", "مینارِ پاکستان انیس سو اڑسٹھ میں مکمل ہوا۔", "1f5fc"),
    ("'Bang-e-Dra' Allama Iqbal ki Urdu shairi ki mashhoor kitab hai.",
     "بانگِ درا علامہ اقبال کی اردو شاعری کی مشہور کتاب ہے۔", "1f4d6"),
    ("Allama Iqbal ne 1930 ke Allahabad khutbe mein Musalmanon ki alag riyasat ka tasawwur pesh kiya.",
     "علامہ اقبال نے انیس سو تیس کے الہ آباد خطبے میں مسلمانوں کی الگ ریاست کا تصور پیش کیا۔", "1f4dc"),
    ("Lafz 'Pakistan' Chaudhry Rahmat Ali ne 1933 mein tajweez kiya.",
     "لفظ پاکستان چوہدری رحمت علی نے انیس سو تینتیس میں تجویز کیا۔", "1f4dd"),
    ("Pakistan ka pehla aaeen 1956 mein bana.", "پاکستان کا پہلا آئین انیس سو چھپن میں بنا۔", "1f4dc"),
    ("Pakistan ki pehli mardum shumari 1951 mein hui.", "پاکستان کی پہلی مردم شماری انیس سو اکاون میں ہوئی۔", "1f4dd"),
    ("Pakistan Television (PTV) ki nashriyat 1964 mein Lahore se shuru hui.",
     "پاکستان ٹیلی ویژن کی نشریات انیس سو چونسٹھ میں لاہور سے شروع ہوئیں۔", "1f4fa"),
    ("Gwadar 1958 mein Oman se Pakistan ka hissa bana.", "گوادر انیس سو اٹھاون میں عمان سے پاکستان کا حصہ بنا۔", "2693"),
    ("Kalash wadi Chitral mein hai.", "کیلاش وادی چترال میں ہے۔", "1f3d4"),
    ("Lowari Tunnel Chitral ko Dir se jorti hai.", "لواری ٹنل چترال کو دیر سے جوڑتی ہے۔", "1f6e3"),
    ("Hunza ki Attabad Jheel 2010 mein ek bari landslide se bani.",
     "ہنزہ کی عطا آباد جھیل دو ہزار دس میں ایک بڑی لینڈ سلائیڈ سے بنی۔", "1f30a"),
    ("Fairy Meadows Nanga Parbat ke qareeb ek khoobsurat maidan hai.",
     "فیری میڈوز نانگا پربت کے قریب ایک خوبصورت میدان ہے۔", "1f3d5"),
    ("Rakaposhi pahar Gilgit-Baltistan mein hai.", "راکاپوشی پہاڑ گلگت بلتستان میں ہے۔", "26f0"),
    ("Tirich Mir Hindu Kush ki sab se oonchi choti hai, yeh Chitral mein hai.",
     "ترچ میر ہندوکش کی سب سے اونچی چوٹی ہے، یہ چترال میں ہے۔", "1f3d4"),
    ("Baltoro Glacier Karakoram ke pahaaron mein hai.", "بلتورو گلیشیئر قراقرم کے پہاڑوں میں ہے۔", "1f3d4"),
    ("Tarbela Dam duniya ke sab se bare mitti se bane dams mein se ek hai.",
     "تربیلا ڈیم دنیا کے سب سے بڑے مٹی سے بنے ڈیموں میں سے ایک ہے۔", "1f30a"),
    ("Hingol Pakistan ka sab se bara National Park hai, yeh Balochistan mein hai.",
     "ہنگول پاکستان کا سب سے بڑا نیشنل پارک ہے، یہ بلوچستان میں ہے۔", "1f3de"),
    ("Kund Malir ka sahil Balochistan mein hai.", "کنڈ ملیر کا ساحل بلوچستان میں ہے۔", "1f3d6"),
    ("Cholistan ka registan Bahawalpur ke qareeb hai.", "چولستان کا ریگستان بہاولپور کے قریب ہے۔", "1f3dc"),
    ("Qila Derawar Cholistan ke registan mein hai.", "قلعہ دراوڑ چولستان کے ریگستان میں ہے۔", "1f3f0"),
    ("Noor Mahal Bahawalpur mein hai.", "نور محل بہاولپور میں ہے۔", "1f3f0"),
    ("Harappa ke khandarat Sahiwal zila mein hain, yeh Wadi-e-Sindh ki tehzeeb ka shehar tha.",
     "ہڑپہ کے کھنڈرات ضلع ساہیوال میں ہیں، یہ وادیٔ سندھ کی تہذیب کا شہر تھا۔", "1f3fa"),
    ("Mehrgarh Balochistan mein hai, yeh duniya ki qadeem tareen kashtkari wali bastiyon mein se ek hai.",
     "مہرگڑھ بلوچستان میں ہے، یہ دنیا کی قدیم ترین کاشتکاری والی بستیوں میں سے ایک ہے۔", "1f3fa"),
    ("Wagah Border Lahore ke qareeb hai, wahan roz parcham utarne ki taqreeb hoti hai.",
     "واہگہ بارڈر لاہور کے قریب ہے، وہاں روز پرچم اتارنے کی تقریب ہوتی ہے۔", "1f1f5_1f1f0"),
    ("Mashhoor Zamzama Top Lahore Museum ke saamne rakhi hai.",
     "مشہور زمزمہ توپ لاہور میوزیم کے سامنے رکھی ہے۔", "1f3db"),
]

# Round 3 (Dec 2026): 44 more well-established facts (history, sports, places, people) - nothing disputed.
FACTS += [
    ("Islamabad ka master plan Yunani mamar Constantinos Doxiadis ne banaya.",
     "اسلام آباد کا ماسٹر پلان یونانی ماہرِ تعمیرات کونسٹنٹینوس ڈوکسیاڈس نے بنایا۔", "1f3d7"),
    ("Pakistan ka qaumi naara 'Iman, Ittehad, Nazm' hai.", "پاکستان کا قومی نعرہ ایمان، اتحاد، نظم ہے۔", "1f1f5_1f1f0"),
    ("Pakistan ke qaumi nishan par chaar fasalein hain: kapas, gandum, chai aur patsan.",
     "پاکستان کے قومی نشان پر چار فصلیں ہیں، کپاس، گندم، چائے اور پٹسن۔", "1f33e"),
    ("Qaumi tarana pehli baar 13 August 1954 ko Radio Pakistan par nashar hua.",
     "قومی ترانہ پہلی بار تیرہ اگست انیس سو چون کو ریڈیو پاکستان پر نشر ہوا۔", "1f4fb"),
    ("Pakistan ne apna pehla Test match October 1952 mein Bharat ke khilaf khela.",
     "پاکستان نے اپنا پہلا ٹیسٹ میچ اکتوبر انیس سو باون میں بھارت کے خلاف کھیلا۔", "1f3cf"),
    ("Hanif Mohammad ne 1958 mein West Indies ke khilaf Test mein 337 run banaye.",
     "حنیف محمد نے انیس سو اٹھاون میں ویسٹ انڈیز کے خلاف ٹیسٹ میں تین سو سینتیس رنز بنائے۔", "1f3cf"),
    ("Wasim Akram ODI cricket mein 500 wicket lene wale pehle bowler thay.",
     "وسیم اکرم ون ڈے کرکٹ میں پانچ سو وکٹیں لینے والے پہلے باؤلر تھے۔", "1f3cf"),
    ("Shoaib Akhtar ko 'Rawalpindi Express' kaha jata hai.", "شعیب اختر کو راولپنڈی ایکسپریس کہا جاتا ہے۔", "26a1"),
    ("Pakistan ne Asia Cup 2000 aur 2012 mein jeeta.", "پاکستان نے ایشیا کپ دو ہزار اور دو ہزار بارہ میں جیتا۔", "1f3c6"),
    ("Malala Yousafzai ne 2014 mein Nobel Amn Inaam jeeta. Woh Nobel Inaam jeetne wali sab se kam umar shakhsiyat hain.",
     "ملالہ یوسفزئی نے دو ہزار چودہ میں نوبیل امن انعام جیتا۔ وہ نوبیل انعام جیتنے والی سب سے کم عمر شخصیت ہیں۔", "1f3c5"),
    ("Pakistan ka pehla satellite Badr-1 1990 mein khala mein bheja gaya.",
     "پاکستان کا پہلا سیٹلائٹ بدر ون انیس سو نوے میں خلا میں بھیجا گیا۔", "1f6f0"),
    ("SUPARCO Pakistan ka khalai tehqeeq ka idara hai.", "سپارکو پاکستان کا خلائی تحقیق کا ادارہ ہے۔", "1f680"),
    ("Pakistan ne 28 May 1998 ko Chagai, Balochistan mein atomi dhamake kiye.",
     "پاکستان نے اٹھائیس مئی انیس سو اٹھانوے کو چاغی، بلوچستان میں ایٹمی دھماکے کیے۔", "1f4a5"),
    ("Nishan-e-Haider Pakistan ka sab se bara fauji aizaz hai.", "نشانِ حیدر پاکستان کا سب سے بڑا فوجی اعزاز ہے۔", "1f396"),
    ("Captain Muhammad Sarwar Shaheed ko sab se pehle Nishan-e-Haider mila.",
     "کیپٹن محمد سرور شہید کو سب سے پہلے نشانِ حیدر ملا۔", "1f396"),
    ("Major Aziz Bhatti Shaheed ko 1965 ki jang mein Nishan-e-Haider mila.",
     "میجر عزیز بھٹی شہید کو انیس سو پینسٹھ کی جنگ میں نشانِ حیدر ملا۔", "1f396"),
    ("Pilot Officer Rashid Minhas Shaheed sab se kam umar mein Nishan-e-Haider pane wale hain.",
     "پائلٹ آفیسر راشد منہاس شہید سب سے کم عمر میں نشانِ حیدر پانے والے ہیں۔", "2708"),
    ("Sui gas ka bara zakheera 1952 mein Balochistan mein mila.", "سوئی گیس کا بڑا ذخیرہ انیس سو باون میں بلوچستان میں ملا۔", "1f525"),
    ("Thar ke registan mein koyle ke bohat bare zakhair hain.", "تھر کے ریگستان میں کوئلے کے بہت بڑے ذخائر ہیں۔", "1f3dc"),
    ("Sukkur Barrage Darya-e-Sindh par hai aur 1932 mein mukammal hua.",
     "سکھر بیراج دریائے سندھ پر ہے اور انیس سو بتیس میں مکمل ہوا۔", "1f30a"),
    ("Rani Kot Qila Sindh mein hai. Isay 'Sindh ki Deewar-e-Cheen' bhi kaha jata hai.",
     "رنی کوٹ قلعہ سندھ میں ہے۔ اسے سندھ کی دیوارِ چین بھی کہا جاتا ہے۔", "1f3f0"),
    ("Thatta ki Shah Jahan Masjid Mughal badshah Shah Jahan ne banwayi.",
     "ٹھٹھہ کی شاہ جہاں مسجد مغل بادشاہ شاہ جہاں نے بنوائی۔", "1f54c"),
    ("Wazir Khan Masjid Lahore ki mashhoor Mughal daur ki masjid hai.", "وزیر خان مسجد لاہور کی مشہور مغل دور کی مسجد ہے۔", "1f54c"),
    ("Lahore ke Shahi Qila mein mashhoor Sheesh Mahal hai.", "لاہور کے شاہی قلعے میں مشہور شیش محل ہے۔", "1f3f0"),
    ("Attock ka Qila Mughal badshah Akbar ne banwaya.", "اٹک کا قلعہ مغل بادشاہ اکبر نے بنوایا۔", "1f3f0"),
    ("Ziarat Residency Balochistan mein hai. Quaid-e-Azam ne zindagi ke aakhri dinon mein yahan qayam kiya.",
     "زیارت ریزیڈنسی بلوچستان میں ہے۔ قائداعظم نے زندگی کے آخری دنوں میں یہاں قیام کیا۔", "1f3e0"),
    ("Hazrat Data Ganj Bakhsh (Ali Hajveri) ka mazaar Lahore mein hai.", "حضرت داتا گنج بخش علی ہجویری کا مزار لاہور میں ہے۔", "1f54c"),
    ("Hazrat Lal Shahbaz Qalandar ka mazaar Sehwan Sharif, Sindh mein hai.",
     "حضرت لعل شہباز قلندر کا مزار سہون شریف، سندھ میں ہے۔", "1f54c"),
    ("Shah Abdul Latif Bhittai Sindhi zaban ke mashhoor sufi shair hain. Unki shairi 'Shah Jo Risalo' kehlati hai.",
     "شاہ عبداللطیف بھٹائی سندھی زبان کے مشہور صوفی شاعر ہیں۔ ان کی شاعری شاہ جو رسالو کہلاتی ہے۔", "1f4d6"),
    ("Baba Bulleh Shah ka mazaar Kasur mein hai.", "بابا بلھے شاہ کا مزار قصور میں ہے۔", "1f54c"),
    ("Baba Fareed Ganj Shakar ka mazaar Pakpattan mein hai.", "بابا فرید گنج شکر کا مزار پاکپتن میں ہے۔", "1f54c"),
    ("Faiz Ahmed Faiz Urdu ke mashhoor shair thay. Woh Sialkot zila mein paida huay.",
     "فیض احمد فیض اردو کے مشہور شاعر تھے۔ وہ سیالکوٹ ضلع میں پیدا ہوئے۔", "270d"),
    ("Nusrat Fateh Ali Khan duniya bhar mein mashhoor qawwal thay. Unka taluq Faisalabad se tha.",
     "نصرت فتح علی خان دنیا بھر میں مشہور قوال تھے۔ ان کا تعلق فیصل آباد سے تھا۔", "1f3a4"),
    ("Deosai duniya ke sab se oonche maidanon mein se ek hai. Yeh Gilgit-Baltistan mein hai.",
     "دیوسائی دنیا کے سب سے اونچے میدانوں میں سے ایک ہے۔ یہ گلگت بلتستان میں ہے۔", "1f3d4"),
    ("Neelum Valley Azad Kashmir mein hai.", "وادی نیلم آزاد کشمیر میں ہے۔", "1f3de"),
    ("Muzaffarabad Azad Kashmir ka darul hukumat hai.", "مظفرآباد آزاد کشمیر کا دارالحکومت ہے۔", "1f3d9"),
    ("Darya-e-Kabul Attock ke qareeb Darya-e-Sindh mein milta hai.", "دریائے کابل اٹک کے قریب دریائے سندھ میں ملتا ہے۔", "1f30a"),
    ("Dara-e-Khyber Pakistan ko Afghanistan se jorta hai.", "درہ خیبر پاکستان کو افغانستان سے جوڑتا ہے۔", "26f0"),
    ("Pakistan ke mashriq mein Bharat, maghrib mein Afghanistan aur Iran, aur shimal mein China hai.",
     "پاکستان کے مشرق میں بھارت، مغرب میں افغانستان اور ایران، اور شمال میں چین ہے۔", "1f5fa"),
    ("Punjab University 1882 mein Lahore mein qaim hui.", "پنجاب یونیورسٹی اٹھارہ سو بیاسی میں لاہور میں قائم ہوئی۔", "1f393"),
    ("Lahore Museum 1865 mein qaim hua.", "لاہور میوزیم اٹھارہ سو پینسٹھ میں قائم ہوا۔", "1f3db"),
    ("Karachi ki bandargah Pakistan ki sab se bari aur masroof bandargah hai.",
     "کراچی کی بندرگاہ پاکستان کی سب سے بڑی اور مصروف بندرگاہ ہے۔", "2693"),
    ("PIA (Pakistan International Airlines) Pakistan ki qaumi airline hai.",
     "پی آئی اے، یعنی پاکستان انٹرنیشنل ایئرلائنز، پاکستان کی قومی ایئرلائن ہے۔", "2708"),
    ("Minar-e-Pakistan Lahore ke Greater Iqbal Park mein hai.", "مینارِ پاکستان لاہور کے گریٹر اقبال پارک میں ہے۔", "1f3db"),
]

# Round 4 (Dec 2026): 40 more well-established facts - places, saints and poets, sport, nature. Nothing disputed.
FACTS += [
    ("Pakistan ki 8,000 meter se oonchi 5 chotiyan: K2, Nanga Parbat, Gasherbrum I, Broad Peak aur Gasherbrum II.",
     "پاکستان کی آٹھ ہزار میٹر سے اونچی پانچ چوٹیاں ہیں، کے ٹو، نانگا پربت، گاشربرم ون، براڈ پیک اور گاشربرم ٹو۔", "1f3d4"),
    ("Broad Peak ki oonchai 8,051 meter hai, yeh Karakoram mein hai.",
     "براڈ پیک کی اونچائی آٹھ ہزار اکیاون میٹر ہے، یہ قراقرم میں ہے۔", "1f3d4"),
    ("Biafo Glacier Karakoram mein hai, yeh duniya ke sab se lambe ghair-qutbi glaciers mein se ek hai.",
     "بیافو گلیشیئر قراقرم میں ہے، یہ دنیا کے سب سے لمبے غیر قطبی گلیشیئرز میں سے ایک ہے۔", "26f0"),
    ("Manchar Jheel Sindh mein hai, yeh Pakistan ki sab se bari meethe pani ki jheel hai.",
     "منچھر جھیل سندھ میں ہے، یہ پاکستان کی سب سے بڑی میٹھے پانی کی جھیل ہے۔", "1f30a"),
    ("Keenjhar Jheel Thatta ke qareeb hai, yeh Karachi ko pani deti hai.",
     "کینجھر جھیل ٹھٹھہ کے قریب ہے، یہ کراچی کو پانی دیتی ہے۔", "1f30a"),
    ("Hanna Jheel Quetta ke qareeb hai.", "ہنہ جھیل کوئٹہ کے قریب ہے۔", "1f30a"),
    ("Satpara Jheel Skardu ke qareeb hai.", "سدپارہ جھیل اسکردو کے قریب ہے۔", "1f30a"),
    ("Baltit Qila Hunza mein Karimabad ke paas hai.", "بلتت قلعہ ہنزہ میں کریم آباد کے پاس ہے۔", "1f3f0"),
    ("Altit Qila bhi Hunza mein hai.", "التت قلعہ بھی ہنزہ میں ہے۔", "1f3f0"),
    ("Mohatta Palace Karachi mein hai, ab yeh ek museum hai.", "موہٹہ پیلس کراچی میں ہے، اب یہ ایک میوزیم ہے۔", "1f3db"),
    ("Frere Hall Karachi ki mashhoor purani imarat hai.", "فریئر ہال کراچی کی مشہور پرانی عمارت ہے۔", "1f3db"),
    ("Chaukhandi ke qadeem maqbare Karachi ke qareeb hain.", "چوکنڈی کے قدیم مقبرے کراچی کے قریب ہیں۔", "1f3db"),
    ("Mahabat Khan Masjid Peshawar mein Mughal daur ki masjid hai.", "مہابت خان مسجد پشاور میں مغل دور کی مسجد ہے۔", "1f54c"),
    ("Bala Hisar Qila Peshawar mein hai.", "بالا حصار قلعہ پشاور میں ہے۔", "1f3f0"),
    ("Qissa Khwani Bazaar Peshawar ka purana aur mashhoor bazaar hai.", "قصہ خوانی بازار پشاور کا پرانا اور مشہور بازار ہے۔", "1f6cd"),
    ("Anarkali Bazaar Lahore ka purana aur mashhoor bazaar hai.", "انارکلی بازار لاہور کا پرانا اور مشہور بازار ہے۔", "1f6cd"),
    ("Hazrat Shah Rukn-e-Alam ka maqbara Multan mein hai.", "حضرت شاہ رکنِ عالم کا مقبرہ ملتان میں ہے۔", "1f54c"),
    ("Hazrat Bahauddin Zakariya ka mazaar Multan mein hai.", "حضرت بہاؤالدین زکریا کا مزار ملتان میں ہے۔", "1f54c"),
    ("Hazrat Sultan Bahu ka mazaar Jhang zila mein hai.", "حضرت سلطان باہو کا مزار جھنگ ضلع میں ہے۔", "1f54c"),
    ("Uch Sharif mein Bibi Jawindi ka mashhoor maqbara hai.", "اوچ شریف میں بی بی جیوندی کا مشہور مقبرہ ہے۔", "1f54c"),
    ("Waris Shah ne mashhoor Punjabi kissa 'Heer' likha.", "وارث شاہ نے مشہور پنجابی قصہ ہیر لکھا۔", "1f4d6"),
    ("Mian Muhammad Bakhsh ne mashhoor Punjabi kalaam 'Saif-ul-Malook' likha.",
     "میاں محمد بخش نے مشہور پنجابی کلام سیف الملوک لکھا۔", "1f4d6"),
    ("Khushal Khan Khattak Pashto zaban ke mashhoor shair thay.", "خوشحال خان خٹک پشتو زبان کے مشہور شاعر تھے۔", "270d"),
    ("Sachal Sarmast Sindh ke mashhoor sufi shair thay.", "سچل سرمست سندھ کے مشہور صوفی شاعر تھے۔", "270d"),
    ("Ahmed Faraz Urdu ke mashhoor shair thay, woh Kohat mein paida huay.",
     "احمد فراز اردو کے مشہور شاعر تھے، وہ کوہاٹ میں پیدا ہوئے۔", "270d"),
    ("Parveen Shakir Urdu ki mashhoor shaira thin.", "پروین شاکر اردو کی مشہور شاعرہ تھیں۔", "270d"),
    ("Saadat Hasan Manto Urdu ke mashhoor afsana nigar thay.", "سعادت حسن منٹو اردو کے مشہور افسانہ نگار تھے۔", "1f4d6"),
    ("Mehdi Hassan ko 'Shahenshah-e-Ghazal' kaha jata hai.", "مہدی حسن کو شہنشاہِ غزل کہا جاتا ہے۔", "1f3b5"),
    ("Noor Jehan ko 'Malika-e-Tarannum' kaha jata hai.", "نور جہاں کو ملکۂ ترنم کہا جاتا ہے۔", "1f3a4"),
    ("Abida Parveen sufi kalaam gaane ke liye duniya bhar mein mashhoor hain.",
     "عابدہ پروین صوفی کلام گانے کے لیے دنیا بھر میں مشہور ہیں۔", "1f3a4"),
    ("Javed Miandad ne 1986 mein Sharjah mein aakhri gend par chhakka maar kar Pakistan ko final jitwaya.",
     "جاوید میانداد نے انیس سو چھیاسی میں شارجہ میں آخری گیند پر چھکا مار کر پاکستان کو فائنل جتوایا۔", "1f3cf"),
    ("Younis Khan Test cricket mein 10,000 run banane wale pehle Pakistani hain.",
     "یونس خان ٹیسٹ کرکٹ میں دس ہزار رنز بنانے والے پہلے پاکستانی ہیں۔", "1f3cf"),
    ("Shahid Afridi ne 1996 mein sirf 37 gendon par ODI century banayi.",
     "شاہد آفریدی نے انیس سو چھیانوے میں صرف سینتیس گیندوں پر ون ڈے سنچری بنائی۔", "1f3cf"),
    ("Nazir Sabir Mount Everest sar karne wale pehle Pakistani hain.", "نذیر صابر ماؤنٹ ایورسٹ سر کرنے والے پہلے پاکستانی ہیں۔", "1f9d7"),
    ("Samina Baig ne 2013 mein Mount Everest sar kiya. Woh yeh karne wali pehli Pakistani khatoon hain.",
     "ثمینہ بیگ نے دو ہزار تیرہ میں ماؤنٹ ایورسٹ سر کیا۔ وہ یہ کرنے والی پہلی پاکستانی خاتون ہیں۔", "1f9d7"),
    ("Ziarat ka Sanobar (juniper) ka jangal duniya ke qadeem tareen juniper jangalon mein se ek hai.",
     "زیارت کا صنوبر کا جنگل دنیا کے قدیم ترین صنوبر کے جنگلوں میں سے ایک ہے۔", "1f332"),
    ("Changa Manga Punjab mein insanon ke lagaye hue sab se bare jangalon mein se ek hai.",
     "چھانگا مانگا پنجاب میں انسانوں کے لگائے ہوئے سب سے بڑے جنگلوں میں سے ایک ہے۔", "1f333"),
    ("Lal Suhanra National Park Bahawalpur ke qareeb hai.", "لال سہانرا نیشنل پارک بہاولپور کے قریب ہے۔", "1f3de"),
    ("Khunjerab National Park mein barfani cheetay (snow leopard) paye jate hain.",
     "خنجراب نیشنل پارک میں برفانی چیتے پائے جاتے ہیں۔", "1f406"),
    ("Darya-e-Sindh mein andha dolphin (Indus River Dolphin) paya jata hai.",
     "دریائے سندھ میں اندھی ڈولفن پائی جاتی ہے، جسے انڈس ریور ڈولفن کہتے ہیں۔", "1f42c"),
]

# Round 5 (Dec 2026): 80 more well-established facts (two more 8+ minute videos). Nothing disputed, no politics.
FACTS += [
    ("Allama Iqbal ka inteqal 21 April 1938 ko Lahore mein hua.", "علامہ اقبال کا انتقال اکیس اپریل انیس سو اڑتیس کو لاہور میں ہوا۔", "1f4c5"),
    ("Allama Iqbal Sialkot ke 'Iqbal Manzil' mein paida huay.", "علامہ اقبال سیالکوٹ کے اقبال منزل میں پیدا ہوئے۔", "1f3e0"),
    ("Allama Iqbal ka Lahore wala ghar 'Javed Manzil' ab Allama Iqbal Museum hai.",
     "علامہ اقبال کا لاہور والا گھر جاوید منزل اب علامہ اقبال میوزیم ہے۔", "1f3db"),
    ("Allama Iqbal ne Germany ki Munich University se PhD ki.", "علامہ اقبال نے جرمنی کی میونخ یونیورسٹی سے پی ایچ ڈی کی۔", "1f393"),
    ("Bachon ki mashhoor dua 'Lab pe aati hai dua ban ke tamanna meri' Allama Iqbal ne likhi.",
     "بچوں کی مشہور دعا، لب پہ آتی ہے دعا بن کے تمنا میری، علامہ اقبال نے لکھی۔", "1f932"),
    ("Quaid-e-Azam Karachi ke Wazir Mansion mein paida huay.", "قائداعظم کراچی کے وزیر مینشن میں پیدا ہوئے۔", "1f3e0"),
    ("Quaid-e-Azam ne London ke Lincoln's Inn se wakalat ki taleem hasil ki.",
     "قائداعظم نے لندن کے لنکنز اِن سے وکالت کی تعلیم حاصل کی۔", "2696"),
    ("Quaid-e-Azam ne 1929 mein apne mashhoor 'Chaudah Nukaat' pesh kiye.",
     "قائداعظم نے انیس سو انتیس میں اپنے مشہور چودہ نکات پیش کیے۔", "1f4dc"),
    ("Quaid-e-Azam ne 1 July 1948 ko State Bank of Pakistan ka iftitah kiya.",
     "قائداعظم نے یکم جولائی انیس سو اڑتالیس کو اسٹیٹ بینک آف پاکستان کا افتتاح کیا۔", "1f3e6"),
    ("Karachi ka Flagstaff House, jahan Quaid-e-Azam rahe, ab Quaid-e-Azam House Museum hai.",
     "کراچی کا فلیگ اسٹاف ہاؤس، جہاں قائداعظم رہے، اب قائداعظم ہاؤس میوزیم ہے۔", "1f3db"),
    ("Fatima Jinnah Quaid-e-Azam ki chhoti behan thin.", "فاطمہ جناح قائداعظم کی چھوٹی بہن تھیں۔", "1f469"),
    ("Fatima Jinnah daanton ki doctor (dentist) thin.", "فاطمہ جناح دانتوں کی ڈاکٹر تھیں۔", "1f9b7"),
    ("All-India Muslim League 1906 mein Dhaka mein qaim hui.", "آل انڈیا مسلم لیگ انیس سو چھ میں ڈھاکہ میں قائم ہوئی۔", "1f4dc"),
    ("Qarardad-e-Lahore A. K. Fazlul Haq ne pesh ki.", "قراردادِ لاہور اے کے فضل الحق نے پیش کی۔", "1f4dc"),
    ("23 March ko har saal Youm-e-Pakistan manaya jata hai.", "تئیس مارچ کو ہر سال یومِ پاکستان منایا جاتا ہے۔", "1f389"),
    ("14 aur 15 August 1947 ki darmiyani raat Radio Pakistan se azadi ka elaan nashar hua.",
     "چودہ اور پندرہ اگست انیس سو سینتالیس کی درمیانی رات ریڈیو پاکستان سے آزادی کا اعلان نشر ہوا۔", "1f4fb"),
    ("Pakistan 30 September 1947 ko Aqwam-e-Muttahida (UN) ka rukn bana.",
     "پاکستان تیس ستمبر انیس سو سینتالیس کو اقوامِ متحدہ کا رکن بنا۔", "1f310"),
    ("Liaquat Ali Khan 16 October 1951 ko Rawalpindi mein shaheed huay. Wahan ka Liaquat Bagh unke naam par hai.",
     "لیاقت علی خان سولہ اکتوبر انیس سو اکیاون کو راولپنڈی میں شہید ہوئے۔ وہاں کا لیاقت باغ ان کے نام پر ہے۔", "1f333"),
    ("Islamabad ke banne tak Rawalpindi arzi darul hukumat raha.", "اسلام آباد کے بننے تک راولپنڈی عارضی دارالحکومت رہا۔", "1f3d9"),
    ("Pakistan Monument Islamabad mein hai, iski shakal phool ki pattiyon jaisi hai.",
     "پاکستان مونومنٹ اسلام آباد میں ہے، اس کی شکل پھول کی پتیوں جیسی ہے۔", "1f3db"),
    ("Pakistani parcham ka sabz hissa Musalmanon ki aur safed hissa aqliyaton ki numaindagi karta hai.",
     "پاکستانی پرچم کا سبز حصہ مسلمانوں کی اور سفید حصہ اقلیتوں کی نمائندگی کرتا ہے۔", "1f1f5_1f1f0"),
    ("Pakistan ka qaumi libaas shalwar qameez hai.", "پاکستان کا قومی لباس شلوار قمیض ہے۔", "1f455"),
    ("Lafz 'Urdu' Turki zaban se aaya hai, iska matlab 'lashkar' hai.",
     "لفظ اردو ترکی زبان سے آیا ہے، اس کا مطلب لشکر ہے۔", "1f4dc"),
    ("Urdu Nastaleeq andaaz mein, dayen se bayen likhi jati hai.", "اردو نستعلیق انداز میں، دائیں سے بائیں لکھی جاتی ہے۔", "270d"),
    ("Pakistan Military Academy Kakul, Abbottabad mein hai.", "پاکستان ملٹری اکیڈمی کاکول، ایبٹ آباد میں ہے۔", "1f3eb"),
    ("K2 ko pehli baar 1954 mein ek Italvi team ne sar kiya.", "کے ٹو کو پہلی بار انیس سو چون میں ایک اطالوی ٹیم نے سر کیا۔", "1f3d4"),
    ("Nanga Parbat ko pehli baar 1953 mein Hermann Buhl ne sar kiya.", "نانگا پربت کو پہلی بار انیس سو تریپن میں ہرمن بُوہل نے سر کیا۔", "1f9d7"),
    ("Nanga Parbat ko 'Killer Mountain' bhi kaha jata hai.", "نانگا پربت کو قاتل پہاڑ بھی کہا جاتا ہے۔", "1f3d4"),
    ("K2 ko 'Savage Mountain' bhi kaha jata hai.", "کے ٹو کو وحشی پہاڑ بھی کہا جاتا ہے۔", "26f0"),
    ("K2 ka naam 1856 ke survey mein rakha gaya. 'K' ka matlab Karakoram hai.",
     "کے ٹو کا نام اٹھارہ سو چھپن کے سروے میں رکھا گیا۔ کے کا مطلب قراقرم ہے۔", "1f5fa"),
    ("Gasherbrum I ki oonchai 8,080 meter hai.", "گاشربرم ون کی اونچائی آٹھ ہزار اسی میٹر ہے۔", "1f3d4"),
    ("Gilgit ke qareeb teen bare pahari silsile milte hain: Karakoram, Himalaya aur Hindu Kush.",
     "گلگت کے قریب تین بڑے پہاڑی سلسلے ملتے ہیں، قراقرم، ہمالیہ اور ہندوکش۔", "1f3d4"),
    ("Khunjerab Pass ki oonchai 4,693 meter hai.", "خنجراب پاس کی اونچائی چار ہزار چھ سو ترانوے میٹر ہے۔", "1f6e3"),
    ("Passu Cones Hunza mein nukeele pahaaron ka mashhoor silsila hai.", "پسو کونز ہنزہ میں نوکیلے پہاڑوں کا مشہور سلسلہ ہے۔", "1f3d4"),
    ("Hussaini ka jhoolta pul Hunza mein hai.", "حسینی کا جھولتا پل ہنزہ میں ہے۔", "1f309"),
    ("Deosai ke maidan mein Himalayai bhoore reechh paye jate hain.", "دیوسائی کے میدان میں ہمالیائی بھورے ریچھ پائے جاتے ہیں۔", "1f43b"),
    ("Babusar Pass Kaghan Valley ko Chilas se jorta hai.", "بابوسر پاس وادیٔ کاغان کو چلاس سے جوڑتا ہے۔", "1f6e3"),
    ("Lulusar Jheel Kaghan Valley mein hai. Darya-e-Kunhar isi se nikalta hai.",
     "لولوسر جھیل وادیٔ کاغان میں ہے۔ دریائے کنہار اسی سے نکلتا ہے۔", "1f30a"),
    ("Ansoo Jheel Kaghan Valley mein hai, iski shakal aansu jaisi hai.", "آنسو جھیل وادیٔ کاغان میں ہے، اس کی شکل آنسو جیسی ہے۔", "1f4a7"),
    ("Malam Jabba Swat mein hai, yahan ski resort hai.", "مالم جبہ سوات میں ہے، یہاں اسکی ریزورٹ ہے۔", "26f7"),
    ("Dara-e-Bolan Quetta ko Sibi ke maidani ilaqe se jorta hai.", "درۂ بولان کوئٹہ کو سبی کے میدانی علاقے سے جوڑتا ہے۔", "26f0"),
    ("Khojak Tunnel Balochistan mein rail ki surang hai, yeh 1891 mein mukammal hui.",
     "کوژک ٹنل بلوچستان میں ریل کی سرنگ ہے، یہ اٹھارہ سو اکانوے میں مکمل ہوئی۔", "1f682"),
    ("Hingol National Park mein 'Princess of Hope' naam ki mashhoor qudrati chattan hai.",
     "ہنگول نیشنل پارک میں پرنسس آف ہوپ نام کی مشہور قدرتی چٹان ہے۔", "1faa8"),
    ("Astola Pakistan ka sab se bara samandari jazeera hai, yeh Balochistan ke sahil ke qareeb hai.",
     "استولا پاکستان کا سب سے بڑا سمندری جزیرہ ہے، یہ بلوچستان کے ساحل کے قریب ہے۔", "1f3dd"),
    ("Makran Coastal Highway Karachi ko Gwadar se jorti hai.", "مکران کوسٹل ہائی وے کراچی کو گوادر سے جوڑتی ہے۔", "1f6e3"),
    ("M-2 Lahore-Islamabad Motorway Pakistan ki pehli motorway hai, yeh 1997 mein khuli.",
     "ایم ٹو لاہور اسلام آباد موٹروے پاکستان کی پہلی موٹروے ہے، یہ انیس سو ستانوے میں کھلی۔", "1f697"),
    ("Lansdowne Bridge Sukkur mein Darya-e-Sindh par hai, yeh 1889 mein khula.",
     "لینس ڈاؤن برج سکھر میں دریائے سندھ پر ہے، یہ اٹھارہ سو نواسی میں کھلا۔", "1f309"),
    ("Mohenjo-daro ka matlab hai 'murdon ka teela'.", "موئن جو دڑو کا مطلب ہے مُردوں کا ٹیلہ۔", "1f3fa"),
    ("Mashhoor 'Dancing Girl' ka mujassama Mohenjo-daro se mila.", "مشہور ڈانسنگ گرل کا مجسمہ موئن جو دڑو سے ملا۔", "1f5ff"),
    ("Taxila qadeem Gandhara tehzeeb ka bara markaz tha.", "ٹیکسلا قدیم گندھارا تہذیب کا بڑا مرکز تھا۔", "1f3fa"),
    ("Lahore Museum mein Gandhara daur ka mashhoor 'Fasting Buddha' ka mujassama hai.",
     "لاہور میوزیم میں گندھارا دور کا مشہور فاسٹنگ بدھا کا مجسمہ ہے۔", "1f3db"),
    ("Katas Raj ke qadeem mandir Chakwal zila mein hain.", "کٹاس راج کے قدیم مندر چکوال ضلع میں ہیں۔", "1f6d5"),
    ("Sikh mazhab ke bani Guru Nanak Nankana Sahib mein paida huay.", "سکھ مذہب کے بانی گرو نانک ننکانہ صاحب میں پیدا ہوئے۔", "1f4cd"),
    ("Mughal badshah Akbar Umerkot, Sindh mein paida huay.", "مغل بادشاہ اکبر عمرکوٹ، سندھ میں پیدا ہوئے۔", "1f451"),
    ("Mughal badshah Jahangir ka maqbara Lahore ke Shahdara mein hai.", "مغل بادشاہ جہانگیر کا مقبرہ لاہور کے شاہدرہ میں ہے۔", "1f3db"),
    ("Lahore Qile ka Alamgiri Darwaza Mughal badshah Aurangzeb ne banwaya.",
     "لاہور قلعے کا عالمگیری دروازہ مغل بادشاہ اورنگزیب نے بنوایا۔", "1f3f0"),
    ("Muhammad bin Qasim ne 712 Eesvi mein Sindh fatah kiya.", "محمد بن قاسم نے سات سو بارہ عیسوی میں سندھ فتح کیا۔", "2694"),
    ("Hazrat Abdullah Shah Ghazi ka mazaar Karachi ke Clifton mein hai.", "حضرت عبداللہ شاہ غازی کا مزار کراچی کے کلفٹن میں ہے۔", "1f54c"),
    ("Rehman Baba Pashto ke mashhoor sufi shair thay, unka mazaar Peshawar mein hai.",
     "رحمان بابا پشتو کے مشہور صوفی شاعر تھے، ان کا مزار پشاور میں ہے۔", "270d"),
    ("Ibn-e-Safi ne mashhoor jasoosi 'Imran Series' likhi.", "ابنِ صفی نے مشہور جاسوسی عمران سیریز لکھی۔", "1f575"),
    ("Bano Qudsia ka mashhoor novel 'Raja Gidh' hai.", "بانو قدسیہ کا مشہور ناول راجہ گدھ ہے۔", "1f4d6"),
    ("Sadequain mashhoor musawwir aur khattat thay. Frere Hall ki chhat par unka bana mashhoor mural hai.",
     "صادقین مشہور مصور اور خطاط تھے۔ فریئر ہال کی چھت پر ان کا بنایا ہوا مشہور میورل ہے۔", "1f3a8"),
    ("Pakistan ka rang-barangi 'Truck Art' duniya bhar mein mashhoor hai.", "پاکستان کا رنگ برنگا ٹرک آرٹ دنیا بھر میں مشہور ہے۔", "1f69a"),
    ("Ajrak Sindh ki mashhoor riwayati chadar hai.", "اجرک سندھ کی مشہور روایتی چادر ہے۔", "1f9e3"),
    ("Peshawari chappal Khyber Pakhtunkhwa ki mashhoor chappal hai.", "پشاوری چپل خیبر پختونخوا کی مشہور چپل ہے۔", "1f461"),
    ("Multan neele rang ke bartanon (blue pottery) ke liye mashhoor hai.", "ملتان نیلے رنگ کے برتنوں کے لیے مشہور ہے۔", "1f3fa"),
    ("Chiniot lakri ke khoobsurat farnichar ke liye mashhoor hai.", "چنیوٹ لکڑی کے خوبصورت فرنیچر کے لیے مشہور ہے۔", "1fa91"),
    ("Sargodha kinnow ke liye mashhoor hai.", "سرگودھا کینو کے لیے مشہور ہے۔", "1f34a"),
    ("Sindhri aur Chaunsa Pakistan ke mashhoor aam hain.", "سندھڑی اور چونسا پاکستان کے مشہور آم ہیں۔", "1f96d"),
    ("Pakistan ka Basmati chawal duniya bhar mein mashhoor hai.", "پاکستان کا باسمتی چاول دنیا بھر میں مشہور ہے۔", "1f35a"),
    ("Hashim Khan ne British Open squash 7 baar jeeta.", "ہاشم خان نے برٹش اوپن اسکواش سات بار جیتا۔", "1f3c6"),
    ("1992 Cricket World Cup ka final Melbourne mein England ke khilaf khela gaya.",
     "انیس سو بانوے کے کرکٹ ورلڈ کپ کا فائنل میلبورن میں انگلینڈ کے خلاف کھیلا گیا۔", "1f3cf"),
    ("1996 Cricket World Cup ka final Lahore ke Qaddafi Stadium mein hua.",
     "انیس سو چھیانوے کے کرکٹ ورلڈ کپ کا فائنل لاہور کے قذافی اسٹیڈیم میں ہوا۔", "1f3df"),
    ("Hockey World Cup ka khayal Pakistan ke Air Marshal Nur Khan ne pesh kiya.",
     "ہاکی ورلڈ کپ کا خیال پاکستان کے ایئر مارشل نور خان نے پیش کیا۔", "1f3d1"),
    ("Hockey Champions Trophy 1978 mein Lahore se shuru hui.", "ہاکی چیمپئنز ٹرافی انیس سو اٹھہتر میں لاہور سے شروع ہوئی۔", "1f3c6"),
    ("Muhammad Asif ne 2012 mein World Amateur Snooker Championship jeeti.",
     "محمد آصف نے دو ہزار بارہ میں ورلڈ امیچر اسنوکر چیمپئن شپ جیتی۔", "1f3b1"),
    ("Arfa Karim 9 saal ki umar mein Microsoft Certified Professional baneen.",
     "ارفع کریم نو سال کی عمر میں مائیکروسافٹ سرٹیفائیڈ پروفیشنل بنیں۔", "1f4bb"),
    ("Dr Ruth Pfau ne Pakistan mein kodh (leprosy) ke mareezon ki khidmat ki.",
     "ڈاکٹر روتھ فاؤ نے پاکستان میں کوڑھ کے مریضوں کی خدمت کی۔", "1fa7a"),
    ("Lahore ka Chiriya Ghar 1872 mein qaim hua.", "لاہور کا چڑیا گھر اٹھارہ سو بہتر میں قائم ہوا۔", "1f981"),
    ("Rawalpindi aur Islamabad ko 'jurwan shehar' kaha jata hai.", "راولپنڈی اور اسلام آباد کو جڑواں شہر کہا جاتا ہے۔", "1f3d9"),
]

_queue = []
OUTRO = (["SUBSCRIBE", "& SHARE!"], "اپنے پاکستان کی یہ خوبصورت باتیں اپنے دوستوں اور گھر والوں کو بھی بتائیں، یہ ویڈیو ضرور شیئر کریں اور چینل سبسکرائب کریں۔ اللہ حافظ!",
         "SUBSCRIBE  •  SHARE")

PALETTES = [  # deep green / navy, gold accent
    ((6, 95, 70), (2, 44, 34), (250, 204, 21)),
    ((15, 52, 96), (5, 18, 40), (250, 204, 21)),
    ((20, 83, 45), (5, 30, 18), (255, 255, 255)),
]
LONG_INFO = {
    "fact": (["PAKISTAN", "FACTS!"], "السلام علیکم! آئیے جانتے ہیں پاکستان کے بارے میں پانچ دلچسپ باتیں!", ["Pakistan Facts 🇵🇰"]),
}
M = None


def make(main_module):
    global M
    M = main_module
    kids.M = main_module
    kids.STYLE.update(voice=VOICE, palettes=PALETTES, long_info=LONG_INFO, play="SUNIYE!", round_lines=True,
                      outro=OUTRO,
                      footer="\n\nRoz Pakistan ke baare mein nayi maloomat.\n"
                             "Channel subscribe karein aur doston ke saath share karein! 🔔\n"
                             "Maloomat ke hawale: Hukumat-e-Pakistan, UNESCO, Encyclopaedia Britannica.\n\n"
                             "#pakistan #pakistanfacts #urdu #gkurdu #shorts")
    kids.ROUND_SECONDS = 12.0
    return pick


def fact(workdir, final, used):
    i = _queue.pop(0)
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


def _start(history):
    n = sum(1 for h in history for k in [h.get("key", "")] + h.get("keys", []) if k.startswith("pkfact:"))
    return n % len(FACTS)


def pick(workdir, final, history, force_format=None):
    global _queue
    import os
    pos = int(os.getenv("BANK_POS", "0"))  # bank: make the pos-th Short after the ones already uploaded
    start = (_start(history) + 5 * pos) % len(FACTS)
    _queue = [(start + k) % len(FACTS) for k in range(5)]
    meta = kids.pick_long(workdir, final, [], fact, rounds=5)
    n = sum(1 for h in history if h.get("format") == "pkfacts") + 1 + pos
    meta["title"] = random.choice([
        f"Pakistan ke Baare mein 5 Dilchasp Baatein 🇵🇰 (Part {n}) #shorts",
        f"Kya Aap Jante Hain? 🇵🇰 Pakistan Facts in Urdu (Part {n}) #shorts",
        f"Pakistan GK 🇵🇰 5 Maloomat Jo Har Pakistani Ko Pata Honi Chahiyen (Part {n}) #shorts",
    ])[:100]
    meta.update(made_for_kids=False, channel="story", lang="ur", format="pkfacts")
    return meta


# ------------------------------------------------------------------ 8+ minute landscape video
LONG_N = 40  # 40 facts x 12.5 s + intro + outro = about 8.5 minutes


def make_long(main_module, workdir, final, history):
    global _queue
    make(main_module)
    kids.ROUND_SECONDS = 12.5
    done = sum(1 for h in history if h.get("format") == "pkfacts_long")
    start = (done * LONG_N) % len(FACTS)
    _queue = [(start + k) % len(FACTS) for k in range(LONG_N)]
    kids.STYLE["long_info"] = {"fact": (["PAKISTAN", "40 FACTS!"], "السلام علیکم! آئیے جانتے ہیں پاکستان کے بارے میں چالیس دلچسپ باتیں!", ["x"])}
    vertical = workdir / "vertical.mp4"
    meta = kids.pick_long(workdir, vertical, [], fact, rounds=LONG_N)
    kids.to_landscape(vertical, final)
    thumbnail(final.with_suffix(".jpg"))
    facts = "\n".join(l for l in meta["description"].splitlines() if l.startswith("🇵🇰"))
    meta.update(
        format="pkfacts_long", long=True, made_for_kids=False, channel="story", lang="ur", keys=[],
        title=f"Pakistan ke Baare mein 40 Dilchasp Maloomat 🇵🇰 Pakistan Facts in Urdu | Part {done + 1}"[:100],
        description=(f"Pakistan ke baare mein 40 dilchasp aur sahi maloomat, Urdu mein "
                     f"({round(M.probe_duration(final) / 60)} minute).\n\n{facts[:3800]}\n\n"
                     "Maloomat ke hawale: Hukumat-e-Pakistan, UNESCO, Encyclopaedia Britannica.\n\n"
                     "Channel subscribe karein aur yeh video doston ke saath zaroor share karein! 🔔\n\n"
                     "#pakistanfacts #pakistan #generalknowledge #urdu"),
    )
    return meta


def thumbnail(path):
    from PIL import Image, ImageFilter
    w, h = 1280, 720
    top, bot, gold = (6, 110, 75), (2, 40, 28), (250, 204, 21)
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        k = y / h
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] * (1 - k) + bot[i] * k) for i in range(3)))
    img = img.convert("RGBA")
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([w - 560, h // 2 - 260, w - 40, h // 2 + 260], fill=gold + (70,))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, w - 10, h - 10], outline=gold + (255,), width=10)
    tmp = path.parent / "thumb_emoji"
    tmp.mkdir(exist_ok=True)
    try:
        flag = kids.emoji("1f1f5_1f1f0", 360, tmp)
        img.alpha_composite(flag, (w - 300 - 180, h // 2 - 180))
    except Exception as e:
        M.log("thumbnail flag skipped:", e)
    lines = [("PAKISTAN", 120, (255, 255, 255)), ("40 FACTS", 130, gold), ("Jo Aap Ko Pata Honi Chahiyen", 48, (255, 255, 255))]
    fitted = [(M.fit_text(t, 720, 220, sz, "Black"), c) for t, sz, c in lines]
    total = sum(len(wl) * int(sz * 1.08) + 12 for (f, wl, sz), c in fitted)
    y = (h - total) // 2
    for (f, wl, sz), col in fitted:
        for word in wl:
            d.text((60, y), word, font=f, fill=col, stroke_width=max(4, sz // 12), stroke_fill=(5, 30, 20))
            y += int(sz * 1.08)
        y += 12
    img.convert("RGB").save(path, quality=92)
