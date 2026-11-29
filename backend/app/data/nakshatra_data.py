"""Nakshatra / Pada reference data (27 nakshatras x 4 padas = 108 records).

Syllable table: the widely-published traditional table. Regional variants exist
(e.g. Shravana: Khi-Khu-Khe-Kho vs Ju-Je-Jo-Gha; Ardra, Purva Ashadha, Uttara Bhadrapada).
All records ship with verified=False until a human expert signs them off.
"""
from math import floor

ARCMIN_PER_NAK = 800    # 13 deg 20 min
ARCMIN_PER_PADA = 200   # 3 deg 20 min
ARCMIN_PER_RASHI = 1800

VIMSHOTTARI = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]

# (sa, en, deity_sa, deity_en, gana, nadi, yoni, "Lat:Deva x4")
_RAW = [
("अश्विनी","Ashwini","अश्विनीकुमारौ","Ashwini Kumaras","Deva","Adi","Horse","Chu:चु Che:चे Cho:चो La:ला"),
("भरणी","Bharani","यम","Yama","Manushya","Madhya","Elephant","Li:ली Lu:लू Le:ले Lo:लो"),
("कृत्तिका","Krittika","अग्नि","Agni","Rakshasa","Antya","Sheep","A:अ I:ई U:उ E:ए"),
("रोहिणी","Rohini","ब्रह्मा (प्रजापति)","Brahma (Prajapati)","Manushya","Antya","Serpent","O:ओ Va:वा Vi:वी Vu:वू"),
("मृगशिरा","Mrigashira","सोम","Soma","Deva","Madhya","Serpent","Ve:वे Vo:वो Ka:का Ki:की"),
("आर्द्रा","Ardra","रुद्र","Rudra","Manushya","Adi","Dog","Ku:कू Gha:घ Ṅa:ङ Chha:छ"),
("पुनर्वसु","Punarvasu","अदिति","Aditi","Deva","Adi","Cat","Ke:के Ko:को Ha:हा Hi:ही"),
("पुष्य","Pushya","बृहस्पति","Brihaspati","Deva","Madhya","Sheep","Hu:हू He:हे Ho:हो Da:डा"),
("आश्लेषा","Ashlesha","सर्प (नाग)","Sarpa (Nagas)","Rakshasa","Antya","Cat","Di:डी Du:डू De:डे Do:डो"),
("मघा","Magha","पितर","Pitris","Rakshasa","Antya","Rat","Ma:मा Mi:मी Mu:मू Me:मे"),
("पूर्वाफाल्गुनी","Purva Phalguni","भग","Bhaga","Manushya","Madhya","Rat","Mo:मो Ta:टा Ti:टी Tu:टू"),
("उत्तराफाल्गुनी","Uttara Phalguni","अर्यमा","Aryaman","Manushya","Adi","Cow","Te:टे To:टो Pa:पा Pi:पी"),
("हस्त","Hasta","सवितृ","Savitar","Deva","Adi","Buffalo","Pu:पू Ṣa:ष Ṇa:ण Ṭha:ठ"),
("चित्रा","Chitra","त्वष्टा (विश्वकर्मा)","Tvashtar (Vishwakarma)","Rakshasa","Madhya","Tiger","Pe:पे Po:पो Ra:रा Ri:री"),
("स्वाती","Swati","वायु","Vayu","Deva","Antya","Buffalo","Ru:रू Re:रे Ro:रो Ta:ता"),
("विशाखा","Vishakha","इन्द्राग्नी","Indra-Agni","Rakshasa","Antya","Tiger","Ti:ती Tu:तू Te:ते To:तो"),
("अनुराधा","Anuradha","मित्र","Mitra","Deva","Madhya","Deer","Na:ना Ni:नी Nu:नू Ne:ने"),
("ज्येष्ठा","Jyeshtha","इन्द्र","Indra","Rakshasa","Adi","Deer","No:नो Ya:या Yi:यी Yu:यू"),
("मूल","Mula","निरृति","Nirriti","Rakshasa","Adi","Dog","Ye:ये Yo:यो Bha:भा Bhi:भी"),
("पूर्वाषाढा","Purva Ashadha","आपः","Apas","Manushya","Madhya","Monkey","Bhu:भू Dha:धा Pha:फा Ḍha:ढा"),
("उत्तराषाढा","Uttara Ashadha","विश्वेदेवाः","Vishvadevas","Manushya","Antya","Mongoose","Bhe:भे Bho:भो Ja:जा Ji:जी"),
("श्रवण","Shravana","विष्णु","Vishnu","Deva","Antya","Monkey","Khi:खी Khu:खू Khe:खे Kho:खो"),
("धनिष्ठा","Dhanishta","वसवः","Vasus","Rakshasa","Madhya","Lion","Ga:गा Gi:गी Gu:गू Ge:गे"),
("शतभिषा","Shatabhisha","वरुण","Varuna","Rakshasa","Adi","Horse","Go:गो Sa:सा Si:सी Su:सू"),
("पूर्वाभाद्रपदा","Purva Bhadrapada","अजैकपाद्","Aja Ekapada","Manushya","Adi","Lion","Se:से So:सो Da:दा Di:दी"),
("उत्तराभाद्रपदा","Uttara Bhadrapada","अहिर्बुध्न्य","Ahirbudhnya","Manushya","Madhya","Cow","Du:दू Tha:थ Jha:झ Ña:ञ"),
("रेवती","Revati","पूषन्","Pushan","Deva","Antya","Elephant","De:दे Do:दो Cha:चा Chi:ची"),
]

SOURCE = "Traditional published table (Jyotish compendia); regional variants exist; pending expert review"

RASHIS = [
 ("मेष","Aries","Mars","Fire"),("वृषभ","Taurus","Venus","Earth"),("मिथुन","Gemini","Mercury","Air"),
 ("कर्क","Cancer","Moon","Water"),("सिंह","Leo","Sun","Fire"),("कन्या","Virgo","Mercury","Earth"),
 ("तुला","Libra","Venus","Air"),("वृश्चिक","Scorpio","Mars","Water"),("धनु","Sagittarius","Jupiter","Fire"),
 ("मकर","Capricorn","Saturn","Earth"),("कुम्भ","Aquarius","Saturn","Air"),("मीन","Pisces","Jupiter","Water"),
]


def rashi_info(n: int) -> dict:
    sa, en, ruler, el = RASHIS[(n - 1) % 12]
    return {"number": n, "sa": sa, "en": en, "ruler": ruler, "element": el}


NAKSHATRAS, PADAS = [], []
for i, r in enumerate(_RAW, start=1):
    sa, en, dsa, den, gana, nadi, yoni, syl = r
    NAKSHATRAS.append({"number": i, "sa": sa, "en": en, "deity_sa": dsa, "deity_en": den, "gana": gana,
                       "nadi": nadi, "yoni": yoni, "ruler": VIMSHOTTARI[(i - 1) % 9]})
    for p, tok in enumerate(syl.split(), start=1):
        lat, dev = tok.split(":")
        start = (i - 1) * ARCMIN_PER_NAK + (p - 1) * ARCMIN_PER_PADA
        rn = start // ARCMIN_PER_RASHI + 1
        ri = rashi_info(rn)
        PADAS.append({"nakshatra_number": i, "nakshatra_en": en, "nakshatra_sa": sa, "pada": p,
                      "syllable_en": lat, "syllable_sa": dev, "rashi_number": rn, "rashi_en": ri["en"],
                      "rashi_sa": ri["sa"], "deity_en": den, "deity_sa": dsa, "gana": gana, "nadi": nadi,
                      "yoni": yoni, "varna": None, "source_reference": SOURCE, "verified": False})

assert len(NAKSHATRAS) == 27 and len(PADAS) == 108


def locate(longitude: float):
    """Sidereal longitude -> (nakshatra_number, pada, rashi_number). Arc-minute arithmetic."""
    total = round((longitude % 360.0) * 60.0, 6)
    nak = min(int(floor(total / ARCMIN_PER_NAK)), 26)
    pada = min(int(floor((total - nak * ARCMIN_PER_NAK) / ARCMIN_PER_PADA)), 3)
    rashi = min(int(floor(total / ARCMIN_PER_RASHI)), 11) + 1
    return nak + 1, pada + 1, rashi


def pada_record(nak: int, pada: int) -> dict:
    return PADAS[(nak - 1) * 4 + (pada - 1)]
