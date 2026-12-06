"""Rule table for the computed festival calendar.

month: Amanta lunar month index (0 = Chaitra ... 11 = Phalguna) or None for every month.
tithi: 1-15 Shukla (15 = Purnima), 16-30 Krishna (30 = Amavasya).
kala: the part of the day in which the tithi must prevail (see yearcal.kala_window).
Rules follow the common 'udaya tithi' / 'kala-vyapini' principle in simplified form; regional panchangs may differ by a day for some entries.
"""
# id, English, Sanskrit/Hindi, month, tithi, kala, kind, note
FESTIVALS = [
 ("ugadi", "Ugadi / Gudi Padwa (Chaitra Navratri begins)", "उगादि / गुडी पाडवा", 0, 1, "udaya", "festival", "Hindu new year in many regions."),
 ("ram_navami", "Rama Navami", "रामनवमी", 0, 9, "madhyahna", "festival", ""),
 ("mahavir_jayanti", "Mahavir Jayanti", "महावीर जयन्ती", 0, 13, "udaya", "festival", ""),
 ("hanuman_jayanti", "Hanuman Jayanti (Chaitra Purnima)", "हनुमान जयन्ती", 0, 15, "udaya", "festival", "Some regions observe it in another month."),
 ("akshaya_tritiya", "Akshaya Tritiya", "अक्षय तृतीया", 1, 3, "purvahna", "festival", ""),
 ("buddha_purnima", "Buddha Purnima", "बुद्ध पूर्णिमा", 1, 15, "udaya", "festival", ""),
 ("vat_savitri", "Vat Savitri Vrat (Jyeshtha Amavasya)", "वट सावित्री व्रत", 2, 30, "udaya", "festival", "Amanta Jyeshtha; some regions observe on Purnima."),
 ("rath_yatra", "Rath Yatra", "रथयात्रा", 3, 2, "udaya", "festival", ""),
 ("guru_purnima", "Guru Purnima", "गुरु पूर्णिमा", 3, 15, "udaya", "festival", ""),
 ("nag_panchami", "Nag Panchami", "नाग पञ्चमी", 4, 5, "madhyahna", "festival", ""),
 ("raksha_bandhan", "Raksha Bandhan", "रक्षाबन्धन", 4, 15, "aparahna", "festival", "Traditionally avoided during Bhadra (Vishti karana)."),
 ("janmashtami", "Krishna Janmashtami", "कृष्ण जन्माष्टमी", 4, 23, "nishita", "festival", "Ashtami at midnight (Nishita)."),
 ("ganesh_chaturthi", "Ganesh Chaturthi", "गणेश चतुर्थी", 5, 4, "madhyahna", "festival", ""),
 ("anant_chaturdashi", "Anant Chaturdashi", "अनन्त चतुर्दशी", 5, 14, "udaya", "festival", ""),
 ("sarvapitri", "Sarva Pitru Amavasya", "सर्वपितृ अमावस्या", 5, 30, "aparahna", "festival", "Ends Pitru Paksha."),
 ("navratri", "Sharad Navratri begins", "शारदीय नवरात्रि आरम्भ", 6, 1, "udaya", "festival", ""),
 ("durga_ashtami", "Durga Ashtami", "दुर्गा अष्टमी", 6, 8, "udaya", "festival", ""),
 ("maha_navami", "Maha Navami", "महानवमी", 6, 9, "udaya", "festival", ""),
 ("vijayadashami", "Vijayadashami (Dussehra)", "विजयादशमी (दशहरा)", 6, 10, "aparahna", "festival", ""),
 ("karva_chauth", "Karva Chauth", "करवा चौथ", 6, 19, "moonrise", "festival", "Chaturthi prevailing at moonrise."),
 ("dhanteras", "Dhanteras", "धनतेरस", 6, 28, "pradosh", "festival", ""),
 ("naraka_chaturdashi", "Naraka Chaturdashi (Choti Diwali)", "नरक चतुर्दशी", 6, 29, "udaya", "festival", ""),
 ("diwali", "Diwali (Lakshmi Puja)", "दीपावली (लक्ष्मी पूजा)", 6, 30, "pradosh", "festival", "Amavasya during Pradosh; the date is often debated when Amavasya spans two evenings."),
 ("govardhan", "Govardhan Puja", "गोवर्धन पूजा", 7, 1, "udaya", "festival", ""),
 ("bhai_dooj", "Bhai Dooj", "भाई दूज", 7, 2, "aparahna", "festival", ""),
 ("chhath", "Chhath Puja (evening Arghya)", "छठ पूजा (सन्ध्या अर्घ्य)", 7, 6, "sunset", "festival", ""),
 ("kartik_purnima", "Kartik Purnima (Dev Diwali)", "कार्तिक पूर्णिमा", 7, 15, "pradosh", "festival", ""),
 ("gita_jayanti", "Gita Jayanti", "गीता जयन्ती", 8, 11, "udaya", "festival", "Coincides with Mokshada Ekadashi."),
 ("dattatreya", "Dattatreya Jayanti", "दत्तात्रेय जयन्ती", 8, 15, "pradosh", "festival", ""),
 ("vasant_panchami", "Vasant Panchami (Saraswati Puja)", "वसन्त पञ्चमी", 10, 5, "purvahna", "festival", ""),
 ("ratha_saptami", "Ratha Saptami", "रथ सप्तमी", 10, 7, "udaya", "festival", ""),
 ("maha_shivaratri", "Maha Shivaratri", "महाशिवरात्रि", 10, 29, "nishita", "festival", "Chaturdashi at midnight (Nishita)."),
 ("holika_dahan", "Holika Dahan", "होलिका दहन", 11, 15, "pradosh", "festival", "Traditionally avoided during Bhadra."),
]
# monthly observances (every lunar month)
MONTHLY = [
 ("ekadashi", "Ekadashi", "एकादशी", [11, 26], "udaya", "vrata", "Smarta (sunrise) rule; Vaishnava traditions may observe the following day."),
 ("pradosh", "Pradosh Vrat", "प्रदोष व्रत", [13, 28], "pradosh", "vrata", ""),
 ("sankashti", "Sankashti Chaturthi", "सङ्कष्टी चतुर्थी", [19], "moonrise", "vrata", "Chaturthi prevailing at moonrise."),
 ("vinayaka", "Vinayaka Chaturthi", "विनायक चतुर्थी", [4], "madhyahna", "vrata", ""),
 ("masik_shivaratri", "Masik Shivaratri", "मासिक शिवरात्रि", [29], "nishita", "vrata", ""),
 ("purnima", "Purnima", "पूर्णिमा", [15], "udaya", "observance", ""),
 ("amavasya", "Amavasya", "अमावस्या", [30], "aparahna", "observance", ""),
]
# Ekadashi names by Purnimanta month index (Krishna paksha, Shukla paksha); (sa_k, sa_s) Devanagari
EKADASHI = [
 ("Papmochani", "Kamada", "पापमोचनी", "कामदा"), ("Varuthini", "Mohini", "वरूथिनी", "मोहिनी"), ("Apara", "Nirjala", "अपरा", "निर्जला"),
 ("Yogini", "Devshayani", "योगिनी", "देवशयनी"), ("Kamika", "Shravana Putrada", "कामिका", "पुत्रदा (श्रावण)"), ("Aja", "Parivartini", "अजा", "परिवर्तिनी"),
 ("Indira", "Papankusha", "इन्दिरा", "पापाङ्कुशा"), ("Rama", "Devutthana (Prabodhini)", "रमा", "देवउत्थान (प्रबोधिनी)"), ("Utpanna", "Mokshada", "उत्पन्ना", "मोक्षदा"),
 ("Saphala", "Pausha Putrada", "सफला", "पुत्रदा (पौष)"), ("Shattila", "Jaya", "षट्तिला", "जया"), ("Vijaya", "Amalaki", "विजया", "आमलकी"),
]
EKADASHI_ADHIKA = ("Parama", "Padmini", "परमा", "पद्मिनी")
