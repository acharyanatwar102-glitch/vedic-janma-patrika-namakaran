"""Starter baby-name dataset. Meanings are standard dictionary senses of well-known Sanskrit-origin names.
ALL entries ship verified=False: they must be checked against a lexicon (e.g. Monier-Williams) before
being marked verified. This is a starter set (see docs/LIMITATIONS.md), not the 500-name target."""
SRC = "Common Sanskrit lexicon sense; pending lexicon check (Monier-Williams)"
# name_en, name_sa, gender, meaning, origin
_B = [
("Arjun","अर्जुन","boy","bright, clear, white; a Pandava prince"),("Ashwin","अश्विन्","boy","possessor of horses; a lunar month/nakshatra name"),
("Bharat","भरत","boy","one who is maintained/supported; an ancient king"),("Bhaskar","भास्कर","boy","maker of light; the Sun"),
("Chetan","चेतन","boy","consciousness, sentient"),("Daksh","दक्ष","boy","skilled, capable"),
("Dev","देव","boy","divine, a god"),("Dhruv","ध्रुव","boy","firm, constant; the pole star"),
("Gagan","गगन","boy","sky"),("Hari","हरि","boy","a name of Vishnu"),("Harsh","हर्ष","boy","joy, delight"),
("Hemant","हेमन्त","boy","the early-winter season"),("Ishaan","ईशान","boy","lord; Shiva; the north-east"),
("Jayant","जयन्त","boy","victorious"),("Keshav","केशव","boy","a name of Krishna/Vishnu"),
("Lalit","ललित","boy","charming, graceful"),("Lav","लव","boy","a son of Rama"),("Madhav","माधव","boy","a name of Krishna; of spring"),
("Mahesh","महेश","boy","great lord; Shiva"),("Manas","मानस","boy","mind, heart"),("Mitra","मित्र","boy","friend; the Vedic deity Mitra"),
("Mohan","मोहन","boy","enchanting"),("Nakul","नकुल","boy","a Pandava prince"),("Neel","नील","boy","blue"),
("Pavan","पवन","boy","wind, pure"),("Pranav","प्रणव","boy","the sacred syllable Om"),("Pushkar","पुष्कर","boy","lotus"),
("Ravi","रवि","boy","the Sun"),("Rishi","ऋषि","boy","sage, seer"),("Rohan","रोहण","boy","ascending, rising"),
("Sagar","सागर","boy","ocean"),("Shiv","शिव","boy","auspicious; Shiva"),("Surya","सूर्य","boy","the Sun"),
("Sushil","सुशील","boy","of good character"),("Tarun","तरुण","boy","young, youthful"),("Uday","उदय","boy","rising, dawn"),
("Vijay","विजय","boy","victory"),("Vishal","विशाल","boy","vast, great"),("Vivek","विवेक","boy","discernment, wisdom"),
("Yash","यश","boy","glory, fame"),("Kartik","कार्तिक","boy","related to Krittika; a name of Kartikeya"),
("Kiran","किरण","unisex","ray of light"),("Charu","चारु","unisex","beautiful, charming"),("Ritu","ऋतु","unisex","season; order"),
("Amrit","अमृत","unisex","nectar; immortal"),("Jyoti","ज्योति","unisex","light, flame"),
]
_G = [
("Aditi","अदिति","girl","boundless; mother of the Adityas"),("Ananya","अनन्या","girl","unique; without another"),
("Anuradha","अनुराधा","girl","a nakshatra; one who brings success"),("Bhavya","भव्या","girl","grand, splendid"),
("Dhriti","धृति","girl","steadfastness, resolve"),("Divya","दिव्या","girl","divine, radiant"),
("Gauri","गौरी","girl","fair; a name of Parvati"),("Harini","हरिणी","girl","doe, deer"),("Hema","हेमा","girl","golden"),
("Ishani","ईशानी","girl","goddess Durga; north-east"),("Jaya","जया","girl","victory"),("Kavya","काव्य","girl","poetry"),
("Komal","कोमल","girl","soft, tender"),("Kriti","कृति","girl","creation, work"),("Lakshmi","लक्ष्मी","girl","goddess of prosperity"),
("Leela","लीला","girl","play; divine play"),("Madhavi","माधवी","girl","spring creeper; of spring"),
("Mrinal","मृणाल","girl","lotus stalk"),("Nandini","नन्दिनी","girl","delightful; daughter"),("Nisha","निशा","girl","night"),
("Nitya","नित्या","girl","eternal"),("Padma","पद्मा","girl","lotus"),("Pooja","पूजा","girl","worship, reverence"),
("Priya","प्रिया","girl","beloved, dear"),("Radha","राधा","girl","Krishna's beloved"),("Revati","रेवती","girl","a nakshatra; wealthy"),
("Rohini","रोहिणी","girl","a nakshatra; the red one"),("Rukmini","रुक्मिणी","girl","consort of Krishna"),
("Sarita","सरिता","girl","river"),("Savitri","सावित्री","girl","of Savitar (the Sun); a Vedic verse"),
("Shanti","शान्ति","girl","peace"),("Shreya","श्रेया","girl","auspicious, excellent"),("Sita","सीता","girl","furrow; consort of Rama"),
("Tanvi","तन्वी","girl","delicate, slender"),("Uma","उमा","girl","a name of Parvati"),("Vani","वाणी","girl","speech; Sarasvati"),
("Vidya","विद्या","girl","knowledge"),("Yamini","यामिनी","girl","night"),
]
NAMES = [{"name_en": a, "name_sa": b, "gender": c, "meaning": d, "sanskrit_root": None, "origin": "Sanskrit",
          "regional_language": None, "source_reference": SRC, "verified": False} for a, b, c, d in _B + _G]
