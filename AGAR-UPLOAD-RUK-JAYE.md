# Agar upload ruk jaye to kya karein (Claude ke bina)

Ye bot GitHub par chalta hai. Aap ka computer band ho ya Claude na ho, tab bhi videos bante aur upload hote rehte hain.
Ye guide sirf us waqt ke liye hai jab kisi channel par upload ruk jaye.

---

## 1. Pata kaise chalega ki upload ruka hai?

- GitHub aap ko **email** bhejega, aur repo mein ek **issue** khulega jis ka naam hoga:
  **"⚠️ Upload rukk gayi: (channel ka naam)"**
- Ya YouTube par kisi channel par 1-2 din se nayi video na aaye.

Issue dekhne ke liye: https://github.com/alexharray30-boop/ai-shorts-bot/issues

Jab masla theek ho jayega, ye issue agli kaamyab upload par **khud band** ho jayega.

---

## 2. Wajah dekhein

1. Kholein: https://github.com/alexharray30-boop/ai-shorts-bot/actions
2. Laal ❌ wali (failed) run par click karein → us ka job kholein → laal step kholein.
3. Aakhri lines parhein:

| Log mein kya likha hai | Matlab | Kya karein |
|---|---|---|
| `invalid_grant` ya `YOUTUBE LOGIN FAILED` | Channel ka connection (token) toot gaya | **Step 3** |
| `quotaExceeded` | Google ki aaj ki upload limit poori ho gayi | Kuch nahi. Kal khud chal jayega. |
| `uploadLimitExceeded` | YouTube ne channel par aaj ke uploads rok diye | Kuch nahi. 24 ghante baad khud chalega. |
| Koi aur error, aur sirf ek baar | Internet ya GitHub ka waqti masla | Kuch nahi. Agla run khud chal jayega. |
| Wahi error baar baar | Code ka masla | Ye guide kaafi nahi. Kisi programmer ko dikhayein. |

---

## 3. Channel dobara connect karna (token theek karna)

### Kaun sa channel, kaun si app, kaun sa secret

| Channel | GitHub secret | Google Cloud app (project) |
|---|---|---|
| Urdu Qaida for Kids | `YT_REFRESH_TOKEN` | Daily Videos Bot |
| Dimagh Lagao | `YT2_REFRESH_TOKEN` | Daily Videos Bot |
| Pakistan ki Dilchasp Maloomat | `YT3_REFRESH_TOKEN` | Khurram Shahzad Bot |
| Deen Ki Roshni Official | `YT4_REFRESH_TOKEN` | Khurram Shahzad Bot |

Har channel ke liye **wahi Gmail** chunein jis se wo channel bana hai.

### Step 1: Python (sirf pehli baar)
python.org se Python install karein. Install karte waqt **"Add Python to PATH"** par tick lagayein.
Phir Command Prompt kholein aur likhein:
```
pip install google-auth-oauthlib
```

### Step 2: App ki file download karein
1. https://console.cloud.google.com → upar se sahi project chunein (table dekhein)
2. **APIs & Services → Credentials**
3. "OAuth 2.0 Client IDs" mein app ke saamne **download (⬇)** dabayein → **Download JSON**
4. File ka naam badal kar **`client_secret.json`** rakhein, aur use `get_token.py` wale folder mein rakhein.
   (`get_token.py` isi repo mein hai: GitHub par file kholein → Download raw file)

### Step 3: Connect karein
Usi folder mein Command Prompt kholein aur channel ke hisaab se likhein:
```
python get_token.py YT4
```
(Deen = YT4, Pakistan Facts = YT3, Dimagh = YT2, Urdu Qaida = YT)

1. Browser khulega. **Sahi Gmail** chunein. Agar koi aur account khula ho to "Use another account".
2. Agar "Google hasn't verified this app" aaye: **Advanced → Go to ... (unsafe)**. Ye aap ki apni app hai.
3. **Sahi channel** chunein → sab par tick → **Allow / Continue**
4. Command Prompt mein ek lambi value aayegi: `YT4_REFRESH_TOKEN = 1//0g...`

### Step 4: GitHub mein paste karein
1. https://github.com/alexharray30-boop/ai-shorts-bot/settings/secrets/actions
2. Wahi secret dhoondein (jaise `YT4_REFRESH_TOKEN`) → ✏️ **Update** → sirf `1//...` wali value paste karein → **Update secret**
3. Test: **Actions** → us channel ka workflow → **Run workflow** → mode **upload** → Run.
   ✅ Hara nishan aaya to masla khatam.

⚠️ Ghalat Gmail se connect hua to video **doosre channel** par chali jayegi. Isi liye Step 3 mein Gmail aur channel dhyan se chunein.

---

## 4. Ye kaam KABHI na karein
- Google Cloud mein app ko wapas **"Testing"** mode mein na daalein. Is se token har 7 din baad toot jata hai. Ise **"In production"** hi rehne dein.
- Google account → Security → Third-party apps se "Daily Videos Bot" ya "Khurram Shahzad Bot" ko **remove** na karein.
- Google Cloud projects **delete** na karein.
- `client_secret.json` ya token kisi ko na dein, aur GitHub par upload na karein.

---

## 5. Videos ka bank (pehle se bani hui videos)

Videos yahan rakhi hain: https://github.com/alexharray30-boop/ai-shorts-bot/releases
(`deen-bank`, `qaida-bank`, `pakfacts-bank`, `pk-bank`, aur lambi videos ke `...-long-bank`)

- Bot pehle bank se video upload karta hai. Bank khaali ho jaye to **khud nayi video bana leta hai**, to upload kabhi nahi rukta.
- Har channel par roz 2 Shorts jate hain, aur hafte mein 2 din lambi video (us din Shorts nahi).
