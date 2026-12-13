"""Seeded generator of (written Tamil, spoken Tamil) pairs for text normalization before TTS.

Each item draws a class, a carrier template and a case suffix; the written side uses the forms seen in
Tamil news (₹1,25,000க்கு, $48 பில்லியனுக்கு, 45%ஆக, 15/08/2024), the gold side reads them aloud with
the suffix moved onto the last spoken word (நாற்பத்தெட்டு பில்லியன் டாலருக்கு). Dates keep the source order.
A row's `accept` lists other readings that are equally right aloud (currency read first: ரூபாய் அறுபத்தெட்டு
லட்சத்தை); the scorer counts a match with any of them. A row's `nums` lists the values its gold reading speaks
(selfcheck.py reads the gold back and compares). Every reading follows style_guide.CONVENTIONS.

    python generator.py --n 150 --seed 1 --out gate.jsonl
"""

from __future__ import annotations

import argparse
import json
import random
import re
from dataclasses import dataclass, field
from decimal import Decimal

from numwords import SUFFIX_V6, attributive, decimal_words, digits_words, inflect, sandhi, to_words

INSTRUCTION = (
    "கீழே உள்ள தமிழ் உரையை ஒலிபெயர்ப்புக்கு (TTS) ஏற்றவாறு மாற்றி எழுதுக: எண்கள், தொகைகள், தேதிகள், "
    "சதவீதங்கள், தொலைபேசி எண்கள் அனைத்தையும் பேசும் தமிழ்ச் சொற்களாக எழுதுக; மற்ற சொற்களை மாற்றாதே. "
    "மாற்றிய உரையை மட்டும் தருக."
)

# C1: a case suffix is written glued, hyphenated or detached; the reading always merges it onto the last word.
WRITTEN_SUFFIX = {
    "kku": ["க்கு", "க்கு", "-க்கு", " க்கு", "க்கு", "-உக்கு", " - உக்கு"],
    "kkum": ["க்கும்", "க்கும்", "-க்கும்", " க்கும்", "-உக்கும்"],
    "kkul": ["க்குள்", "-க்குள்"],
    "kkaana": ["க்கான", "ற்கான", "-க்கான", "-ற்கான"],
    "il": ["ல்", "-ல்", "இல்", " இல்", "-இல்", " ல்"],
    "ilum": ["லும்", "-லும்", "இலும்", " இலும்"],
    "ilirunthu": ["லிருந்து", "-லிருந்து", "இலிருந்து", " இலிருந்து", "-இலிருந்து", " லிருந்து"],
    "in": ["இன்", "-இன்", " இன்"],
    "ai": ["ஐ", "ஐ", "-ஐ", " ஐ", "யை", " யை"],
    "aiyum": ["ஐயும்", "-ஐயும்"],
    "udan": ["உடன்", "-உடன்", " உடன்"],
    "aal": ["ஆல்", "-ஆல்"],
    "aaga": ["ஆக", "-ஆக", " ஆக"],
    "aagavum": ["ஆகவும்", "-ஆகவும்", " ஆகவும்"],
    "aana": ["ஆன", "-ஆன"],
    "um": ["உம்", "-உம்"],
    "thaan": ["தான்"],
    "aam": ["ஆம்", "-ஆம்", " ஆம்", "ம்"],
    "kkal": ["க்கள்"], "kkalai": ["க்களை"], "kkalil": ["க்களில்"],
}
PLURAL_TAGS = {"kkal", "kkalai", "kkalil"}
# % takes its own written endings: 51% த்தை -> ஐம்பத்தொரு சதவீதத்தை.
PERCENT_SUFFIX = {"ai": ["த்தை", " த்தை"], "kku": ["த்துக்கு", "த்திற்கு"], "aal": ["த்தால்"], "aaga": ["மாக"],
                  "il": ["த்தில்"], "aana": ["மான"], "kkum": ["த்திற்கும்", " க்கும்"]}
# A word after a figure that a written hyphen joins: 2016-வரை -> இரண்டாயிரத்து பதினாறு வரை.
POSTPOSITIONS = ("வரை", "முதல்", "மேல்", "பிறகு", "பின்னர்", "முன்பு", "வரையிலான")
# Words before which a figure is not attributive: 21 என்ற -> இருபத்தொன்று என்ற (but 21 பேர் -> இருபத்தொரு பேர்).
FUNCTION_WORDS = ("என்ற", "என்று", "என", "எனும்", "ஆகும்", "ஆக", "ஆகிய", "ஆனது", "ஆன", "மற்றும்", "அல்லது", "வரை",
                  "முதல்", "போன்ற", "இடையே", "உள்ள", "ஆவது", "எனப்", "எனக்", "தான்", "மட்டுமே", "மட்டும்")

MONTHS = ["ஜனவரி", "பிப்ரவரி", "மார்ச்", "ஏப்ரல்", "மே", "ஜூன்", "ஜூலை", "ஆகஸ்ட்", "செப்டம்பர்",
          "அக்டோபர்", "நவம்பர்", "டிசம்பர்"]
# C7: a month written as a word keeps the source spelling; a numeric date reads the standard spelling only.
MONTH_SPELLINGS = {"ஜனவரி": ["சனவரி"], "பிப்ரவரி": ["பெப்ரவரி", "பிப்ருவரி"], "மார்ச்": ["மார்ச்சு"],
                   "ஏப்ரல்": ["ஏப்பிரல்"], "மே": [], "ஜூன்": ["யூன்", "சூன்"], "ஜூலை": ["யூலை", "சூலை"],
                   "ஆகஸ்ட்": ["ஆகத்து", "ஆகஸ்டு", "ஓகஸ்ட்"], "செப்டம்பர்": ["செப்டெம்பர்"], "அக்டோபர்": ["ஒக்டோபர்"],
                   "நவம்பர்": ["நொவம்பர்"], "டிசம்பர்": ["திசம்பர்", "டிசெம்பர்"]}
MONTH_ABBR = {"ஜனவரி": ["ஜன."], "பிப்ரவரி": ["பிப்."], "மார்ச்": [], "ஏப்ரல்": ["ஏப்."], "மே": [], "ஜூன்": [],
              "ஜூலை": [], "ஆகஸ்ட்": ["ஆக."], "செப்டம்பர்": ["செப்.", "செப்"], "அக்டோபர்": ["அக்."],
              "நவம்பர்": ["நவ.", "நவ"], "டிசம்பர்": ["டிச.", "டிச"]}  # copied as written, like any month spelling (C7)
DOLLAR_SCALES = {"மில்லியன்": 6, "பில்லியன்": 9, "டிரில்லியன்": 12}
RUPEE_SCALES = {"லட்சம்": 5, "கோடி": 7}
# C8: a currency symbol reads after the number; யுஎஸ்$ reads like US$.
DOLLAR_SYMBOLS = [("$", "டாலர்")] * 6 + [("US$", "அமெரிக்க டாலர்"), ("US$ ", "அமெரிக்க டாலர்"), ("US $", "அமெரிக்க டாலர்"),
                                         ("யுஎஸ்$", "அமெரிக்க டாலர்"), ("யுஎஸ் $", "அமெரிக்க டாலர்")]
FOREIGN_SYMBOLS = [("€", "யூரோ"), ("€", "யூரோ"), ("£", "பவுண்ட்"), ("£", "பவுண்ட்"), ("¥", "யென்"),
                   ("A$", "ஆஸ்திரேலிய டாலர்"), ("C$", "கனடா டாலர்"), ("S$", "சிங்கப்பூர் டாலர்"),
                   ("HK$", "ஹாங்காங் டாலர்"), ("NZ$", "நியூசிலாந்து டாலர்")]
CURRENCY_WORDS = ["யூரோ", "பவுண்டு", "பவுண்ட்", "யென்", "டொலர்", "டாலர்கள்", "தினார்", "ரியால்", "ரிங்கிட்"]

# Carrier templates written by hand: used only for the `hand` eval split (training draws LLM templates).
# {X} is the slot; the tag is the case suffix written on the slot (None = bare).
TEMPLATES: dict[str, list[tuple[str, str | None]]] = {
    "cardinal": [
        ("இந்தத் தேர்வில் {X} மாணவர்கள் தேர்ச்சி பெற்றனர்.", None),
        ("விழாவில் {X} பேர் கலந்துகொண்டனர்.", None),
        ("மாவட்டத்தில் {X} புதிய வீடுகள் கட்டப்பட்டுள்ளன.", None),
        ("{X} மேற்பட்ட கிராமங்களுக்குக் குடிநீர் வழங்கப்படுகிறது.", "kkum"),
        ("மொத்த வாக்காளர்களின் எண்ணிக்கை {X} உயர்ந்துள்ளது.", "aaga"),
        ("கடந்த ஆண்டு இந்த எண்ணிக்கை {X} இருந்தது.", "aaga"),
        ("பள்ளியில் உள்ள {X} மாணவர்களுக்கும் இலவசச் சீருடை வழங்கப்பட்டது.", None),
        ("இந்த நூலகத்தில் {X} புத்தகங்கள் உள்ளன.", None),
        ("{X} மேல் விண்ணப்பங்கள் பெறப்பட்டன.", "kku"),
        ("விபத்தில் காயமடைந்தவர்களின் எண்ணிக்கை {X} அதிகரித்தது.", "aaga"),
        ("பயணிகளின் எண்ணிக்கை {X} அதிகரித்து வருகிறது.", "ilirunthu"),
        ("இந்தத் தொகுதியின் மொத்த வாக்காளர்கள் {X} ஆகும்.", None),
    ],
    "rupee": [
        ("இந்த வீடு {X} விற்கப்பட்டது.", "kku"),
        ("அவருக்கு {X} அபராதம் விதிக்கப்பட்டது.", None),
        ("திட்டத்தின் மதிப்பீடு {X} ஆகும்.", None),
        ("தங்கத்தின் விலை சவரனுக்கு {X} உயர்ந்தது.", "aaga"),
        ("மாநில அரசு {X} நிதி ஒதுக்கீடு செய்துள்ளது.", None),
        ("இந்த மருந்து {X} கிடைக்கிறது.", "kku"),
        ("ஒவ்வொரு குடும்பத்துக்கும் {X} உதவித்தொகை வழங்கப்படும்.", None),
        ("நிறுவனத்தின் வருவாய் {X} எட்டியது.", "ai"),
        ("{X} மேல் உள்ள பரிவர்த்தனைகளுக்கு வரி உண்டு.", "kku"),
        ("டிக்கெட் விலை {X} குறைக்கப்பட்டுள்ளது.", "aaga"),
        ("மாதச் சம்பளம் ரூபாய் {X} என நிர்ணயிக்கப்பட்டது.", None),
    ],
    "dollar": [
        ("அந்த நிறுவனம் {X} கையகப்படுத்தப்பட்டது.", "kku"),
        ("இந்த ஒப்பந்தத்தின் மதிப்பு {X} ஆகும்.", None),
        ("நாட்டின் ஏற்றுமதி {X} உயர்ந்தது.", "aaga"),
        ("அவர் {X} முதலீடு செய்தார்.", None),
        ("புதிய தொழிற்சாலைக்கு {X} செலவாகும்.", None),
        ("அந்நியச் செலாவணி இருப்பு {X} குறைந்தது.", "aaga"),
        ("நிறுவனம் {X} நிதி திரட்டியது.", None),
        ("இந்த ஓவியம் ஏலத்தில் {X} விற்பனையானது.", "kku"),
        ("{X} மேல் மதிப்புள்ள ஒப்பந்தங்கள் கையெழுத்தாகின.", "kku"),
        ("உலக வங்கி {X} கடன் வழங்க ஒப்புக்கொண்டது.", None),
    ],
    "currency": [
        ("அந்த வீரர் {X} ஒப்பந்தத்தில் கையெழுத்திட்டார்.", None),
        ("ஐரோப்பிய ஒன்றியம் {X} உதவி அறிவித்தது.", None),
        ("இந்தப் படம் வெளிநாடுகளில் {X} வசூலித்தது.", "ai"),
    ],
    "percent": [
        ("பணவீக்கம் {X} உயர்ந்துள்ளது.", "aaga"),
        ("இந்த ஆண்டு தேர்ச்சி விகிதம் {X} ஆகும்.", None),
        ("வாக்குப்பதிவு {X} பதிவானது.", "aaga"),
        ("பொருளாதார வளர்ச்சி {X} இருக்கும் என்று கணிக்கப்பட்டுள்ளது.", "aaga"),
        ("ஊழியர்களுக்கு {X} ஊதிய உயர்வு அறிவிக்கப்பட்டது.", None),
        ("அணையின் நீர் இருப்பு {X} குறைந்துள்ளது.", "aaga"),
        ("{X} மேல் மதிப்பெண் பெற்றவர்களுக்கு உதவித்தொகை உண்டு.", "kku"),
        ("கடனுக்கான வட்டி விகிதம் {X} நிர்ணயிக்கப்பட்டது.", "aaga"),
        ("விற்பனை {X} அதிகரித்துள்ளது.", None),
        ("இதில் {X} மட்டுமே பெண்கள்.", None),
    ],
    "date": [
        ("தேர்வு முடிவுகள் {X} அன்று வெளியிடப்படும்.", None),
        ("{X} முதல் புதிய கட்டணம் அமலுக்கு வரும்.", None),
        ("கூட்டம் {X} நடைபெறும்.", None),
        ("விண்ணப்பிக்கக் கடைசி நாள் {X} ஆகும்.", None),
        ("அவர் {X} அன்று பதவியேற்றார்.", None),
        ("இந்த உத்தரவு {X} வரை நடைமுறையில் இருக்கும்.", None),
        ("{X} அன்று பள்ளிகளுக்கு விடுமுறை அறிவிக்கப்பட்டுள்ளது.", None),
        ("படம் {X} திரைக்கு வருகிறது.", None),
    ],
    "phone": [
        ("மேலும் விவரங்களுக்கு {X} என்ற எண்ணைத் தொடர்புகொள்ளவும்.", None),
        ("புகார்களை {X} என்ற எண்ணில் தெரிவிக்கலாம்.", None),
        ("உதவி தேவைப்படுவோர் {X} அழைக்கலாம்.", "kku"),
        ("கட்டுப்பாட்டு அறையின் எண் {X} ஆகும்.", None),
        ("முன்பதிவுக்கு {X} என்ற எண்ணுக்கு அழைக்கவும்.", None),
        ("{X} வாட்ஸ்அப் மூலம் தகவல் அனுப்பலாம்.", "kku"),
    ],
    "time": [
        ("கூட்டம் காலை {X} மணிக்குத் தொடங்கும்.", None),
        ("ரயில் இரவு {X} மணிக்குப் புறப்படும்.", None),
        ("வாக்குப்பதிவு மாலை {X} மணி வரை நடைபெறும்.", None),
        ("கடைகள் இரவு {X} மணிக்கு மூடப்பட வேண்டும்.", None),
        ("விமானம் அதிகாலை {X} மணிக்குத் தரையிறங்கியது.", None),
        ("முதல்வர் மதியம் {X} மணிக்குச் செய்தியாளர்களைச் சந்திக்கிறார்.", None),
        ("நிகழ்ச்சி தினமும் இரவு {X} ஒளிபரப்பாகிறது.", None),
        ("செயற்கைக்கோள் {X} உலக நேரப்படி ஏவப்பட்டது.", None),
        ("இந்தப் பகுதியின் நேரம் ஒ.ச.நே {X} ஆகும்.", None),
    ],
    "ordinal": [
        ("இது அவரது {X} சர்வதேச சதமாகும்.", None),
        ("அணி புள்ளிப் பட்டியலில் {X} இடத்தில் உள்ளது.", None),
        ("இந்த மாநாடு {X} முறையாக நடைபெறுகிறது.", None),
        ("அவர் தேர்வில் மாநில அளவில் {X} இடம் பிடித்தார்.", None),
        ("இது நிறுவனத்தின் {X} ஆண்டு விழா.", None),
        ("{X} வார்டில் சாலைப் பணிகள் தொடங்கின.", None),
    ],
    "year": [
        ("{X} இந்தத் திட்டம் தொடங்கப்பட்டது.", "il"),
        ("இந்த அணை {X} கட்டப்பட்டது.", "il"),
        ("{X} முதல் இந்தச் சட்டம் அமலில் உள்ளது.", None),
        ("{X} ஆண்டு நடந்த தேர்தலில் அவர் வெற்றி பெற்றார்.", "aam"),
        ("{X} பிறகு இந்த விழா நடத்தப்படவில்லை.", "kku"),
        ("அவர் {X} ஓய்வு பெற்றார்.", "il"),
        ("{X} இந்த நிறுவனம் இயங்கி வருகிறது.", "ilirunthu"),
    ],
    "unit": [
        ("சென்னையில் வெப்பநிலை {X} பதிவானது.", "aaga"),
        ("நேற்று {X} மழை பதிவாகியுள்ளது.", None),
        ("கிராமத்திலிருந்து நகரம் {X} தொலைவில் உள்ளது.", None),
        ("ஒவ்வொரு குடும்பத்துக்கும் {X} அரிசி வழங்கப்படும்.", None),
        ("குழந்தைக்கு {X} மருந்து கொடுக்க வேண்டும்.", None),
        ("புதிய சாலை {X} நீளம் கொண்டது.", None),
        ("வெப்பநிலை {X} தாண்டியது.", "ai"),
        ("அவர் {X} ஓட்டப் பந்தயத்தில் தங்கம் வென்றார்.", None),
        ("இந்தக் கிராமத்தில் {X} நிலம் பாசன வசதி பெறுகிறது.", None),
        ("புதிய மின் நிலையம் {X} மின்சாரம் உற்பத்தி செய்யும்.", None),
    ],
    "range": [
        ("இந்தப் பணிக்கு {X} பேர் தேவைப்படுவார்கள்.", None),
        ("விலை {X} உயர வாய்ப்புள்ளது.", None),
        ("குழந்தைகள் தினமும் {X} மணி நேரம் தூங்க வேண்டும்.", None),
        ("இந்த வீடுகளின் விலை {X} வரை இருக்கும்.", None),
        ("{X} வயதுக்குட்பட்டவர்கள் விண்ணப்பிக்கலாம்.", None),
        ("வெப்பநிலை {X} இருக்கும் என்று எதிர்பார்க்கப்படுகிறது.", None),
        ("இந்தக் கோயில் {X} நூற்றாண்டில் கட்டப்பட்டது.", "aam"),
    ],
    "cricket": [
        ("முதலில் பேட் செய்த இந்திய அணி {X} எடுத்தது.", None),
        ("ஆட்ட நேர முடிவில் ஆஸ்திரேலியா {X} எடுத்திருந்தது.", None),
        ("சென்னை அணி தனது இன்னிங்ஸில் {X} குவித்தது.", None),
        ("மழையால் ஆட்டம் நிறுத்தப்பட்டபோது இலங்கை {X} எடுத்திருந்தது.", None),
    ],
    "multi": [
        ("இந்த ஆண்டு {A} மாணவர்கள் தேர்வு எழுதினர்; அவர்களில் {B} தேர்ச்சி பெற்றனர்.", None),
        ("{A} முதல் பெட்ரோல் விலை லிட்டருக்கு {B} உயர்த்தப்படுகிறது.", None),
        ("{A} மதிப்பிலான திட்டத்தால் {B} பேருக்கு வேலை கிடைக்கும்.", None),
        ("வெப்பநிலை {A} பதிவான நிலையில், {B} மக்கள் பாதிக்கப்பட்டனர்.", None),
    ],
    "fraction": [
        ("ஒவ்வொரு குடும்பத்துக்கும் {X} கிலோ சர்க்கரை வழங்கப்படும்.", None),
        ("இந்தச் செடி ஓர் ஆண்டில் {X} அடி வரை வளரும்.", None),
        ("நிலத்தின் {X} பங்கு விவசாயத்துக்குப் பயன்படுகிறது.", None),
        ("ஒரு நாளைக்கு {X} லிட்டர் பால் போதுமானது என மருத்துவர்கள் கூறுகின்றனர்.", None),
    ],
    "score": [
        ("இறுதிப் போட்டியில் இந்திய அணி {X} என்ற கோல் கணக்கில் வெற்றி பெற்றது.", None),
        ("அரையிறுதியில் சென்னை அணி {X} என்ற செட் கணக்கில் தோல்வியடைந்தது.", None),
        ("கடைசியாக நடந்த போட்டியில் பிரேசில் {X} வென்றது.", "aaga"),
        ("கபடிப் போட்டியில் தமிழக அணி {X} என்ற புள்ளிக் கணக்கில் தோற்றது.", None),
    ],
    "trainno": [
        ("{X} நீலகிரி விரைவுவண்டி இன்று இரவு தாமதமாகப் புறப்படும்.", None),
        ("வண்டி எண் {X} கோவை எக்ஸ்பிரஸ் ரத்து செய்யப்பட்டுள்ளது.", None),
        ("{X} என்ற வண்டி எண்ணுடன் இயங்கும் இந்த ரயில் மதுரை வழியாகச் செல்கிறது.", None),
    ],
    "alnum": [
        ("காவலர்களுக்கு ஏகே-{X} ரக துப்பாக்கிகள் வழங்கப்பட்டன.", None),
        ("மிக்-{X} போர் விமானம் பயிற்சியின்போது விபத்துக்குள்ளானது.", None),
        ("பிஎஸ்எல்வி-சி{X} ராக்கெட் வெற்றிகரமாக ஏவப்பட்டது.", None),
        ("அவர் தனது முதல் டி{X}ப போட்டியில் அறிமுகமானார்.", None),
    ],
    "slash": [
        ("அவர் {X} பருவத்தில் அணியின் தலைவராக இருந்தார்.", None),
        ("அலுவலகம் {X}, பெரியார் சாலை என்ற முகவரியில் இயங்குகிறது.", None),
        ("ராக்கெட் ஏவுதளம் {X} இருந்து ஏவப்பட்டது.", "ilirunthu"),
        ("கோடை சிறப்பு ரயில்கள் {X} என்ற எண்களுடன் இயக்கப்படும்.", None),
        ("{X} தாக்குதலுக்குப் பிறகு விமான நிலையங்களில் சோதனை கடுமையாக்கப்பட்டது.", None),
        ("விமர்சகர்கள் இந்தப் படத்துக்கு {X} மதிப்பெண் வழங்கினர்.", None),
        ("இந்தக் குழாயின் விட்டம் {X} அங்குலம் ஆகும்.", None),
        ("சிமெண்ட், மணல், ஜல்லி {X} என்ற விகிதத்தில் கலக்கப்பட வேண்டும்.", None),
    ],
    "hyphen": [
        ("இந்த நூலின் முதல் பகுதி - {X} பாடல்கள் கொண்டது.", None),
        ("தேசிய நெடுஞ்சாலை {X} விரிவாக்கப் பணிகள் தொடங்கின.", None),
        ("இந்த நொதி {X} என்று அழைக்கப்படுகிறது.", None),
    ],
    "latin": [
        ("NASA அனுப்பிய விண்கலம் {X} கிலோமீட்டர் பயணம் செய்தது.", None),
        ("GDP வளர்ச்சி {X} குறைந்தது என IMF தெரிவித்தது.", "aaga"),
        ("WHO அறிக்கையின்படி {X} புதிய நோயாளிகள் கண்டறியப்பட்டனர்.", None),
    ],
    "latincode": [
        ("வளிமண்டலத்தில் CO2 அளவு தொடர்ந்து அதிகரித்து வருகிறது.", None),
        ("இந்திய விமானப்படை புதிய Su-30MKI விமானங்களை வாங்கியது.", None),
        ("COVID-19 பரவல் காரணமாகப் பள்ளிகள் மூடப்பட்டன.", None),
    ],
    "nochange": [
        ("முதலமைச்சர் இன்று புதிய திட்டங்களைத் தொடங்கி வைத்தார்.", None),
        ("கனமழை காரணமாக பள்ளிகளுக்கு விடுமுறை அறிவிக்கப்பட்டுள்ளது.", None),
        ("இந்திய அணி இறுதிப் போட்டிக்குத் தகுதி பெற்றது.", None),
        ("விவசாயிகளுக்கு இலவச மின்சாரம் தொடர்ந்து வழங்கப்படும்.", None),
        ("புதிய திரைப்படம் அடுத்த வாரம் வெளியாகிறது.", None),
        ("மருத்துவமனையில் கூடுதல் படுக்கைகள் அமைக்கப்பட்டுள்ளன.", None),
    ],
}
# The kind a hand template asks for (LLM templates carry theirs in templates.jsonl).
HAND_HINT = {
    "செயற்கைக்கோள் {X} உலக நேரப்படி ஏவப்பட்டது.": "seconds",
    "இந்தப் பகுதியின் நேரம் ஒ.ச.நே {X} ஆகும்.": "utc",
    "நிகழ்ச்சி தினமும் இரவு {X} ஒளிபரப்பாகிறது.": "plain",
    "மாதச் சம்பளம் ரூபாய் {X} என நிர்ணயிக்கப்பட்டது.": "wordfirst",
    "இந்தக் கிராமத்தில் {X} நிலம் பாசன வசதி பெறுகிறது.": "area",
    "புதிய மின் நிலையம் {X} மின்சாரம் உற்பத்தி செய்யும்.": "energy",
    "இந்தக் கோயில் {X} நூற்றாண்டில் கட்டப்பட்டது.": "century",
    "கபடிப் போட்டியில் தமிழக அணி {X} என்ற புள்ளிக் கணக்கில் தோற்றது.": "points",
    "அவர் தனது முதல் டி{X}ப போட்டியில் அறிமுகமானார்.": "mixed",
    "அவர் {X} பருவத்தில் அணியின் தலைவராக இருந்தார்.": "season",
    "அலுவலகம் {X}, பெரியார் சாலை என்ற முகவரியில் இயங்குகிறது.": "address",
    "ராக்கெட் ஏவுதளம் {X} இருந்து ஏவப்பட்டது.": "pad",
    "கோடை சிறப்பு ரயில்கள் {X} என்ற எண்களுடன் இயக்கப்படும்.": "trainpair",
    "{X} தாக்குதலுக்குப் பிறகு விமான நிலையங்களில் சோதனை கடுமையாக்கப்பட்டது.": "idiom",
    "விமர்சகர்கள் இந்தப் படத்துக்கு {X} மதிப்பெண் வழங்கினர்.": "rating",
    "இந்தக் குழாயின் விட்டம் {X} அங்குலம் ஆகும்.": "mixedfrac",
    "சிமெண்ட், மணல், ஜல்லி {X} என்ற விகிதத்தில் கலக்கப்பட வேண்டும்.": "ratio",
    "இந்த நூலின் முதல் பகுதி - {X} பாடல்கள் கொண்டது.": "dashlist",
    "தேசிய நெடுஞ்சாலை {X} விரிவாக்கப் பணிகள் தொடங்கின.": "road",
    "இந்த நொதி {X} என்று அழைக்கப்படுகிறது.": "name",
    "NASA அனுப்பிய விண்கலம் {X} கிலோமீட்டர் பயணம் செய்தது.": "cardinal",
    "GDP வளர்ச்சி {X} குறைந்தது என IMF தெரிவித்தது.": "percent",
    "WHO அறிக்கையின்படி {X} புதிய நோயாளிகள் கண்டறியப்பட்டனர்.": "cardinal",
}

GATE_CLASSES = ["cardinal", "rupee", "dollar", "percent", "date", "phone"]
HELD_OUT_CLASSES = ["cricket"]  # the `class` eval split: hand cricket carriers (cricket itself is now trained, C11)

# Units (C5, C6). spoken unit -> (category, abbreviations read as the spoken unit, word forms copied verbatim,
# (lo, hi, share of decimals)). A word form written on the figure is copied: 12 கிலோமீற்றர் -> பன்னிரண்டு கிலோமீற்றர்.
UNIT_TABLE: dict[str, tuple[str, list[str], list[str], tuple[int, int, float]]] = {
    "கிலோமீட்டர்": ("length", ["கி.மீ.", "கி.மீ", "கிமீ", "km"], ["கிலோமீட்டர்", "கிலோ மீட்டர்", "கிலோமீற்றர்"], (1, 800, 0.3)),
    "மீட்டர்": ("length", ["மீ.", "m"], ["மீட்டர்", "மீற்றர்", "மீட்டர்கள்"], (2, 9000, 0.15)),
    "சென்டிமீட்டர்": ("length", ["செ.மீ.", "செ.மீ", "செமீ", "cm"], ["சென்டிமீட்டர்", "சென்டி மீட்டர்", "சதம மீற்றர்"], (1, 300, 0.3)),
    "மில்லிமீட்டர்": ("length", ["மி.மீ.", "மி.மீ", "mm"], ["மில்லிமீட்டர்", "மில்லி மீட்டர்", "மில்லிமீற்றர்"], (1, 250, 0.3)),
    "மைக்ரோமீட்டர்": ("length", ["µm", "μm"], ["மைக்ரோமீட்டர்", "மைக்ரோ மீட்டர்"], (1, 500, 0.2)),
    "நானோமீட்டர்": ("length", ["nm"], ["நானோமீட்டர்", "நானோ மீட்டர்"], (1, 900, 0.1)),
    "மில்லிமீட்டர் பாதரசம்": ("pressure", ["mmHg", "mm Hg", "மி.மீ. பாதரசம்"], [], (40, 220, 0.05)),
    "அடி": ("length", ["ft"], ["அடி", "அடிகள்"], (2, 30000, 0.1)),
    "அங்குலம்": ("length", ["அங்."], ["அங்குலம்", "அங்குலங்கள்"], (1, 100, 0.2)),
    "மைல்": ("length", [], ["மைல்", "மைல்கள்"], (1, 900, 0.2)),
    "சதுர கிலோமீட்டர்": ("area", ["ச.கி.மீ.", "சதுர கி.மீ.", "km²", "sq km"], ["சதுர கிலோமீட்டர்", "சதுர கிலோமீற்றர்"], (1, 90000, 0.1)),
    "சதுர மீட்டர்": ("area", ["ச.மீ.", "m²", "sq m"], ["சதுர மீட்டர்"], (5, 50000, 0.1)),
    "சதுர அடி": ("area", ["ச.அடி", "sq ft"], ["சதுர அடி"], (100, 500000, 0.0)),
    "ஏக்கர்": ("area", [], ["ஏக்கர்"], (1, 5000, 0.2)),
    "ஹெக்டேர்": ("area", ["ha"], ["ஹெக்டேர்", "எக்டேர்"], (1, 90000, 0.2)),
    "லிட்டர்": ("volume", ["லி.", "L"], ["லிட்டர்", "லீட்டர்", "இலிட்டர்"], (1, 5000, 0.2)),
    "மில்லிலிட்டர்": ("volume", ["மி.லி.", "மி.லி", "ml", "mL"], ["மில்லிலிட்டர்"], (1, 1000, 0.1)),
    "கன மீட்டர்": ("volume", ["m³", "க.மீ."], ["கன மீட்டர்"], (1, 90000, 0.1)),
    "கன அடி": ("volume", [], ["கன அடி"], (100, 90000, 0.0)),
    "கிலோ": ("mass", ["kg", "கி.கி."], ["கிலோ"], (1, 100, 0.2)),
    "கிலோகிராம்": ("mass", [], ["கிலோகிராம்", "கிலோ கிராம்"], (1, 500, 0.2)),
    "கிராம்": ("mass", ["g"], ["கிராம்"], (1, 1000, 0.3)),
    "மில்லிகிராம்": ("mass", ["mg", "மி.கி."], ["மில்லிகிராம்"], (1, 1000, 0.1)),
    "மைக்ரோகிராம்": ("mass", ["µg", "μg"], ["மைக்ரோகிராம்"], (1, 500, 0.1)),
    "டன்": ("mass", [], ["டன்", "டன்கள்", "தொன்", "மெட்ரிக் டன்"], (1, 900000, 0.2)),
    "குவிண்டால்": ("mass", [], ["குவிண்டால்"], (1, 5000, 0.1)),
    "டிகிரி செல்சியஸ்": ("temperature", ["°C", "°C", "° C", "°செ", "° செ", "℃"], ["டிகிரி செல்சியஸ்"], (10, 48, 0.4)),
    "டிகிரி ஃபாரன்ஹீட்": ("temperature", ["°F", "° F", "℉"], ["டிகிரி ஃபாரன்ஹீட்"], (50, 115, 0.3)),
    "கெல்வின்": ("temperature", ["K", "K", "k"], ["கெல்வின்"], (2, 6000, 0.2)),
    "வாட்": ("energy", ["W"], ["வாட்"], (1, 2000, 0.1)),
    "கிலோவாட்": ("energy", ["kW"], ["கிலோவாட்"], (1, 5000, 0.1)),
    "மெகாவாட்": ("energy", ["MW", "மெ.வா."], ["மெகாவாட்"], (1, 20000, 0.1)),
    "ஜிகாவாட்": ("energy", ["GW"], ["ஜிகாவாட்"], (1, 500, 0.2)),
    "கிலோவாட் மணி": ("energy", ["kWh"], [], (1, 9000, 0.1)),
    "யூனிட்": ("energy", [], ["யூனிட்", "யூனிட்டுகள்"], (1, 5000, 0.0)),
    "வோல்ட்": ("energy", ["V"], ["வோல்ட்"], (1, 1000, 0.1)),
    "கிலோவோல்ட்": ("energy", ["kV"], ["கிலோவோல்ட்"], (11, 765, 0.0)),
    "கிலோகலோரி": ("energy", ["kcal"], ["கிலோகலோரி"], (50, 3000, 0.0)),
    "மில்லியாம்பியர் மணி": ("data", ["mAh"], [], (1000, 7000, 0.0)),
    "ஹெர்ட்ஸ்": ("data", ["Hz"], ["ஹெர்ட்ஸ்"], (50, 240, 0.0)),
    "மெகாஹெர்ட்ஸ்": ("data", ["MHz"], ["மெகாஹெர்ட்ஸ்"], (88, 2600, 0.2)),
    "ஜிகாஹெர்ட்ஸ்": ("data", ["GHz"], ["ஜிகாஹெர்ட்ஸ்"], (1, 6, 0.5)),
    "மெகாபைட்": ("data", ["MB"], ["மெகாபைட்"], (1, 900, 0.1)),
    "ஜிகாபைட்": ("data", ["GB"], ["ஜிகாபைட்"], (1, 1024, 0.1)),
    "டெராபைட்": ("data", ["TB"], ["டெராபைட்"], (1, 100, 0.1)),
    "மெகாபிக்சல்": ("data", ["MP"], ["மெகாபிக்சல்"], (2, 200, 0.1)),
}
# A degree sign written with a word: the sign reads டிகிரி and the word is copied (° செல்சியசு -> டிகிரி செல்சியசு).
DEGREE_WORDS = {"டிகிரி செல்சியஸ்": ["° செல்சியஸ்", "° செல்சியசு", "°செல்சியஸ்", "° சென்டிகிரேட்", "பாகை செல்சியசு"],
                "டிகிரி ஃபாரன்ஹீட்": ["° ஃபாரன்ஹீட்", "°ஃபாரன்ஹீட்"]}
UNIT_WEIGHT = {"கிலோமீட்டர்": 3, "மீட்டர்": 3, "அடி": 2, "அங்குலம்": 3, "நானோமீட்டர்": 2, "சென்டிமீட்டர்": 2, "கிலோ": 3, "டன்": 2,
               "லிட்டர்": 3, "கிலோகிராம்": 3, "கிராம்": 2, "டிகிரி செல்சியஸ்": 4, "ஏக்கர்": 2, "மெகாவாட்": 2}  # how often a category draws each unit
UNIT_CATEGORIES = sorted({c for c, *_ in UNIT_TABLE.values()})
UNITS = {u: abbr + words for u, (_, abbr, words, _) in UNIT_TABLE.items()}  # every written form of a unit
unit_hint: dict[str, str] = dict(HAND_HINT)  # template -> unit or kind, for LLM-drafted and hand templates
UNIT_FOR_TEMPLATE = {"இரத்த அழுத்த": "மில்லிமீட்டர் பாதரசம்", "வெப்பநிலை": "டிகிரி செல்சியஸ்", "மழை": "மில்லிமீட்டர்", "தொலைவில்": "கிலோமீட்டர்",
                     "அரிசி": "கிலோ", "மருந்து": "மில்லிலிட்டர்", "நீளம்": "கிலோமீட்டர்", "ஓட்டப்": "மீட்டர்"}
UNIT_ALIAS = {"மில்லி": "மில்லிலிட்டர்"}  # C5: மி.லி. reads மில்லிலிட்டர்


VARIANT: list[str | None] = [None]  # the draw's variant (build_sets TRAIN_MIX "class:variant"), read by the makers


def variant() -> str | None:
    return VARIANT[0]


@dataclass
class Item:
    cls: str
    written: str
    spoken: str
    values: list[str] = field(default_factory=list)
    accept: list[str] = field(default_factory=list)
    nums: list[str] = field(default_factory=list)


def _n(*vals) -> list[str]:
    """Spoken values as strings: a figure the gold reading speaks, for selfcheck.py."""
    return [format(Decimal(str(v)).normalize(), "f") for v in vals]


# ---------------------------------------------------------------------------------------------
# number formatting on the written side
# ---------------------------------------------------------------------------------------------

def group_indian(n: int) -> str:
    s = str(n)
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    return ",".join([head, *parts, tail]) if head else ",".join([*parts, tail])


def group_western(n: int) -> str:
    return f"{n:,}"


def written_int(rng: random.Random, n: int, style: str = "indian") -> str:
    if n < 1000:
        return str(n)
    r = rng.random()
    if r < 0.25:
        return str(n)
    if style == "indian":
        return group_western(n) if r < 0.45 and n >= 10000 else group_indian(n)
    return group_indian(n) if r < 0.4 and n >= 100000 else group_western(n)


def magnitude(rng: random.Random, lo: int, hi: int) -> int:
    """Log-uniform integer in [lo, hi], rounded the way real figures are."""
    digits = rng.uniform(len(str(lo)) - 1, len(str(hi)))
    n = max(lo, min(hi, int(10 ** digits)))
    if n >= 1000 and rng.random() < 0.6:
        q = 10 ** (len(str(n)) - rng.choice([1, 2, 2, 3]))
        n = max(lo, n // q * q)
    return n


def long_int(rng: random.Random) -> tuple[int, str]:
    """F7: a 6-10 digit integer, unrounded, written with no separator or Western grouping (2,151,400)."""
    k = rng.randint(6, 10)
    n = rng.randint(10 ** (k - 1), 10 ** k - 1)
    if n >= 10 ** 6 and rng.random() < 0.45:
        return n, group_western(n)
    return n, str(n) if rng.random() < 0.75 else group_indian(n)


def rand_decimal(rng: random.Random, lo: int, hi: int, places: int | None = None) -> Decimal:
    """A decimal in [lo, hi] with 1-3 places as written (4.06, 72.87, 1108.900): zeros kept, read digit by digit."""
    p = places or rng.choice([1, 1, 2, 2, 3])
    return Decimal(rng.randint(lo * 10**p + 1, hi * 10**p)).scaleb(-p)


SMALL_MONEY = ("விலை", "கட்டண", "டிக்கெட்", "மருந்து", "அபராத", "சவரன", "லிட்டர", "கிலோ", "ஊதிய", "உதவித்தொகை", "சம்பள")
LARGE_MONEY = ("திட்ட", "நிதி", "ஒதுக்கீ", "முதலீ", "வருவாய", "ஒப்பந்த", "நிறுவன", "பட்ஜெட", "கடன", "இழப்ப", "மதிப்பீ",
               "ஏற்றுமதி", "இறக்குமதி", "சந்தை", "லாப")


def money_band(template: str) -> str:
    """'small' (a price, a fine), 'large' (a budget, a deal) or 'any', from the carrier's words."""
    if any(k in template for k in SMALL_MONEY):
        return "small"
    if any(k in template for k in LARGE_MONEY):
        return "large"
    return "any"


def noun_follows(template: str, slot: str = "{X}") -> bool:
    """The slot is followed by a content word: an attributive ஒரு reading fits there (21 பேர், not 21 என்ற)."""
    tail = template.split(slot, 1)[1] if slot in template else ""
    m = re.match(r" ([஀-௿]+)", tail)
    return bool(m) and not m.group(1).startswith(FUNCTION_WORDS)


def attach(written: str, tag: str | None, rng: random.Random) -> str:
    """The written slot with its case suffix (C1). A Tamil word at the end of the slot (a unit, a scale) takes the
    suffix the way Tamil writes it (கிலோமீட்டருக்கு) or hyphenated or apart; a figure or sign takes any form."""
    if not tag:
        return written
    if "\u0b80" <= written[-1] <= "\u0bff":
        head, _, last = written.rpartition(" ")
        apart = [f for f in WRITTEN_SUFFIX[tag] if f[0] in " -" and not f.lstrip(" -").startswith(("க்", "ல", "ற", "ய"))]
        if apart and rng.random() < 0.3:
            return written + rng.choice(apart)
        fig, word = re.match(r"(.*?)([\u0b80-\u0bff]*)$", last).groups()  # 212தொன்: inflect the word, not the figure
        return f"{head + ' ' if head else ''}{fig}{inflect(word, tag)}"
    return written + rng.choice(WRITTEN_SUFFIX[tag])


def W(n: int) -> str:
    return to_words(n)


def ordinal(n: int) -> str:
    return sandhi(to_words(n), "ஆம்")


def frac_reading(a: int | Decimal, b: int, attributive_a: bool, tag: str | None = None) -> str:
    """a/b read as 'b-இல் a': 3/5 -> ஐந்தில் மூன்று; a decimal a keeps புள்ளி: 6.5/9 -> ஒன்பதில் ஆறு புள்ளி ஐந்து."""
    a_words = decimal_words(a) if isinstance(a, Decimal) and a != int(a) else to_words(int(a))
    if attributive_a and not tag:
        a_words = attributive(a_words)
    return f"{inflect(to_words(b), 'il')} {inflect(a_words, tag)}"


# ---------------------------------------------------------------------------------------------
# classes: each returns (written slot with its suffix, spoken slot with the suffix moved, values, alts, nums)
# ---------------------------------------------------------------------------------------------

def make_cardinal(rng, tag, template="", lo=2, hi=50_00_000):
    if rng.random() < 0.15:
        n, written = long_int(rng)
    else:
        n = magnitude(rng, lo, hi)
        written = written_int(rng, n)
    plain = to_words(n)
    if tag:
        return attach(written, tag, rng), inflect(plain, tag), [str(n)], [], _n(n)
    spoken = attributive(plain) if noun_follows(template) else plain
    return written, spoken, [str(n)], [plain] if spoken != plain else [], _n(n)


def make_rupee(rng, tag, template=""):
    if unit_hint.get(template) == "wordfirst":  # C8: ரூபாய் 5000 -> ரூபாய் ஐந்தாயிரம் (the word stays first)
        if rng.random() < 0.25:
            scale = rng.choice(["லட்சம்", "கோடி", "ஆயிரம்"])
            k = rng.randint(1, 99)
            value = k * {"லட்சம்": 10**5, "கோடி": 10**7, "ஆயிரம்": 1000}[scale]
            if scale == "ஆயிரம்":
                return f"{k} {inflect(scale, tag)}", inflect(to_words(value), tag), [str(value)], [], _n(value)
            return (f"{k} {inflect(scale, tag)}", f"{attributive(to_words(k))} {inflect(scale, tag)}", [str(value)], [],
                    _n(value))
        n = magnitude(rng, 10, 99_99_999)
        return attach(written_int(rng, n), tag, rng), inflect(to_words(n), tag), [str(n)], [], _n(n)
    band = money_band(template)
    r = rng.random()
    if variant() == "partial" or (band != "small" and r < 0.03):  # ரூ. 98 கோடியே 88 லட்சம், ₹2 லட்சத்து 50 ஆயிரம்
        sym = rng.choice(["₹", "ரூ.", "ரூ. ", "ரூ "])
        if rng.random() < 0.6:
            a, b = magnitude(rng, 1, 999), rng.randint(1, 99)
            written, value = f"{sym}{a} கோடியே {b} லட்சம்", a * 10 ** 7 + b * 10 ** 5
        else:
            a, b = rng.randint(1, 99), rng.randint(1, 99)
            written, value = f"{sym}{a} {rng.choice(['லட்சத்து', 'இலட்சத்து'])} {b} ஆயிரம்", a * 10 ** 5 + b * 1000
        spoken = to_words(value).replace("இலட்ச", "லட்ச")
        if "இலட்சத்து" in written:
            spoken = spoken.replace("லட்சத்து", "இலட்சத்து")  # the source's spelling of the scale word is kept
        if tag:
            written = f"{written[:-len(written.split()[-1])]}{inflect(written.split()[-1], tag)}"
        return written, f"{spoken} {inflect('ரூபாய்', tag)}", [str(value)], [f"ரூபாய் {inflect(spoken, tag)}"], _n(value)
    if band == "large" and r < 0.6 or band == "any" and r < 0.3:  # ₹500 கோடி, ரூ.2.5 லட்சம்
        scale = rng.choice(list(RUPEE_SCALES))
        expanded = []
        if rng.random() < 0.3:
            num = rand_decimal(rng, 1, 99 if scale == "லட்சம்" else 999, rng.choice([1, 1, 2]))
            amount, spoken_num = str(num), decimal_words(num)
            value = int(num * 10 ** RUPEE_SCALES[scale])
            full = attributive(to_words(value))
            expanded = [f"{full} {inflect('ரூபாய்', tag)}", f"ரூபாய் {inflect(full, tag)}"]
        else:
            k = magnitude(rng, 1, 9999 if scale == "கோடி" else 99)
            amount, spoken_num = written_int(rng, k), attributive(to_words(k))
            value = k * 10 ** RUPEE_SCALES[scale]
        sym = rng.choice(["₹", "₹", "ரூ.", "ரூ. "])
        word = "இலட்சம்" if scale == "லட்சம்" and rng.random() < 0.25 else scale  # the source's spelling is kept
        written = f"{sym}{amount} {inflect(word, tag)}"
        spoken = f"{spoken_num} {word} {inflect('ரூபாய்', tag)}"
        return (written, spoken, [f"{amount}e{RUPEE_SCALES[scale]}"],
                [f"ரூபாய் {spoken_num} {inflect(word, tag)}", *expanded], _n(value))
    if band != "large" and r < 0.42:  # ₹18 ஆயிரம் -> பதினெட்டாயிரம் ரூபாய்
        k = rng.randint(2, 99)
        sym = rng.choice(["₹", "₹", "ரூ.", "ரூ. "])
        full = to_words(k * 1000)
        return (f"{sym}{k} {inflect('ஆயிரம்', tag)}", f"{full} {inflect('ரூபாய்', tag)}", [str(k * 1000)],
                [f"ரூபாய் {inflect(full, tag)}"], _n(k * 1000))
    sym = rng.choice(["₹", "₹", "₹", "ரூ.", "ரூ. ", "Rs.", "Rs ", "Rs. "])
    lo, hi = {"small": (20, 50_000), "large": (10_00_000, 99_99_99_999), "any": (5, 99_99_99_999)}[band]
    n = magnitude(rng, lo, hi)
    if band != "large" and r > 0.85 and n < 10000:  # ₹12.50 -> பன்னிரண்டு ரூபாய் ஐம்பது பைசா
        paise = rng.choice([25, 50, 75, rng.randint(1, 99)])
        written = attach(f"{sym}{n}.{paise:02d}", tag, rng)
        spoken = f"{attributive(to_words(n))} ரூபாய் {inflect(attributive(to_words(paise)) + ' பைசா', tag)}"
        return written, spoken, [f"{n}.{paise:02d}"], [], _n(n, paise)
    word = rng.choice(["ரூபாய்"] * 4 + ["ரூபா"])  # 5,000 ரூபாய்க்கு / 5000 ரூபா: already a word, only the figure changes
    if rng.random() < 0.18:
        written = f"{written_int(rng, n)} {inflect(word, tag)}"
        return written, f"{attributive(to_words(n))} {inflect(word, tag)}", [str(n)], [], _n(n)
    written = attach(f"{sym}{written_int(rng, n)}", tag, rng)
    spoken = f"{attributive(to_words(n))} {inflect('ரூபாய்', tag)}"
    return written, spoken, [str(n)], [f"ரூபாய் {inflect(to_words(n), tag)}"], _n(n)


def _money(rng, tag, symbols, words):
    """A currency symbol or word with an amount: $48 பில்லியன், €2.5 மில்லியன், A$26,000, 500 டாலர்கள்."""
    sym, cur = rng.choice(symbols)
    if rng.random() < 0.55:
        scale = rng.choice(["மில்லியன்", "பில்லியன்", "பில்லியன்", "டிரில்லியன்"])
        if rng.random() < 0.35:
            num = rand_decimal(rng, 1, 99, rng.choice([1, 1, 2]))
            amount, spoken_num, value = str(num), decimal_words(num), num
        else:
            k = magnitude(rng, 1, 999)
            amount, spoken_num, value = str(k), attributive(to_words(k)), k
        if tag is None and rng.random() < 0.12:  # $463 million: a Latin scale word is copied (C3)
            latin = {"மில்லியன்": "million", "பில்லியன்": "billion", "டிரில்லியன்": "trillion"}[scale]
            latin = latin if rng.random() < 0.8 else latin.capitalize()
            return (f"{sym}{amount} {latin}", f"{spoken_num} {latin} {cur}", [f"{amount}e{DOLLAR_SCALES[scale]}"],
                    [f"{cur} {spoken_num} {latin}"], _n(value))
        written = f"{sym}{amount} {inflect(scale, tag)}"
        spoken = f"{spoken_num} {scale} {inflect(cur, tag)}"
        return written, spoken, [f"{amount}e{DOLLAR_SCALES[scale]}"], [f"{cur} {spoken_num} {inflect(scale, tag)}"], _n(value)
    if rng.random() < 0.08:  # US$1,139.9 -> ஆயிரத்து நூற்று முப்பத்தொன்பது புள்ளி ஒன்பது டாலர்
        num = rand_decimal(rng, 1000, 99999, rng.choice([1, 2]))
        written = attach(f"{sym}{int(num):,}.{str(num).split('.')[1]}", tag, rng)
        return written, f"{decimal_words(num)} {inflect(cur, tag)}", [str(num)], [], _n(num)
    n = magnitude(rng, 1, 9_999_999)
    if rng.random() < 0.2:  # 28,553 அமெரிக்க டொலர்: the currency is already a word and keeps its spelling
        cur = rng.choice(words)
        return (f"{written_int(rng, n, 'western')} {inflect(cur, tag)}", f"{attributive(to_words(n))} {inflect(cur, tag)}",
                [str(n)], [], _n(n))
    written = attach(f"{sym}{written_int(rng, n, 'western')}", tag, rng)
    spoken = f"{attributive(to_words(n))} {inflect(cur, tag)}"
    return written, spoken, [str(n)], [f"{cur} {inflect(to_words(n), tag)}"], _n(n)


def make_dollar(rng, tag, template=""):
    return _money(rng, tag, DOLLAR_SYMBOLS, ["டாலர்", "டொலர்", "அமெரிக்க டாலர்", "அமெரிக்க டொலர்", "டாலர்கள்"])


def make_currency(rng, tag, template=""):
    return _money(rng, tag, FOREIGN_SYMBOLS, CURRENCY_WORDS)


def make_percent(rng, tag, template=""):
    if rng.random() < 0.45:
        num = rand_decimal(rng, 0, 99, rng.choice([1, 2, 2]))
        amount, spoken_num = str(num), decimal_words(num)
    else:
        k = rng.randint(1, 100)
        amount, spoken_num = str(k), attributive(to_words(k))
    r = rng.random()
    if r < 0.15:  # the word is written: 38.5 சதவீதமும், 12 விழுக்காடு
        word = rng.choice(["சதவீதம்", "சதவீதம்", "விழுக்காடு", "சதவிகிதம்"])
        return f"{amount} {inflect(word, tag)}", f"{spoken_num} {inflect(word, tag)}", [amount], [], _n(amount)
    if tag in PERCENT_SUFFIX and r < 0.3:
        written = f"{amount}%{rng.choice(PERCENT_SUFFIX[tag])}"
    else:
        written = attach(f"{amount}%", tag, rng)
    return written, f"{spoken_num} {inflect('சதவீதம்', tag)}", [amount], [], _n(amount)


def _month_word(rng: random.Random, m: int) -> str:
    """A month the source writes as a word: the standard spelling or one of its variants (C7)."""
    std = MONTHS[m - 1]
    if MONTH_ABBR[std] and rng.random() < 0.1:
        return rng.choice(MONTH_ABBR[std])
    return rng.choice(MONTH_SPELLINGS[std]) if MONTH_SPELLINGS[std] and rng.random() < 0.3 else std


def make_date(rng, tag, template=""):
    y, m, d = rng.randint(1947, 2030) if rng.random() < 0.85 else rng.randint(1800, 1946), rng.randint(1, 12), rng.randint(1, 28)
    day, year = to_words(d), to_words(y)
    style = rng.random()
    if variant() == "nth" or (variant() is None and style < 0.04):  # 7-ந் தேதி -> ஏழாம் தேதி (ந் is the colloquial ஆம்)
        mark = rng.choice(["-ந் தேதி", "-ந் தேதி", "ந் தேதி", "-ந்தேதி", "ந்தேதி", " ந் தேதி"])
        if rng.random() < 0.5:
            written, spoken = f"{d}{mark}", f"{ordinal(d)} தேதி"
            return attach(written, tag, rng), inflect(spoken, tag), [f"---{d:02d}"], [], _n(d)
        month = _month_word(rng, m)
        written, spoken = (f"{month} {d}{mark}", f"{month} {ordinal(d)} தேதி") if rng.random() < 0.6 else \
            (f"{month} மாதம் {d}{mark}", f"{month} மாதம் {ordinal(d)} தேதி")
        return attach(written, tag, rng), inflect(spoken, tag), [f"--{m:02d}-{d:02d}"], [], _n(d)
    if variant() == "iso" or (variant() is None and style < 0.06):  # 2006-08-14 (year first), 13. 2. 2018 (spaced)
        if rng.random() < 0.55:
            sep = rng.choice(["-", "-", ".", "/"])
            written, spoken = f"{y}{sep}{m:02d}{sep}{d:02d}", f"{year} {MONTHS[m - 1]} {ordinal(d)} தேதி"
        else:
            sep = rng.choice([". ", ". ", " . ", "."])
            dd, mm = (str(d), str(m)) if rng.random() < 0.7 else (f"{d:02d}", f"{m:02d}")
            written, spoken = f"{dd}{sep}{mm}{sep}{y}", f"{ordinal(d)} தேதி {MONTHS[m - 1]} {year}"
        return attach(written, tag, rng), inflect(spoken, tag), [f"{y}-{m:02d}-{d:02d}"], [], _n(d, y)
    if style < 0.38:  # 26/11/1977 -> இருபத்தாறாம் தேதி நவம்பர் ...; a numeric month reads the standard spelling (C7)
        sep = rng.choice(["/", "-", "."])
        dd, mm = (f"{d:02d}", f"{m:02d}") if rng.random() < 0.7 else (str(d), str(m))
        written, spoken = f"{dd}{sep}{mm}{sep}{y}", f"{ordinal(d)} தேதி {MONTHS[m - 1]} {year}"
        return attach(written, tag, rng), inflect(spoken, tag), [f"{y}-{m:02d}-{d:02d}"], [], _n(d, y)
    month = _month_word(rng, m)
    if style < 0.58:  # ஜூன் 20, 1954 / சூன் 20,1954 -> ... இருபது, ... (a comma between figures reads as a pause)
        comma = rng.choice([", ", ", ", ",", " , "])
        written, spoken = f"{month} {d}{comma}{y}", f"{month} {day}, {year}"
        if rng.random() < 0.15:
            written, spoken = f"{month}, {d}, {y}", f"{month}, {day}, {year}"
    elif style < 0.72:
        written, spoken = f"{d} {month} {y}", f"{day} {month} {year}"
    elif style < 0.8:  # 2014 அக்டோபர் 26 / 2010 ஆம் ஆண்டு ஜனவரி 31க்குள்
        if rng.random() < 0.5:
            written, spoken = f"{y} {month} {d}", f"{year} {month} {day}"
        else:
            written, spoken = f"{y} ஆம் ஆண்டு {month} {d}", f"{ordinal(y)} ஆண்டு {month} {day}"
    elif style < 0.88:  # செப்டம்பர் 2012
        written, spoken = f"{month} {y}", f"{month} {year}"
        return attach(written, tag, rng), inflect(spoken, tag), [f"{y}-{m:02d}"], [], _n(y)
    elif style < 0.94:  # டிசம்பர் 2 ஆம் தேதி -> டிசம்பர் இரண்டாம் தேதி
        mark = rng.choice([" ஆம் தேதி", "-ஆம் தேதி", "ஆம் தேதி", "ம் தேதி"])
        written, spoken = f"{month} {d}{mark}", f"{month} {ordinal(d)} தேதி"
        return attach(written, tag, rng), inflect(spoken, tag), [f"--{m:02d}-{d:02d}"], [], _n(d)
    else:
        written, spoken = f"{month} {d}", f"{month} {day}"
        return attach(written, tag, rng), inflect(spoken, tag), [f"--{m:02d}-{d:02d}"], [], _n(d)
    return attach(written, tag, rng), inflect(spoken, tag), [f"{y}-{m:02d}-{d:02d}"], [], _n(d, y)


def _phone_digits(rng: random.Random, n: int, first: str = "") -> str:
    """Random digits; about a third of numbers carry runs of a repeated digit (0400811, 94444 00000)."""
    out = first
    while len(out) < n:
        d = str(rng.randint(0, 9))
        out += d * (rng.choice([1, 1, 2, 3, 4]) if rng.random() < 0.35 else 1)
    return out[:n]


def make_phone(rng, tag, template=""):
    r = rng.random()
    if unit_hint.get(template) == "hotline" or variant() == "hotline":  # 108, 1077, 1930: short numbers, digit by digit
        def short() -> str:
            return rng.choice(["1", "1", "1", "0", "4"]) + _phone_digits(rng, rng.choice([2, 3, 3, 4]))
        nums_w = [short()]
        if re.search(r"எண்கள|இலக்கங்க", template) or rng.random() < 0.15:
            nums_w.append(short())
        join = rng.choice([" மற்றும் ", ", ", " அல்லது "])
        written = join.join(nums_w)
        spoken = join.join(digits_words(x) for x in nums_w)
        last = spoken.rpartition(" ")
        spoken = last[0] + last[1] + inflect(last[2], tag)
        return attach(written, tag, rng), spoken, nums_w, [], _n(*[int(c) for c in "".join(nums_w)])
    if r < 0.5:
        digits = _phone_digits(rng, 10, str(rng.choice([6, 7, 8, 9])))
        groups = [digits[:5], digits[5:]]
        prefix_w, prefix_s = rng.choice([("", ""), ("+91 ", "பிளஸ் ஒன்பது ஒன்று "), ("+91-", "பிளஸ் ஒன்பது ஒன்று ")])
        if rng.random() < 0.25:
            written = prefix_w + digits
            groups = [digits]
        else:
            written = prefix_w + rng.choice([" ", "", "-"]).join(groups)
            if written[len(prefix_w):] == digits:
                groups = [digits]
    elif r < 0.85:
        code = rng.choice(["044", "0422", "0452", "0431", "0462", "0427", "04652", "0416"])
        rest = _phone_digits(rng, 11 - len(code))
        if rng.random() < 0.4:  # 0431-0400811: code and one group
            groups = [code, rest]
            written = f"{code}-{rest}" if rng.random() < 0.7 else f"{code} {rest}"
        else:
            groups = [code, rest[:4], rest[4:]] if len(rest) == 8 else [code, rest[:3], rest[3:]]
            written = f"{groups[0]}-{groups[1]}{rng.choice([' ', ''])}{groups[2]}"
            if " " not in written:
                groups = [groups[0], groups[1] + groups[2]]
        prefix_s, digits = "", "".join(groups)
    else:
        digits = "1800" + _phone_digits(rng, 7)
        groups = [digits[:4], digits[4:7], digits[7:]]
        written = " ".join(groups)
        prefix_s = ""
    spoken_groups = [digits_words(g) for g in groups]
    spoken_groups[-1] = inflect(spoken_groups[-1], tag)
    nums = ([9, 1] if prefix_s else []) + [int(c) for c in digits]
    return attach(written, tag, rng), prefix_s + ", ".join(spoken_groups), [digits], [], _n(*nums)


def make_ordinal(rng, tag, template=""):
    n = rng.choice([rng.randint(1, 30), rng.randint(1, 30), rng.randint(31, 150), rng.choice([100, 200, 500, 1000]),
                    rng.randint(1900, 2030)])
    marker = rng.choice(["வது", "-வது", "ஆவது", "-ஆவது", " ஆவது", "ஆம்", "-ஆம்", " ஆம்", "ம்", "-ம்", " ம்"])
    written = f"{n}{marker}"
    if "ஆம்" in marker or marker.endswith("ம்"):  # நூறாம், ஆயிரமாம்: ஆம் joins the plain stem, written apart too (D1)
        alts = [f"{to_words(n)} ஆம்"] if marker in (" ஆம்", " ம்") else []
        return written, sandhi(to_words(n), "ஆம்"), [str(n)], alts, _n(n)
    return written, sandhi(to_words(n), "ஆவது"), [str(n)], [sandhi(to_words(n), "ஆம்")], _n(n)


def plural_number(words: str, end: str) -> str:
    """கள் on a number: எழுநூறுகளில், இருபதுகளில்; a final ம் turns to ங் (தொள்ளாயிரங்களில், ஆயிரங்களில்)."""
    return (words[:-2] + "ங்" if words.endswith("ம்") else words) + end


def make_year(rng, tag, template=""):
    if variant() == "roman" and tag is None:  # 1568 (MDLXVIII): the Roman form is read too
        y = rng.randint(1001, 2030)  # a lone M is not read as a numeral
        written = rng.choice([f"{y} ({roman(y)})", f"{y} ({roman(y)})", f"{y}({roman(y)})"])
        return written, written.replace(str(y), to_words(y)).replace(roman(y), to_words(y)), [str(y)], [], _n(y, y)
    y = rng.randint(1900, 2030) if rng.random() < 0.8 else rng.randint(100, 1899)
    if rng.random() < 0.05:
        y -= y % 100  # 1900 ஆம் ஆண்டுகள் -> ஆயிரத்து தொள்ளாயிரமாம்
    if tag is None and rng.random() < 0.08:  # 920, 1612,மற்றும் 1821: a list of years (punctuation copied)
        ys = sorted({rng.randint(500, 2025) for _ in range(rng.randint(2, 4))})
        if len(ys) >= 2:
            joins = [", " for _ in ys[:-1]]  # 683,696 would read as one grouped figure
            last = rng.choice([", ", " மற்றும் ", ",மற்றும் "])
            joins[-1] = last
            written = str(ys[0]) + "".join(j + str(v) for j, v in zip(joins, ys[1:]))
            spoken = to_words(ys[0]) + "".join(j + to_words(v) for j, v in zip(joins, ys[1:]))
            return written, spoken, [str(v) for v in ys], [], _n(*ys)
    if tag is None and (variant() == "decade3" or rng.random() < 0.02) and "{X} வாக்கில்" not in template:  # 700 களில்
        y = rng.choice([*range(1, 9), *range(11, 19)]) * 100  # not 900, 1000, 1900: தொள்ளாயிரங்களில் is not read back
        end = rng.choice(["களில்", "களின்", " களில்", "-களில்", "களிலும்"])
        return f"{y}{end}", plural_number(to_words(y), end.lstrip(" -")), [str(y)], [], _n(y)
    if tag is None and not re.match(r"\{X\} (ஆண்டு|வாக்கில்)", template[template.find("{X}"):]) and rng.random() < 0.12:  # 1920களில் -> ஆயிரத்து தொள்ளாயிரத்து இருபதுகளில்
        y -= y % 10
        if to_words(y).endswith("ம்"):
            y += 10  # 1900களில் would need தொள்ளாயிரங்களில், which the reader does not parse
        end = rng.choice(["களில்", "களின்", "கள்", "களிலும்", " களின்", " களில்", "-களில்"])
        return f"{y}{end}", plural_number(to_words(y), end.lstrip(" -")), [str(y)], [], _n(y)
    if tag == "aam":  # D1: 2000 ஆம் -> இரண்டாயிரமாம் (apart is accepted)
        mark = rng.choice(['ஆம்', '-ஆம்', 'ம்', ' ஆம்', '-ம்', ' ம்'])
        alts = [f"{to_words(y)} ஆம்"] if mark in (" ஆம்", " ம்") else []
        return f"{y}{mark}", sandhi(to_words(y), "ஆம்"), [str(y)], alts, _n(y)
    return attach(str(y), tag, rng), inflect(to_words(y), tag), [str(y)], [], _n(y)


def _unit_choice(rng: random.Random, template: str) -> str:
    hint = unit_hint.get(template)
    hint = UNIT_ALIAS.get(hint, hint)
    if hint in UNIT_TABLE:
        return hint
    if hint in UNIT_CATEGORIES:
        units = [u for u, v in UNIT_TABLE.items() if v[0] == hint]
        return rng.choices(units, [UNIT_WEIGHT.get(u, 1) for u in units])[0]
    found = next((u for key, u in UNIT_FOR_TEMPLATE.items() if key in template), None)
    return found or rng.choice(["கிலோமீட்டர்", "கிலோ", "டிகிரி செல்சியஸ்", "மில்லிமீட்டர்", "மில்லிலிட்டர்", "மீட்டர்",
                                "சென்டிமீட்டர்"])


PLURAL_UNITS = {"மீட்டர்", "அடி", "கிலோமீட்டர்", "சென்டிமீட்டர்"}


def unit_form(rng: random.Random, unit: str) -> tuple[str, str]:
    """(written form, spoken form): an abbreviation reads the unit in full, a written word is copied (C6)."""
    _, abbr, words, _ = UNIT_TABLE[unit]
    r = rng.random()
    if unit in DEGREE_WORDS and r < 0.2:
        w = rng.choice(DEGREE_WORDS[unit])
        if not w.startswith("°"):
            return w, w  # பாகை செல்சியசு is a Tamil unit word: copied
        return w, "டிகிரி " + w.lstrip("° ")
    if abbr and (r < 0.42 or not words):
        return rng.choice(abbr), unit
    w = rng.choice(words)
    if w in PLURAL_UNITS and rng.random() < 0.3:
        w += "கள்"  # 300 மீட்டர்கள், 30 அடிகள்: a plural unit word is copied as written
    return w, w


def make_unit(rng, tag, template=""):
    unit = _unit_choice(rng, template)
    cat, _, _, (lo, hi, dec) = UNIT_TABLE[unit]
    if "மருந்து" in template or "குழந்தை" in template:
        lo, hi = 1, 20
    w_unit, s_unit = unit_form(rng, unit)
    if cat == "temperature" and unit != "கெல்வின்" and rng.random() < 0.25:  # -50 °C -> மைனஸ் ஐம்பது டிகிரி செல்சியஸ் (C9)
        n = rng.randint(1, 80)
        written = attach(f"{rng.choice(['-', '−', '- ', '−'])}{n}{rng.choice(['', ' ']) if w_unit[0] == '°' else ' '}{w_unit}",
                         tag, rng)
        head, _, last = s_unit.rpartition(" ")
        return (written, f"மைனஸ் {attributive(to_words(n))} {head + ' ' if head else ''}{inflect(last, tag)}", [f"-{n}"], [],
                _n(n))
    if unit == "மீட்டர்" and "ஓட்ட" in template:
        num = Decimal(rng.choice([100, 200, 400, 800, 1500, 5000, 10000]))
    elif unit == "டிகிரி செல்சியஸ்":
        num = Decimal(rng.randint(150, 480)) / 10 if rng.random() < dec else Decimal(rng.randint(lo, hi))
    elif cat in ("length", "area", "mass", "volume") and hi >= 10000 and rng.random() < dec * 0.6:
        num = rand_decimal(rng, 1000, min(hi, 99999), 1)  # 1,234.5 ஹெக்டேர்
    elif rng.random() < dec:
        num = rand_decimal(rng, lo, min(hi, 999))
    else:
        num = Decimal(magnitude(rng, lo, hi))
    amount = str(num)
    spoken_num = decimal_words(num) if "." in amount else attributive(to_words(int(num)))
    if "." in amount and num >= 1000 and rng.random() < 0.6:
        amount = f"{int(num):,}.{amount.split('.')[1]}"
    if tag is None and cat in ("length", "area") and rng.random() < 0.12:  # 70 x 80 மீட்டர் -> எழுபது பை எண்பது மீட்டர்
        a, b = magnitude(rng, 5, 500), magnitude(rng, 5, 500)
        bw = attributive(to_words(b))  # the second side stands before the unit
        return (f"{a} {rng.choice(['x', 'X', '×'])} {b} {w_unit}", f"{to_words(a)} பை {bw} {s_unit}",
                [str(a), str(b)], [f"{to_words(a)}க்கு {bw} {s_unit}"], _n(a, b))
    if cat in ("length", "mass", "volume", "pressure") and rng.random() < (0.3 if cat == "pressure" else 0.1):
        # a measured span: 0.1-2 மி.மீ., 34-60 கிலோ, 30-40mmHg, 5.5-6.0 கிலோ
        b = rng.randint(max(2, lo), min(hi, 999))
        lo_v = rand_decimal(rng, 0, min(9, b - 1), 1) if rng.random() < 0.4 else Decimal(rng.randint(1, b - 1))
        if cat == "pressure":
            b = rng.randint(60, 220)
            lo_v = Decimal(rng.randint(b - 40, b - 5))
        if lo_v != int(lo_v) and rng.random() < 0.4:  # 5.5-6.0: the top keeps its written decimal
            b = Decimal(f"{rng.randint(int(lo_v) + 1, int(lo_v) + 3)}.{rng.choice([0, 0, 5, rng.randint(1, 9)])}")
            sep = "" if w_unit.isascii() and rng.random() < 0.5 else " "
            written = attach(f"{lo_v}{rng.choice(DASHES)}{b}{sep}{w_unit}", tag, rng)
            head, _, last = s_unit.rpartition(" ")
            spoken = f"{decimal_words(lo_v)} முதல் {decimal_words(b)} {head + ' ' if head else ''}{inflect(last, tag)}"
            return written, spoken, [f"{lo_v}-{b}"], [], _n(lo_v, b)
        sep = "" if w_unit.isascii() and rng.random() < 0.5 else " "
        written = attach(f"{lo_v}{rng.choice(DASHES)}{b}{sep}{w_unit}", tag, rng)
        head, _, last = s_unit.rpartition(" ")
        spoken = f"{decimal_words(lo_v)} முதல் {attributive(to_words(b))} {head + ' ' if head else ''}{inflect(last, tag)}"
        return written, spoken, [f"{lo_v}-{b}"], [], _n(lo_v, b)
    if w_unit[0] == "°":
        sep = rng.choice(["", "", " "])
    elif w_unit.isascii():
        sep = rng.choice(["", " "])
    else:
        sep = " " if rng.random() < 0.9 else ""
    written = attach(f"{amount}{sep}{w_unit}", tag, rng)
    head, _, last = s_unit.rpartition(" ")
    spoken = f"{spoken_num} {head + ' ' if head else ''}{inflect(last, tag)}"
    return written, spoken, [amount], [], _n(num)


def _year_range(rng, tag, century=False):
    """1918-1919, 2006-07, 1998-01: both years read in full (the short second year may also be read short)."""
    a = rng.randint(1800, 2025) if rng.random() < 0.85 else rng.randint(1000, 1799)
    if rng.random() < 0.08 and a < 2000:  # across a century: 1998-01 -> ... முதல் இரண்டாயிரத்து ஒன்று
        a = a // 100 * 100 + rng.choice([97, 98, 99])
    b = a + (1 if rng.random() < 0.6 else rng.randint(2, 9))
    short = rng.random() < 0.6 and b % 100 != 0
    written_b = f"{b % 100:02d}" if short else str(b)
    last = sandhi(to_words(b), "ஆம்") if tag == "aam" else inflect(to_words(b), tag)
    alts = []
    if short:
        last_short = sandhi(to_words(b % 100), "ஆம்") if tag == "aam" else inflect(to_words(b % 100), tag)
        alts.append(f"{to_words(a)} முதல் {last_short}")
    return a, written_b, f"{to_words(a)} முதல் {last}", [f"{a}-{b}"], alts, _n(a, b)


DASHES = ["-", "-", "–", " - ", " – ", "- ", " -"]


def make_range(rng, tag, template=""):
    hint = unit_hint.get(template)
    dash = rng.choice(DASHES)
    if hint == "recipe":  # கொத்தமல்லி 4-5, -> நான்கு முதல் ஐந்து (an approximate count)
        a = rng.randint(1, 8)
        b = a + rng.choice([1, 1, 1, 2])
        return f"{a}{rng.choice(['-', '-', '–'])}{b}", f"{to_words(a)} முதல் {to_words(b)}", [f"{a}-{b}"], [], _n(a, b)
    if tag is None and noun_follows(template) and (variant() == "pair" or rng.random() < 0.04) and \
            not any(k in template for k in PLAIN_RANGE_SKIP):  # 5,6 மாதங்கள் -> ஐந்து, ஆறு மாதங்கள் (a pause)
        a = rng.randint(1, 8)
        b = a + 1
        written = f"{a},{b}" if rng.random() < 0.6 else f"{a}, {b}"
        return written, f"{to_words(a)}, {attributive(to_words(b))}", [str(a), str(b)], [], _n(a, b)
    if hint == "verse":  # 14:25-33 -> பதினான்கு இருபத்தைந்து முதல் முப்பத்து மூன்று
        c, v1 = rng.randint(1, 150), rng.randint(1, 40)
        if rng.random() < 0.3:
            return attach(f"{c}:{v1}", tag, rng), f"{to_words(c)} {inflect(to_words(v1), tag)}", [f"{c}:{v1}"], [], _n(c, v1)
        v2 = v1 + rng.randint(1, 15)
        return (attach(f"{c}:{v1}-{v2}", tag, rng), f"{to_words(c)} {to_words(v1)} முதல் {inflect(to_words(v2), tag)}",
                [f"{c}:{v1}-{v2}"], [], _n(c, v1, v2))
    if hint == "monthyear":  # ஜனவரி 1953-ஜனவரி 1961 -> ஜனவரி ... முதல் ஜனவரி ...
        y1 = rng.randint(1900, 2020)
        y2 = y1 + rng.randint(0, 12)
        m1, m2 = _month_word(rng, rng.randint(1, 12)), _month_word(rng, rng.randint(1, 12))
        d = rng.choice(["-", " - ", "–", " – "])
        return (attach(f"{m1} {y1}{d}{m2} {y2}", tag, rng), f"{m1} {to_words(y1)} முதல் {m2} {inflect(to_words(y2), tag)}",
                [f"{y1}-{y2}"], [], _n(y1, y2))
    if hint == "century" or "நூற்றாண்டு" in template:  # 10-12 ஆம் நூற்றாண்டு -> பத்தாம் முதல் பன்னிரண்டாம் நூற்றாண்டு
        a = rng.randint(1, 19)
        b = a + rng.randint(1, 3)
        if tag == "aam":
            written = f"{a}{dash}{b}{rng.choice([' ஆம்', 'ஆம்', '-ஆம்', 'ம்', '-ம்'])}"
            return written, f"{ordinal(a)} முதல் {ordinal(b)}", [f"{a}-{b}"], [f"{to_words(a)} முதல் {ordinal(b)}"], _n(a, b)
        written = attach(f"{a}{dash}{b}", tag, rng)
        return written, f"{to_words(a)} முதல் {inflect(to_words(b), tag)}", [f"{a}-{b}"], [], _n(a, b)
    if hint == "year" or any(k in template for k in ("ஆண்டு", "நிதியாண்டு", "காலகட்ட", "காலப்பகுதி")):
        a, written_b, spoken, values, alts, nums = _year_range(rng, tag)
        written = f"{a}{dash}{written_b}"
        if tag == "aam":
            written += rng.choice([" ஆம்", "ஆம்", "-ஆம்"])
        elif tag:
            written = attach(written, tag, rng)
        return written, spoken, values, alts, nums
    if "மணி நேர" in template:
        a = rng.randint(1, 10)
        b = a + rng.randint(1, 3)
    elif "வயது" in template:
        a = rng.randint(18, 40)
        b = a + rng.choice([5, 10, 15, 20])
    else:
        a = rng.randint(2, 60) if rng.random() < 0.6 else magnitude(rng, 50, 50000)
        b = a + rng.choice([2, 3, 5, 10, 15, 20]) * max(1, 10 ** (len(str(a)) - 2))
    if "விலை" in template and "வரை" in template:
        scale = rng.choice(["லட்சம்", "கோடி"])
        a = rng.randint(2, 90) if scale == "லட்சம்" else magnitude(rng, 1, 900)
        b = min(a + rng.randint(1, 30) * max(1, 10 ** (len(str(a)) - 2)), 99 if scale == "லட்சம்" else 999)
        if b <= a:
            a, b = a - 5, a
        written = f"₹{a}{dash}{b} {scale}"
        spoken = f"{to_words(a)} முதல் {attributive(to_words(b))} {scale} ரூபாய்"
        return written, spoken, [f"{a}-{b}"], [f"ரூபாய் {to_words(a)} முதல் {to_words(b)} {scale}"], _n(a, b * 10 ** RUPEE_SCALES[scale])
    if "விலை" in template:
        written = f"{a}{dash}{b}%"
        spoken = f"{to_words(a)} முதல் {attributive(to_words(b))} சதவீதம்"
        return written, spoken, [f"{a}-{b}"], [f"{to_words(a)} சதவீதம் முதல் {to_words(b)} சதவீதம்"], _n(a, b)
    if "வெப்பநிலை" in template:
        a, b = rng.randint(20, 38), rng.randint(39, 45)
        written = f"{a}{dash}{b}°C"
        spoken = f"{to_words(a)} முதல் {attributive(to_words(b))} டிகிரி செல்சியஸ்"
        return written, spoken, [f"{a}-{b}"], [], _n(a, b)
    if not noun_follows(template) and rng.random() < 0.35:  # 34-60 செ.மீ., 0.1-2 மி.மீ., 80-100nm: only where no noun follows
        unit = rng.choice(["கிலோமீட்டர்", "கிலோ", "மில்லிமீட்டர்", "சென்டிமீட்டர்", "நானோமீட்டர்", "கிராம்", "மீட்டர்"])
        w_unit, s_unit = unit_form(rng, unit)
        lo = rand_decimal(rng, 0, min(9, b - 1), 1) if rng.random() < 0.3 else Decimal(a)
        sep = "" if w_unit.isascii() and rng.random() < 0.5 else " "
        written = attach(f"{lo}{dash}{b}{sep}{w_unit}", tag, rng)
        head, _, last = s_unit.rpartition(" ")
        spoken = f"{decimal_words(lo)} முதல் {attributive(to_words(b))} {head + ' ' if head else ''}{inflect(last, tag)}"
        return written, spoken, [f"{lo}-{b}"], [], _n(lo, b)
    written = f"{written_int(rng, a)}{dash}{written_int(rng, b)}" if a >= 1000 and rng.random() < 0.6 else f"{a}{dash}{b}"
    if tag:
        return attach(written, tag, rng), f"{to_words(a)} முதல் {inflect(to_words(b), tag)}", [f"{a}-{b}"], [], _n(a, b)
    spoken = f"{to_words(a)} முதல் {attributive(to_words(b)) if noun_follows(template) else to_words(b)}"
    return written, spoken, [f"{a}-{b}"], [f"{to_words(a)} முதல் {to_words(b)}"], _n(a, b)


AMPM = ["a.m.", "p.m.", "AM", "PM", "am", "pm", "மு.ப.", "பி.ப.", "மு.ப", "பி.ப"]
DAY_PARTS = ("காலை", "மாலை", "இரவு", "மதியம்", "அதிகாலை", "பிற்பகல்", "முற்பகல்", "நள்ளிரவு")
UTC_SIGNS = [("+", "பிளஸ்"), ("+", "பிளஸ்"), ("+ ", "பிளஸ்"), ("−", "மைனஸ்"), ("-", "மைனஸ்"), ("±", "பிளஸ் மைனஸ்"),
             ("± ", "பிளஸ் மைனஸ்")]


def clock(h: int, m: int, mani: bool, tag: str | None):
    """(spoken, nums, alts) for h:mm (C4). Before மணி, :00 reads the hour only; elsewhere minutes read as a
    number (00 -> பூஜ்ஜியம்). Up to 12 o'clock, :30 reads அரை (எட்டரை); a 24-hour time is read as written."""
    hour = to_words(h)
    if m == 0:
        if mani:
            spoken = inflect(hour, tag) if tag else attributive(hour)
            return spoken, _n(h), [inflect(hour, tag)] if spoken != inflect(hour, tag) else []
        return f"{hour} {inflect(to_words(0), tag)}", _n(h, 0), [f"{hour} பூஜ்ஜியம் {inflect(to_words(0), tag)}"]
    if m == 30 and h <= 12:
        return inflect(sandhi(hour, "அரை"), tag), _n(Decimal(h) + Decimal("0.5")), [f"{hour} {inflect(to_words(30), tag)}"]
    alts = [f"{hour} பூஜ்ஜியம் {inflect(to_words(m), tag)}"] if m < 10 else []
    return f"{hour} {inflect(to_words(m), tag)}", _n(h, m), alts


def make_time(rng, tag, template=""):
    """Clock times read as written; மணி is never inserted (C4). Kinds: before மணி, plain, 24h, seconds, utc."""
    hint = unit_hint.get(template)
    tail = template.split("{X}", 1)[1] if "{X}" in template else ""
    mani = bool(re.match(r"\s*மணி", tail))
    if hint == "utc":  # ஒ.ச.நே +05:30 -> பிளஸ் ஐந்து முப்பது
        sign, word = rng.choice(UTC_SIGNS)
        hh = 0 if "±" in sign else rng.randint(0, 14)
        mm = rng.choice([0, 0, 0, 30, 30, 45])
        written = f"{sign}{hh:02d}:{mm:02d}" if rng.random() < 0.75 else f"{sign}{hh}:{mm:02d}"
        spoken = f"{word} {to_words(hh)} {inflect(to_words(mm), tag)}"
        return attach(written, tag, rng), spoken, [written], [f"{word} பூஜ்ஜியம் {spoken.split(' ', len(word.split()))[-1]}"] if hh < 10 else [], _n(hh, mm)
    if hint == "seconds":  # 07:49:37 -> ஏழு நாற்பத்தொன்பது முப்பத்தேழு
        h, m, s = rng.randint(0, 23), rng.randint(0, 59), rng.randint(0, 59)
        if rng.random() < 0.15:
            m, s = rng.choice([0, 30]), 0
        written = f"{h:02d}:{m:02d}:{s:02d}"
        spoken = f"{to_words(h)} {to_words(m)} {inflect(to_words(s), tag)}"
        return attach(written, tag, rng), spoken, [written], [], _n(h, m, s)
    if hint == "24h" or (hint == "plain" and rng.random() < 0.5):
        h = rng.randint(1, 23)
        m = rng.choice([0, 30, 15, 45, rng.randint(1, 59), rng.randint(1, 59)])
        written = f"{h:02d}:{m:02d}" if rng.random() < 0.6 else f"{h}:{m:02d}"
        spoken, nums, alts = clock(h, m, mani, tag)
        return attach(written, tag, rng), spoken, [f"{h}:{m:02d}"], alts, nums
    h = rng.randint(1, 12)
    m = rng.choice([0, 0, 30, 30, 15, 45, rng.randint(1, 59)])
    if not mani:  # with no மணி after it a time keeps its minutes and a colon: 08:30, 9:15 a.m.
        written = f"{h:02d}:{m:02d}" if rng.random() < 0.4 else f"{h}:{m:02d}"
        spoken, nums, alts = clock(h, m, mani, tag)
        if not tag and not any(p in template for p in DAY_PARTS) and rng.random() < 0.35:  # a.m./மு.ப. stay as written
            mark = rng.choice(AMPM)
            sp = rng.choice([" ", " ", ""])
            return f"{written}{sp}{mark}", f"{spoken} {mark}", [f"{h}:{m:02d}"], [f"{a} {mark}" for a in alts], nums
        return attach(written, tag, rng), spoken, [f"{h}:{m:02d}"], alts, nums
    sep = rng.choice([".", ".", ":"])
    written = str(h) if m == 0 and rng.random() < 0.7 else f"{h}{sep}{m:02d}"
    spoken, nums, alts = clock(h, m, mani, tag)
    return attach(written, tag, rng), spoken, [f"{h}:{m:02d}"], alts, nums


FRACTION_WORDS = {(1, 2): "அரை", (1, 4): "கால்", (3, 4): "முக்கால்"}
FRACTION_GLYPHS = {(1, 2): "½", (1, 4): "¼", (3, 4): "¾"}


def make_fraction(rng, tag, template=""):
    """1/2 -> அரை, 3/4 -> முக்கால், 2/3 -> மூன்றில் இரண்டு; points out of games 6.5/9 -> ஒன்பதில் ஆறு புள்ளி ஐந்து."""
    if unit_hint.get(template) == "points" or "புள்ளி" in template:  # a tournament score: points out of rounds
        b = rng.randint(5, 13)
        a = Decimal(rng.randint(1, 2 * b - 1)) / 2 if rng.random() < 0.6 else Decimal(rng.randint(1, b))
        return f"{a}/{b}", frac_reading(a, b, True), [f"{a}/{b}"], [frac_reading(a, b, False)], _n(b, a)  # பதினொரு புள்ளிகள்
    r = rng.random()
    if r < 0.45:
        a, b = rng.choice([(1, 2), (1, 2), (1, 4), (3, 4), (3, 4), (1, 3), (2, 3), (1, 5), (2, 5), (3, 5), (1, 8), (3, 8)])
    elif r < 0.8:
        b = rng.randint(3, 12)
        a = rng.randint(1, b - 1)
    elif r < 0.9:  # 1/2,000 பங்கு -> இரண்டாயிரத்தில் ஒரு பங்கு
        a, b = rng.choice([1, 1, 2, 3]), rng.choice([100, 1000, 2000, 5000, 10000, 100000])
        written = f"{a}/{written_int(rng, b)}"
        return written, frac_reading(a, b, noun_follows(template)), [f"{a}/{b}"], [], _n(b, a)
    else:  # an improper ratio: 4/3 மடங்கு
        a = rng.randint(3, 9)
        b = rng.randint(2, a - 1)
    if (a, b) in FRACTION_WORDS:
        written = f"{a}/{b}" if rng.random() < 0.85 else FRACTION_GLYPHS[(a, b)]
        return written, FRACTION_WORDS[(a, b)], [f"{a}/{b}"], [], _n(Decimal(a) / b)
    return f"{a}/{b}", frac_reading(a, b, noun_follows(template)), [f"{a}/{b}"], [], _n(b, a)


def make_score(rng, tag, template=""):
    """A result a-b in either order (C10): 5–0 -> ஐந்துக்கு பூஜ்ஜியம், 13-21 -> பதின்மூன்றுக்கு இருபத்தொன்று."""
    hint = unit_hint.get(template)

    def one():
        if hint == "chess":
            return rng.choice([(1, 0), (0, 1)])
        if hint == "points" and rng.random() < 0.4:  # 206-211 என்ற புள்ளிகள் கணக்கில்
            hi = rng.randint(60, 320)
            lo = rng.randint(max(0, hi - 40), hi)
            return (hi, lo) if rng.random() < 0.5 else (lo, hi)
        hi = rng.randint(1, 7) if rng.random() < 0.55 else rng.randint(8, 50)
        lo = rng.randint(0, hi)
        return (hi, lo) if rng.random() < 0.5 else (lo, hi)

    dash = rng.choice(["-", "–", "-"])
    if hint == "sets" or (hint is None and rng.random() < 0.1):  # 7-6, 5-7, 7-6 -> ஏழுக்கு ஆறு, ஐந்துக்கு ஏழு, ...
        game = rng.choice(["tennis", "badminton", "volley"])
        sets = []
        for _ in range(rng.randint(2, 3)):
            if game == "tennis":
                w, l = rng.choice([(6, rng.randint(0, 4)), (7, 5), (7, 6)])
            else:
                top = 21 if game == "badminton" else 25
                w, l = top, rng.randint(5, top - 2)
            sets.append((w, l) if rng.random() < 0.6 else (l, w))
        join = rng.choice([", ", ", ", " ", ","])
        written = attach(join.join(f"{a}{dash}{b}" for a, b in sets), tag, rng)
        say = ", " if "," in join else join  # a comma between figures reads as a pause, written with a space
        spoken = say.join(f"{inflect(to_words(a), 'kku')} {to_words(b)}" for a, b in sets)
        spoken = spoken[: spoken.rfind(" ") + 1] + inflect(spoken[spoken.rfind(" ") + 1:], tag)
        alt = say.join(f"{to_words(a)} {to_words(b)}" for a, b in sets)
        return written, spoken, [f"{a}-{b}" for a, b in sets], [alt], _n(*[v for s in sets for v in s])
    a, b = one()
    written = attach(f"{a}{dash}{b}", tag, rng)
    return (written, f"{inflect(to_words(a), 'kku')} {inflect(to_words(b), tag)}", [f"{a}-{b}"],
            [f"{to_words(a)} {inflect(to_words(b), tag)}"], _n(a, b))


def make_cricket(rng, tag, template=""):
    """C11: 245/6 -> இருநூற்று நாற்பத்தைந்து ரன்களுக்கு ஆறு விக்கெட்; bowling 4/9 (wickets/runs) -> ஒன்பது ரன்களுக்கு
    நான்கு விக்கெட். ஓட்டங்கள் replaces ரன்கள் when the carrier says ஓட்டம்."""
    runs_word = "ஓட்டங்களுக்கு" if "ஓட்ட" in template else "ரன்களுக்கு"
    if unit_hint.get(template) == "bowling":
        wkts, runs = rng.randint(0, 10), rng.randint(0, 90)
        written = rng.choice([f"{wkts}/{runs}", f"{wkts}/{runs}", f"{wkts}-{runs}"])
    else:
        runs, wkts = rng.randint(30, 450), rng.randint(1, 9)
        written = rng.choice([f"{runs}/{wkts}", f"{runs}/{wkts}", f"{runs}-{wkts}"])
    wk = attributive(to_words(wkts))
    rw = attributive(to_words(runs))  # runs stand before ரன்களுக்கு: இருபத்தொரு ரன்களுக்கு
    spoken = f"{rw} {runs_word} {wk} {inflect('விக்கெட்', tag)}"
    alts = [f"{rw} {runs_word} {wk} {inflect('விக்கெட்டுகள்', tag)}",
            f"{wk} விக்கெட் இழப்புக்கு {inflect(to_words(runs) + ' ரன்கள்', tag)}"]
    return attach(written, tag, rng), spoken, [written], alts, _n(runs, wkts)


def make_trainno(rng, tag, template=""):
    """A train number, digit by digit: 12674 -> ஒன்று இரண்டு ஆறு ஏழு நான்கு."""
    n = str(rng.randint(10001, 22999) if rng.random() < 0.6 else rng.randint(30000, 99999))
    return attach(n, tag, rng), inflect(digits_words(n), tag), [n], [], _n(*[int(c) for c in n])


def make_pin(rng, tag, template=""):
    """A PIN code digit by digit, a pause between written groups: 600 051 -> ஆறு பூஜ்ஜியம் பூஜ்ஜியம், பூஜ்ஜியம் ஐந்து ஒன்று."""
    n = str(rng.randint(1, 8)) + _phone_digits(rng, 5)
    if rng.random() < 0.4:
        written, spoken = f"{n[:3]} {n[3:]}", f"{digits_words(n[:3])}, {digits_words(n[3:])}"
    else:
        written, spoken = n, digits_words(n)
    head, _, last = spoken.rpartition(" ")
    return attach(written, tag, rng), f"{head} {inflect(last, tag)}", [n], [], _n(*[int(c) for c in n])


def make_alnum(rng, tag, template=""):
    """The number in a model name (ஏகே-47, மிக்-21, இ20ப): read as a whole number, the letters stay."""
    n = rng.choice([rng.randint(1, 99), rng.randint(1, 99), rng.randint(100, 999)])
    if tag in PLURAL_TAGS or rng.random() < 0.03:
        tag = tag or rng.choice(sorted(PLURAL_TAGS))
        return str(n) + SUFFIX_V6[tag], inflect(to_words(n), tag), [str(n)], [], _n(n)
    return attach(str(n), tag, rng), inflect(to_words(n), tag), [str(n)], [], _n(n)


def make_slash(rng, tag, template=""):
    """The slash classes (C10); the carrier decides which one a/b is. See style_guide.CONVENTIONS."""
    kind = unit_hint.get(template)
    if kind == "season":  # 1947/48 -> ... நாற்பத்தேழு முதல் ... நாற்பத்தெட்டு; 94/95 read as written
        a = rng.randint(1900, 2025) if rng.random() < 0.9 else rng.randint(1850, 1899)
        b = a + 1
        r = rng.random()
        if r < 0.15 and b % 100 and a % 100 >= 10:
            sa, sb = a % 100, b % 100
            return (attach(f"{sa:02d}/{sb:02d}", tag, rng), f"{to_words(sa)} முதல் {inflect(to_words(sb), tag)}", [f"{a}-{b}"],
                    [f"{to_words(a)} முதல் {inflect(to_words(b), tag)}"], _n(sa, sb))
        short = r < 0.75 and b % 100 != 0
        written = f"{a}/{b % 100:02d}" if short else f"{a}/{b}"
        alts = [f"{to_words(a)} முதல் {inflect(to_words(b % 100), tag)}"] if short else []
        return attach(written, tag, rng), f"{to_words(a)} முதல் {inflect(to_words(b), tag)}", [f"{a}-{b}"], alts, _n(a, b)
    if kind in ("address", "pad"):  # 49/1 -> நாற்பத்தொன்பது ஒன்று; தளம் 1/5 -> ஒன்று ஐந்து
        a, b = (rng.randint(1, 999), rng.randint(1, 30)) if kind == "address" else (rng.randint(1, 50), rng.randint(1, 12))
        return (attach(f"{a}/{b}", tag, rng), f"{to_words(a)} {inflect(to_words(b), tag)}", [f"{a}/{b}"],
                [f"{to_words(a)} பை {inflect(to_words(b), tag)}"], _n(a, b))
    if kind == "trainpair":  # 22671/22672 -> digits, a pause, digits
        a = rng.randint(5000, 11499) * 2
        b = a + 1
        sa, sb = digits_words(str(a)), inflect(digits_words(str(b)), tag)
        return (attach(f"{a}/{b}", tag, rng), f"{sa}, {sb}", [f"{a}/{b}"], [f"{sa}/{sb}", f"{sa} {sb}"],
                _n(*[int(c) for c in f"{a}{b}"]))
    if kind == "allday":  # 24/7 (round the clock): two plain numbers, 7/24 likewise
        a, b = rng.choice([(24, 7), (24, 7), (24, 7), (7, 24)])
        mark = rng.choice(["/", "/", "x", "×", " x "])
        written = f"{a}{mark}{b}"
        return (attach(written, tag, rng), f"{to_words(a)} {inflect(to_words(b), tag)}", [written],
                [f"{to_words(a)} பை {inflect(to_words(b), tag)}"] if mark.strip() != "/" else [], _n(a, b))
    if kind == "idiom":  # 9/11 -> செப்டம்பர் பதினொன்று
        return (attach("9/11", tag, rng), f"செப்டம்பர் {inflect(to_words(11), tag)}", ["9/11"],
                [f"செப்டம்பர் {inflect(ordinal(11) + ' தேதி', tag)}", f"ஒன்பது {inflect(to_words(11), tag)}"], _n(11))
    if kind == "mixedfrac":  # 1-3/8 -> ஒன்றே எட்டில் மூன்று, 2½ -> இரண்டரை, 1 1/4 -> ஒன்றே கால்
        w = rng.randint(1, 12)
        a, b = rng.choice([(1, 2), (1, 2), (1, 4), (3, 4), (1, 8), (3, 8), (5, 8), (7, 8), (1, 3), (2, 3), (1, 16)])
        styles = [f"{w}-{a}/{b}", f"{w} {a}/{b}"] + ([f"{w}{FRACTION_GLYPHS[(a, b)]}"] if (a, b) in FRACTION_GLYPHS else [])
        written = attach(rng.choice(styles), tag, rng)
        if (a, b) == (1, 2):
            spoken, nums = sandhi(to_words(w), "அரை"), _n(Decimal(w) + Decimal("0.5"))
            alt = f"{to_words(w)} மற்றும் அரை"
        elif (a, b) in FRACTION_WORDS:
            spoken = f"{sandhi(to_words(w), 'ஏ')} {FRACTION_WORDS[(a, b)]}"
            nums, alt = _n(Decimal(w) + Decimal(a) / b), f"{to_words(w)} மற்றும் {FRACTION_WORDS[(a, b)]}"
        else:
            before_noun = noun_follows(template) and not tag  # ஐந்தே எட்டில் ஒரு மடங்கு
            spoken = f"{sandhi(to_words(w), 'ஏ')} {frac_reading(a, b, before_noun)}"
            nums, alt = _n(w, b, a), f"{to_words(w)} மற்றும் {frac_reading(a, b, before_noun)}"
        return written, inflect(spoken, tag), [f"{w}+{a}/{b}"], [inflect(alt, tag)], nums
    if kind == "ratio":  # 3:2 -> மூன்றுக்கு இரண்டு; 1:2:4 -> ஒன்று, இரண்டு, நான்கு
        parts = [rng.randint(1, 20) for _ in range(2 if rng.random() < 0.7 else rng.randint(3, 6))]
        written = attach(":".join(map(str, parts)), tag, rng)
        if len(parts) == 2:
            a, b = parts
            return (written, f"{inflect(to_words(a), 'kku')} {inflect(to_words(b), tag)}", [written],
                    [f"{to_words(a)} {inflect(to_words(b), tag)}"], _n(a, b))
        words = [to_words(p) for p in parts]
        words[-1] = inflect(words[-1], tag)
        return written, ", ".join(words), [written], [" ".join(words)], _n(*parts)
    # rating (the default): 3/5 -> ஐந்தில் மூன்று, 7.5/10 -> பத்தில் ஏழு புள்ளி ஐந்து
    b = rng.choice([5, 5, 10, 10, 100, 4])
    a = Decimal(rng.randint(1, 2 * b - 1)) / 2 if b <= 10 and rng.random() < 0.3 else Decimal(rng.randint(0, b))
    spoken = frac_reading(a, b, noun_follows(template), tag)
    a_words = decimal_words(a) if a != int(a) else to_words(int(a))
    return (attach(f"{a}/{b}", tag, rng), spoken, [f"{a}/{b}"], [f"{inflect(to_words(b), 'kku')} {inflect(a_words, tag)}"],
            _n(b, a))


def make_hyphen(rng, tag, template=""):
    """A hyphen that is not a minus (C9): a road number keeps its dash (நெடுஞ்சாலை -ஏழு), a name keeps its hyphen
    (எட்டு-பதினேழு), a list dash stays in the carrier (பஜனை - நாற்பத்தைந்து கீர்த்தனைகள்)."""
    kind = unit_hint.get(template)
    if kind == "name":
        a, b = rng.randint(1, 30), rng.randint(1, 40)
        return (attach(f"{a}-{b}", tag, rng), f"{to_words(a)}-{inflect(to_words(b), tag)}", [f"{a}-{b}"],
                [f"{to_words(a)} {inflect(to_words(b), tag)}"], _n(a, b))
    if kind == "road":
        n = rng.randint(1, 999) if rng.random() < 0.7 else rng.randint(1, 99)
        dash = rng.choice(["-", "-", "- ", "–"])
        return (attach(f"{dash}{n}", tag, rng), f"{dash}{inflect(to_words(n), tag)}", [str(n)],
                [inflect(to_words(n), tag)], _n(n))
    n = magnitude(rng, 2, 500)  # dashlist: the dash is part of the carrier
    plain = to_words(n)
    spoken = inflect(plain, tag) if tag else attributive(plain) if noun_follows(template) else plain
    return attach(written_int(rng, n), tag, rng), spoken, [str(n)], [plain] if spoken != plain else [], _n(n)


CODE = re.compile(r"(?<![A-Za-z0-9.஀-௿])[A-Za-z0-9]+(?:[-.][A-Za-z0-9]+)*(?![A-Za-z0-9])")
LETTERS_DIGITS = re.compile(r"[A-Za-z]+|\d+|[-.]")


def read_code(code: str) -> tuple[str, list[str]]:
    """C3(d): the letters stay as written and only the digits are read. CO2 -> CO இரண்டு, AS-202 -> AS-இருநூற்றிரண்டு,
    H2O -> H இரண்டு O, 5G -> ஐந்து G. A hyphen stays; a letter and a digit meeting are spoken apart."""
    out, nums, prev = "", [], ""
    for part in LETTERS_DIGITS.findall(code):
        if part.isdigit():
            word = digits_words(part) if part.startswith("0") and len(part) > 1 else to_words(int(part))
            nums += [int(c) for c in part] if part.startswith("0") and len(part) > 1 else [int(part)]
            out += ("" if prev in ("", "-") else " ") + word
        elif part == "-":
            out += "-"
        elif part == ".":
            out += "."
        else:
            out += ("" if prev in ("", "-", ".") else " ") + part
        prev = "-" if part == "-" else "." if part == "." else ("d" if part.isdigit() else "a")
    return out, _n(*nums)


def read_codes(text: str) -> tuple[str, list[str]]:
    """Every Latin letter-digit code in a sentence read per C3(d); Latin words without digits stay untouched."""
    nums: list[str] = []

    def sub(m: re.Match) -> str:
        if not re.search(r"\d", m.group(0)):
            return m.group(0)
        spoken, n = read_code(m.group(0))
        nums.extend(n)
        return spoken

    return CODE.sub(sub, text), nums


# Codes whose digits are free to vary (a flight number, a road, a flu subtype), so the model reads digits, not names.
VARIABLE_CODES = [(re.compile(r"(?<![A-Za-z0-9])(6E|AI|UK|EK|SG|QR|EY|IX)\d{2,4}(?![A-Za-z0-9])"),
                   lambda rng, m: m.group(1) + str(rng.randint(10, 9999))),
                  (re.compile(r"(?<![A-Za-z0-9])(NH|SH)\d{1,3}(?![A-Za-z0-9])"), lambda rng, m: m.group(1) + str(rng.randint(1, 999))),
                  (re.compile(r"(?<![A-Za-z0-9])H\dN\d(?![A-Za-z0-9])"), lambda rng, m: f"H{rng.randint(1, 9)}N{rng.randint(1, 9)}")]


def vary_codes(rng: random.Random, template: str) -> str:
    for pattern, draw in VARIABLE_CODES:
        if rng.random() < 0.7:
            template = pattern.sub(lambda m: draw(rng, m), template)
    return template


def make_latin(rng, tag, template=""):
    """A figure in a sentence that also holds Latin tokens (C3): the Latin stays, the figure is read as its class."""
    return MAKERS[unit_hint.get(template) or "cardinal"](rng, tag, template)


# ---------------------------------------------------------------------------------------------
# v6-c families: Roman numerals, formulas, product codes, carrier noise
# ---------------------------------------------------------------------------------------------

ROMAN_PAIRS = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
               (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]


def roman(n: int) -> str:
    out = ""
    for v, r in ROMAN_PAIRS:
        while n >= v:
            out, n = out + r, n - v
    return out


def make_roman(rng, tag, template=""):
    """A Roman numeral after a name or a part word is read as a number (ஜார்ஜ் VI -> ஜார்ஜ் ஆறு, பாகம் II -> பாகம் இரண்டு)."""
    n = rng.choice([rng.randint(1, 4), rng.randint(1, 8), rng.randint(1, 20), rng.randint(5, 30)])
    return roman(n), inflect(to_words(n), tag), [roman(n)], [], _n(n)


FORMULA_OPS = {"+": "பிளஸ்", "−": "மைனஸ்", "-": "மைனஸ்", "=": "சமம்"}
# A unit symbol after a figure in a formula is read in full (C5): 10−6 F -> பத்து மைனஸ் ஆறு ஃபராட்.
FORMULA_UNITS = {"F": "ஃபராட்", "m": "மீட்டர்", "s": "வினாடி", "g": "கிராம்", "kg": "கிலோகிராம்", "J": "ஜூல்",
                 "C": "கூலூம்", "mol": "மோல்", "Pa": "பாஸ்கல்", "N": "நியூட்டன்", "W": "வாட்", "Hz": "ஹெர்ட்ஸ்",
                 "H": "ஹென்றி", "T": "டெஸ்லா", "K": "கெல்வின்", "V": "வோல்ட்", "A": "ஆம்பியர்", "L": "லிட்டர்"}


def _formula_text(tokens: list[tuple[str, object]], spaced: bool) -> tuple[str, str, list]:
    """Written and spoken text of a token list. Kinds: v (a Latin variable, kept), n (a number, read), o (+ − =),
    u (a unit symbol, read in full), p (a bracket, kept glued). A letter and a digit that meet are spoken apart."""
    written, spoken, nums, prev = "", "", [], None
    for kind, val in tokens:
        if kind == "o":
            w = f" {val} " if spaced else str(val)
            written += w
            spoken += f" {FORMULA_OPS[val]} "
        elif kind == "s":  # a sign glued to its number: = −1
            written += str(val)
            spoken += f" {FORMULA_OPS[val]} "
        else:
            if kind == "n":
                w, sp = str(val), decimal_words(val) if isinstance(val, Decimal) else to_words(val)
                nums.append(val)
            elif kind == "u":
                w, sp = str(val), FORMULA_UNITS[val]
            else:
                w, sp = str(val), str(val)
            gap_w = " " if prev in ("u",) or (prev == "n" and kind == "u") else ""
            if prev in ("v", "n", "u") and kind in ("v", "n", "u") and not gap_w:
                spoken += " "
            elif gap_w:
                spoken += " "
            written += gap_w + w
            spoken += sp
        prev = kind if kind not in ("o", "s") else None
    return written.strip(), re.sub(r"\s+", " ", spoken).strip(), nums


# The quantity a carrier names decides its unit: மின்தேக்கியின் கொள்ளளவு 10−6 F, வேகம் 3 m s−1.
QUANTITY_UNITS = [("கொள்ளளவு", ["F"]), ("முடுக்க", ["m", "s"]), ("வேக", ["m", "s"]), ("அலைநீள", ["m"]),
                  ("அதிர்வெண்", ["s", "Hz"]), ("அடர்த்தி", ["kg", "m"]), ("அழுத்த", ["Pa", "N"]), ("ஆற்றல்", ["J"]),
                  ("மின்னோட்ட", ["A"]), ("மின்னழுத்த", ["V"]), ("காந்த", ["T"]), ("திறன்", ["W"]), ("விசை", ["N"]),
                  ("நிறை", ["kg", "g"]), ("வெப்ப", ["K", "J"]), ("தூண்டல்", ["H"]), ("மின்னூட்ட", ["C"])]


COMPOUND_UNITS = [("m", "s", 1), ("m", "s", 2), ("kg", "m", 3), ("J", "mol", 1), ("N", "m", 2), ("W", "m", 2),
                  ("mol", "L", 1), ("J", "kg", 1), ("C", "kg", 1), ("Pa", "s", 1), ("J", "K", 1), ("V", "m", 1)]
INVERSE_UNITS = ["m", "s", "K", "mol", "kg"]


def make_formula(rng, tag, template=""):
    """C12: a formula keeps its Latin letters and brackets; + − = are read பிளஸ், மைனஸ், சமம்; digits are read as
    numbers (x2 -> x இரண்டு, 2x2 -> இரண்டு x இரண்டு); in a quantity a unit symbol is read in full (m−1 -> மீட்டர்
    மைனஸ் ஒன்று, 10−6 F -> பத்து மைனஸ் ஆறு ஃபராட்)."""
    minus = "−" if rng.random() < 0.7 else "-"
    if unit_hint.get(template) == "quantity":
        minus = "−"  # 10-6 with a hyphen would read as a span
        named = next((us for key, us in QUANTITY_UNITS if key in template), None)
        u = rng.choice(named or list(FORMULA_UNITS))
        r = rng.random()
        if r < 0.35:  # 10−6 F
            toks = [("n", 10), ("o", minus), ("n", rng.randint(1, 12))] + ([("u", u)] if rng.random() < 0.8 else [])
        elif r < 0.6:  # 2 m−1, s−1
            u = rng.choice([x for x in (named or []) if x in INVERSE_UNITS] or INVERSE_UNITS)
            toks = ([("n", rng.randint(1, 50))] if rng.random() < 0.6 else []) + [("u", u), ("o", minus), ("n", 1)]
        else:  # 9.8 m s−2, 1000 kg m−3, 8.314 J mol−1
            fits = [c for c in COMPOUND_UNITS if named and c[0] in named] or COMPOUND_UNITS
            u1, u2, e = rng.choice(fits)
            toks = [("n", rand_decimal(rng, 1, 99, rng.choice([1, 2, 3]))), ("u", u1), ("u", u2), ("o", minus), ("n", e)]
        written, spoken, nums = _formula_text(toks, False)
        return written, spoken, [written], [], _n(*nums)
    var = rng.choice(["x", "x", "y", "a", "b", "n", "t", "k", "p", "z"])
    r = rng.random()
    ops = lambda: rng.choice(["+", minus])  # noqa: E731
    if r < 0.35:  # x3 + 2x2 − 7x + 4 (= 0)
        deg = rng.randint(2, 4)
        toks = [("v", var), ("n", deg)]
        for k in range(deg - 1, -1, -1):
            if rng.random() < 0.25 and k:
                continue
            c = rng.randint(1, 20)
            toks.append(("o", ops()))
            toks += ([("n", c)] if c > 1 or k == 0 else []) + ([("v", var)] if k else []) + ([("n", k)] if k > 1 else [])
        if rng.random() < 0.5:
            toks += [("o", "="), ("n", rng.choice([0, 0, rng.randint(1, 50)]))]
        spaced = True
    elif r < 0.5:  # x2 = −1, y = 3x − 5
        if rng.random() < 0.5:
            toks = [("v", var), ("n", 2), ("o", "="), ("s", minus), ("n", rng.randint(1, 20))]
        else:
            toks = [("v", rng.choice(["y", "f(x)", "z"])), ("o", "="), ("n", rng.randint(2, 20)), ("v", "x"), ("o", ops()),
                    ("n", rng.randint(1, 50))]
        spaced = True
    elif r < 0.7:  # Sn−2, an+1, T2n
        name = rng.choice(["S", "a", "T", "u", "F", "x"]) + rng.choice(["n", "k"])
        toks = [("v", name), ("o", ops()), ("n", rng.randint(1, 5))]
        spaced = rng.random() < 0.3
    elif r < 0.85:  # an = a1 + (n − 1)d
        toks = [("v", "an"), ("o", "="), ("v", "a"), ("n", 1), ("o", "+"), ("p", "("), ("v", "n"), ("o", minus), ("n", 1),
                ("p", ")"), ("v", "d")] if rng.random() < 0.4 else \
            [("v", rng.choice(["E", "P", "f", "g"])), ("n", rng.randint(1, 9)), ("p", "("), ("v", rng.choice(["x", "t", "n"])),
             ("p", ")")]
        spaced = True
    else:  # a2 + b2 = c2, E = mc2
        toks = [("v", "a"), ("n", 2), ("o", "+"), ("v", "b"), ("n", 2), ("o", "="), ("v", "c"), ("n", 2)] if rng.random() < 0.5 \
            else [("v", "E"), ("o", "="), ("v", "mc"), ("n", 2)]
        spaced = True
    written, spoken, nums = _formula_text(toks, spaced)
    written = written.replace("( ", "(").replace(" )", ")")
    spoken = spoken.replace("( ", "(").replace(" )", ")")
    return written, spoken, [written], [], _n(*nums)


PRODUCT_NAMES = ["Freedom", "Galaxy S", "Galaxy A", "Galaxy M", "iPhone", "Pixel", "Windows", "Redmi Note", "Nord CE",
                 "Boeing", "Airbus A", "PlayStation", "Model", "Vision", "Note", "Mark", "Series", "Version", "Tab S"]


def product_code(rng: random.Random) -> str:
    """A Latin product name with a number (Freedom 251, Galaxy S 21) or a long model code (M2010J19CI, SM-G991B)."""
    r = rng.random()
    if r < 0.45:
        name = rng.choice(PRODUCT_NAMES)
        return f"{name}{rng.choice([' ', ' ', ''])}{rng.choice([rng.randint(2, 30), rng.randint(100, 999)])}"
    up = lambda k: "".join(rng.choice("ABDEFGHJKMNPRSTUWYZ") for _ in range(k))  # noqa: E731
    shapes = [lambda: f"{up(1)}{rng.randint(2000, 2099)}{up(1)}{rng.randint(10, 99)}{up(2)}",
              lambda: f"{up(2)}-{up(1)}{rng.randint(100, 999)}{up(1)}",
              lambda: f"{up(3)}{rng.randint(1000, 9999)}",
              lambda: f"{up(2)}{rng.randint(1000, 9999)}-{rng.randint(1, 9)}",
              lambda: f"{up(1)}{rng.randint(1000, 2999)}"]
    return rng.choice(shapes)()


# Carrier noise (v6-c F1): real text carries typos, split or joined words, broken glyphs and stray marks. The
# reading copies all of it; only the figures change. Never within two words of the slot, so the carrier's cue for
# the figure (என்ற கணக்கில், என்று அழைக்கப்படும்) stays clean.
VOWEL_SWAPS = [("ி", "ீ"), ("ீ", "ி"), ("ு", "ூ"), ("ூ", "ு"), ("ெ", "ே"), ("ே", "ெ"), ("ொ", "ோ"), ("ோ", "ொ"),
               ("ண", "ன"), ("ன", "ண"), ("ல", "ள"), ("ள", "ல"), ("ர", "ற"), ("ற", "ர")]
SPLIT_ENDINGS = ("யில்", "த்தில்", "வில்", "க்கு", "களை", "களில்", "களின்", "மாக", "த்தின்", "யின்", "னர்")
MOJIBAKE = ["ý", "Ã", "Â", "�", "Ÿ", "ª", "ð"]  # no € or other sign a reader would voice


def noise_carrier(rng: random.Random, template: str) -> str:
    words = template.split(" ")
    slot = next((i for i, w in enumerate(words) if "{X}" in w), -9)
    free = [i for i, w in enumerate(words) if abs(i - slot) > 2 and re.fullmatch(r"[\u0b80-\u0bff]{2,}[.,]?", w)]
    if not free:
        return template
    for _ in range(rng.choice([1, 1, 2])):
        i = rng.choice(free)
        w = words[i]
        core = w.rstrip(".,")
        tail = w[len(core):]
        op = rng.random()
        if op < 0.15:
            words[i] = rng.choice(['"', '"', "“", "'", "‘"]) + w  # an unbalanced quote
        elif op < 0.3 and (end := next((e for e in SPLIT_ENDINGS if core.endswith(e) and len(core) > len(e) + 2), None)):
            words[i] = core[:-len(end)] + " " + end + tail  # முன்னிலை யில்
        elif op < 0.42 and i + 1 < len(words) and abs(i + 1 - slot) > 2 and re.fullmatch(r"[\u0b80-\u0bff]+", core) \
                and re.match(r"[\u0b80-\u0bff]", words[i + 1]):
            words[i] = w + "\x00"  # joined to the next word
        elif op < 0.6 and (swaps := [(a, b) for a, b in VOWEL_SWAPS if a in core[1:]]):
            a, b = rng.choice(swaps)
            k = core.index(a, 1)
            words[i] = core[:k] + b + core[k + 1:] + tail  # a typo
        elif op < 0.7 and (m := re.match(r"([க-ஹ])([ெேை])", core)):
            words[i] = m.group(2) + m.group(1) + core[2:] + tail  # a vowel sign typed before its consonant (ெரயில்)
        elif op < 0.8:
            k = rng.randint(1, len(core) - 1)
            words[i] = core[:k] + rng.choice(MOJIBAKE) + core[k + 1:] + tail  # mojibake
        elif op < 0.87:
            words[i] = w + " &amp;" if rng.random() < 0.5 else w.replace("மற்றும்", "&amp;")
        elif op < 0.95:
            words[i] = w + " "  # a double space
        else:
            words[i] = core + " " + tail if tail else w + " "  # a space before a stop, else a double space
    return " ".join(words).replace("\x00 ", "")


MAKERS = {"cardinal": make_cardinal, "rupee": make_rupee, "dollar": make_dollar, "currency": make_currency,
          "percent": make_percent, "date": make_date, "phone": make_phone,
          "ordinal": make_ordinal, "year": make_year, "unit": make_unit,
          "range": make_range, "cricket": make_cricket, "time": make_time, "fraction": make_fraction,
          "score": make_score, "trainno": make_trainno, "alnum": make_alnum, "slash": make_slash,
          "hyphen": make_hyphen, "latin": make_latin, "roman": make_roman, "formula": make_formula,
          "pin": make_pin}
FIGURE_CLASSES = [*MAKERS, "latincode", "multi"]


def _multi_slots(rng: random.Random, index: int, template: str):
    """Both slots of a multi template, drawn so the pair is plausible (passed <= sat, a price per litre)."""
    if index == 0:
        a = magnitude(rng, 100, 10_00_000)
        b = rng.randint(a // 3, a)
        return [(written_int(rng, n), attributive(to_words(n)), [str(n)], _n(n)) for n in (a, b)]
    if index == 1:
        rupees = rng.randint(1, 5)
        da = make_date(rng, None)
        return [(da[0], da[1], da[2], da[4]), (f"₹{rupees}", f"{attributive(to_words(rupees))} ரூபாய்", [str(rupees)], _n(rupees))]
    if index == 2:
        ra, ca = make_rupee(rng, None, "திட்டம்"), make_cardinal(rng, None, template, 50, 50_000)
        return [(ra[0], ra[1], ra[2], ra[4]), (ca[0], ca[1], ca[2], ca[4])]
    ua, ca = make_unit(rng, None, "வெப்பநிலை"), make_cardinal(rng, None, template, 100, 10_00_000)
    return [(ua[0], ua[1], ua[2], ua[4]), (ca[0], ca[1], ca[2], ca[4])]


def _suffix_start(word: str) -> bool:
    return any(word.startswith(s.strip(" -")) for forms in WRITTEN_SUFFIX.values() for s in forms) or word.startswith(
        ("ஆம்", "ம்", "வது", "ஆவது", "கள்", "க"))


def _written_join(rng: random.Random, cls: str, template: str, tag: str | None) -> str:
    """The written template, sometimes with the slot glued to the next word (3மணி, 1960/61பருவ) or hyphenated to
    a postposition (2016-வரை). The reading puts a space there either way."""
    if "{X} வாக்கில்" in template:  # 1991-வாக்கில், 1991 வாக்கில், 1991வாக்கில் -> ... வாக்கில்
        return template.replace("{X} வாக்கில்", "{X}" + rng.choice(["-", "-", " ", " ", ""]) + "வாக்கில்", 1)
    if tag or cls in ("phone", "trainno", "alnum", "unit", "latin", "date", "formula", "roman", "pin"):
        return template
    m = re.search(r"\{X\} ([஀-௿]+)", template)
    if not m:
        return template
    word = m.group(1)
    if word in POSTPOSITIONS and rng.random() < 0.2:
        return template.replace("{X} " + word, "{X}" + rng.choice(["-", "-", ""]) + word, 1)
    if cls in ("cardinal", "range", "time", "slash", "year") and rng.random() < 0.04 and not _suffix_start(word) \
            and "க" <= word[0] <= "ஹ":
        return template.replace("{X} " + word, "{X}" + word, 1)
    return template


VARIANT_CARRIERS = {"vaakkil", "hotline", "list", "recipe", "allday", "pressure"}
PAREN_SLOT = re.compile(r"(^|[\s,])\{X\}([\s,.;:!?]|$)")
NO_PAREN = ("alnum", "latincode", "nochange", "multi")


def generate(rng: random.Random, cls: str, templates: dict | None = None, var: str | None = None) -> Item:
    """One item; `var` asks for a variant: a figure family's sub-kind (date "nth", phone "hotline", ...) or
    "paren" (the figure in brackets), "noise" (a noisy carrier) or "spaced" (a decimal written 1. 5)."""
    VARIANT[0] = var
    try:
        return _generate(rng, cls, templates, var)
    finally:
        VARIANT[0] = None


def _generate(rng: random.Random, cls: str, templates: dict | None, var: str | None) -> Item:
    pool = (templates or TEMPLATES)[cls]
    if var and (hinted := [p for p in pool if unit_hint.get(p[0]) == var]):
        pool = hinted  # a variant named after a carrier kind draws only those carriers (year:vaakkil, phone:hotline)
    elif own := [p for p in pool if unit_hint.get(p[0]) not in VARIANT_CARRIERS]:
        pool = own  # those carriers come only through their variant, at the size TRAIN_MIX gives it
    if var == "paren":
        pool = [p for p in pool if p[1] is None and PAREN_SLOT.search(p[0])] or pool
    if var in ("roman", "decade3"):  # 1568 (MDLXVIII), 700 களில்: a bare year slot, not {X} ஆம் ஆண்டு
        pool = [p for p in pool if p[1] is None and not re.search(r"\{X\}\s*(ஆண்டு|ஆண்டி|ம் |வாக்கில்)", p[0])] or pool
    if var == "pair":  # 5,6 மாதங்கள்: a count before a noun
        pool = [p for p in pool if p[1] is None and noun_follows(p[0]) and unit_hint.get(p[0]) is None
                and not any(k in p[0] for k in PLAIN_RANGE_SKIP)] or pool
    template, tag = rng.choice(pool)
    if cls == "nochange":
        template = noise_carrier(rng, template) if var == "noise" else template
        return Item(cls, template, template)
    if cls == "latincode":
        template = vary_codes(rng, template)
        if rng.random() < 0.5:  # Freedom 251, M2010J19CI: a product name or a long model code in place of one code
            codes = [m for m in CODE.finditer(template) if re.search(r"\d", m.group(0))]
            if codes:
                m = rng.choice(codes)
                template = template[:m.start()] + product_code(rng) + template[m.end():]
        if var == "noise":
            template = noise_carrier(rng, template)
        spoken, nums = read_codes(template)
        return Item(cls, template, spoken, [], [], nums)
    if cls == "multi":
        (wa, sa, va, na), (wb, sb, vb, nb) = _multi_slots(rng, TEMPLATES["multi"].index((template, tag)), template)
        fill2 = lambda x, y: template.replace("{A}", x).replace("{B}", y)  # noqa: E731
        return Item(cls, fill2(wa, wb), fill2(sa, sb), va + vb, [], na + nb)
    detached_verb = False
    if tag == "aaga" and "{X} இருந்" in template and rng.random() < 0.5:  # C2: ` ஆக இருந்தது` stays apart
        detached_verb, tag = True, None
    written_slot, spoken_slot, values, alts, nums = MAKERS[cls](rng, tag, template)
    if tag == "aaga" and written_slot.endswith(" ஆக") and re.search(r"\{X\} இருந்", template):
        written_slot = written_slot[:-3] + "ஆக"  # a detached ஆக before இருந்தது is the verb form, drawn above
    if detached_verb:
        written_slot, spoken_slot, alts = written_slot + " ஆக", spoken_slot + " ஆக", [inflect(spoken_slot, "aaga")]
    if var == "spaced" and (m := re.search(r"(\d)\.(\d)", written_slot)):  # 1. 5, 2. 30: the decimal still reads புள்ளி
        written_slot = written_slot[:m.start() + 1] + ". " + written_slot[m.end() - 1:]
    if var == "noise":
        template = noise_carrier(rng, template)
    w_template = _written_join(rng, cls, template, tag)
    if var == "paren" and tag is None and cls not in NO_PAREN and PAREN_SLOT.search(template):
        written_slot, spoken_slot, alts = f"({written_slot})", f"({spoken_slot})", [f"({a})" for a in alts]
    if cls == "alnum":  # letters glued to the number are spoken apart (டி20 -> டி இருபது, இ20ப -> இ இருபது ப)
        if "-{X}" in template:  # ஏகே-நாற்பத்தேழு, or apart: ஏகே நாற்பத்தேழு
            w_template = template = template.replace("-{X}", "{X}")
            written_slot, alts = "-" + written_slot, [" " + spoken_slot]
            spoken_slot = "-" + spoken_slot
        elif re.search(r"[஀-௿A-Za-z]\{X\}", template):
            spoken_slot, alts = " " + spoken_slot, ["-" + spoken_slot]
        if re.search(r"\{X\}[஀-௿A-Za-z]", template):
            spoken_slot += " "
    written = w_template.replace("{X}", written_slot)
    fill = lambda slot: template.replace("{X}", slot)  # noqa: E731
    return Item(cls, written, fill(spoken_slot), values, [fill(a) for a in alts], nums)


def normalize_template(template: str, tag: str | None, cls: str) -> tuple[str, str | None]:
    """A suffix the carrier writes apart from the slot (`{X} இல்`) becomes the slot's tag, so the reading merges it
    (C1); ` ஆக இருந்தது` and the verbs of C2 stay as written."""
    if tag or cls in ("ordinal", "nochange", "latincode"):
        return template, tag
    if cls in ("year", "latin", "range") and (m := re.search(r"\{X\} ?-?ஆம்(?![\u0b80-\u0bff])", template)):
        return template[:m.start()] + "{X}" + template[m.end():], "aam"  # D1: 2000 ஆம் -> இரண்டாயிரமாம்
    m = re.search(r"\{X\} (இலிருந்து|இல்|இன்|ஐ|உடன்|ஆக)(?![஀-௿])", template)
    if not m or (m.group(1) == "ஆக" and template[m.end():].startswith(" இருந்")):
        return template, tag
    new_tag = {"இலிருந்து": "ilirunthu", "இல்": "il", "இன்": "in", "ஐ": "ai", "உடன்": "udan", "ஆக": "aaga"}[m.group(1)]
    return template[:m.start()] + "{X}" + template[m.end():], new_tag


# ---------------------------------------------------------------------------------------------
# contrast pairs (F2): the same figure string in two carriers, read two ways; only the carrier words decide
# ---------------------------------------------------------------------------------------------

def _pick(rng: random.Random, pools: dict, cls: str, kinds: set | None = None, keep=lambda t: True):
    cands = [(t, tag) for t, tag in pools.get(cls, []) if (kinds is None or unit_hint.get(t) in kinds) and keep(t)]
    return rng.choice(cands) if cands else None


# A carrier that says a-b is a name: a naming phrase or a singular kind-of-thing noun right after the slot
# (8-17 என்று அழைக்கப்படும், 4-17 சேர்மம், 2-4 மாதிரியை). Plural nouns (திட்டங்கள்) and முறை (times) are counts.
NAME_CUE = re.compile(r"\{X\} (?:என்ற பெயர|என்று அழைக்க|எனப் பெயர|என்று பெயர|என உருவாக்க|சேர்மம|விதி(?:முறை)?(?![\u0b80-\u0bff])"
                      r"|மாதிரி(?!கள)|அமைப்பி|அமைப்பு(?!கள)|ஒப்பந்த(?!ங)|திட்டம்|திட்டத்(?!ங))")


def is_name_carrier(template: str, tag: str | None = None) -> bool:
    """The carrier alone decides that a-b is a name (C9), not a range."""
    return tag is None and bool(NAME_CUE.search(template))


# A carrier that says a-b is a result: a score word right after the slot (13-21 என்ற கணக்கில், 5-0 என வென்றது,
# 206-211 என்ற புள்ளிக் கணக்கில்). A range carrier in a contrast pair never has one.
SCORE_CUE = re.compile(r"\{X\} (?:என்ற |எனும் )?(?:புள்ளிக் |புள்ளிகள் |கோல் |கோல்கள் |செட் |செட்களில் )?"
                       r"(?:கணக்கில்|கணக்கிலான|வித்தியாசத்தில்)|\{X\} (?:என|என்று) (?:வென்|தோற்|வீழ்த்)")
PLAIN_RANGE_SKIP = ("ஆண்டு", "நிதியாண்டு", "காலகட்ட", "காலப்பகுதி", "மணி நேர", "வயது", "விலை", "வெப்பநிலை", "நூற்றாண்டு")


def _fill(template: str, tag: str | None, rng: random.Random, written: str, spoken: str, cls: str, nums) -> Item:
    return Item(cls, template.replace("{X}", attach(written, tag, rng)), template.replace("{X}", spoken), [written], [], nums)


def make_contrast(rng: random.Random, pools: dict) -> list[Item]:
    """Two items whose figure strings are identical and whose readings differ by the carrier alone."""
    for _ in range(20):
        kind = rng.choice(["dash", "dash", "slash", "minus", "dot", "name", "bowling", "score3", "score3", "count", "count"])
        if kind == "score3":  # 206-211 என்ற புள்ளிக் கணக்கில் (a score) / 206-211 பேர் (a range)
            s = _pick(rng, pools, "score", {"points", None}, lambda t: bool(SCORE_CUE.search(t)))
            r = _pick(rng, pools, "range", {None}, lambda t: not any(k in t for k in PLAIN_RANGE_SKIP)
                      and not SCORE_CUE.search(t) and not NAME_CUE.search(t))
            if not (s and r) or s[1] or r[1] not in (None, "il"):
                continue
            a = rng.randint(60, 300)
            b = a + rng.randint(1, 40)
            (st, _), (rt, rtag) = s, r
            dash = rng.choice(["-", "–"])
            i1 = _fill(st, None, rng, f"{a}{dash}{b}", f"{inflect(to_words(a), 'kku')} {to_words(b)}", "score", _n(a, b))
            rb = inflect(to_words(b), rtag) if rtag else attributive(to_words(b)) if noun_follows(rt) else to_words(b)
            return [i1, _fill(rt, rtag, rng, f"{a}{dash}{b}", f"{to_words(a)} முதல் {rb}", "range", _n(a, b))]
        if kind == "count":  # பூண்டு 4-5, (an approximate count) / 4-5 என்ற கணக்கில் (a score)
            rc = _pick(rng, pools, "range", {"recipe"})
            s = _pick(rng, pools, "score", {None, "loss", "points"}, lambda t: bool(SCORE_CUE.search(t)))
            if not (rc and s) or s[1]:
                continue
            a = rng.randint(1, 8)
            b = a + rng.choice([1, 1, 2])
            (rt, _), (st, _) = rc, s
            i1 = _fill(rt, None, rng, f"{a}-{b}", f"{to_words(a)} முதல் {to_words(b)}", "range", _n(a, b))
            return [i1, _fill(st, None, rng, f"{a}-{b}", f"{inflect(to_words(a), 'kku')} {to_words(b)}", "score", _n(a, b))]
        if kind == "dash":  # 13-21 என்ற கணக்கில் (score) / 13-21 பேர் (range)
            s = _pick(rng, pools, "score", {None, "loss", "points"}, lambda t: bool(SCORE_CUE.search(t)))
            r = _pick(rng, pools, "range", {None}, lambda t: not any(k in t for k in PLAIN_RANGE_SKIP)
                      and not SCORE_CUE.search(t) and not NAME_CUE.search(t))
            if not (s and r):
                continue
            a = rng.randint(0, 25)
            b = rng.randint(a + 1, a + 15)
            if rng.random() < 0.5 and a:
                a, b = b, a
            if a >= b:
                a, b = b, a
            dash = rng.choice(["-", "–"])
            (st, stag), (rt, rtag) = s, r
            if rtag not in (None, "il"):
                continue
            score = _fill(st, stag, rng, f"{a}{dash}{b}", f"{inflect(to_words(a), 'kku')} {inflect(to_words(b), stag)}",
                          "score", _n(a, b))
            rb = inflect(to_words(b), rtag) if rtag else attributive(to_words(b)) if noun_follows(rt) else to_words(b)
            rng_item = _fill(rt, rtag, rng, f"{a}{dash}{b}", f"{to_words(a)} முதல் {rb}", "range", _n(a, b))
            return [score, rng_item]
        if kind == "slash":  # 3/5 மதிப்பெண் (rating) / தளம் 3/5 (pad) or 3/5, சாலை (address)
            rt = _pick(rng, pools, "slash", {"rating"})
            pt = _pick(rng, pools, "slash", {"pad", "address"})
            if not (rt and pt):
                continue
            b = rng.choice([5, 10, 4, 6, 8])
            a = rng.randint(1, b)
            (t1, tag1), (t2, tag2) = rt, pt
            i1 = _fill(t1, tag1, rng, f"{a}/{b}", frac_reading(a, b, noun_follows(t1), tag1), "slash", _n(b, a))
            i2 = _fill(t2, tag2, rng, f"{a}/{b}", f"{to_words(a)} {inflect(to_words(b), tag2)}", "slash", _n(a, b))
            return [i1, i2]
        if kind == "minus":  # -7°C (minus) / நெடுஞ்சாலை -7 (a dash)
            tt = _pick(rng, pools, "unit", {"temperature", "டிகிரி செல்சியஸ்"})
            rd = _pick(rng, pools, "hyphen", {"road"})
            if not (tt and rd):
                continue
            n = rng.randint(1, 60)
            (t1, tag1), (t2, tag2) = tt, rd
            unit = rng.choice(["°C", "° C", "°செ"])
            i1 = _fill(t1, tag1, rng, f"-{n}{unit}", f"மைனஸ் {attributive(to_words(n))} டிகிரி {inflect('செல்சியஸ்', tag1)}", "unit", _n(n))
            i2 = _fill(t2, tag2, rng, f"-{n}", f"-{inflect(to_words(n), tag2)}", "hyphen", _n(n))
            return [i1, i2]
        if kind == "dot":  # 10.30 மணிக்கு (a time) / 10.30 கிலோ (a decimal)
            tm = _pick(rng, pools, "time", {None}, lambda t: bool(re.search(r"\{X\} ?மணி", t)))
            un = _pick(rng, pools, "unit", {"mass", "கிலோ", "length", "கிலோமீட்டர்", "volume"})
            if not (tm and un):
                continue
            h, m = rng.randint(1, 12), rng.choice([15, 30, 45, 10, 20, 40])
            (t1, tag1), (t2, tag2) = tm, un
            if tag1:
                continue
            spoken_t, nums_t, _ = clock(h, m, True, None)
            i1 = _fill(t1, None, rng, f"{h}.{m:02d}", spoken_t, "time", nums_t)
            unit = _unit_choice(rng, t2)
            w_unit, s_unit = unit_form(rng, unit)
            num = Decimal(f"{h}.{m:02d}")
            head, _, last = s_unit.rpartition(" ")
            i2 = _fill(t2, tag2, rng, f"{h}.{m:02d} {w_unit}",
                       f"{decimal_words(num)} {head + ' ' if head else ''}{inflect(last, tag2)}", "unit", _n(num))
            return [i1, i2]
        if kind == "name":  # 8-17 என்று அழைக்கப்படும் (a name) / 8-17 பேர் (a range)
            nm = _pick(rng, pools, "hyphen", {"name"}, is_name_carrier)
            r = _pick(rng, pools, "range", {None},
                      lambda t: not any(k in t for k in PLAIN_RANGE_SKIP) and not NAME_CUE.search(t))
            if not (nm and r) or r[1] not in (None, "il") or nm[1]:
                continue
            a = rng.randint(1, 20)
            b = a + rng.randint(1, 20)
            (t1, tag1), (t2, tag2) = nm, r
            i1 = _fill(t1, tag1, rng, f"{a}-{b}", f"{to_words(a)}-{inflect(to_words(b), tag1)}", "hyphen", _n(a, b))
            rb = inflect(to_words(b), tag2) if tag2 else attributive(to_words(b)) if noun_follows(t2) else to_words(b)
            i2 = _fill(t2, tag2, rng, f"{a}-{b}", f"{to_words(a)} முதல் {rb}", "range", _n(a, b))
            return [i1, i2]
        if kind == "bowling":  # 4/9 (bowling figures) / 4/9 புள்ளிகள் (points out of rounds)
            bw = _pick(rng, pools, "cricket", {"bowling"})
            pt = _pick(rng, pools, "fraction", {"points"})
            if not (bw and pt):
                continue
            a, b = rng.randint(1, 8), rng.randint(5, 13)
            if a > b:
                continue
            (t1, tag1), (t2, tag2) = bw, pt
            runs_word = "ஓட்டங்களுக்கு" if "ஓட்ட" in t1 else "ரன்களுக்கு"
            i1 = _fill(t1, tag1, rng, f"{a}/{b}",
                       f"{attributive(to_words(b))} {runs_word} {attributive(to_words(a))} {inflect('விக்கெட்', tag1)}", "cricket",
                       _n(b, a))
            i2 = _fill(t2, None, rng, f"{a}/{b}", frac_reading(a, b, True), "fraction", _n(b, a))
            return [i1, i2]
    raise ValueError("no contrast carriers in this pool")


def to_row(item: Item, idx: int, seed: int) -> dict:
    return {
        "id": f"tn-{seed}-{idx:06d}",
        "class": item.cls,
        "input": item.written,
        "output": item.spoken,
        "values": item.values,
        "accept": item.accept,
        "nums": item.nums,
        # An explicit system turn: without one, Ministral 3's template inserts a default prompt carrying today's date.
        "messages": [
            {"role": "system", "content": INSTRUCTION},
            {"role": "user", "content": item.written},
            {"role": "assistant", "content": item.spoken},
        ],
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--n", type=int, default=150)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--classes", default=",".join(GATE_CLASSES))
    ap.add_argument("--out", required=True)
    ap.add_argument("--messages-only", action="store_true", help="write only the messages column (training files)")
    args = ap.parse_args()
    rng = random.Random(args.seed)
    classes = args.classes.split(",")
    with open(args.out, "w", encoding="utf-8") as f:
        for i in range(args.n):
            row = to_row(generate(rng, classes[i % len(classes)]), i, args.seed)
            if args.messages_only:
                row = {"messages": row["messages"]}
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
