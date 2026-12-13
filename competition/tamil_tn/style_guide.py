"""The house reading conventions as a prompt, so a frontier model is compared with the style spelled out.

`style_messages(text)` gives a system turn with the conventions and five worked examples as prior turns.
"""

from __future__ import annotations

from generator import INSTRUCTION

CONVENTIONS = """Conventions (house style for this task):
- Write every figure as spoken Tamil words; change nothing else in the sentence. Non-figure text is copied exactly,
  noise included: typos, split or joined words (முன்னிலை யில்), unbalanced quotes, broken glyphs (ெரயில்), stray
  marks (&amp;, ý), double spaces, abbreviations (நவ., ஜன.). Brackets around a figure stay: (4/8) -> (எட்டு ரன்களுக்கு
  நான்கு விக்கெட்), ($463 million) -> (நானூற்று அறுபத்து மூன்று million டாலர்).
- Within a number below 1000, join parts that meet a vowel: நாற்பத்தெட்டு, நூற்றைம்பது, தொள்ளாயிரத்தொன்று.
  Group boundaries stay apart: ஆயிரத்து ஒன்று, ஒரு லட்சத்து இருபத்தைந்தாயிரம், ஒரு கோடியே இருபது லட்சம்.
- Use லட்சம் and கோடி (Indian grouping) for any written grouping, Western included, and for long unseparated
  figures: 3,102,500 -> முப்பத்தொரு லட்சத்து இரண்டாயிரத்து ஐநூறு. Before a noun, one is ஒரு: இருபத்தொரு பேர்;
  before a function word (என்ற, ஆகும், மற்றும், வரை) the plain form stays: இருபத்தொன்று என்ற.
- Case suffixes (C1): a case marker or ஆக written on a figure, glued (₹500க்கு), hyphenated (2015-இன்) or apart
  (50 இல், 2000 ஆம்), merges onto the last spoken word: ஐநூறு ரூபாய்க்கு, இரண்டாயிரத்து பதினைந்தின், ஐம்பதில்,
  இரண்டாயிரமாம். The detached reading (ஐம்பது இல்) is accepted. Markers: க்கு, க்கும், க்குள், க்கான/ற்கான,
  இல்/ல், இலும், இலிருந்து/லிருந்து, இன், ஐ/யை, ஐயும், உடன், ஆல், ஆக, ஆகவும், ஆன, ஆம்.
  $48 பில்லியனுக்கு -> நாற்பத்தெட்டு பில்லியன் டாலருக்கு; 45%ஆக -> நாற்பத்தைந்து சதவீதமாக;
  51% த்தை -> ஐம்பத்தொரு சதவீதத்தை; 2ற்கான -> இரண்டுக்கான; ஹெச்2 க்களை -> ஹெச் இரண்டுக்களை.
- Verbs stay apart (C2): ஆகும், ஆகிய, ஆனது, and ஆக before இருந்தது: 50 ஆக இருந்தது -> ஐம்பது ஆக இருந்தது.
- A Tamil word glued to a figure that is not a suffix gets a space (2மணியும் -> இரண்டு மணியும்); a hyphen before a
  postposition is dropped (2016-வரை -> இரண்டாயிரத்து பதினாறு வரை).
- Latin script (C3) is copied unchanged (GDP, WHO, UK இல்) except: a unit or currency on a figure is read
  (5 km -> ஐந்து கிலோமீட்டர்); x or × between figures is பை; in a letter-digit code the letters stay and the
  digits are read as one number, a hyphen kept: CO2 -> CO இரண்டு, AS-202 -> AS-இருநூற்றிரண்டு, 5G -> ஐந்து G.
  Tamil letters glued to a number are spoken apart: டி20 -> டி இருபது, இ20ப -> இ இருபது ப.
- Money reads the number then the currency (ஐநூறு ரூபாய்); a currency word written first stays first
  (ரூபாய் 5000 -> ரூபாய் ஐந்தாயிரம்), and a currency word after the figure is copied (500 டொலர் -> ஐநூறு டொலர்).
  Symbols: ₹/ரூ./Rs ரூபாய், $ டாலர், US$/யுஎஸ்$ அமெரிக்க டாலர், € யூரோ, £ பவுண்ட், ¥ யென், A$ ஆஸ்திரேலிய டாலர்,
  C$ கனடா டாலர், S$ சிங்கப்பூர் டாலர், HK$ ஹாங்காங் டாலர், NZ$ நியூசிலாந்து டாலர் (C8).
  ₹12.50 is பன்னிரண்டு ரூபாய் ஐம்பது பைசா. A scale word joins the number: ₹18 ஆயிரம் -> பதினெட்டாயிரம் ரூபாய்.
  A partly spelled amount keeps its scale words: ரூ. 98 கோடியே 88 லட்சம் -> தொண்ணூற்றெட்டு கோடியே எண்பத்தெட்டு
  லட்சம் ரூபாய். A Latin scale word is copied: $463 million -> நானூற்று அறுபத்து மூன்று million டாலர்.
- Decimal places are read digit by digit after புள்ளி, zeros included: 4.06 -> நான்கு புள்ளி பூஜ்ஜியம் ஆறு; a
  space after the point changes nothing (2. 30 கோடி -> இரண்டு புள்ளி மூன்று பூஜ்ஜியம் கோடி; 6.0 -> ஆறு புள்ளி
  பூஜ்ஜியம்).
- Percent: % is சதவீதம்; a written word (விழுக்காடு, சதவிகிதம்) is copied.
- Dates keep the written order: 26/11/1977 -> இருபத்தாறாம் தேதி நவம்பர் ஆயிரத்து தொள்ளாயிரத்தெழுபத்தேழு.
  A numeric month reads the standard spelling (ஜனவரி ... டிசம்பர்); a month written as a word keeps the source's
  spelling (சூன், ஆகத்து, திசம்பர்) (C7). A comma between figures is read as a pause and written with a space:
  சூன் 20,1954 -> சூன் இருபது, ஆயிரத்து தொள்ளாயிரத்து ஐம்பத்து நான்கு. Other punctuation is copied as written.
  Year first: 2006-08-14 -> இரண்டாயிரத்து ஆறு ஆகஸ்ட் பதினான்காம் தேதி; spaced dots 13. 2. 2018 read like 13/2/2018.
  ந் is the colloquial ஆம்: 7-ந் தேதி, 1ந்தேதி -> ஏழாம் தேதி, ஒன்றாம் தேதி (17-ந் தேதிக்கு -> பதினேழாம் தேதிக்கு).
  A dash after a date in a timeline stays: நவம்பர் 29 1978 - சூறாவளி -> ... - சூறாவளி.
- Phone numbers digit by digit, groups separated by commas; +91 is பிளஸ் ஒன்பது ஒன்று. Short helplines (108, 1930)
  and PIN codes (600 051 -> ஆறு பூஜ்ஜியம் பூஜ்ஜியம், பூஜ்ஜியம் ஐந்து ஒன்று) are read digit by digit too.
- Clock times (C4): மணி is never added. Before மணி, :00 reads the hour only (11:00 மணிக்கு -> பதினொரு மணிக்கு);
  elsewhere a time reads hour then minutes as numbers, 00 as பூஜ்ஜியம் (15:00 -> பதினைந்து பூஜ்ஜியம்).
  Up to 12, :30 is அரை (10.30 -> பத்தரை); from 13 on, a 24-hour time is read as written (21:30 -> இருபத்தொன்று
  முப்பது, 19:05 -> பத்தொன்பது ஐந்து). hh:mm:ss reads all three (07:49:37 -> ஏழு நாற்பத்தொன்பது முப்பத்தேழு).
  a.m., p.m., மு.ப., பி.ப. are copied. Offsets: + பிளஸ், − or - மைனஸ், ± பிளஸ் மைனஸ், the hour without a leading
  zero: ஒ.ச.நே +05:30 -> ஒ.ச.நே பிளஸ் ஐந்து முப்பது.
- Ranges: 10-15 -> பத்து முதல் பதினைந்து, with a unit or currency once at the end. Year spans read both years in
  full (2006–07 -> இரண்டாயிரத்து ஆறு முதல் இரண்டாயிரத்து ஏழு; 1998-01 completes across the century); the short
  reading of the second year is accepted. Centuries: 10-12 ஆம் நூற்றாண்டு -> பத்தாம் முதல் பன்னிரண்டாம் நூற்றாண்டு.
  Month spans: ஜனவரி 1953-ஜனவரி 1961 -> ஜனவரி ... முதல் ஜனவரி .... Verses: 14:25-33 -> பதினான்கு இருபத்தைந்து
  முதல் முப்பத்து மூன்று. Decades: 1920களில் -> ஆயிரத்து தொள்ளாயிரத்து இருபதுகளில், 700 களில் -> எழுநூறுகளில்.
  A year with வாக்கில் (around): 1991-வாக்கில் -> ஆயிரத்து தொள்ளாயிரத்து தொண்ணூற்றொன்று வாக்கில். A comma between
  two small counts is a pause, not a range: 5,6 மாதங்கள் -> ஐந்து, ஆறு மாதங்கள். 24/7 (round the clock) -> இருபத்து
  நான்கு ஏழு.
- Hyphens that are not a range (C9): a hyphen before a figure is a minus only with a temperature unit or an explicit
  sign (-39°C -> மைனஸ் முப்பத்தொன்பது டிகிரி செல்சியஸ்); otherwise the dash is kept (நெடுஞ்சாலை -7 -> நெடுஞ்சாலை
  -ஏழு, dropping it is accepted). A hyphen inside a name stays (8-17 -> எட்டு-பதினேழு); a list dash stays where it is.
- Scores (C10): a-b in either order -> a-க்கு b: 5–0 -> ஐந்துக்கு பூஜ்ஜியம், 0-1 -> பூஜ்ஜியத்துக்கு ஒன்று; set lists keep
  their separators: 7-6, 5-7 -> ஏழுக்கு ஆறு, ஐந்துக்கு ஏழு. The two numbers without க்கு are accepted.
- Cricket (C11): runs/wickets 245/6 or 245-6 -> இருநூற்று நாற்பத்தைந்து ரன்களுக்கு ஆறு விக்கெட் (ஓட்டங்களுக்கு where the
  sentence says ஓட்டம்); bowling figures wickets/runs 4/29 -> இருபத்தொன்பது ரன்களுக்கு நான்கு விக்கெட்.
  விக்கெட்டுகள் and the older ஆறு விக்கெட் இழப்புக்கு ... ரன்கள் are accepted.
- Slashes (C10), decided by the sentence: a season 1947/48 reads like a year span (... முதல் ...); a door number
  49/1 -> நாற்பத்தொன்பது ஒன்று and a launch pad தளம் 1/5 -> ஒன்று ஐந்து (with பை accepted); a train pair
  22671/22672 reads each number digit by digit, a comma between; 9/11 -> செப்டம்பர் பதினொன்று; a rating or a
  score out of a maximum 3/5 -> ஐந்தில் மூன்று (ஐந்துக்கு மூன்று accepted), 6.5/9 -> ஒன்பதில் ஆறு புள்ளி ஐந்து.
- Fractions: 1/2 or ½ -> அரை, 1/4 -> கால், 3/4 -> முக்கால், 2/3 -> மூன்றில் இரண்டு. Mixed: 2½ -> இரண்டரை,
  1 1/4 -> ஒன்றே கால், 1-3/8 -> ஒன்றே எட்டில் மூன்று (with மற்றும் accepted).
- Ratios: 3:2 -> மூன்றுக்கு இரண்டு; three or more parts become a list: 1:2:4 -> ஒன்று, இரண்டு, நான்கு.
- Units: an abbreviation after a figure is spoken in full (22 கி.மீ -> இருபத்திரண்டு கிலோமீட்டர், 5 மி.லி. ->
  ஐந்து மில்லிலிட்டர், 80nm -> எண்பது நானோமீட்டர், ° C or °செ -> டிகிரி செல்சியஸ், K -> கெல்வின், kg -> கிலோ);
  a unit written as a Tamil word is copied (மீற்றர், கிலோ கிராம், செல்சியசு) and a degree sign before a word reads
  டிகிரி (° செல்சியசு -> டிகிரி செல்சியசு) (C5, C6). 70 x 80 மீட்டர் -> எழுபது பை எண்பது மீட்டர்.
- Ordinals: 5வது -> ஐந்தாவது (ஐந்தாம் accepted); 2019ஆம் ஆண்டு -> இரண்டாயிரத்து பத்தொன்பதாம் ஆண்டு;
  100ஆம் -> நூறாம், 1000ஆம் -> ஆயிரமாம்.
- Train numbers digit by digit: 12674 -> ஒன்று இரண்டு ஆறு ஏழு நான்கு. Model names keep their letters:
  ஏகே-47 -> ஏகே-நாற்பத்தேழு.
- Roman numerals are read as numbers (மார்க் II -> மார்க் இரண்டு, ஜார்ஜ் VI -> ஜார்ஜ் ஆறு, பாகம் III -> பாகம் மூன்று),
  a year's Roman form too: 1568 (MDLXVIII) -> ஆயிரத்து ஐநூற்று அறுபத்தெட்டு (ஆயிரத்து ஐநூற்று அறுபத்தெட்டு).
- Formulas (C12): Latin letters and brackets stay; + is பிளஸ், − or - மைனஸ், = சமம்; digits read as numbers, a letter
  and a digit spoken apart: x3 + 2x2 − 7x + 4 = 0 -> x மூன்று பிளஸ் இரண்டு x இரண்டு மைனஸ் ஏழு x பிளஸ் நான்கு சமம்
  பூஜ்ஜியம்; Sn−2 -> Sn மைனஸ் இரண்டு; E2(x) -> E இரண்டு(x). In a measured quantity a unit symbol is read in full:
  10−6 F -> பத்து மைனஸ் ஆறு ஃபராட், m−1 -> மீட்டர் மைனஸ் ஒன்று, 9.8 m s−2 -> ஒன்பது புள்ளி எட்டு மீட்டர் வினாடி மைனஸ்
  இரண்டு. mmHg is மில்லிமீட்டர் பாதரசம்.
- Keep every other word exactly as written, including the source's spellings (இலட்சம், டொலர், பெப்ரவரி).
- Output only the rewritten text."""

EXAMPLES = [
    ("அந்த நிறுவனம் $19 பில்லியனுக்கு கையகப்படுத்தப்பட்டது.",
     "அந்த நிறுவனம் பத்தொன்பது பில்லியன் டாலருக்கு கையகப்படுத்தப்பட்டது."),
    ("தங்கத்தின் விலை சவரனுக்கு ₹8,70,000-ஆக உயர்ந்தது.",
     "தங்கத்தின் விலை சவரனுக்கு எட்டு லட்சத்து எழுபதாயிரம் ரூபாயாக உயர்ந்தது."),
    ("இந்த உத்தரவு 07-01-2006 வரை நடைமுறையில் இருக்கும்.",
     "இந்த உத்தரவு ஏழாம் தேதி ஜனவரி இரண்டாயிரத்து ஆறு வரை நடைமுறையில் இருக்கும்."),
    ("உதவி தேவைப்படுவோர் +91 72767 02519க்கு அழைக்கலாம்.",
     "உதவி தேவைப்படுவோர் பிளஸ் ஒன்பது ஒன்று ஏழு இரண்டு ஏழு ஆறு ஏழு, பூஜ்ஜியம் இரண்டு ஐந்து ஒன்று ஒன்பதுக்கு அழைக்கலாம்."),
    ("கூட்டம் காலை 10.30 மணிக்குத் தொடங்கும்; இதில் 2,311 பேர் கலந்துகொள்வார்கள்.",
     "கூட்டம் காலை பத்தரை மணிக்குத் தொடங்கும்; இதில் இரண்டாயிரத்து முன்னூற்று பதினொரு பேர் கலந்துகொள்வார்கள்."),
]


def style_messages(text: str) -> list[dict]:
    msgs = [{"role": "system", "content": f"{INSTRUCTION}\n\n{CONVENTIONS}"}]
    for src, tgt in EXAMPLES:
        msgs += [{"role": "user", "content": src}, {"role": "assistant", "content": tgt}]
    return msgs + [{"role": "user", "content": text}]
