"""Draft carrier templates with an LLM (an OpenAI-compatible endpoint), validated and written as JSONL.

    python templates_llm.py --out data/templates.jsonl [--model deepseek-ai/DeepSeek-V4.1-Flash-1017] [--per-call 12]

Each template holds {X} once, optionally followed by a written case suffix ({X}க்கு); the suffix is parsed
into the row's tag so the generator writes and reads it like its own templates. Domains in EVAL_DOMAINS are
kept for evaluation only.
"""

from __future__ import annotations

import argparse
import json
import os
import re
from concurrent.futures import ThreadPoolExecutor

from generator import NAME_CUE
from predict import chat

TRAIN_DOMAINS = {
    "politics": "அரசியல் மற்றும் அரசு அறிவிப்புகள்", "business": "வணிகம், பங்குச்சந்தை, பொருளாதாரம்",
    "sports": "விளையாட்டு (கிரிக்கெட் தவிர்த்து)", "weather": "வானிலை மற்றும் பேரிடர்",
    "education": "கல்வி மற்றும் தேர்வுகள்", "cinema": "சினிமா மற்றும் பொழுதுபோக்கு",
    "technology": "தொழில்நுட்பம் மற்றும் அறிவியல்", "health": "சுகாதாரம் மற்றும் மருத்துவம்",
}
EVAL_DOMAINS = {"agriculture": "விவசாயம் மற்றும் கிராமப்புறம்", "courts": "நீதிமன்றம், காவல்துறை, குற்றச் செய்திகள்"}

SLOT_MEANING = {
    "cardinal": "a count of people or things written in digits, such as 1,250 or 45000",
    "rupee": "an amount of Indian rupees written like ₹1,25,000 or ₹500 கோடி or ரூ.2.5 லட்சம்",
    "dollar": "an amount of US dollars written like $250 or $48 பில்லியன்",
    "percent": "a percentage written like 45% or 12.5%",
    "date": "a full date written like 15/08/2024 or ஆகஸ்ட் 15, 2024",
    "phone": "an Indian phone number written like 98765 43210 or 044-2345 6789",
    "ordinal": "an ordinal written like 5வது or 21-ஆவது (the ordinal marker is part of {X}; add nothing after it)",
    "year": "a year written like 2019 (write '{X}ஆம் ஆண்டு' or '{X}ல்' or '{X}க்கு' where natural)",
    "unit:கிலோமீட்டர்": "a distance in kilometres written like 12 கி.மீ.",
    "unit:கிலோ": "a weight in kilograms written like 25 கிலோ",
    "unit:டிகிரி செல்சியஸ்": "a temperature written like 38°C",
    "unit:மில்லிமீட்டர்": "rainfall in millimetres written like 45 மி.மீ.",
    "time": "a clock time written with digits only, like 10.30 or 7:15 or 4, either followed by the word மணி "
            "(for example 'காலை {X} மணிக்கு', 'இரவு {X} மணி வரை') or not (for example 'காலை {X} முதல்')",
    "range": "a range of two counts written with a dash, like 10-15 or 20–25, followed by a noun "
             "(for example '{X} பேர்', '{X} நாட்களில்', '{X} வயதுடையவர்கள்')",
    "range:year": "a span of years written with a dash, like 2006-07 or 1918-1919 or 2019–20 (for example "
                  "'{X} நிதியாண்டில்', '{X} காலகட்டத்தில்', '{X} ஆம் ஆண்டுகளில்')",
    "fraction": "a simple fraction written like 1/2 or 3/4 or 2/3, followed by a unit or noun (for example "
                "'{X} கிலோ', '{X} லிட்டர்', '{X} பங்கு', '{X} ஏக்கர்')",
    "score": "a final score between two teams written like 3-1 or 2–0 (for example '{X} என்ற கோல் கணக்கில்', "
             "'{X} என்ற செட் கணக்கில்', '{X} ஆக வென்றது')",
    "trainno": "a 5-digit Indian train number written like 12674 or 16127, next to the train's name (for example "
               "'{X} சேரன் எக்ஸ்பிரஸ்', '{X} என்ற வண்டி எண்ணுடன்', 'வண்டி எண் {X}')",
    "alnum": "the number in a model name made of Tamil letters and a number, written with {X} for the number only, "
             "for example 'ஏகே-{X} துப்பாக்கி', 'மிக்-{X} போர் விமானம்', 'பிஎஸ்எல்வி-சி{X} ராக்கெட்', 'ஐஎன்எஸ் விக்ராந்த்' is NOT allowed (no number)",
    "fraction:points": "a tournament result written as points out of rounds, like 6.5/9 or 5/7 (chess, quiz or "
                       "shooting contests); always follow {X} with புள்ளிகள் or புள்ளி (for example '{X} புள்ளிகள் பெற்றார்')",
    "alnum:glued": "the number in a short code glued to Tamil letters with no hyphen, written with {X} for the number "
                   "only, for example 'டி{X} போட்டி', 'ஜி{X} மாநாடு', 'என்எச்{X} சாலை', 'எம்{X} ரக'",
    "time:24h": "a 24-hour railway or flight timetable time written like 19:05 or 06:25 or 23:40 (for example "
                "'{X} மணிக்கு புறப்படும்', '{X}க்கு வந்தடையும்', 'இரவு {X} முதல்')",
    "nochange": None,
    # v6 families (F1-F7, C11). The part after ':' is the kind the generator reads from the row's `unit`.
    **{f"latin:{c}": f"{m}. The sentence must ALSO contain one to three English words or abbreviations written in "
                     "Latin letters, as Tamil news writes them (for example GDP, WHO, ISRO, CEO, iPhone, Wi-Fi, IPL, "
                     "Google, NASA, UPI); these Latin words must contain no digits and must not be Roman numerals"
       for c, m in (("cardinal", "a count of people or things written in digits, such as 1,250"),
                    ("percent", "a percentage written like 45% or 12.5%"),
                    ("dollar", "an amount of US dollars written like $250 or $48 பில்லியன்"),
                    ("year", "a year written like 2019"),
                    ("rupee", "an amount of Indian rupees written like ₹1,25,000 or ₹500 கோடி"))},
    **{f"{c}:sfx": f"{m}. In EVERY sentence attach one of these Tamil endings to {{X}}, as Tamil news writes it after a "
                   "numeral, and vary them across sentences: க்குள், க்கான, இலிருந்து, லிருந்து, இன், உடன், ஆல், "
                   "ஆகவும், ஆன, ஐயும், க்கும், லும், யை (for example '{X}க்குள்', '{X}-இலிருந்து', '{X}இன்', "
                   "'{X} உடன்', '{X}ஆகவும்')"
       for c, m in (("cardinal", "a count of people or things written in digits, such as 1,250"),
                    ("year", "a year written like 2019"), ("percent", "a percentage written like 45%"),
                    ("rupee", "an amount of Indian rupees written like ₹1,25,000 or ₹500 கோடி"),
                    ("dollar", "an amount of US dollars written like $250 or $48 பில்லியன்"),
                    ("date", "a full date written like 15/08/2024 or ஆகஸ்ட் 15, 2024"))},
    "score:loss": "a final score written with the LOSING side's goals first, like 1-3 or 0–2, about the team that "
                  "lost (for example '{X} என்ற கோல் கணக்கில் தோல்வியடைந்தது')",
    "score:sets": "the set scores of a tennis, badminton or volleyball match, written like 6-4, 3-6, 7-5 or 21-15, "
                  "18-21 (for example '{X} என்ற செட் கணக்கில்')",
    "score:points": "a kabaddi, basketball or hockey score written like 35-28 (for example '{X} என்ற புள்ளிக் கணக்கில்', "
                    "'{X} புள்ளிகளுடன்')",
    "score:chess": "a single chess game result written like 1-0 or 0-1 (for example '{X} என்ற கணக்கில் வென்றார்')",
    "cricket:team": "a cricket team score written as runs/wickets like 245/6 or 312-8 (for example '{X} எடுத்தது', "
                    "'{X} என்ற நிலையில்', '{X} ரன்கள் எடுத்திருந்தது' is NOT allowed: write no word ரன் after {X})",
    "cricket:bowling": "a bowler's figures written as wickets/runs like 4/29 or 3-41 (for example 'அவர் {X} என "
                       "பந்துவீசினார்', '{X} என்ற பந்துவீச்சு')",
    "slash:season": "a sports season or academic year written with a slash, like 2019/20 or 1998/99 (for example "
                    "'{X} பருவத்தில்', '{X} கல்வியாண்டில்')",
    "slash:address": "a door number in a postal address written with a slash, like 49/1 or 12/3A is NOT allowed "
                     "(digits only, like 49/1 or 112/7), followed by a street name (for example 'கதவு எண் {X}, "
                     "காந்தி சாலை')",
    "slash:pad": "a rocket launch pad number written like 1/5 or 2/1 after the word ஏவுதளம் or தளம் (for example "
                 "'ஏவுதளம் {X}இலிருந்து')",
    "slash:trainpair": "a pair of Indian train numbers for the two directions of one service, written like "
                       "22671/22672 (for example '{X} என்ற எண் கொண்ட ரயில்கள்')",
    "slash:idiom": "the name 9/11 for the September 2001 attacks in the United States, written exactly as 9/11",
    "slash:rating": "a rating or mark out of a maximum, written like 3/5 or 8/10 or 7.5/10 (for example "
                    "'{X} மதிப்பீடு', '{X} மதிப்பெண்')",
    "slash:mixedfrac": "a size written as a whole number and a fraction, like 1-1/2 or 2 3/4 or 1½ (for example "
                       "'{X} அங்குலம்', '{X} கிலோ', '{X} மடங்கு')",
    "slash:ratio": "a ratio written with colons, like 3:2 or 1:2:4 (for example '{X} என்ற விகிதத்தில்')",
    "hyphen:dashlist": "a count written in digits, placed right after a dash that separates a heading from a list "
                       "item (for example 'பகுதி இரண்டு - {X} பாடல்கள்', 'முதல் தொகுதி - {X} கட்டுரைகள்'); write "
                       "the dash and a space just before {X}",
    "hyphen:road": "a highway or route number written after the road's name (for example 'தேசிய நெடுஞ்சாலை {X}', "
                   "'மாநில நெடுஞ்சாலை {X} வழியாக', 'பேருந்து வழித்தடம் {X}')",
    "hyphen:name": "a designation made of two numbers joined by a hyphen, like 8-17 or 2-4, used as the name of a "
                   "compound, a rule, a formation or a model (for example '{X} என்று அழைக்கப்படும்', "
                   "'{X} ஒப்பந்தம்', '{X} அமைப்பில்')",
    "range:verse": "a Bible or scripture reference written as chapter:verse-verse, like 14:25-33 or 3:16 (for "
                   "example 'யோவான் {X} வசனங்களில்')",
    "range:monthyear": "a span between two months written like ஜனவரி 1953-ஜனவரி 1961 or மார்ச் 2019 - ஜூன் 2020 "
                       "(the whole span is {X}; write no month names outside {X})",
    "range:century": "a span of centuries written like 10-12 followed by ஆம் நூற்றாண்டு (for example "
                     "'{X} ஆம் நூற்றாண்டுகளில்', '{X}ஆம் நூற்றாண்டுக்கு இடைப்பட்ட')",
    **{f"unit:{c}": f"a measurement of {m}, written as a number with its unit (the unit is part of {{X}}; write no "
                    "unit word after {X})"
       for c, m in (("length", "length or distance, in any unit from nanometres to kilometres or miles"),
                    ("area", "area, in square kilometres, square metres, square feet, acres or hectares"),
                    ("volume", "volume, in litres, millilitres or cubic metres"),
                    ("mass", "weight, in grams, kilograms, milligrams, tonnes or quintals"),
                    ("temperature", "temperature, in degrees Celsius, Fahrenheit or kelvin (it may be below zero)"),
                    ("energy", "electric power, energy or voltage, in watts, kilowatts, megawatts, units or volts"),
                    ("data", "data size, frequency, battery capacity or camera resolution (MB, GB, GHz, mAh, MP)"))},
    "currency:foreign": "an amount of euros, pounds, yen or Australian, Canadian or Singapore dollars written with its "
                        "symbol, like €250, £1.5 மில்லியன், A$26,000",
    "rupee:wordfirst": "an amount written in digits right after the word ரூபாய் (write 'ரூபாய் {X}', for example "
                       "'ரூபாய் {X} வழங்கப்படும்', 'ரூபாய் {X}க்கு விற்கப்பட்டது')",
    "time:plain": "a clock time written like 08:30 or 9:15 with NO word மணி after it (for example 'காலை {X} முதல்', "
                  "'{X}க்குத் தொடங்கும்', '{X} அளவில்')",
    "time:seconds": "an exact clock time with seconds written like 07:49:37 (for example 'உள்ளூர் நேரப்படி {X} அளவில்')",
    "time:utc": "a time-zone offset written like +05:30 or −03:00 or ±00:00 after ஒ.ச.நே or UTC (for example "
                "'இந்திய நேரம் ஒ.ச.நே {X} ஆகும்', 'UTC {X} நேர வலயம்')",
    "latincode": "CODE",
    "latincode:wide": "CODE_WIDE",
    "hyphen:name2": "a designation made of two numbers joined by a hyphen, like 8-17 or 2-4, that names a compound, "
                    "a rule, a model, an agreement or a scheme. Directly after {X} write one of: 'என்ற பெயரில்', "
                    "'என்று அழைக்கப்படும்', 'சேர்மம்', 'விதி', 'மாதிரி', 'அமைப்பு', 'ஒப்பந்தம்', 'திட்டம்' (for "
                    "example '{X} என்று அழைக்கப்படும் புதிய முறை', '{X} சேர்மம்', '{X} ஒப்பந்தத்தின் கீழ்')",
    # v6-c families
    "roman:regnal": "a Roman numeral (like VI or III or XIV) written right after the name of a king, queen, pope, "
                    "shah, pharaoh or emperor, the way a regnal number is written (for example 'மன்னர் ஜார்ஜ் {X}', "
                    "'போப் ஜான் பால் {X}', 'ஷா அப்பாஸ் {X}', 'ராணி எலிசபெத் {X} காலத்தில்'); write the name in Tamil "
                    "letters directly before {X}",
    "roman:part": "a Roman numeral (like II or IV) written right after the word for a part, volume, chapter, phase, "
                  "series or sequel (for example 'பாகம் {X}', 'அத்தியாயம் {X}', 'தொகுதி {X}', 'கட்டம் {X}', "
                  "'திரைப்படத்தின் பாகம் {X}'); write that word directly before {X}",
    "formula:expr": "a mathematical or scientific equation or expression written in Latin letters, digits and the "
                    "signs + − = ( ), such as x2 + 3x − 4 = 0 or Sn−2 or E = mc2 (for example 'சமன்பாடு {X} என்பதைத் "
                    "தீர்க்க', '{X} என்ற சூத்திரத்தின்படி', 'கோவை {X} ஆகும்')",
    "formula:quantity": "a physical quantity written with a power of ten or a unit with a negative exponent, such as "
                        "10−6 F, 3 × 10−3 m, 9.8 m s−2 or 2 m−1 (for example 'மின்தேக்கியின் கொள்ளளவு {X} ஆகும்', "
                        "'அலைநீளம் {X} என அளவிடப்பட்டது', 'அதன் அலகு {X}')",
    "phone:hotline": "a short helpline or toll-free number of 3 to 5 digits, like 108, 1077, 1098 or 1930 (for "
                     "example 'உதவி எண் {X}', '{X} என்ற கட்டணமில்லா எண்ணில்', '{X} என்ற தொலைபேசி இலக்கத்துக்கு')",
    "pin:address": "a six-digit Indian postal PIN code written right after a town name in an address (for example "
                   "'சென்னை - {X}', 'கோயம்புத்தூர்-{X}', 'மதுரை {X} என்ற முகவரிக்கு')",
    "trainno:wide": "an Indian train number of five digits written after ரயில் எண். or வண்டி எண் or in brackets "
                    "after a train's name (for example 'ரயில் எண். {X}', 'வண்டி எண் {X} ஆக இயக்கப்படும்', "
                    "'பயணிகள் ரயில் (எண் {X})')",
    "unit:pressure": "a blood pressure or pressure reading written with the unit mmHg, like 120 mmHg or 30-40mmHg "
                     "(for example 'இரத்த அழுத்தம் {X} ஆக உயர்ந்தது', '{X} அளவுக்கு மேல்')",
    "year:vaakkil": "a year, written with வாக்கில் right after it to mean 'around that year' (write '{X}-வாக்கில்' or "
                    "'{X} வாக்கில்', for example 'இந்த மரபு {X}-வாக்கில் தொடங்கியது')",
    "range:recipe": "an approximate count of items in a recipe or a list of ingredients or materials, written like "
                    "4-5 or 2-3 right after the item's name and followed by a comma (for example 'பூண்டு {X}, இஞ்சி "
                    "ஒரு துண்டு', 'பச்சை மிளகாய் {X}, உப்பு தேவையான அளவு')",
    "date:list": "a full date written like நவம்பர் 29 1978 or 12 ஜனவரி 1950 at the start of a timeline entry, "
                 "followed by a dash and the event (write '{X} - ' and then the event, for example '{X} - புதிய "
                 "அணை திறக்கப்பட்டது')",
    "slash:allday": "the expression 24/7 meaning round the clock (for example '{X} சேவை', '{X} இயங்கும் கட்டுப்பாட்டு "
                    "அறை', 'மருத்துவமனை {X} திறந்திருக்கும்')",
}
FREQUENT_CODES = ("CO2", "5G", "COVID-19", "H1N1", "A320", "BS6", "S24", "AI171", "F-16", "Su-30MKI")
SLOT_DOMAINS = {"roman:regnal": {"politics", "education", "cinema", "courts"},
                "roman:part": {"cinema", "education", "technology", "sports", "business"},
                "formula:expr": {"education", "technology"}, "formula:quantity": {"education", "technology"},
                "phone:hotline": {"politics", "health", "weather", "education", "business", "courts"},
                "pin:address": {"politics", "business", "health", "education", "courts"},
                "trainno:wide": {"politics", "business", "weather", "education", "agriculture", "courts"},
                "unit:pressure": {"health", "weather"},
                "year:vaakkil": {"politics", "cinema", "education", "technology", "business", "agriculture"},
                "range:recipe": {"health", "cinema", "agriculture"},
                "date:list": {"politics", "sports", "cinema", "education", "weather", "technology", "courts"},
                "slash:allday": {"business", "health", "technology", "politics", "courts"},
                "score": {"sports"}, "fraction:points": {"sports", "education"}, "trainno": {"politics", "business", "weather", "education", "technology", "agriculture", "courts"},
                "time:24h": {"politics", "business", "weather", "education", "technology", "sports", "agriculture", "courts"},
                "score:loss": {"sports"}, "score:sets": {"sports"}, "score:points": {"sports"}, "score:chess": {"sports"},
                "cricket:team": {"sports"}, "cricket:bowling": {"sports"},
                "slash:season": {"sports", "education", "cinema", "business"},
                "slash:address": {"politics", "business", "health", "education", "courts"},
                "slash:pad": {"technology"}, "slash:idiom": {"politics", "technology", "business", "courts"},
                "slash:trainpair": {"politics", "business", "weather", "education", "agriculture", "courts"},
                "slash:rating": {"cinema", "technology", "education", "sports", "business"},
                "slash:mixedfrac": {"technology", "agriculture", "health", "business"},
                "slash:ratio": {"education", "business", "health", "agriculture", "sports", "technology"},
                "hyphen:dashlist": {"cinema", "education", "politics", "health", "agriculture", "courts"},
                "hyphen:road": {"politics", "weather", "business", "agriculture", "courts"},
                "hyphen:name": {"technology", "health", "education", "agriculture", "courts", "politics"},
                "range:verse": {"education", "cinema", "politics", "courts"},
                "range:monthyear": {"politics", "business", "sports", "education", "courts"},
                "range:century": {"education", "cinema", "politics", "agriculture"},
                "currency:foreign": {"business", "sports", "cinema", "technology", "politics", "courts"},
                "rupee:wordfirst": {"business", "politics", "education", "health", "cinema", "agriculture", "courts"},
                "time:plain": {"politics", "business", "weather", "education", "sports", "cinema", "health",
                               "technology", "agriculture", "courts"},
                "time:seconds": {"technology", "sports", "weather", "health", "courts"},
                "time:utc": {"technology", "weather", "education", "business", "agriculture"},
                "hyphen:name2": {"technology", "health", "education", "agriculture", "courts", "politics",
                                 "business", "weather"},
                "latincode:wide": {"technology", "health", "business", "sports", "politics", "weather", "agriculture",
                                   "courts"},
                "latincode": {"technology", "health", "business", "sports", "politics", "weather", "agriculture",
                              "courts"}}
# Calls per (slot, domain) where one call per domain would leave a slot with too few carriers.
SLOT_CALLS = {"roman:regnal": 4, "roman:part": 3, "formula:expr": 7, "formula:quantity": 5, "phone:hotline": 2,
              "pin:address": 2, "trainno:wide": 2, "unit:pressure": 4, "year:vaakkil": 2, "range:recipe": 4,
              "date:list": 2, "slash:allday": 2, "latincode:wide": 5, "hyphen:name2": 3, "score:loss": 6, "score:sets": 6, "score:points": 4, "score:chess": 3, "cricket:team": 6,
              "cricket:bowling": 6, "slash:pad": 5, "slash:rating": 2, "slash:mixedfrac": 2, "slash:ratio": 2,
              "slash:season": 2, "hyphen:road": 2, "range:century": 2, "currency:foreign": 2, "rupee:wordfirst": 2,
              "latincode": 2, "time:seconds": 2, "time:utc": 2}
DOMAIN_NAME = {"cricket:team": "கிரிக்கெட்", "cricket:bowling": "கிரிக்கெட்"}  # sports excludes cricket elsewhere
# Written suffixes after the slot, longest first, and the tag each one carries.
SUFFIXES = sorted([("க்கும்", "kkum"), ("க்குள்", "kkul"), ("க்கு", "kku"), ("க்கான", "kkaana"), ("ற்கான", "kkaana"),
                   ("இலிருந்து", "ilirunthu"), ("லிருந்து", "ilirunthu"), ("இலும்", "ilum"), ("லும்", "ilum"),
                   ("இல்", "il"), ("ல்", "il"), ("இன்", "in"), ("ஐயும்", "aiyum"), ("ஐ", "ai"), ("யை", "ai"),
                   ("உடன்", "udan"), ("ஆல்", "aal"), ("ஆகவும்", "aagavum"), ("ஆக", "aaga"), ("ஆன", "aana"),
                   ("ஆம்", "aam")], key=lambda p: -len(p[0]))
# A suffix written apart from the slot is read merged (C1); only these, and only as a whole word.
DETACHED = {"க்கு": "kku", "க்கும்": "kkum", "இல்": "il", "இலிருந்து": "ilirunthu", "லிருந்து": "ilirunthu",
            "இன்": "in", "ஐ": "ai", "யை": "ai", "உடன்": "udan", "ஆக": "aaga", "ஆகவும்": "aagavum"}
AAM_SLOTS = ("year", "range:year", "range:century")
TAMIL_LETTER = re.compile(r"[஀-௿]")
LATIN_WORD = re.compile(r"[A-Za-z]{2,}")
ROMAN = re.compile(r"(?<![A-Za-z])[IVXLC]{1,5}(?![A-Za-z])")
CODE = re.compile(r"(?<![A-Za-z0-9])(?=[A-Za-z0-9-]*[A-Za-z])(?=[A-Za-z0-9-]*\d)[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*(?![A-Za-z0-9])")


NO_SUFFIX_SLOTS = ("ordinal", "fraction", "alnum", "slash:idiom", "range:monthyear", "hyphen:dashlist", "roman",
                   "formula", "pin", "phone:hotline", "trainno:wide", "unit:pressure", "year:vaakkil",
                   "range:recipe", "date:list", "slash:allday")
LATIN_FORMULA = re.compile(r"[A-Za-z0-9+=−()×./\- ]")


def prompt_for(slot: str, domain: str, n: int) -> str:
    meaning = SLOT_MEANING[slot]
    if meaning is None:
        return (f"Write {n} different, natural Tamil news sentences about {domain}. They must contain no numbers, "
                "digits, dates, amounts or percentages at all. Vary length and structure. "
                "Answer with a JSON list of strings only.")
    if meaning == "CODE_WIDE":
        return (f"Write {n} different, natural Tamil news sentences about {domain}. Each sentence must contain one "
                "code written in Latin letters and digits, the way Tamil news writes it, and every sentence must use a "
                "DIFFERENT code. Pick from many kinds: aircraft and missiles (Mi-17, C-295, MQ-9B, Rafale-M is NOT "
                "allowed: it has no digit), launch vehicles and missions (PSLV-C58, GSLV-F14, LVM3-M4, Aditya-L1), "
                "chemicals (SO2, NH3, H2SO4, CH4, NO2), virus variants (H5N1, H3N2, JN1), vitamins (B12, D3, Omega-3), "
                "flights and trains (6E2341, UK834, EK542), chips and devices (DDR5, M3, A17, RTX4090, HDMI2), "
                "summits and teams (G20, G7, U19, U-17), roads (NH44, SH17), paddy and crop varieties (CO51, ADT43, "
                "IR20, ASD16), standards (BS4, IP68, Euro6). Do not use CO2, 5G, COVID-19, H1N1, A320, BS6, S24, "
                "AI171, F-16 or Su-30MKI. Write no other digits anywhere, no decimal points inside a code, and no "
                "Roman numerals. Answer with a JSON list of strings only.")
    if meaning == "CODE":
        return (f"Write {n} different, natural Tamil news sentences about {domain}. Each sentence must contain one or "
                "two codes written in Latin letters and digits, the way Tamil news writes them: a chemical formula, "
                "a model, a variant, a standard or a flight number (for example CO2, H1N1, COVID-19, Su-30MKI, A320, "
                "5G, BS6, AI171, Galaxy S24, F-16). Write no other digits anywhere, no decimal points inside a code, "
                "and no Roman numerals. Answer with a JSON list of strings only.")
    if slot.endswith(":sfx"):
        suffix = ""
    elif slot.split(":")[0] in NO_SUFFIX_SLOTS or slot in (*NO_SUFFIX_SLOTS, "range:century"):
        suffix = "Write {X} standing alone before the next word. "
    else:
        suffix = ("In about half of the sentences, attach a Tamil case suffix to {X} the way it is written after a "
                  "numeral in Tamil news (for example '{X}க்கு', '{X}ஆக', '{X}ஐ', '{X}ல்', '{X}-இலிருந்து', "
                  "'{X} இல்', '{X}க்கான'); in the rest, {X} stands alone before the next word. ")
    return (
        f"Write {n} different, natural Tamil news sentences about {domain}. Each sentence must contain the "
        f"placeholder {{X}} exactly once, where {{X}} stands for {meaning}. {suffix}"
        "Write no other digits or numbers anywhere in the sentence. Vary sentence length and structure, and use "
        "formal written Tamil. Answer with a JSON list of strings only."
    )


def parse_code_sentence(text: str) -> tuple[str, None] | None:
    """A latincode sentence: every digit sits inside a Latin letter-digit code, no decimal inside a code."""
    if "{X}" in text or re.search(r"[₹$%°€£¥௦-௯]|\d[.,]\d", text) or len(TAMIL_LETTER.findall(text)) < 15:
        return None
    if not CODE.search(text) or re.search(r"\d", CODE.sub("", text)) or ROMAN.search(text):
        return None
    return text, None


def parse_template(text: str, slot: str) -> tuple[str, str | None] | None:
    """(template with the suffix removed, tag), or None when the sentence breaks a rule."""
    text = " ".join(text.split())
    if slot == "nochange":
        ok = "{X}" not in text and not re.search(r"[0-9௦-௯₹$%]", text) and len(TAMIL_LETTER.findall(text)) > 15
        return (text, None) if ok else None
    if slot == "latincode":
        return parse_code_sentence(text)
    if slot == "latincode:wide":
        return None if any(c in text for c in FREQUENT_CODES) else parse_code_sentence(text)
    if text.count("{X}") != 1 or re.search(r"[0-9௦-௯₹$%°€£¥]", text.replace("{X}", "")):
        return None
    if slot == "year:vaakkil":  # 1991-வாக்கில் / 1991 வாக்கில்: the generator writes the join
        text = re.sub(r"\{X\}\s?-?\s?வாக்கில்", "{X} வாக்கில்", text)
        if "{X} வாக்கில்" not in text:
            return None
    if slot == "date:list":
        text = re.sub(r"\{X\}\s*[-–]\s*", "{X} - ", text)
        if "{X} - " not in text:
            return None
    if slot.startswith("roman:") and not re.search(r"[\u0b80-\u0bff]+ \{X\}", text):
        return None  # the numeral follows a name or a part word
    if slot == "range:recipe" and not re.search(r"\{X\},", text):
        return None
    if slot.startswith("formula:") and re.search(r"[A-Za-z]", text.replace("{X}", "")):
        return None  # the expression is the slot; Latin elsewhere would be read by another rule
    if ROMAN.search(text.replace("{X}", "")):
        return None  # Roman numerals are read by a rule this set does not train
    kind = slot.split(":")[0]
    if slot.startswith("latin:") and not LATIN_WORD.search(text.replace("{X}", "")):
        return None
    head, tail = text.split("{X}")
    if slot == "hyphen:road":
        head = re.sub(r"\s*[-–]\s*$", " ", head)  # the generator writes the dash
    if slot == "hyphen:dashlist" and not re.search(r"[-–] $", head):
        return None
    if slot == "rupee:wordfirst" and not head.endswith("ரூபாய் "):
        return None
    tail = tail.removeprefix("-")
    if slot in AAM_SLOTS and tail.startswith(" ஆம்"):  # "{X} ஆம் ஆண்டு" is written apart but read joined (D1)
        tail = tail[1:]
    tag = None
    for written, t in SUFFIXES:
        if tail.startswith(written) and (t != "aam" or slot in AAM_SLOTS) and not (t == "aaga" and slot in ("year", "date")):
            tag, tail = t, tail[len(written):]
            break
    if tag is None and slot in AAM_SLOTS and tail.startswith("ம் "):
        tag, tail = "aam", tail[2:]
    if tag is None and (m := re.match(r" (\S+)(?=$|[\s,.;:!?])", tail)) and m.group(1) in DETACHED \
            and not (m.group(1) == "ஆக" and tail[m.end():].startswith(" இருந்")):
        if slot not in ("year", "date") or m.group(1) != "ஆக":
            tag, tail = DETACHED[m.group(1)], tail[m.end():]
    if tag is None and tail[:1] and TAMIL_LETTER.match(tail[:1]):
        return None  # something glued to the slot that is not a known suffix
    if slot == "ordinal" and tag:
        return None
    if kind == "score" and tail.startswith(" ஆக"):  # "{X} ஆக வென்றது" is written apart but read joined
        tail = tail[1:]
    if slot == "fraction:points" and "புள்ளி" not in tail:
        return None
    if slot == "alnum:glued" and head.endswith("-"):
        return None
    if (kind in ("fraction", "alnum") or slot in NO_SUFFIX_SLOTS or kind in NO_SUFFIX_SLOTS) and tag:
        return None
    if kind == "alnum" and not re.search(r"[\u0b80-\u0bff]-?[\u0b80-\u0bff]?$", head):
        return None  # the number must be glued to the letters of a name
    if slot.startswith("range") and slot != "range:verse" and tag not in (None, "il", "aam"):
        return None
    if slot == "range:century" and tag != "aam":
        return None
    if slot in ("time", "time:24h") and tag and tail.startswith(" மணி"):
        return None
    if slot in ("time:plain", "time:seconds", "time:utc") and re.match(r"\s*மணி", tail):
        return None
    if slot == "time:utc" and not re.search(r"(ஒ\.?ச\.?நே\.?|UTC|GMT|ஒசநே) ?$", head):
        return None
    if kind == "cricket" and re.match(r"\s*(ரன்|ஓட்ட)", tail):
        return None
    if slot.endswith(":sfx") and tag is None:
        return None
    if slot == "hyphen:name2" and (tag or not NAME_CUE.search(head + "{X}" + tail)):
        return None
    return head + "{X}" + tail, tag


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="deepseek-ai/DeepSeek-V4.1-Flash-1017")
    ap.add_argument("--per-call", type=int, default=12)
    ap.add_argument("--calls", type=int, default=2, help="calls per (slot, domain)")
    ap.add_argument("--slots", default="", help="comma-separated subset of slots (default: all)")
    ap.add_argument("--append", action="store_true", help="add to an existing file, skipping its templates")
    ap.add_argument("--base-url", default="https://router.huggingface.co/v1")
    ap.add_argument("--api-key-env", default="HF_TOKEN")
    ap.add_argument("--dry-run", action="store_true", help="print the number of calls and stop")
    args = ap.parse_args()
    base, key = args.base_url, os.environ.get(args.api_key_env, "")
    jobs = [(slot, dkey, dname, split, i)
            for split, domains in (("train", TRAIN_DOMAINS), ("eval", EVAL_DOMAINS))
            for dkey, dname in domains.items() for slot in (args.slots.split(",") if args.slots else SLOT_MEANING)
            if dkey in SLOT_DOMAINS.get(slot, {dkey}) for i in range(SLOT_CALLS.get(slot, args.calls))]
    if args.dry_run:
        print(f"{len(jobs)} calls")
        return

    def run(job):
        slot, dkey, dname, split, i = job
        msg = [{"role": "user", "content": prompt_for(slot, DOMAIN_NAME.get(slot, dname), args.per_call)}]
        try:
            reply = chat(base, key, args.model, msg, 16384)  # reasoning models spend most of it thinking
            items = json.loads(reply[reply.index("["): reply.rindex("]") + 1])
        except Exception as e:  # a malformed reply costs one call, not the run
            print("skip", slot, dkey, i, type(e).__name__)
            return []
        out = []
        for item in items:
            parsed = parse_template(str(item), slot)
            if parsed:
                cls, _, unit = slot.partition(":")
                unit = {"sfx": None, "wide": None, "name2": "name", "regnal": None, "part": None,
                        "address": None}.get(unit, unit)
                out.append({"class": cls, "unit": unit or None, "domain": dkey, "split": split,
                            "template": parsed[0], "tag": parsed[1]})
        return out

    seen, kept = set(), 0
    if args.append and os.path.exists(args.out):
        seen = {json.loads(line)["template"] for line in open(args.out, encoding="utf-8")}
    with open(args.out, "a" if args.append else "w", encoding="utf-8") as f, ThreadPoolExecutor(16) as pool:
        for rows in pool.map(run, jobs):
            for r in rows:
                if r["template"] not in seen:
                    seen.add(r["template"])
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
                    kept += 1
    print(f"{len(jobs)} calls, {kept} templates kept")


if __name__ == "__main__":
    main()
