"""Sanskrit/English labels for Panchang elements."""
TITHI = [("प्रतिपदा", "Pratipada"), ("द्वितीया", "Dwitiya"), ("तृतीया", "Tritiya"), ("चतुर्थी", "Chaturthi"),
         ("पञ्चमी", "Panchami"), ("षष्ठी", "Shashthi"), ("सप्तमी", "Saptami"), ("अष्टमी", "Ashtami"),
         ("नवमी", "Navami"), ("दशमी", "Dashami"), ("एकादशी", "Ekadashi"), ("द्वादशी", "Dwadashi"),
         ("त्रयोदशी", "Trayodashi"), ("चतुर्दशी", "Chaturdashi")]  # 15th = Purnima / Amavasya

YOGA = [("विष्कम्भ", "Vishkambha"), ("प्रीति", "Priti"), ("आयुष्मान्", "Ayushman"), ("सौभाग्य", "Saubhagya"),
        ("शोभन", "Shobhana"), ("अतिगण्ड", "Atiganda"), ("सुकर्मा", "Sukarma"), ("धृति", "Dhriti"),
        ("शूल", "Shula"), ("गण्ड", "Ganda"), ("वृद्धि", "Vriddhi"), ("ध्रुव", "Dhruva"),
        ("व्याघात", "Vyaghata"), ("हर्षण", "Harshana"), ("वज्र", "Vajra"), ("सिद्धि", "Siddhi"),
        ("व्यतीपात", "Vyatipata"), ("वरीयान्", "Variyan"), ("परिघ", "Parigha"), ("शिव", "Shiva"),
        ("सिद्ध", "Siddha"), ("साध्य", "Sadhya"), ("शुभ", "Shubha"), ("शुक्ल", "Shukla"),
        ("ब्रह्म", "Brahma"), ("ऐन्द्र", "Aindra"), ("वैधृति", "Vaidhriti")]

KARANA_MOVABLE = [("बव", "Bava"), ("बालव", "Balava"), ("कौलव", "Kaulava"), ("तैतिल", "Taitila"),
                  ("गर", "Gara"), ("वणिज", "Vanija"), ("विष्टि (भद्रा)", "Vishti (Bhadra)")]
KARANA_FIXED = {0: ("किंस्तुघ्न", "Kimstughna"), 57: ("शकुनि", "Shakuni"),
                58: ("चतुष्पाद", "Chatushpada"), 59: ("नाग", "Naga")}

VARA = [("रविवार", "Sunday"), ("सोमवार", "Monday"), ("मङ्गलवार", "Tuesday"), ("बुधवार", "Wednesday"),
        ("गुरुवार", "Thursday"), ("शुक्रवार", "Friday"), ("शनिवार", "Saturday")]

LUNAR_MONTH = [("चैत्र", "Chaitra"), ("वैशाख", "Vaishakha"), ("ज्येष्ठ", "Jyeshtha"), ("आषाढ", "Ashadha"),
               ("श्रावण", "Shravana"), ("भाद्रपद", "Bhadrapada"), ("आश्विन", "Ashvina"), ("कार्तिक", "Kartika"),
               ("मार्गशीर्ष", "Margashirsha"), ("पौष", "Pausha"), ("माघ", "Magha"), ("फाल्गुन", "Phalguna")]

PLANETS = [("sun", "Su", "सूर्य", "Sun"), ("moon", "Mo", "चन्द्र", "Moon"), ("mars", "Ma", "मङ्गल", "Mars"),
           ("mercury", "Me", "बुध", "Mercury"), ("jupiter", "Ju", "गुरु", "Jupiter"),
           ("venus", "Ve", "शुक्र", "Venus"), ("saturn", "Sa", "शनि", "Saturn"),
           ("rahu", "Ra", "राहु", "Rahu"), ("ketu", "Ke", "केतु", "Ketu")]


def karana(idx: int):
    if idx in KARANA_FIXED:
        return KARANA_FIXED[idx]
    return KARANA_MOVABLE[(idx - 1) % 7]


def tithi(n: int):
    if n == 15:
        return ("पूर्णिमा", "Purnima")
    if n == 30:
        return ("अमावस्या", "Amavasya")
    return TITHI[(n - 1) % 15]
