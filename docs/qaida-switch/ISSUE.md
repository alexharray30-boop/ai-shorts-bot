## Kya badla (khud-ba-khud)

15 January 2027 tak channel ke subscribers 50 se kam thay, ya aakhri 20 videos ke average views 100 se kam thay.
Is liye bot ne channel ka content **khud badal diya** hai:

- **Shorts:** ab har Short mein Quran Pak ki ek ayat ka **lafzi (word by word) Urdu tarjuma** hota hai
  (Arabic aur har lafz ka matlab quran.com se, poora tarjuma Maulana Fateh Muhammad Jalandhari ka). Ayat Quran ki tarteeb se chalti hain.
- **Lambi videos (Mon + Thu):** ~8.5 minute, ek video mein ~20 ayat, isi tarah.
- Upload ka waqt wahi hai. Ab ye videos **"made for kids" NAHI** hain.
- Purane Qaida bank (qaida-bank / qaida-long-bank) ki videos ab upload nahi hongi.

Aap ko code mein kuch nahi karna. Sirf ye 4 kaam **YouTube Studio** mein haath se karein (5 minute):

1. **Naam badlein:** YouTube Studio → Customization → Basic info → Name.
   Naye naam ki tajaweez: `docs/qaida-switch/NAMES.md` (pehla: **Quran Lafzi Tarjuma**).
2. **Tasveer aur banner:** Customization → Branding:
   - Picture: `docs/qaida-switch/icon.png` (800x800)
   - Banner: `docs/qaida-switch/banner.png` (2560x1440)
   (GitHub par file kholein → "Download raw file" button.)
3. **Description:** Customization → Basic info → Description. Text yahan se copy karein: `docs/qaida-switch/DESCRIPTION.md`
4. **Audience:** Settings → Channel → Advanced settings → Audience →
   **"No, set this channel as not made for kids"** → Save.

Wapas Urdu Qaida par jana ho to: repo mein `state/qaida_mode.json` kholein, `"lafzi"` ko `"qaida"` kar dein aur save (commit) kar dein.

Ye issue aap khud band kar sakte hain jab ye 4 kaam ho jayein.
