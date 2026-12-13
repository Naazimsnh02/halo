# v6 gold changes: wild, wildtest, wild3, wild4

Written by `runs/rescore_v6/regold.py` from the committed gold (copy in `runs/rescore_v6/old_gold/`) under the
v6 conventions C1-C10 and the rulings D1 (ordinal marker apart) and D2 (written separator kept), and readings style_guide.py documents (SG). Primaries change only where a convention requires it; all other entries are accepted
readings (ALTs) added or removed by rule. `before` / `after` show the differing words with one word of context;
for an added ALT, `before` is the reading it was derived from.

| set | items | primary changed | items with new ALTs | ALTs before | ALTs after |
|---|---|---|---|---|---|
| wild | 255 | 1 | 94 | 38 | 162 |
| wildtest | 150 | 5 | 53 | 49 | 139 |
| wild3 | 189 | 0 | 83 | 73 | 222 |
| wild4 | 189 | 1 | 84 | 68 | 287 |

| rule | change | count |
|---|---|---|
| C1 | ALT added | 176 |
| C10 | ALT added | 39 |
| C2 | ALT added | 22 |
| C2 | primary | 4 |
| C3d | primary | 1 |
| C4 | ALT removed | 8 |
| C4 | primary | 1 |
| C9 | ALT added | 2 |
| C9 | primary | 1 |
| D1 | ALT added | 229 |
| D2 | ALT added | 94 |
| SG | ALT added | 33 |

## Primary changes

| id | rule | before | after | why |
|---|---|---|---|---|
| wild-0049 | C2 | மூன்று சதவீதமாகும். | மூன்று சதவீதம் ஆகும். | the source writes the verb apart after the figure; it stays apart (merged form is an ALT) |
| wildtest-0003 | C2 | ஐந்து டாலராக இருந்தது. | ஐந்து டாலர் ஆக இருந்தது. | ஆக இருந்தது after a figure stays apart (merged form is an ALT) |
| wildtest-0038 | C2 | ஐந்து சதவீதமாகும். | ஐந்து சதவீதம் ஆகும். | the source writes the verb apart after the figure; it stays apart (merged form is an ALT) |
| wildtest-0119 | C2 | எண்ணூற்று நாற்பதாக இருக்கலாம் | எண்ணூற்று நாற்பது ஆக இருக்கலாம் | ஆக இரு… after a figure stays apart (merged form is an ALT) |
| wildtest-0143 | C3d | வுரூபிளேவ்ஸ்கி கார்பன் டை ஆக்சைடு ஐதரேட்டைக் | வுரூபிளேவ்ஸ்கி CO இரண்டு ஐதரேட்டைக் | letter-digit code: letters stay, digits are read (CO2 -> CO இரண்டு); the expansion to a chemical name is no longer accepted |
| wildtest-0145 | C9 | நெடுஞ்சாலை ஏழு உடனும் | நெடுஞ்சாலை -ஏழு உடனும் | a hyphen before a number with no temperature unit is a dash and is kept (the reading without it is an ALT) |
| wild4-0044 | C4 | இரவு பத்து மணிக்கு துணுக்கை | இரவு பத்துக்கு துணுக்கை | never insert மணி: 10:00:00க்கு reads as written (hour only for :00:00; the all-digits reading stays an ALT) |

## ALTs removed

| id | rule | primary | removed ALT | why |
|---|---|---|---|---|
| wild-0068 | C4 | நுழைந்து இருபத்தொன்று முப்பது மணியளவில் | நுழைந்து இரவு ஒன்பதரை மணியளவில் | reads a 24-hour time as a 12-hour one; times are read as written |
| wildtest-0049 | C4 | ஒன்பது, பதினெட்டு இருபது | ஒன்பது, மாலை ஆறு இருபது | reads a 24-hour time as a 12-hour one; times are read as written |
| wildtest-0051 | C4 | இருந்து பத்தொன்பது ஐந்து | இருந்து இரவு ஏழு ஐந்து | reads a 24-hour time as a 12-hour one; times are read as written |
| wild3-0048 | C4 | பொதுவாக இருபது முப்பது மணி | பொதுவாக இரவு எட்டரை மணி | reads a 24-hour time as a 12-hour one; times are read as written |
| wild3-0049 | C4 | கணக்கு பதினெட்டு முப்பது பிகோநேர | கணக்கு மாலை ஆறரை பிகோநேர | reads a 24-hour time as a 12-hour one; times are read as written |
| wild4-0040 | C4 | இருபது நான்குக்கு விளையாட்டுக்களின் | இருபது நான்கு மணிக்கு விளையாட்டுக்களின் | inserts மணி |
| wild4-0043 | C4 | கரையில் பதினெட்டு நாற்பத்தொன்பது | கரையில் மாலை ஆறு நாற்பத்தொன்பது | reads a 24-hour time as a 12-hour one; times are read as written |
| wild4-0046 | C4 | இரவு இருபத்தொன்று இருபத்து | இரவு ஒன்பது இருபத்து | reads a 24-hour time as a 12-hour one; times are read as written |

## ALTs added

| id | rule | before | after | why |
|---|---|---|---|---|
| wild-0007 | C1 | இரண்டாயிரத்து ஐந்தில் நியூயார்க்கு | இரண்டாயிரத்து ஐந்து இல் நியூயார்க்கு | case suffix kept apart from the number |
| wild-0007 | C2 | டிரில்லியன் டாலர் ஆகும். | டிரில்லியன் டாலராகும். | verb merged onto the figure |
| wild-0007 | C2 | டிரில்லியன் டாலர் ஆகும். | டிரில்லியன் டாலராகும். | verb merged onto the figure |
| wild-0013 | C1 | எண்ணூற்று தொண்ணூற்றொன்றில் ஆப்கன் | எண்ணூற்று தொண்ணூற்றொன்று இல் ஆப்கன் | case suffix kept apart from the number |
| wild-0015 | D1 | இரண்டாயிரத்து பன்னிரண்டாம் ஆண்டில் | இரண்டாயிரத்து பன்னிரண்டு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild-0017 | D1 | நாணயத்தை பதினாறாம் நூற்றாண்டில் | நாணயத்தை பதினாறு ஆம் நூற்றாண்டில் | ordinal marker kept apart from the number |
| wild-0021 | C1 | ஆயிரத்து தொள்ளாயிரத்தெண்பத்தாறில் அறிவித்தது. | ஆயிரத்து தொள்ளாயிரத்தெண்பத்தாறு இல் அறிவித்தது. | case suffix kept apart from the number |
| wild-0023 | D1 | இரண்டாயிரத்து பத்தாம் ஆண்டில் | இரண்டாயிரத்து பத்து ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild-0026 | D1 | தொள்ளாயிரத்து முப்பத்தெட்டாம் ஆண்டு | தொள்ளாயிரத்து முப்பத்தெட்டு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild-0027 | C1 | இருநூற்றைம்பது ரூபாய்க்கு அப்பாசாமியிடம் | இருநூற்றைம்பது ரூபாய் க்கு அப்பாசாமியிடம் | case suffix kept apart from the number |
| wild-0032 | C1 | தொள்ளாயிரத்து தொண்ணூற்றைந்தில் தஞ்சாவூரில் | தொள்ளாயிரத்து தொண்ணூற்றைந்து இல் தஞ்சாவூரில் | case suffix kept apart from the number |
| wild-0049 | C2 | மூன்று சதவீதம் ஆகும். | மூன்று சதவீதமாகும். | previous primary kept as an accepted reading |
| wild-0050 | SG | நாடுகளில் இருபத்தேழாவது இடத்தில் | நாடுகளில் இருபத்தேழாம் இடத்தில் | ordinal read with ஆம் (accepted by the style guide) |
| wild-0050 | SG | நாடுகளில் இருபத்தேழாவது இடத்தில் | நாடுகளில் இருபத்தேழாம் இடத்தில் | ordinal read with ஆம் (accepted by the style guide) |
| wild-0053 | C1 | இரண்டாயிரத்து எட்டில், நியூசிலாந்தின் | இரண்டாயிரத்து எட்டு இல், நியூசிலாந்தின் | case suffix kept apart from the number |
| wild-0065 | C1 | ஆயிரத்து தொள்ளாயிரத்திருபத்தொன்றில் செப்டம்பர் | ஆயிரத்து தொள்ளாயிரத்திருபத்தொன்று இல் செப்டம்பர் | case suffix kept apart from the number |
| wild-0065 | C1 | ஆயிரத்து தொள்ளாயிரத்திருபத்தொன்றில் செப்டம்பர் | ஆயிரத்து தொள்ளாயிரத்திருபத்தொன்று இல் செப்டம்பர் | case suffix kept apart from the number |
| wild-0069 | C1 | தொள்ளாயிரத்து பதினொன்றில் பகல் | தொள்ளாயிரத்து பதினொன்று இல் பகல் | case suffix kept apart from the number |
| wild-0082 | C1 | தொள்ளாயிரத்து தொண்ணூற்றாறில் கொழும்பில் | தொள்ளாயிரத்து தொண்ணூற்றாறு இல் கொழும்பில் | case suffix kept apart from the number |
| wild-0092 | D1 | ஆகஸ்ட் ஆறாம் தேதி | ஆகஸ்ட் ஆறு ஆம் தேதி | ordinal marker kept apart from the number |
| wild-0093 | C1 | இரண்டாயிரத்து பதினைந்தின் கணக்கெடுப்பின்படி | இரண்டாயிரத்து பதினைந்து இன் கணக்கெடுப்பின்படி | case suffix kept apart from the number |
| wild-0094 | C1 | ஆகஸ்ட் பத்தில் இவர்களுக்கு | ஆகஸ்ட் பத்து இல் இவர்களுக்கு | case suffix kept apart from the number |
| wild-0096 | C1 | ஆயிரத்து தொள்ளாயிரத்தைம்பத்தெட்டில் மீண்டும் | ஆயிரத்து தொள்ளாயிரத்தைம்பத்தெட்டு இல் மீண்டும் | case suffix kept apart from the number |
| wild-0097 | C1 | தொள்ளாயிரத்தெழுபத்து நான்கில் திருச்சிராப்பள்ளி | தொள்ளாயிரத்தெழுபத்து நான்கு இல் திருச்சிராப்பள்ளி | case suffix kept apart from the number |
| wild-0098 | C1 | இரண்டாயிரத்து நான்கில் இந்தியப் | இரண்டாயிரத்து நான்கு இல் இந்தியப் | case suffix kept apart from the number |
| wild-0099 | C1 | தொள்ளாயிரத்தெண்பத்து நான்கில் சீக்கியர்களான, | தொள்ளாயிரத்தெண்பத்து நான்கு இல் சீக்கியர்களான, | case suffix kept apart from the number |
| wild-0100 | C1 | தொள்ளாயிரத்து முப்பதில் ஆங்கிலேய | தொள்ளாயிரத்து முப்பது இல் ஆங்கிலேய | case suffix kept apart from the number |
| wild-0101 | C1 | டிசம்பர் ஒன்பதில் தி.மு.க. | டிசம்பர் ஒன்பது இல் தி.மு.க. | case suffix kept apart from the number |
| wild-0103 | C1 | இரண்டாயிரத்து நான்கில், பன்னிரண்டு | இரண்டாயிரத்து நான்கு இல், பன்னிரண்டு | case suffix kept apart from the number |
| wild-0105 | C1 | ஜனவரி ஒன்றில் உட்புற | ஜனவரி ஒன்று இல் உட்புற | case suffix kept apart from the number |
| wild-0108 | SG | தனது எழுபத்தாறாவது அகவையில் | தனது எழுபத்தாறாம் அகவையில் | ordinal read with ஆம் (accepted by the style guide) |
| wild-0108 | C1 | மார்ச் பதினான்கில் தனது | மார்ச் பதினான்கு இல் தனது | case suffix kept apart from the number |
| wild-0108 | C1 | மார்ச் பதினான்கில் தனது | மார்ச் பதினான்கு இல் தனது | case suffix kept apart from the number |
| wild-0109 | C1 | ஏப்ரல் நான்கில் இடம்பெற்ற | ஏப்ரல் நான்கு இல் இடம்பெற்ற | case suffix kept apart from the number |
| wild-0110 | D1 | அக்டோபர் பதினாறாம் நாள் | அக்டோபர் பதினாறு ஆம் நாள் | ordinal marker kept apart from the number |
| wild-0110 | D1 | ஆயிரத்து தொள்ளாயிரத்தெழுபத்தெட்டாம் ஆண்டு | ஆயிரத்து தொள்ளாயிரத்தெழுபத்தெட்டு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild-0110 | D1 | ஆயிரத்து தொள்ளாயிரத்தெழுபத்தெட்டாம் ஆண்டு அக்டோபர் பதினாறாம் நாள் | ஆயிரத்து தொள்ளாயிரத்தெழுபத்தெட்டு ஆம் ஆண்டு அக்டோபர் பதினாறு ஆம் நாள் | ordinal marker kept apart from the number |
| wild-0111 | C1 | நவம்பர் பதினைந்தில் உலகிலேயே | நவம்பர் பதினைந்து இல் உலகிலேயே | case suffix kept apart from the number |
| wild-0116 | C1 | இரண்டாயிரத்து எட்டில் நியூ | இரண்டாயிரத்து எட்டு இல் நியூ | case suffix kept apart from the number |
| wild-0119 | D1 | தொள்ளாயிரத்தைம்பத்து நான்காம் வருடம் | தொள்ளாயிரத்தைம்பத்து நான்கு ஆம் வருடம் | ordinal marker kept apart from the number |
| wild-0119 | D1 | நவம்பர் பன்னிரண்டாம் நாள் | நவம்பர் பன்னிரண்டு ஆம் நாள் | ordinal marker kept apart from the number |
| wild-0119 | D1 | நவம்பர் பன்னிரண்டாம் நாள் ஆயிரத்து தொள்ளாயிரத்தைம்பத்து நான்காம் வருடம் | நவம்பர் பன்னிரண்டு ஆம் நாள் ஆயிரத்து தொள்ளாயிரத்தைம்பத்து நான்கு ஆம் வருடம் | ordinal marker kept apart from the number |
| wild-0121 | C1 | தொள்ளாயிரத்தெண்பத்து நான்கில் கொலை | தொள்ளாயிரத்தெண்பத்து நான்கு இல் கொலை | case suffix kept apart from the number |
| wild-0121 | C1 | ஆயிரத்து தொள்ளாயிரத்தெண்பதில் பிரதமராக | ஆயிரத்து தொள்ளாயிரத்தெண்பது இல் பிரதமராக | case suffix kept apart from the number |
| wild-0121 | C1 | ஆயிரத்து தொள்ளாயிரத்தெண்பதில் பிரதமராக மீண்டும் பொறுப்பேற்றுக் கொண்ட இவர் ஆயிரத்து தொள்ளாயிரத்தெண்பத்து நான்கில் கொலை | ஆயிரத்து தொள்ளாயிரத்தெண்பது இல் பிரதமராக மீண்டும் பொறுப்பேற்றுக் கொண்ட இவர் ஆயிரத்து தொள்ளாயிரத்தெண்பத்து நான்கு இல் கொலை | case suffix kept apart from the number |
| wild-0122 | C1 | மே இருபதில் அடைந்தார். | மே இருபது இல் அடைந்தார். | case suffix kept apart from the number |
| wild-0123 | D1 | நவம்பர் பதினாறாம் தேதி | நவம்பர் பதினாறு ஆம் தேதி | ordinal marker kept apart from the number |
| wild-0123 | D1 | தொள்ளாயிரத்து நாற்பத்தைந்தாம் ஆண்டு | தொள்ளாயிரத்து நாற்பத்தைந்து ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild-0123 | D1 | தொள்ளாயிரத்து நாற்பத்தைந்தாம் ஆண்டு நவம்பர் பதினாறாம் தேதி | தொள்ளாயிரத்து நாற்பத்தைந்து ஆம் ஆண்டு நவம்பர் பதினாறு ஆம் தேதி | ordinal marker kept apart from the number |
| wild-0125 | C1 | ஐநூற்று நான்கில் வெளியான | ஐநூற்று நான்கு இல் வெளியான | case suffix kept apart from the number |
| wild-0125 | C1 | முதல் நான்கில் வெளியான | முதல் நான்கு இல் வெளியான | case suffix kept apart from the number |
| wild-0128 | C1 | நாற்பத்து நான்காயிரமாக நிர்ணயிக்கப்பட்டது. | நாற்பத்து நான்காயிரம் ஆக நிர்ணயிக்கப்பட்டது. | case suffix kept apart from the number |
| wild-0130 | D1 | முதல் பன்னிரண்டாம் நூற்றாண்டுகளில், | முதல் பன்னிரண்டு ஆம் நூற்றாண்டுகளில், | ordinal marker kept apart from the number |
| wild-0130 | D1 | பத்தாம் முதல் | பத்து ஆம் முதல் | ordinal marker kept apart from the number |
| wild-0130 | D1 | பத்தாம் முதல் பன்னிரண்டாம் நூற்றாண்டுகளில், | பத்து ஆம் முதல் பன்னிரண்டு ஆம் நூற்றாண்டுகளில், | ordinal marker kept apart from the number |
| wild-0130 | D1 | முதல் பன்னிரண்டாம் நூற்றாண்டுகளில், | முதல் பன்னிரண்டு ஆம் நூற்றாண்டுகளில், | ordinal marker kept apart from the number |
| wild-0131 | C1 | தொள்ளாயிரத்து பதினெட்டில், நாடாளுமன்ற | தொள்ளாயிரத்து பதினெட்டு இல், நாடாளுமன்ற | case suffix kept apart from the number |
| wild-0132 | D1 | முதல் நானூறாம் ஆண்டிற்கு | முதல் நானூறு ஆம் ஆண்டிற்கு | ordinal marker kept apart from the number |
| wild-0135 | D1 | ஆயிரத்து தொள்ளாயிரத்தெழுபத்தைந்தாம் ஆண்டில் | ஆயிரத்து தொள்ளாயிரத்தெழுபத்தைந்து ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild-0135 | D1 | முதல் எழுபத்தைந்தாம் ஆண்டில் | முதல் எழுபத்தைந்து ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild-0146 | D1 | எண்ணூற்று நாற்பத்தொன்பதாம் ஆண்டுகளின் | எண்ணூற்று நாற்பத்தொன்பது ஆம் ஆண்டுகளின் | ordinal marker kept apart from the number |
| wild-0150 | D1 | பத்தொன்பதாம் நூற்றாண்டில் | பத்தொன்பது ஆம் நூற்றாண்டில் | ordinal marker kept apart from the number |
| wild-0151 | D1 | ஆயிரத்து தொள்ளாயிரத்தெழுபத்தாறாம் ஆண்டு | ஆயிரத்து தொள்ளாயிரத்தெழுபத்தாறு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild-0152 | D1 | ஆயிரத்து தொள்ளாயிரத்தைம்பத்தொன்பதாம் ஆண்டு | ஆயிரத்து தொள்ளாயிரத்தைம்பத்தொன்பது ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild-0153 | D1 | தொள்ளாயிரத்து தொண்ணூற்றொன்பதாம் ஆண்டு | தொள்ளாயிரத்து தொண்ணூற்றொன்பது ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild-0154 | D1 | தொள்ளாயிரத்து நாற்பத்தெட்டாம் ஆண்டு | தொள்ளாயிரத்து நாற்பத்தெட்டு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild-0155 | D1 | அறுநூறாம் ஆண்டின் | அறுநூறு ஆம் ஆண்டின் | ordinal marker kept apart from the number |
| wild-0156 | SG | அவர்களின் எண்பதாவது பிறந்தநாள் | அவர்களின் எண்பதாம் பிறந்தநாள் | ordinal read with ஆம் (accepted by the style guide) |
| wild-0157 | D1 | மாதம் இருபத்திரண்டாம் தேதி | மாதம் இருபத்திரண்டு ஆம் தேதி | ordinal marker kept apart from the number |
| wild-0157 | D1 | அறுநூற்று முப்பத்தொன்பதாம் ஆண்டு | அறுநூற்று முப்பத்தொன்பது ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild-0157 | D1 | அறுநூற்று முப்பத்தொன்பதாம் ஆண்டு ஆகத்து மாதம் இருபத்திரண்டாம் தேதி | அறுநூற்று முப்பத்தொன்பது ஆம் ஆண்டு ஆகத்து மாதம் இருபத்திரண்டு ஆம் தேதி | ordinal marker kept apart from the number |
| wild-0158 | D1 | அறுநூற்று முப்பத்தொன்பதாம் ஆண்டு | அறுநூற்று முப்பத்தொன்பது ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild-0159 | D1 | இவர் இருபதாம் நூற்றாண்டின் | இவர் இருபது ஆம் நூற்றாண்டின் | ordinal marker kept apart from the number |
| wild-0160 | D1 | தொள்ளாயிரத்து நாற்பத்திரண்டாம் ஆண்டில் | தொள்ளாயிரத்து நாற்பத்திரண்டு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild-0161 | D1 | மாதம் இருபத்தொன்பதாம் நாள் | மாதம் இருபத்தொன்பது ஆம் நாள் | ordinal marker kept apart from the number |
| wild-0161 | D1 | தொள்ளாயிரத்தைம்பத்து மூன்றாம் ஆண்டு | தொள்ளாயிரத்தைம்பத்து மூன்று ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild-0161 | D1 | தொள்ளாயிரத்தைம்பத்து மூன்றாம் ஆண்டு மே மாதம் இருபத்தொன்பதாம் நாள் | தொள்ளாயிரத்தைம்பத்து மூன்று ஆம் ஆண்டு மே மாதம் இருபத்தொன்பது ஆம் நாள் | ordinal marker kept apart from the number |
| wild-0162 | SG | இணையாருக்கு எட்டாவது மகனாக | இணையாருக்கு எட்டாம் மகனாக | ordinal read with ஆம் (accepted by the style guide) |
| wild-0163 | D1 | ஆறாம் நூற்றாண்டில் | ஆறு ஆம் நூற்றாண்டில் | ordinal marker kept apart from the number |
| wild-0164 | D1 | தொண்ணூற்று நான்காம் ஆண்டு | தொண்ணூற்று நான்கு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild-0165 | D1 | இரண்டாம் நூற்றாண்டுக்குப் | இரண்டு ஆம் நூற்றாண்டுக்குப் | ordinal marker kept apart from the number |
| wild-0166 | D1 | ஆயிரத்து தொள்ளாயிரத்தறுபத்தேழாம் ஆண்டு | ஆயிரத்து தொள்ளாயிரத்தறுபத்தேழு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild-0167 | D1 | பிறந்த ஐந்தாம் நாளில் | பிறந்த ஐந்து ஆம் நாளில் | ordinal marker kept apart from the number |
| wild-0168 | D1 | ஏப்பிரல் இருபத்தேழாம் நாள் | ஏப்பிரல் இருபத்தேழு ஆம் நாள் | ordinal marker kept apart from the number |
| wild-0169 | SG | தமது எழுபதாவது வயதில் | தமது எழுபதாம் வயதில் | ordinal read with ஆம் (accepted by the style guide) |
| wild-0169 | D1 | தமது எழுபதாவது வயதில் | தமது எழுபது ஆவது வயதில் | ordinal marker kept apart from the number |
| wild-0182 | C2 | நூற்றைம்பத்தொன்பது கெல்வின் ஆகும், இதன் | நூற்றைம்பத்தொன்பது கெல்வினாகும், இதன் | verb merged onto the figure |
| wild-0183 | C2 | குறை மூன்று ஆகும். | குறை மூன்றாகும். | verb merged onto the figure |
| wild-0189 | C1 | டிகிரி செல்சியஸை வந்தடையும். | டிகிரி செல்சியஸ் ஐ வந்தடையும். | case suffix kept apart from the number |
| wild-0190 | C1 | தொள்ளாயிரத்து தொண்ணூற்றேழில், உலகின் | தொள்ளாயிரத்து தொண்ணூற்றேழு இல், உலகின் | case suffix kept apart from the number |
| wild-0196 | D1 | இரண்டாயிரத்து ஏழாம் ஆண்டில் | இரண்டாயிரத்து ஏழு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild-0199 | C1 | தொள்ளாயிரத்தெழுபத்து மூன்றில் துவங்கப்பட்டது. | தொள்ளாயிரத்தெழுபத்து மூன்று இல் துவங்கப்பட்டது. | case suffix kept apart from the number |
| wild-0200 | C1 | எண்ணூற்று முப்பத்தேழில் விக்டோரிய | எண்ணூற்று முப்பத்தேழு இல் விக்டோரிய | case suffix kept apart from the number |
| wild-0201 | C1 | ஆயிரத்து தொள்ளாயிரத்திருபதில் மொகெஞ்சதாரோவில் | ஆயிரத்து தொள்ளாயிரத்திருபது இல் மொகெஞ்சதாரோவில் | case suffix kept apart from the number |
| wild-0202 | D1 | ஆயிரத்து தொள்ளாயிரமாம் ஆண்டுகளின் | ஆயிரத்து தொள்ளாயிரம் ஆம் ஆண்டுகளின் | ordinal marker kept apart from the number |
| wild-0202 | D1 | ஆயிரத்து எண்ணூறாம் ஆண்டுகளின் | ஆயிரத்து எண்ணூறு ஆம் ஆண்டுகளின் | ordinal marker kept apart from the number |
| wild-0202 | D1 | ஆயிரத்து எண்ணூறாம் ஆண்டுகளின் பிற்பகுதியில் UK இல் இந்தப் பொழுதுபோக்கு தோன்றியது, பின்னர் ஆயிரத்து தொள்ளாயிரமாம் ஆண்டுகளின் | ஆயிரத்து எண்ணூறு ஆம் ஆண்டுகளின் பிற்பகுதியில் UK இல் இந்தப் பொழுதுபோக்கு தோன்றியது, பின்னர் ஆயிரத்து தொள்ளாயிரம் ஆம் ஆண்டுகளின் | ordinal marker kept apart from the number |
| wild-0203 | C1 | இரண்டாயிரத்து ஏழில் ராஜின் | இரண்டாயிரத்து ஏழு இல் ராஜின் | case suffix kept apart from the number |
| wild-0205 | C1 | ஆயிரத்து தொள்ளாயிரத்தறுபதில் சிறந்த | ஆயிரத்து தொள்ளாயிரத்தறுபது இல் சிறந்த | case suffix kept apart from the number |
| wild-0206 | C1 | ஆயிரத்து தொள்ளாயிரத்திருபத்தொன்பதில், கிறிஸ்லெர் | ஆயிரத்து தொள்ளாயிரத்திருபத்தொன்பது இல், கிறிஸ்லெர் | case suffix kept apart from the number |
| wild-0207 | D1 | தொள்ளாயிரத்திருபத்து நான்காம் ஆண்டு | தொள்ளாயிரத்திருபத்து நான்கு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild-0210 | C1 | ஆயிரத்து தொள்ளாயிரத்தெழுபத்தொன்றில் பாகிஸ்தானுடனான | ஆயிரத்து தொள்ளாயிரத்தெழுபத்தொன்று இல் பாகிஸ்தானுடனான | case suffix kept apart from the number |
| wild-0212 | D1 | ஆயிரத்து எண்ணூற்றைம்பதாம் ஆண்டைய | ஆயிரத்து எண்ணூற்றைம்பது ஆம் ஆண்டைய | ordinal marker kept apart from the number |
| wild-0215 | C1 | ஆயிரத்து தொள்ளாயிரத்தறுபத்தொன்பதில் அப்பல்லோ | ஆயிரத்து தொள்ளாயிரத்தறுபத்தொன்பது இல் அப்பல்லோ | case suffix kept apart from the number |
| wild-0216 | D1 | இரண்டாயிரத்து ஆறாம் ஆண்டில் | இரண்டாயிரத்து ஆறு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild-0217 | C1 | ஆயிரத்து எண்ணூற்றறுபத்தாறில் கத்தோலிக்க | ஆயிரத்து எண்ணூற்றறுபத்தாறு இல் கத்தோலிக்க | case suffix kept apart from the number |
| wild-0218 | SG | படத்தின் ஐம்பதாவது ஆண்டு | படத்தின் ஐம்பதாம் ஆண்டு | ordinal read with ஆம் (accepted by the style guide) |
| wild-0218 | D1 | படத்தின் ஐம்பதாவது ஆண்டு | படத்தின் ஐம்பது ஆவது ஆண்டு | ordinal marker kept apart from the number |
| wild-0218 | C1 | தொள்ளாயிரத்தெண்பத்து மூன்றில் இப் | தொள்ளாயிரத்தெண்பத்து மூன்று இல் இப் | case suffix kept apart from the number |
| wild-0218 | D1 | தொள்ளாயிரத்தெண்பத்து மூன்றில் இப் படத்தின் ஐம்பதாவது ஆண்டு | தொள்ளாயிரத்தெண்பத்து மூன்று இல் இப் படத்தின் ஐம்பது ஆவது ஆண்டு | ordinal marker kept apart from the number |
| wild-0218 | C1 | தொள்ளாயிரத்தெண்பத்து மூன்றில் இப் | தொள்ளாயிரத்தெண்பத்து மூன்று இல் இப் | case suffix kept apart from the number |
| wild-0219 | C1 | எண்ணூற்று முப்பத்தாறில் ஆங்கிலத்தில் | எண்ணூற்று முப்பத்தாறு இல் ஆங்கிலத்தில் | case suffix kept apart from the number |
| wild-0220 | C1 | தொள்ளாயிரத்து தொண்ணூற்றாறில் உருவாக்கப்பட்டது. | தொள்ளாயிரத்து தொண்ணூற்றாறு இல் உருவாக்கப்பட்டது. | case suffix kept apart from the number |
| wild-0221 | C1 | எண்ணூற்றறுபத்து மூன்றில் இது | எண்ணூற்றறுபத்து மூன்று இல் இது | case suffix kept apart from the number |
| wild-0222 | D1 | ஆயிரத்து தொள்ளாயிரத்தைம்பத்தாறாம் ஆண்டில், | ஆயிரத்து தொள்ளாயிரத்தைம்பத்தாறு ஆம் ஆண்டில், | ordinal marker kept apart from the number |
| wild-0223 | D1 | இரண்டாயிரத்து நான்காம் ஆண்டுப் | இரண்டாயிரத்து நான்கு ஆம் ஆண்டுப் | ordinal marker kept apart from the number |
| wild-0224 | D1 | தொள்ளாயிரத்து நாற்பத்தாறாம் ஆண்டுக்கும் | தொள்ளாயிரத்து நாற்பத்தாறு ஆம் ஆண்டுக்கும் | ordinal marker kept apart from the number |
| wild-0236 | C1 | நானூற்று நாற்பத்தொன்பதில், அக்கால | நானூற்று நாற்பத்தொன்பது இல், அக்கால | case suffix kept apart from the number |
| wild-0239 | C1 | ஐம்பத்திரண்டில் கேரளாவின் | ஐம்பத்திரண்டு இல் கேரளாவின் | case suffix kept apart from the number |
| wild-0240 | D1 | எழுநூற்றிருபத்திரண்டாம் ஆண்டிலிருந்து | எழுநூற்றிருபத்திரண்டு ஆம் ஆண்டிலிருந்து | ordinal marker kept apart from the number |
| wild-0241 | SG | முப்பத்து மூன்றாவது நூற்பாவான, | முப்பத்து மூன்றாம் நூற்பாவான, | ordinal read with ஆம் (accepted by the style guide) |
| wild-0241 | D1 | முப்பத்து மூன்றாவது நூற்பாவான, | முப்பத்து மூன்று ஆவது நூற்பாவான, | ordinal marker kept apart from the number |
| wild-0242 | C1 | ஆயிரத்து நானூற்றெண்பத்தைந்தில் தெரிவித்தார். | ஆயிரத்து நானூற்றெண்பத்தைந்து இல் தெரிவித்தார். | case suffix kept apart from the number |
| wild-0243 | C1 | ஆயிரத்து நானூற்றெழுபத்தொன்றில் கொலம்பசு | ஆயிரத்து நானூற்றெழுபத்தொன்று இல் கொலம்பசு | case suffix kept apart from the number |
| wild-0248 | C1 | ஆயிரத்து நானூற்றெழுபத்தாறில் கொலம்பசு | ஆயிரத்து நானூற்றெழுபத்தாறு இல் கொலம்பசு | case suffix kept apart from the number |
| wild-0253 | C1 | ஐநூற்று நாற்பத்திரண்டில் கொண்டு | ஐநூற்று நாற்பத்திரண்டு இல் கொண்டு | case suffix kept apart from the number |
| wildtest-0001 | C1 | இரண்டாயிரத்து பதினான்கில் தனது | இரண்டாயிரத்து பதினான்கு இல் தனது | case suffix kept apart from the number |
| wildtest-0003 | C2 | ஐந்து டாலர் ஆக இருந்தது. | ஐந்து டாலராக இருந்தது. | previous primary kept as an accepted reading |
| wildtest-0006 | C1 | கோடி ரூபாயை ஒதுக்கீடு | கோடி ரூபாய் ஐ ஒதுக்கீடு | case suffix kept apart from the number |
| wildtest-0006 | C1 | இரண்டாயிரத்து பதினாறில் நூறு | இரண்டாயிரத்து பதினாறு இல் நூறு | case suffix kept apart from the number |
| wildtest-0006 | C1 | இரண்டாயிரத்து பதினாறில் நூறு கோடி ரூபாயை ஒதுக்கீடு | இரண்டாயிரத்து பதினாறு இல் நூறு கோடி ரூபாய் ஐ ஒதுக்கீடு | case suffix kept apart from the number |
| wildtest-0006 | C1 | கோடி ரூபாயை ஒதுக்கீடு | கோடி ரூபாய் ஐ ஒதுக்கீடு | case suffix kept apart from the number |
| wildtest-0006 | C1 | முதல் பதினாறில் நூறு | முதல் பதினாறு இல் நூறு | case suffix kept apart from the number |
| wildtest-0006 | C1 | முதல் பதினாறில் நூறு கோடி ரூபாயை ஒதுக்கீடு | முதல் பதினாறு இல் நூறு கோடி ரூபாய் ஐ ஒதுக்கீடு | case suffix kept apart from the number |
| wildtest-0009 | D1 | தொள்ளாயிரத்து பதினொன்றாம் ஆண்டு | தொள்ளாயிரத்து பதினொன்று ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wildtest-0010 | D1 | தொள்ளாயிரத்து முப்பத்தொன்பதாம் ஆண்டில் | தொள்ளாயிரத்து முப்பத்தொன்பது ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wildtest-0011 | C1 | கோடி ரூபாயை வசூலித்திருந்தது. | கோடி ரூபாய் ஐ வசூலித்திருந்தது. | case suffix kept apart from the number |
| wildtest-0031 | C1 | எண்பது சதவீதத்திற்கும் அதிகமானோர் | எண்பது சதவீதம் க்கும் அதிகமானோர் | case suffix kept apart from the number |
| wildtest-0034 | C1 | எண்பத்தைந்து சதவீதத்திற்கும் அதிகமானவர்களின் | எண்பத்தைந்து சதவீதம் க்கும் அதிகமானவர்களின் | case suffix kept apart from the number |
| wildtest-0034 | C1 | எண்பத்தைந்து சதவீதத்திற்கும் அதிகமானவர்களின் | எண்பத்தைந்து சதவீதம் இற்கும் அதிகமானவர்களின் | case suffix kept apart from the number |
| wildtest-0037 | C2 | முப்பது சதவீதம் ஆகும். | முப்பது சதவீதமாகும். | verb merged onto the figure |
| wildtest-0037 | C2 | எழுபத்தொரு சதவீதம் ஆகும், இதில் | எழுபத்தொரு சதவீதமாகும், இதில் | verb merged onto the figure |
| wildtest-0037 | C2 | எழுபத்தொரு சதவீதம் ஆகும், இதில் ஆண்களின் கல்வியறிவு நாற்பது சதவீதம், பெண்களின் கல்வியறிவு முப்பது சதவீதம் ஆகும். | எழுபத்தொரு சதவீதமாகும், இதில் ஆண்களின் கல்வியறிவு நாற்பது சதவீதம், பெண்களின் கல்வியறிவு முப்பது சதவீதமாகும். | verb merged onto the figure |
| wildtest-0038 | C2 | ஐந்து சதவீதம் ஆகும். | ஐந்து சதவீதமாகும். | previous primary kept as an accepted reading |
| wildtest-0052 | D1 | பிப்ரவரி பதினாறாம் திகதி | பிப்ரவரி பதினாறு ஆம் திகதி | ordinal marker kept apart from the number |
| wildtest-0055 | C1 | இரண்டாயிரத்து ஏழில் எத்தியோப்பியாவைச் | இரண்டாயிரத்து ஏழு இல் எத்தியோப்பியாவைச் | case suffix kept apart from the number |
| wildtest-0062 | D1 | அக்டோபர் பத்தாம் திகதி | அக்டோபர் பத்து ஆம் திகதி | ordinal marker kept apart from the number |
| wildtest-0063 | D1 | மாதம் இருபத்தெட்டாம் தேதி | மாதம் இருபத்தெட்டு ஆம் தேதி | ordinal marker kept apart from the number |
| wildtest-0063 | C1 | இரண்டாயிரத்து ஐந்தில் பார்த்திப | இரண்டாயிரத்து ஐந்து இல் பார்த்திப | case suffix kept apart from the number |
| wildtest-0063 | D1 | இரண்டாயிரத்து ஐந்தில் பார்த்திப வருடம் சித்திரை மாதம் இருபத்தெட்டாம் தேதி | இரண்டாயிரத்து ஐந்து இல் பார்த்திப வருடம் சித்திரை மாதம் இருபத்தெட்டு ஆம் தேதி | ordinal marker kept apart from the number |
| wildtest-0063 | D1 | இக்கோயிலில் பதினொன்றாம் தேதி | இக்கோயிலில் பதினொன்று ஆம் தேதி | ordinal marker kept apart from the number |
| wildtest-0063 | D1 | இக்கோயிலில் பதினொன்றாம் தேதி மே இரண்டாயிரத்து ஐந்தில் பார்த்திப வருடம் சித்திரை மாதம் இருபத்தெட்டாம் தேதி | இக்கோயிலில் பதினொன்று ஆம் தேதி மே இரண்டாயிரத்து ஐந்தில் பார்த்திப வருடம் சித்திரை மாதம் இருபத்தெட்டு ஆம் தேதி | ordinal marker kept apart from the number |
| wildtest-0063 | D1 | இக்கோயிலில் பதினொன்றாம் தேதி மே இரண்டாயிரத்து ஐந்தில் பார்த்திப | இக்கோயிலில் பதினொன்று ஆம் தேதி மே இரண்டாயிரத்து ஐந்து இல் பார்த்திப | ordinal marker kept apart from the number |
| wildtest-0063 | D1 | இக்கோயிலில் பதினொன்றாம் தேதி மே இரண்டாயிரத்து ஐந்தில் பார்த்திப வருடம் சித்திரை மாதம் இருபத்தெட்டாம் தேதி | இக்கோயிலில் பதினொன்று ஆம் தேதி மே இரண்டாயிரத்து ஐந்து இல் பார்த்திப வருடம் சித்திரை மாதம் இருபத்தெட்டு ஆம் தேதி | ordinal marker kept apart from the number |
| wildtest-0064 | D1 | ஜூலை மூன்றாம் திகதி | ஜூலை மூன்று ஆம் திகதி | ordinal marker kept apart from the number |
| wildtest-0064 | D1 | ஆயிரத்து தொள்ளாயிரத்தெண்பத்தைந்தாம் ஆண்டு | ஆயிரத்து தொள்ளாயிரத்தெண்பத்தைந்து ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wildtest-0064 | D1 | ஆயிரத்து தொள்ளாயிரத்தெண்பத்தைந்தாம் ஆண்டு ஜூலை மூன்றாம் திகதி | ஆயிரத்து தொள்ளாயிரத்தெண்பத்தைந்து ஆம் ஆண்டு ஜூலை மூன்று ஆம் திகதி | ordinal marker kept apart from the number |
| wildtest-0065 | D1 | தனது எழுபத்தொன்பதாம் வயதில் | தனது எழுபத்தொன்பது ஆம் வயதில் | ordinal marker kept apart from the number |
| wildtest-0065 | C1 | எண்ணூற்று தொண்ணூற்றெட்டில் தனது | எண்ணூற்று தொண்ணூற்றெட்டு இல் தனது | case suffix kept apart from the number |
| wildtest-0065 | D1 | எண்ணூற்று தொண்ணூற்றெட்டில் தனது எழுபத்தொன்பதாம் வயதில் | எண்ணூற்று தொண்ணூற்றெட்டு இல் தனது எழுபத்தொன்பது ஆம் வயதில் | ordinal marker kept apart from the number |
| wildtest-0067 | D1 | இரண்டாயிரத்து பதின்மூன்றாம் ஆண்டு | இரண்டாயிரத்து பதின்மூன்று ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wildtest-0068 | D1 | ஆயிரத்து தொள்ளாயிரத்தைம்பதாம் ஆண்டு | ஆயிரத்து தொள்ளாயிரத்தைம்பது ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wildtest-0069 | D1 | ஆயிரத்து தொள்ளாயிரத்தெழுபத்தேழாம் ஆண்டு | ஆயிரத்து தொள்ளாயிரத்தெழுபத்தேழு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wildtest-0070 | D1 | ஆகஸ்ட் இருபத்தொன்பதாம் திகதி | ஆகஸ்ட் இருபத்தொன்பது ஆம் திகதி | ordinal marker kept apart from the number |
| wildtest-0074 | C1 | ஆயிரத்து தொள்ளாயிரத்தெழுபத்தெட்டில் அறிமுகப்படுத்தப்பட்டது. | ஆயிரத்து தொள்ளாயிரத்தெழுபத்தெட்டு இல் அறிமுகப்படுத்தப்பட்டது. | case suffix kept apart from the number |
| wildtest-0076 | C1 | நாற்பத்து மூன்றில், போசாளர்களின் | நாற்பத்து மூன்று இல், போசாளர்களின் | case suffix kept apart from the number |
| wildtest-0077 | D1 | ஆயிரத்து தொள்ளாயிரத்தெண்பத்திரண்டாம் கல்வியாண்டில் | ஆயிரத்து தொள்ளாயிரத்தெண்பத்திரண்டு ஆம் கல்வியாண்டில் | ordinal marker kept apart from the number |
| wildtest-0077 | D1 | முதல் எண்பத்திரண்டாம் கல்வியாண்டில் | முதல் எண்பத்திரண்டு ஆம் கல்வியாண்டில் | ordinal marker kept apart from the number |
| wildtest-0078 | C1 | இரண்டாயிரத்து பதினேழில் எசுப்பானியா | இரண்டாயிரத்து பதினேழு இல் எசுப்பானியா | case suffix kept apart from the number |
| wildtest-0078 | C1 | இரண்டாயிரத்து பதினேழில் எசுப்பானியா ஐந்துக்கு பூஜ்ஜியமாக வெற்றி | இரண்டாயிரத்து பதினேழு இல் எசுப்பானியா ஐந்துக்கு பூஜ்ஜியம் ஆக வெற்றி | case suffix kept apart from the number |
| wildtest-0078 | C10 | எசுப்பானியா ஐந்துக்கு பூஜ்ஜியம் | எசுப்பானியா ஐந்து பூஜ்ஜியம் | a-b or a/b read as two plain numbers |
| wildtest-0078 | C10 | எசுப்பானியா ஐந்துக்கு பூஜ்ஜியம் | எசுப்பானியா ஐந்து பூஜ்ஜியம் | a-b or a/b read as two plain numbers |
| wildtest-0078 | D2 | எசுப்பானியா ஐந்து பூஜ்ஜியம் ஆக | எசுப்பானியா ஐந்து–பூஜ்ஜியம் ஆக | the written dash or slash left between the two numbers |
| wildtest-0078 | D2 | எசுப்பானியா ஐந்து பூஜ்ஜியம் ஆக | எசுப்பானியா ஐந்து–பூஜ்ஜியம் ஆக | the written dash or slash left between the two numbers |
| wildtest-0081 | C1 | ஒன்றுக்கு பூஜ்ஜியமாக வேல்சி | ஒன்றுக்கு பூஜ்ஜியம் ஆக வேல்சி | case suffix kept apart from the number |
| wildtest-0081 | C1 | ஒன்று பூஜ்ஜியமாக வேல்சி | ஒன்று பூஜ்ஜியம் ஆக வேல்சி | case suffix kept apart from the number |
| wildtest-0081 | D2 | விளையாடி, ஒன்று பூஜ்ஜியமாக வேல்சி | விளையாடி, ஒன்று–பூஜ்ஜியமாக வேல்சி | the written dash or slash left between the two numbers |
| wildtest-0081 | D2 | விளையாடி, ஒன்று பூஜ்ஜியம் ஆக | விளையாடி, ஒன்று–பூஜ்ஜியம் ஆக | the written dash or slash left between the two numbers |
| wildtest-0082 | C1 | இரண்டாயிரத்து நான்கில் சிங்கப்பூரில் | இரண்டாயிரத்து நான்கு இல் சிங்கப்பூரில் | case suffix kept apart from the number |
| wildtest-0083 | D2 | அணி ஒன்று பூஜ்ஜியம் எனும் | அணி ஒன்று-பூஜ்ஜியம் எனும் | the written dash or slash left between the two numbers |
| wildtest-0084 | C1 | அறுநூற்றிருபத்து மூன்றில் பிராங்க்போர்ட்டில் | அறுநூற்றிருபத்து மூன்று இல் பிராங்க்போர்ட்டில் | case suffix kept apart from the number |
| wildtest-0084 | C1 | அறுநூற்று பதினான்கில் எழுதப்பட்டு | அறுநூற்று பதினான்கு இல் எழுதப்பட்டு | case suffix kept apart from the number |
| wildtest-0084 | C1 | அறுநூற்று பதினான்கில் எழுதப்பட்டு ஆயிரத்து அறுநூற்றிருபத்து மூன்றில் பிராங்க்போர்ட்டில் | அறுநூற்று பதினான்கு இல் எழுதப்பட்டு ஆயிரத்து அறுநூற்றிருபத்து மூன்று இல் பிராங்க்போர்ட்டில் | case suffix kept apart from the number |
| wildtest-0084 | C1 | அறுநூற்றிருபத்து மூன்றில் பிராங்க்போர்ட்டில் | அறுநூற்றிருபத்து மூன்று இல் பிராங்க்போர்ட்டில் | case suffix kept apart from the number |
| wildtest-0084 | C1 | முதல் பதினான்கில் எழுதப்பட்டு | முதல் பதினான்கு இல் எழுதப்பட்டு | case suffix kept apart from the number |
| wildtest-0084 | C1 | முதல் பதினான்கில் எழுதப்பட்டு ஆயிரத்து அறுநூற்றிருபத்து மூன்றில் பிராங்க்போர்ட்டில் | முதல் பதினான்கு இல் எழுதப்பட்டு ஆயிரத்து அறுநூற்றிருபத்து மூன்று இல் பிராங்க்போர்ட்டில் | case suffix kept apart from the number |
| wildtest-0090 | D1 | இரண்டாயிரத்து பதின்மூன்றாம் ஆண்டு | இரண்டாயிரத்து பதின்மூன்று ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wildtest-0091 | D1 | தொள்ளாயிரத்திருபத்து மூன்றாம் ஆண்டு | தொள்ளாயிரத்திருபத்து மூன்று ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wildtest-0092 | D1 | முதலியார் பதினேழாம் நூற்றாண்டில் | முதலியார் பதினேழு ஆம் நூற்றாண்டில் | ordinal marker kept apart from the number |
| wildtest-0093 | D1 | இரண்டாயிரத்து ஆறாம் ஆண்டு | இரண்டாயிரத்து ஆறு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wildtest-0094 | SG | நபர்கள் பதினாறாவது மக்களவை | நபர்கள் பதினாறாம் மக்களவை | ordinal read with ஆம் (accepted by the style guide) |
| wildtest-0094 | D1 | அரசியல்வாதிகள் இருபத்தொன்றாம் நூற்றாண்டு | அரசியல்வாதிகள் இருபத்தொன்று ஆம் நூற்றாண்டு | ordinal marker kept apart from the number |
| wildtest-0094 | D1 | அரசியல்வாதிகள் இருபத்தொன்றாம் நூற்றாண்டு | அரசியல்வாதிகள் இருபத்தொன்று ஆம் நூற்றாண்டு | ordinal marker kept apart from the number |
| wildtest-0094 | D1 | நபர்கள் பதினாறாம் மக்களவை | நபர்கள் பதினாறு ஆம் மக்களவை | ordinal marker kept apart from the number |
| wildtest-0094 | D1 | நபர்கள் பதினாறாம் மக்களவை உறுப்பினர்கள் பாரதிய ஜனதா கட்சி அரசியல்வாதிகள் உத்தரப் பிரதேச அரசியல்வாதிகள் இருபத்தொன்றாம் நூற்றாண்டு | நபர்கள் பதினாறு ஆம் மக்களவை உறுப்பினர்கள் பாரதிய ஜனதா கட்சி அரசியல்வாதிகள் உத்தரப் பிரதேச அரசியல்வாதிகள் இருபத்தொன்று ஆம் நூற்றாண்டு | ordinal marker kept apart from the number |
| wildtest-0095 | D1 | இரண்டாயிரத்து பதினான்காம் ஆண்டு | இரண்டாயிரத்து பதினான்கு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wildtest-0096 | D1 | இரண்டாயிரத்து பத்தாம் ஆண்டில் | இரண்டாயிரத்து பத்து ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wildtest-0097 | D1 | இரண்டாயிரத்து பதினொன்றாம் ஆண்டு | இரண்டாயிரத்து பதினொன்று ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wildtest-0098 | D1 | ஆயிரத்து தொள்ளாயிரத்திருபத்தைந்தாம் ஆண்டு | ஆயிரத்து தொள்ளாயிரத்திருபத்தைந்து ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wildtest-0099 | D1 | திருவெளிப்பாடு பன்னிரண்டாம் அதிகாரத்தில் | திருவெளிப்பாடு பன்னிரண்டு ஆம் அதிகாரத்தில் | ordinal marker kept apart from the number |
| wildtest-0100 | D1 | தொள்ளாயிரத்து தொண்ணூற்றொன்பதாம் ஆண்டு | தொள்ளாயிரத்து தொண்ணூற்றொன்பது ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wildtest-0101 | D1 | ஆயிரத்து தொள்ளாயிரத்தெழுபத்தெட்டாம் ஆண்டு | ஆயிரத்து தொள்ளாயிரத்தெழுபத்தெட்டு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wildtest-0113 | C2 | டிகிரி பாரன்ஹீட் ஆக இருக்கக்கூடும். | டிகிரி பாரன்ஹீட்டாக இருக்கக்கூடும். | verb merged onto the figure |
| wildtest-0117 | C1 | இரண்டாயிரத்து பதினொன்றில் பெங்களூருவில் | இரண்டாயிரத்து பதினொன்று இல் பெங்களூருவில் | case suffix kept apart from the number |
| wildtest-0119 | C2 | எண்ணூற்று நாற்பது ஆக இருக்கலாம் | எண்ணூற்று நாற்பதாக இருக்கலாம் | previous primary kept as an accepted reading |
| wildtest-0120 | C1 | தொள்ளாயிரத்து முப்பத்தாறில் ராமகிருஷ்ண | தொள்ளாயிரத்து முப்பத்தாறு இல் ராமகிருஷ்ண | case suffix kept apart from the number |
| wildtest-0121 | D1 | இரண்டாயிரத்து ஐந்தாம் ஆண்டு | இரண்டாயிரத்து ஐந்து ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wildtest-0122 | SG | ஆண்டில் எழுபத்தேழாவது அகாடமி | ஆண்டில் எழுபத்தேழாம் அகாடமி | ordinal read with ஆம் (accepted by the style guide) |
| wildtest-0122 | D1 | இரண்டாயிரத்து நான்காம் ஆண்டில் | இரண்டாயிரத்து நான்கு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wildtest-0122 | D1 | ஆண்டில் எழுபத்தேழாம் அகாடமி | ஆண்டில் எழுபத்தேழு ஆம் அகாடமி | ordinal marker kept apart from the number |
| wildtest-0122 | D1 | இரண்டாயிரத்து நான்காம் ஆண்டில் | இரண்டாயிரத்து நான்கு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wildtest-0122 | D1 | இரண்டாயிரத்து நான்காம் ஆண்டில் எழுபத்தேழாம் அகாடமி | இரண்டாயிரத்து நான்கு ஆம் ஆண்டில் எழுபத்தேழு ஆம் அகாடமி | ordinal marker kept apart from the number |
| wildtest-0125 | C1 | எண்ணூற்று தொண்ணூற்றிரண்டில் அரச | எண்ணூற்று தொண்ணூற்றிரண்டு இல் அரச | case suffix kept apart from the number |
| wildtest-0126 | D1 | இவ்வமைப்பு இரண்டாயிரமாம் ஆண்டு | இவ்வமைப்பு இரண்டாயிரம் ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wildtest-0128 | D1 | தொள்ளாயிரத்து தொண்ணூற்றெட்டாம் ஆண்டு | தொள்ளாயிரத்து தொண்ணூற்றெட்டு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wildtest-0129 | C1 | இரண்டாயிரத்து எட்டில் ஏற்பட்ட | இரண்டாயிரத்து எட்டு இல் ஏற்பட்ட | case suffix kept apart from the number |
| wildtest-0130 | C1 | தொள்ளாயிரத்து நாற்பத்தொன்பதில் செங்குந்த | தொள்ளாயிரத்து நாற்பத்தொன்பது இல் செங்குந்த | case suffix kept apart from the number |
| wildtest-0131 | D1 | தொள்ளாயிரத்து முப்பத்தெட்டாம் ஆண்டில் | தொள்ளாயிரத்து முப்பத்தெட்டு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wildtest-0134 | C1 | இரண்டாயிரத்து பதினெட்டில் வெளியானது. | இரண்டாயிரத்து பதினெட்டு இல் வெளியானது. | case suffix kept apart from the number |
| wildtest-0142 | D1 | பதினாறாம் நூற்றாண்டின் | பதினாறு ஆம் நூற்றாண்டின் | ordinal marker kept apart from the number |
| wildtest-0145 | C9 | நெடுஞ்சாலை -ஏழு உடனும் | நெடுஞ்சாலை ஏழு உடனும் | previous primary kept as an accepted reading |
| wildtest-0149 | C1 | ஆயிரத்து அறுநூற்றெண்பத்தொன்பதில் மைசூரை | ஆயிரத்து அறுநூற்றெண்பத்தொன்பது இல் மைசூரை | case suffix kept apart from the number |
| wild3-0001 | SG | ஆண்டில் ஐந்தாவது பலகையில் | ஆண்டில் ஐந்தாம் பலகையில் | ordinal read with ஆம் (accepted by the style guide) |
| wild3-0001 | SG | ஆண்டில் ஐந்தாவது பலகையில் | ஆண்டில் ஐந்தாம் பலகையில் | ordinal read with ஆம் (accepted by the style guide) |
| wild3-0001 | D1 | ஆண்டில் ஐந்தாவது பலகையில் | ஆண்டில் ஐந்து ஆவது பலகையில் | ordinal marker kept apart from the number |
| wild3-0001 | D1 | இரண்டாயிரத்து பதினாறாம் ஆண்டில் | இரண்டாயிரத்து பதினாறு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild3-0001 | D1 | இரண்டாயிரத்து பதினாறாம் ஆண்டில் ஐந்தாவது பலகையில் | இரண்டாயிரத்து பதினாறு ஆம் ஆண்டில் ஐந்து ஆவது பலகையில் | ordinal marker kept apart from the number |
| wild3-0001 | D1 | ஆண்டில் ஐந்தாவது பலகையில் | ஆண்டில் ஐந்து ஆவது பலகையில் | ordinal marker kept apart from the number |
| wild3-0001 | D1 | இரண்டாயிரத்து பதினாறாம் ஆண்டில் | இரண்டாயிரத்து பதினாறு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild3-0001 | D1 | இரண்டாயிரத்து பதினாறாம் ஆண்டில் ஐந்தாவது பலகையில் | இரண்டாயிரத்து பதினாறு ஆம் ஆண்டில் ஐந்து ஆவது பலகையில் | ordinal marker kept apart from the number |
| wild3-0001 | D1 | ஆண்டில் ஐந்தாம் பலகையில் | ஆண்டில் ஐந்து ஆம் பலகையில் | ordinal marker kept apart from the number |
| wild3-0001 | D1 | இரண்டாயிரத்து பதினாறாம் ஆண்டில் | இரண்டாயிரத்து பதினாறு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild3-0001 | D1 | இரண்டாயிரத்து பதினாறாம் ஆண்டில் ஐந்தாம் பலகையில் | இரண்டாயிரத்து பதினாறு ஆம் ஆண்டில் ஐந்து ஆம் பலகையில் | ordinal marker kept apart from the number |
| wild3-0001 | D1 | ஆண்டில் ஐந்தாம் பலகையில் | ஆண்டில் ஐந்து ஆம் பலகையில் | ordinal marker kept apart from the number |
| wild3-0001 | D1 | இரண்டாயிரத்து பதினாறாம் ஆண்டில் | இரண்டாயிரத்து பதினாறு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild3-0001 | D1 | இரண்டாயிரத்து பதினாறாம் ஆண்டில் ஐந்தாம் பலகையில் | இரண்டாயிரத்து பதினாறு ஆம் ஆண்டில் ஐந்து ஆம் பலகையில் | ordinal marker kept apart from the number |
| wild3-0002 | C10 | இப்படத்திற்கு ஐந்தில் மூன்று மதிப்பென் | இப்படத்திற்கு மூன்று ஐந்து மதிப்பென் | a-b or a/b read as two plain numbers |
| wild3-0002 | D2 | இப்படத்திற்கு மூன்று ஐந்து மதிப்பென் | இப்படத்திற்கு மூன்று/ஐந்து மதிப்பென் | the written dash or slash left between the two numbers |
| wild3-0003 | C10 | படத்துக்கு ஐந்தில் மூன்று மதிப்பிட்டுள்ளார். | படத்துக்கு மூன்று ஐந்து மதிப்பிட்டுள்ளார். | a-b or a/b read as two plain numbers |
| wild3-0003 | D2 | படத்துக்கு மூன்று ஐந்து மதிப்பிட்டுள்ளார். | படத்துக்கு மூன்று/ஐந்து மதிப்பிட்டுள்ளார். | the written dash or slash left between the two numbers |
| wild3-0004 | C10 | ஒன்பதில் ஐந்து போன்ற | ஐந்து ஒன்பது போன்ற | a-b or a/b read as two plain numbers |
| wild3-0004 | D2 | ஐந்து ஒன்பது போன்ற | ஐந்து/ஒன்பது போன்ற | the written dash or slash left between the two numbers |
| wild3-0006 | C10 | சிறப்பாக எட்டில் ஆறு என்ற | சிறப்பாக ஆறு எட்டு என்ற | a-b or a/b read as two plain numbers |
| wild3-0006 | D2 | சிறப்பாக ஆறு எட்டு என்ற | சிறப்பாக ஆறு/எட்டு என்ற | the written dash or slash left between the two numbers |
| wild3-0007 | SG | ஒன்று ஐந்திலிருந்து | ஒன்று பை ஐந்திலிருந்து | launch pad 1/5: பை accepted |
| wild3-0007 | C1 | ஒன்று ஐந்திலிருந்து பறக்கும் | ஒன்று ஐந்து இலிருந்து பறக்கும் | case suffix kept apart from the number |
| wild3-0007 | C1 | ஒன்று ஐந்திலிருந்து பறக்கும் | ஒன்று ஐந்து லிருந்து பறக்கும் | case suffix kept apart from the number |
| wild3-0007 | C1 | பை ஐந்திலிருந்து பறக்கும் | பை ஐந்து இலிருந்து பறக்கும் | case suffix kept apart from the number |
| wild3-0007 | C1 | பை ஐந்திலிருந்து பறக்கும் | பை ஐந்து லிருந்து பறக்கும் | case suffix kept apart from the number |
| wild3-0007 | D2 | தளம் ஒன்று ஐந்து இலிருந்து | தளம் ஒன்று/ஐந்து இலிருந்து | the written dash or slash left between the two numbers |
| wild3-0007 | D2 | தளம் ஒன்று ஐந்து லிருந்து | தளம் ஒன்று/ஐந்து லிருந்து | the written dash or slash left between the two numbers |
| wild3-0008 | C10 | இப்படத்திற்கு ஐந்தில் ஒன்று என்ற | இப்படத்திற்கு ஒன்று ஐந்து என்ற | a-b or a/b read as two plain numbers |
| wild3-0008 | D2 | இப்படத்திற்கு ஒன்று ஐந்து என்ற | இப்படத்திற்கு ஒன்று/ஐந்து என்ற | the written dash or slash left between the two numbers |
| wild3-0010 | SG | ஒன்று ஐந்திலிருந்து | ஒன்று பை ஐந்திலிருந்து | launch pad 1/5: பை accepted |
| wild3-0010 | C1 | ஒன்று ஐந்திலிருந்து பறக்கும் | ஒன்று ஐந்து இலிருந்து பறக்கும் | case suffix kept apart from the number |
| wild3-0010 | C1 | ஒன்று ஐந்திலிருந்து பறக்கும் | ஒன்று ஐந்து லிருந்து பறக்கும் | case suffix kept apart from the number |
| wild3-0010 | C1 | பை ஐந்திலிருந்து பறக்கும் | பை ஐந்து இலிருந்து பறக்கும் | case suffix kept apart from the number |
| wild3-0010 | C1 | பை ஐந்திலிருந்து பறக்கும் | பை ஐந்து லிருந்து பறக்கும் | case suffix kept apart from the number |
| wild3-0010 | D2 | தளம் ஒன்று ஐந்து இலிருந்து | தளம் ஒன்று/ஐந்து இலிருந்து | the written dash or slash left between the two numbers |
| wild3-0010 | D2 | தளம் ஒன்று ஐந்து லிருந்து | தளம் ஒன்று/ஐந்து லிருந்து | the written dash or slash left between the two numbers |
| wild3-0011 | C10 | ஆரத்தைப்போல மூன்றில் நான்கு மடங்கு | ஆரத்தைப்போல நான்கு மூன்று மடங்கு | a-b or a/b read as two plain numbers |
| wild3-0011 | D2 | ஆரத்தைப்போல நான்கு மூன்று மடங்கு | ஆரத்தைப்போல நான்கு/மூன்று மடங்கு | the written dash or slash left between the two numbers |
| wild3-0012 | SG | நான்கு விக்கெட்டுகள் என்ற | நான்கு விக்கெட் என்ற | bowling figures: விக்கெட் (documented primary; விக்கெட்டுகள் accepted) |
| wild3-0013 | D1 | இரண்டாயிரத்து பதினெட்டாம் ஆண்டில் | இரண்டாயிரத்து பதினெட்டு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild3-0013 | C10 | போட்டியில் ஒன்பதில் ஏழு என்ற | போட்டியில் ஏழு ஒன்பது என்ற | a-b or a/b read as two plain numbers |
| wild3-0013 | C10 | போட்டியில் ஒன்பதில் ஏழு என்ற | போட்டியில் ஏழு ஒன்பது என்ற | a-b or a/b read as two plain numbers |
| wild3-0013 | D2 | போட்டியில் ஏழு ஒன்பது என்ற | போட்டியில் ஏழு/ஒன்பது என்ற | the written dash or slash left between the two numbers |
| wild3-0013 | D2 | போட்டியில் ஏழு ஒன்பது என்ற | போட்டியில் ஏழு/ஒன்பது என்ற | the written dash or slash left between the two numbers |
| wild3-0016 | C10 | தொடரை நான்குக்கு பூஜ்ஜியம் | தொடரை நான்கு பூஜ்ஜியம் | a-b or a/b read as two plain numbers |
| wild3-0016 | D2 | தொடரை நான்கு பூஜ்ஜியம் என்ற | தொடரை நான்கு–பூஜ்ஜியம் என்ற | the written dash or slash left between the two numbers |
| wild3-0016 | D2 | தொடரை நான்கு பூஜ்ஜியம் என்ற | தொடரை நான்கு–பூஜ்ஜியம் என்ற | the written dash or slash left between the two numbers |
| wild3-0017 | D2 | தென்னாப்பிரிக்கா ஐந்து பூஜ்ஜியம் என்ற | தென்னாப்பிரிக்கா ஐந்து–பூஜ்ஜியம் என்ற | the written dash or slash left between the two numbers |
| wild3-0018 | D2 | ஆத்திரேலியா நான்கு பூஜ்ஜியம் என்ற | ஆத்திரேலியா நான்கு-பூஜ்ஜியம் என்ற | the written dash or slash left between the two numbers |
| wild3-0019 | SG | பிறகு மூன்றாவது போட்டியிலும் | பிறகு மூன்றாம் போட்டியிலும் | ordinal read with ஆம் (accepted by the style guide) |
| wild3-0019 | SG | பிறகு மூன்றாவது போட்டியிலும் | பிறகு மூன்றாம் போட்டியிலும் | ordinal read with ஆம் (accepted by the style guide) |
| wild3-0019 | D2 | வென்று மூன்று பூஜ்ஜியம் என்ற | வென்று மூன்று-பூஜ்ஜியம் என்ற | the written dash or slash left between the two numbers |
| wild3-0019 | D2 | வென்று மூன்று பூஜ்ஜியம் என்ற | வென்று மூன்று-பூஜ்ஜியம் என்ற | the written dash or slash left between the two numbers |
| wild3-0020 | D2 | இலங்கை மூன்று இரண்டு என்ற | இலங்கை மூன்று–இரண்டு என்ற | the written dash or slash left between the two numbers |
| wild3-0021 | D2 | புள்ளிகளாக நான்கு ஒன்று என்று | புள்ளிகளாக நான்கு-ஒன்று என்று | the written dash or slash left between the two numbers |
| wild3-0022 | D2 | ஆத்திரேலியா இரண்டு ஒன்று என்ற | ஆத்திரேலியா இரண்டு-ஒன்று என்ற | the written dash or slash left between the two numbers |
| wild3-0023 | D2 | இருபத்து நான்கு நான்கு என்ற | இருபத்து நான்கு-நான்கு என்ற | the written dash or slash left between the two numbers |
| wild3-0024 | D2 | ஆட்டத்தில் இருபத்தாறு ஆறு என்ற | ஆட்டத்தில் இருபத்தாறு–ஆறு என்ற | the written dash or slash left between the two numbers |
| wild3-0025 | D2 | அணி ஐந்து இரண்டு என்ற | அணி ஐந்து–இரண்டு என்ற | the written dash or slash left between the two numbers |
| wild3-0026 | D2 | ஆஸ்திரேலியா ஐந்து பூஜ்ஜியம் என்ற | ஆஸ்திரேலியா ஐந்து-பூஜ்ஜியம் என்ற | the written dash or slash left between the two numbers |
| wild3-0027 | D2 | இந்தியா இரண்டு பூஜ்ஜியம் என்ற | இந்தியா இரண்டு–பூஜ்ஜியம் என்ற | the written dash or slash left between the two numbers |
| wild3-0028 | D2 | இந்தியா இரண்டு ஒன்று என்ற | இந்தியா இரண்டு-ஒன்று என்ற | the written dash or slash left between the two numbers |
| wild3-0029 | D2 | அணி மூன்று பூஜ்ஜியம் என்ற | அணி மூன்று–பூஜ்ஜியம் என்ற | the written dash or slash left between the two numbers |
| wild3-0032 | SG | ஏழு ஒன்று/இரண்டு இரண்டு | ஏழு ஒன்று, இரண்டு இரண்டு | train pair: each number digit by digit, a comma between (documented primary) |
| wild3-0034 | C1 | இரண்டாயிரத்து பதினொன்றில் இந்திய | இரண்டாயிரத்து பதினொன்று இல் இந்திய | case suffix kept apart from the number |
| wild3-0034 | C1 | இரண்டாயிரத்து பதினொன்றில் இந்திய | இரண்டாயிரத்து பதினொன்று இல் இந்திய | case suffix kept apart from the number |
| wild3-0035 | D1 | இரண்டாயிரத்து பன்னிரண்டாம் ஆண்டில் | இரண்டாயிரத்து பன்னிரண்டு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild3-0038 | C1 | டி இருபதை விளையாடியது. | டி இருபது ஐ விளையாடியது. | case suffix kept apart from the number |
| wild3-0038 | C1 | இரண்டாயிரத்து ஏழில் முதல் | இரண்டாயிரத்து ஏழு இல் முதல் | case suffix kept apart from the number |
| wild3-0038 | C1 | இரண்டாயிரத்து ஏழில் முதல் டி இருபதை விளையாடியது. | இரண்டாயிரத்து ஏழு இல் முதல் டி இருபது ஐ விளையாடியது. | case suffix kept apart from the number |
| wild3-0041 | D1 | இரண்டாயிரத்து ஏழாம் ஆண்டில் | இரண்டாயிரத்து ஏழு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild3-0046 | D1 | மாதம் இருபதாம் தேதி, | மாதம் இருபது ஆம் தேதி, | ordinal marker kept apart from the number |
| wild3-0046 | D1 | இரண்டாயிரத்து பதினெட்டாம் ஆண்டு | இரண்டாயிரத்து பதினெட்டு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild3-0046 | D1 | இரண்டாயிரத்து பதினெட்டாம் ஆண்டு ஜூன் மாதம் இருபதாம் தேதி, | இரண்டாயிரத்து பதினெட்டு ஆம் ஆண்டு ஜூன் மாதம் இருபது ஆம் தேதி, | ordinal marker kept apart from the number |
| wild3-0051 | C2 | ஆறு பூஜ்ஜியம் ஆகிய இரண்டிற்குமான | ஆறு பூஜ்ஜியமாகிய இரண்டிற்குமான | verb merged onto the figure |
| wild3-0051 | C2 | பூஜ்ஜியம் பூஜ்ஜியம் ஆகிய இரண்டிற்குமான | பூஜ்ஜியம் பூஜ்ஜியமாகிய இரண்டிற்குமான | verb merged onto the figure |
| wild3-0053 | SG | பிளஸ் பூஜ்ஜியம் ஆறு | பிளஸ் ஆறு | offset: the hour without a leading zero (documented primary; the gold primary speaks the zero in the second offset only) |
| wild3-0053 | C1 | ஆறு முப்பதின் நேர | ஆறு முப்பது இன் நேர | case suffix kept apart from the number |
| wild3-0053 | C1 | ஆறு முப்பதின் நேர | ஆறு முப்பது இன் நேர | case suffix kept apart from the number |
| wild3-0053 | C1 | ஆறு முப்பதின் நேர | ஆறு முப்பது இன் நேர | case suffix kept apart from the number |
| wild3-0055 | C2 | பதினாறு, முப்பத்திரண்டு ஆகிய விகிதங்களில் | பதினாறு, முப்பத்திரண்டாகிய விகிதங்களில் | verb merged onto the figure |
| wild3-0056 | D1 | பரிந்துரைக்கப்பட்டது.டிசம்பர் இரண்டாம் தேதி | பரிந்துரைக்கப்பட்டது.டிசம்பர் இரண்டு ஆம் தேதி | ordinal marker kept apart from the number |
| wild3-0056 | D1 | பரிந்துரைக்கப்பட்டது.டிசம்பர் இரண்டாம் தேதி | பரிந்துரைக்கப்பட்டது.டிசம்பர் இரண்டு ஆம் தேதி | ordinal marker kept apart from the number |
| wild3-0057 | C1 | மூன்று பூஜ்ஜியத்தை ஆண்டு | மூன்று பூஜ்ஜியம் ஐ ஆண்டு | case suffix kept apart from the number |
| wild3-0057 | C1 | பூஜ்ஜியம் பூஜ்ஜியத்தை ஆண்டு | பூஜ்ஜியம் பூஜ்ஜியம் ஐ ஆண்டு | case suffix kept apart from the number |
| wild3-0057 | C1 | பூஜ்ஜியம் பூஜ்ஜியத்தை ஆண்டு | பூஜ்ஜியம் பூஜ்ஜியம் ஐ ஆண்டு | case suffix kept apart from the number |
| wild3-0063 | D1 | இரண்டாயிரத்து ஏழாம் ஆண்டில் | இரண்டாயிரத்து ஏழு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild3-0065 | D1 | இரண்டாயிரத்து ஐந்தாம் ஆண்டில், | இரண்டாயிரத்து ஐந்து ஆம் ஆண்டில், | ordinal marker kept apart from the number |
| wild3-0071 | C1 | இரண்டாயிரத்து பதினேழில் ஆயிரத்து | இரண்டாயிரத்து பதினேழு இல் ஆயிரத்து | case suffix kept apart from the number |
| wild3-0071 | C1 | இரண்டாயிரத்து பதினேழில் ஆயிரத்து நூற்று முப்பத்தொன்பது புள்ளி ஒன்பது அமெரிக்க டாலராக ஏறி | இரண்டாயிரத்து பதினேழு இல் ஆயிரத்து நூற்று முப்பத்தொன்பது புள்ளி ஒன்பது அமெரிக்க டாலர் ஆக ஏறி | case suffix kept apart from the number |
| wild3-0081 | D1 | தொள்ளாயிரத்தெண்பத்து நான்காம் ஆண்டு | தொள்ளாயிரத்தெண்பத்து நான்கு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild3-0085 | D1 | இரண்டாயிரத்து பதினாறாம் ஆண்டில் | இரண்டாயிரத்து பதினாறு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild3-0090 | C1 | ஒன்பது சதவீதத்தை விடக்குறைவு | ஒன்பது சதவீதம் ஐ விடக்குறைவு | case suffix kept apart from the number |
| wild3-0102 | D1 | இரண்டாயிரத்து பதினெட்டாம் ஆண்டு | இரண்டாயிரத்து பதினெட்டு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild3-0104 | D1 | இரண்டாயிரத்து பதினெட்டாம் ஆண்டு | இரண்டாயிரத்து பதினெட்டு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild3-0105 | C1 | இரண்டாயிரத்து பதினெட்டில் ரூபெல்லா | இரண்டாயிரத்து பதினெட்டு இல் ரூபெல்லா | case suffix kept apart from the number |
| wild3-0106 | C1 | ஆயிரத்து தொள்ளாயிரத்தெழுபத்தொன்பதில் இந்நிகழ்ச்சி | ஆயிரத்து தொள்ளாயிரத்தெழுபத்தொன்பது இல் இந்நிகழ்ச்சி | case suffix kept apart from the number |
| wild3-0107 | D1 | இரண்டாயிரத்து எட்டாம் ஆண்டு | இரண்டாயிரத்து எட்டு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild3-0108 | D1 | தொண்ணூற்று நான்காம் ஆண்டு | தொண்ணூற்று நான்கு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild3-0109 | D1 | இரண்டாயிரத்து பதினைந்தாம் திகதி | இரண்டாயிரத்து பதினைந்து ஆம் திகதி | ordinal marker kept apart from the number |
| wild3-0110 | D1 | பிப்ரவரி பதினைந்தாம் தேதிக்குள், | பிப்ரவரி பதினைந்து ஆம் தேதிக்குள், | ordinal marker kept apart from the number |
| wild3-0112 | C1 | தொள்ளாயிரத்து பன்னிரண்டில் பிறந்தார்., | தொள்ளாயிரத்து பன்னிரண்டு இல் பிறந்தார்., | case suffix kept apart from the number |
| wild3-0116 | D1 | ஜனவரி இருபத்தேழாம் நாள் | ஜனவரி இருபத்தேழு ஆம் நாள் | ordinal marker kept apart from the number |
| wild3-0116 | D1 | இரண்டாயிரத்து பத்தொன்பதாம் ஆண்டு | இரண்டாயிரத்து பத்தொன்பது ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild3-0116 | D1 | இரண்டாயிரத்து பத்தொன்பதாம் ஆண்டு ஜனவரி இருபத்தேழாம் நாள் | இரண்டாயிரத்து பத்தொன்பது ஆம் ஆண்டு ஜனவரி இருபத்தேழு ஆம் நாள் | ordinal marker kept apart from the number |
| wild3-0118 | SG | தனது எண்பத்தொன்பதாவது அகவையில் | தனது எண்பத்தொன்பதாம் அகவையில் | ordinal read with ஆம் (accepted by the style guide) |
| wild3-0118 | D1 | தனது எண்பத்தொன்பதாவது அகவையில் | தனது எண்பத்தொன்பது ஆவது அகவையில் | ordinal marker kept apart from the number |
| wild3-0119 | D1 | மார்ச் பதின்மூன்றாம் நாள் | மார்ச் பதின்மூன்று ஆம் நாள் | ordinal marker kept apart from the number |
| wild3-0120 | C1 | டிசம்பர் பதினேழில் இவரின் | டிசம்பர் பதினேழு இல் இவரின் | case suffix kept apart from the number |
| wild3-0121 | C1 | இரண்டாயிரத்து பதினொன்றில் வெளியிடப்பட்டது. | இரண்டாயிரத்து பதினொன்று இல் வெளியிடப்பட்டது. | case suffix kept apart from the number |
| wild3-0124 | D1 | தொள்ளாயிரத்தெண்பத்து மூன்றாம் ஆண்டுக்கான | தொள்ளாயிரத்தெண்பத்து மூன்று ஆம் ஆண்டுக்கான | ordinal marker kept apart from the number |
| wild3-0124 | D1 | எண்பத்து மூன்றாம் ஆண்டுக்கான | எண்பத்து மூன்று ஆம் ஆண்டுக்கான | ordinal marker kept apart from the number |
| wild3-0125 | D1 | இரண்டாயிரத்து பதினெட்டாம் ஆண்டில் | இரண்டாயிரத்து பதினெட்டு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild3-0126 | C1 | தொள்ளாயிரத்து நாற்பத்தொன்பதில் பிலிப் | தொள்ளாயிரத்து நாற்பத்தொன்பது இல் பிலிப் | case suffix kept apart from the number |
| wild3-0126 | C1 | முதல் நாற்பத்தொன்பதில் பிலிப் | முதல் நாற்பத்தொன்பது இல் பிலிப் | case suffix kept apart from the number |
| wild3-0130 | D2 | அப்பிரிவில் பத்தொன்பது பதின்மூன்று புள்ளிகளுடன் | அப்பிரிவில் பத்தொன்பது-பதின்மூன்று புள்ளிகளுடன் | the written dash or slash left between the two numbers |
| wild3-0133 | D2 | பூஜ்ஜியம் ஒன்று வெள்ளை | பூஜ்ஜியம்-ஒன்று வெள்ளை | the written dash or slash left between the two numbers |
| wild3-0135 | C1 | தொள்ளாயிரத்தறுபத்து நான்கில் மேற்கு | தொள்ளாயிரத்தறுபத்து நான்கு இல் மேற்கு | case suffix kept apart from the number |
| wild3-0135 | C1 | அறுபத்து நான்கில் மேற்கு | அறுபத்து நான்கு இல் மேற்கு | case suffix kept apart from the number |
| wild3-0137 | D1 | முதல் பதினொன்றாம் நூற்றாண்டு | முதல் பதினொன்று ஆம் நூற்றாண்டு | ordinal marker kept apart from the number |
| wild3-0137 | D1 | வளர்ச்சி ஒன்பதாம் முதல் | வளர்ச்சி ஒன்பது ஆம் முதல் | ordinal marker kept apart from the number |
| wild3-0137 | D1 | வளர்ச்சி ஒன்பதாம் முதல் பதினொன்றாம் நூற்றாண்டு | வளர்ச்சி ஒன்பது ஆம் முதல் பதினொன்று ஆம் நூற்றாண்டு | ordinal marker kept apart from the number |
| wild3-0137 | D1 | முதல் பதினொன்றாம் நூற்றாண்டு | முதல் பதினொன்று ஆம் நூற்றாண்டு | ordinal marker kept apart from the number |
| wild3-0138 | D1 | இரண்டாயிரத்து பதினொன்றாம் ஆண்டின் | இரண்டாயிரத்து பதினொன்று ஆம் ஆண்டின் | ordinal marker kept apart from the number |
| wild3-0138 | C2 | பத்தொன்பதாயிரத்து நானூற்றறுபத்திரண்டு ஆகும். | பத்தொன்பதாயிரத்து நானூற்றறுபத்திரண்டாகும். | verb merged onto the figure |
| wild3-0138 | C2 | பத்தொன்பதாயிரத்து நானூற்றறுபத்திரண்டு ஆகும். | பத்தொன்பதாயிரத்து நானூற்றறுபத்திரண்டாகும். | verb merged onto the figure |
| wild3-0139 | D1 | ஐநூறாம் ஆண்டு | ஐநூறு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild3-0140 | SG | தனது இருபத்தொன்பதாவது வயதில் | தனது இருபத்தொன்பதாம் வயதில் | ordinal read with ஆம் (accepted by the style guide) |
| wild3-0140 | D1 | ஆனார்.இரண்டாயிரத்து இரண்டாம் ஆண்டில் | ஆனார்.இரண்டாயிரத்து இரண்டு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild3-0140 | D1 | ஆனார்.இரண்டாயிரத்து இரண்டாம் ஆண்டில் | ஆனார்.இரண்டாயிரத்து இரண்டு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild3-0140 | D1 | தனது இருபத்தொன்பதாம் வயதில் | தனது இருபத்தொன்பது ஆம் வயதில் | ordinal marker kept apart from the number |
| wild3-0140 | D1 | தனது இருபத்தொன்பதாம் வயதில் பற் றாஃப்ரர் என்ற அவுஸ்திரேலிய வீரரை வீழ்த்தி வாகையாளர் ஆனார்.இரண்டாயிரத்து இரண்டாம் ஆண்டில் | தனது இருபத்தொன்பது ஆம் வயதில் பற் றாஃப்ரர் என்ற அவுஸ்திரேலிய வீரரை வீழ்த்தி வாகையாளர் ஆனார்.இரண்டாயிரத்து இரண்டு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild3-0141 | D1 | இரண்டாயிரத்து ஆறாம் ஆண்டில் | இரண்டாயிரத்து ஆறு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild3-0142 | SG | இத்திரைப்படம் முப்பத்திரண்டாவது தேசியத் | இத்திரைப்படம் முப்பத்திரண்டாம் தேசியத் | ordinal read with ஆம் (accepted by the style guide) |
| wild3-0143 | D1 | இரண்டாயிரத்து எட்டாம் ஆண்டு | இரண்டாயிரத்து எட்டு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild3-0144 | D1 | ஆயிரத்து தொள்ளாயிரத்தறுபத்திரண்டாம் ஆண்டு | ஆயிரத்து தொள்ளாயிரத்தறுபத்திரண்டு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild3-0145 | D1 | இரண்டாயிரத்து பதினைந்தாம் ஆண்டு | இரண்டாயிரத்து பதினைந்து ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild3-0146 | D1 | இரண்டாயிரத்து ஐந்தாம் ஆண்டு | இரண்டாயிரத்து ஐந்து ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild3-0147 | D1 | தனது எண்பதாம் வயதில் | தனது எண்பது ஆம் வயதில் | ordinal marker kept apart from the number |
| wild3-0151 | SG | நான்கு கிலோகிராம் பாரம் | நான்கு கிலோ பாரம் | கி.கி reads கிலோ in the generator's unit table |
| wild3-0162 | C2 | நூற்றெழுபத்தாறு கிலோமீட்டர்கள் ஆகும். | நூற்றெழுபத்தாறு கிலோமீட்டர்களாகும். | verb merged onto the figure |
| wild3-0164 | C1 | இரண்டாயிரத்து பதினாறில் விண்ணில் | இரண்டாயிரத்து பதினாறு இல் விண்ணில் | case suffix kept apart from the number |
| wild3-0165 | D1 | இரண்டாயிரத்து பத்தொன்பதாம் ஆண்டு | இரண்டாயிரத்து பத்தொன்பது ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild3-0169 | D1 | தொண்ணூற்று நான்காம் ஆண்டு | தொண்ணூற்று நான்கு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild3-0170 | D1 | தொள்ளாயிரத்தைம்பத்து மூன்றாம் ஆண்டு | தொள்ளாயிரத்தைம்பத்து மூன்று ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild3-0171 | D1 | ஆயிரத்து தொள்ளாயிரத்தைம்பத்திரண்டாம் ஆண்டு | ஆயிரத்து தொள்ளாயிரத்தைம்பத்திரண்டு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild3-0172 | C1 | தொள்ளாயிரத்தெண்பத்து நான்கில் ஜூல்ஸ் | தொள்ளாயிரத்தெண்பத்து நான்கு இல் ஜூல்ஸ் | case suffix kept apart from the number |
| wild3-0174 | D1 | ஆயிரத்து தொள்ளாயிரத்தெண்பதாம் ஆண்டில் | ஆயிரத்து தொள்ளாயிரத்தெண்பது ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild3-0187 | D1 | பிறகு பதினெட்டாம் நூற்றாண்டு | பிறகு பதினெட்டு ஆம் நூற்றாண்டு | ordinal marker kept apart from the number |
| wild4-0001 | C10 | நாற்பத்தேழு முதல் ஆயிரத்து | நாற்பத்தேழு ஆயிரத்து | a-b or a/b read as two plain numbers |
| wild4-0001 | C10 | நாற்பத்தேழு முதல் நாற்பத்தெட்டு, | நாற்பத்தேழு நாற்பத்தெட்டு, | a-b or a/b read as two plain numbers |
| wild4-0001 | D2 | தொள்ளாயிரத்து நாற்பத்தேழு நாற்பத்தெட்டு, ஆயிரத்து | தொள்ளாயிரத்து நாற்பத்தேழு/நாற்பத்தெட்டு, ஆயிரத்து | the written dash or slash left between the two numbers |
| wild4-0002 | C10 | தொள்ளாயிரத்தறுபது முதல் ஆயிரத்து | தொள்ளாயிரத்தறுபது ஆயிரத்து | a-b or a/b read as two plain numbers |
| wild4-0002 | C10 | தொள்ளாயிரத்தைம்பத்தேழு முதல் ஆயிரத்து | தொள்ளாயிரத்தைம்பத்தேழு ஆயிரத்து | a-b or a/b read as two plain numbers |
| wild4-0002 | C10 | தொள்ளாயிரத்தைம்பத்தேழு முதல் ஆயிரத்து தொள்ளாயிரத்தைம்பத்தெட்டு, ஆயிரத்து தொள்ளாயிரத்தறுபது முதல் ஆயிரத்து | தொள்ளாயிரத்தைம்பத்தேழு ஆயிரத்து தொள்ளாயிரத்தைம்பத்தெட்டு, ஆயிரத்து தொள்ளாயிரத்தறுபது ஆயிரத்து | a-b or a/b read as two plain numbers |
| wild4-0002 | C10 | தொள்ளாயிரத்தறுபது முதல் அறுபத்தொன்று | தொள்ளாயிரத்தறுபது அறுபத்தொன்று | a-b or a/b read as two plain numbers |
| wild4-0002 | C10 | தொள்ளாயிரத்தைம்பத்தேழு முதல் ஐம்பத்தெட்டு, | தொள்ளாயிரத்தைம்பத்தேழு ஐம்பத்தெட்டு, | a-b or a/b read as two plain numbers |
| wild4-0002 | C10 | தொள்ளாயிரத்தைம்பத்தேழு முதல் ஐம்பத்தெட்டு, ஆயிரத்து தொள்ளாயிரத்தறுபது முதல் அறுபத்தொன்று | தொள்ளாயிரத்தைம்பத்தேழு ஐம்பத்தெட்டு, ஆயிரத்து தொள்ளாயிரத்தறுபது அறுபத்தொன்று | a-b or a/b read as two plain numbers |
| wild4-0002 | D2 | ஆயிரத்து தொள்ளாயிரத்தறுபது அறுபத்தொன்று பருவ | ஆயிரத்து தொள்ளாயிரத்தறுபது/அறுபத்தொன்று பருவ | the written dash or slash left between the two numbers |
| wild4-0002 | D2 | ஆயிரத்து தொள்ளாயிரத்தைம்பத்தேழு ஐம்பத்தெட்டு, ஆயிரத்து | ஆயிரத்து தொள்ளாயிரத்தைம்பத்தேழு/ஐம்பத்தெட்டு, ஆயிரத்து | the written dash or slash left between the two numbers |
| wild4-0002 | D2 | ஆயிரத்து தொள்ளாயிரத்தறுபது அறுபத்தொன்று பருவ | ஆயிரத்து தொள்ளாயிரத்தறுபது/அறுபத்தொன்று பருவ | the written dash or slash left between the two numbers |
| wild4-0002 | D2 | ஆயிரத்து தொள்ளாயிரத்தைம்பத்தேழு ஐம்பத்தெட்டு, ஆயிரத்து | ஆயிரத்து தொள்ளாயிரத்தைம்பத்தேழு/ஐம்பத்தெட்டு, ஆயிரத்து | the written dash or slash left between the two numbers |
| wild4-0002 | D2 | ஆயிரத்து தொள்ளாயிரத்தைம்பத்தேழு ஐம்பத்தெட்டு, ஆயிரத்து தொள்ளாயிரத்தறுபது அறுபத்தொன்று பருவ | ஆயிரத்து தொள்ளாயிரத்தைம்பத்தேழு/ஐம்பத்தெட்டு, ஆயிரத்து தொள்ளாயிரத்தறுபது/அறுபத்தொன்று பருவ | the written dash or slash left between the two numbers |
| wild4-0003 | C10 | தொண்ணூற்றேழு முதல் ஆயிரத்து | தொண்ணூற்றேழு ஆயிரத்து | a-b or a/b read as two plain numbers |
| wild4-0003 | C10 | தொண்ணூற்றேழு முதல் தொண்ணூற்றெட்டு | தொண்ணூற்றேழு தொண்ணூற்றெட்டு | a-b or a/b read as two plain numbers |
| wild4-0003 | D2 | தொள்ளாயிரத்து தொண்ணூற்றேழு தொண்ணூற்றெட்டு பருவ | தொள்ளாயிரத்து தொண்ணூற்றேழு/தொண்ணூற்றெட்டு பருவ | the written dash or slash left between the two numbers |
| wild4-0004 | C10 | இசைத்தொகுப்பிற்கு பத்தில் ஐந்து தரமதிப்பீட்டை | இசைத்தொகுப்பிற்கு ஐந்து பத்து தரமதிப்பீட்டை | a-b or a/b read as two plain numbers |
| wild4-0004 | D2 | இசைத்தொகுப்பிற்கு ஐந்து பத்து தரமதிப்பீட்டை | இசைத்தொகுப்பிற்கு ஐந்து/பத்து தரமதிப்பீட்டை | the written dash or slash left between the two numbers |
| wild4-0006 | C1 | கொழும்பு ஏழில் வசிக்கும் | கொழும்பு ஏழு இல் வசிக்கும் | case suffix kept apart from the number |
| wild4-0006 | C1 | பூஜ்ஜியம் ஏழில் வசிக்கும் | பூஜ்ஜியம் ஏழு இல் வசிக்கும் | case suffix kept apart from the number |
| wild4-0006 | D2 | குறிப்பு நாற்பத்தொன்பது ஒன்று, வோர்ட் | குறிப்பு நாற்பத்தொன்பது/ஒன்று, வோர்ட் | the written dash or slash left between the two numbers |
| wild4-0006 | D2 | குறிப்பு நாற்பத்தொன்பது ஒன்று, வோர்ட் | குறிப்பு நாற்பத்தொன்பது/ஒன்று, வோர்ட் | the written dash or slash left between the two numbers |
| wild4-0006 | D2 | குறிப்பு நாற்பத்தொன்பது ஒன்று, வோர்ட் | குறிப்பு நாற்பத்தொன்பது/ஒன்று, வோர்ட் | the written dash or slash left between the two numbers |
| wild4-0006 | D2 | குறிப்பு நாற்பத்தொன்பது ஒன்று, வோர்ட் | குறிப்பு நாற்பத்தொன்பது/ஒன்று, வோர்ட் | the written dash or slash left between the two numbers |
| wild4-0007 | C2 | ஒரு பங்கு ஆகும். | ஒரு பங்காகும். | verb merged onto the figure |
| wild4-0008 | C10 | நான்கு முதல் தொண்ணூற்றைந்து | நான்கு தொண்ணூற்றைந்து | a-b or a/b read as two plain numbers |
| wild4-0008 | D2 | தொண்ணூற்று நான்கு தொண்ணூற்றைந்து நியூசிலாந்துப் | தொண்ணூற்று நான்கு/தொண்ணூற்றைந்து நியூசிலாந்துப் | the written dash or slash left between the two numbers |
| wild4-0009 | D2 | குறிப்பாக ஒன்பது பதினொன்று தீவிரவாத | குறிப்பாக ஒன்பது/பதினொன்று தீவிரவாத | the written dash or slash left between the two numbers |
| wild4-0010 | C10 | தொள்ளாயிரத்தைம்பத்தேழு முதல் ஆயிரத்து | தொள்ளாயிரத்தைம்பத்தேழு ஆயிரத்து | a-b or a/b read as two plain numbers |
| wild4-0010 | C10 | நாற்பத்தேழு முதல் ஆயிரத்து | நாற்பத்தேழு ஆயிரத்து | a-b or a/b read as two plain numbers |
| wild4-0010 | C10 | நாற்பத்தேழு முதல் ஆயிரத்து தொள்ளாயிரத்து நாற்பத்தெட்டு, ஆயிரத்து தொள்ளாயிரத்தைம்பத்தேழு முதல் ஆயிரத்து | நாற்பத்தேழு ஆயிரத்து தொள்ளாயிரத்து நாற்பத்தெட்டு, ஆயிரத்து தொள்ளாயிரத்தைம்பத்தேழு ஆயிரத்து | a-b or a/b read as two plain numbers |
| wild4-0010 | C10 | தொள்ளாயிரத்தைம்பத்தேழு முதல் ஐம்பத்தெட்டு | தொள்ளாயிரத்தைம்பத்தேழு ஐம்பத்தெட்டு | a-b or a/b read as two plain numbers |
| wild4-0010 | C10 | நாற்பத்தேழு முதல் நாற்பத்தெட்டு, | நாற்பத்தேழு நாற்பத்தெட்டு, | a-b or a/b read as two plain numbers |
| wild4-0010 | C10 | நாற்பத்தேழு முதல் நாற்பத்தெட்டு, ஆயிரத்து தொள்ளாயிரத்தைம்பத்தேழு முதல் ஐம்பத்தெட்டு | நாற்பத்தேழு நாற்பத்தெட்டு, ஆயிரத்து தொள்ளாயிரத்தைம்பத்தேழு ஐம்பத்தெட்டு | a-b or a/b read as two plain numbers |
| wild4-0010 | D2 | ஆயிரத்து தொள்ளாயிரத்தைம்பத்தேழு ஐம்பத்தெட்டு பருவ | ஆயிரத்து தொள்ளாயிரத்தைம்பத்தேழு/ஐம்பத்தெட்டு பருவ | the written dash or slash left between the two numbers |
| wild4-0010 | D2 | தொள்ளாயிரத்து நாற்பத்தேழு நாற்பத்தெட்டு, ஆயிரத்து | தொள்ளாயிரத்து நாற்பத்தேழு/நாற்பத்தெட்டு, ஆயிரத்து | the written dash or slash left between the two numbers |
| wild4-0010 | D2 | ஆயிரத்து தொள்ளாயிரத்தைம்பத்தேழு ஐம்பத்தெட்டு பருவ | ஆயிரத்து தொள்ளாயிரத்தைம்பத்தேழு/ஐம்பத்தெட்டு பருவ | the written dash or slash left between the two numbers |
| wild4-0010 | D2 | தொள்ளாயிரத்து நாற்பத்தேழு நாற்பத்தெட்டு, ஆயிரத்து | தொள்ளாயிரத்து நாற்பத்தேழு/நாற்பத்தெட்டு, ஆயிரத்து | the written dash or slash left between the two numbers |
| wild4-0010 | D2 | தொள்ளாயிரத்து நாற்பத்தேழு நாற்பத்தெட்டு, ஆயிரத்து தொள்ளாயிரத்தைம்பத்தேழு ஐம்பத்தெட்டு பருவ | தொள்ளாயிரத்து நாற்பத்தேழு/நாற்பத்தெட்டு, ஆயிரத்து தொள்ளாயிரத்தைம்பத்தேழு/ஐம்பத்தெட்டு பருவ | the written dash or slash left between the two numbers |
| wild4-0011 | D2 | குறிப்பாக ஒன்பது பதினொன்று பயங்கரவாத | குறிப்பாக ஒன்பது/பதினொன்று பயங்கரவாத | the written dash or slash left between the two numbers |
| wild4-0013 | SG | நேரத்தில் தொண்ணூற்றெட்டாவது நிமிடத்தின் | நேரத்தில் தொண்ணூற்றெட்டாம் நிமிடத்தின் | ordinal read with ஆம் (accepted by the style guide) |
| wild4-0013 | SG | நேரத்தில் தொண்ணூற்றெட்டாவது நிமிடத்தின் | நேரத்தில் தொண்ணூற்றெட்டாம் நிமிடத்தின் | ordinal read with ஆம் (accepted by the style guide) |
| wild4-0013 | D2 | மொத்தமாக நான்கு மூன்று என்ற | மொத்தமாக நான்கு-மூன்று என்ற | the written dash or slash left between the two numbers |
| wild4-0013 | D2 | மொத்தமாக நான்கு மூன்று என்ற | மொத்தமாக நான்கு-மூன்று என்ற | the written dash or slash left between the two numbers |
| wild4-0014 | D2 | ஆட்டத்தில் ஐந்து மூன்று என்ற | ஆட்டத்தில் ஐந்து-மூன்று என்ற | the written dash or slash left between the two numbers |
| wild4-0015 | D1 | இரண்டாயிரத்து எட்டாம் ஆண்டு | இரண்டாயிரத்து எட்டு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0015 | D1 | இரண்டாயிரத்து எட்டாம் ஆண்டு | இரண்டாயிரத்து எட்டு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0015 | D2 | ஆர்ஸினலை நான்கு பூஜ்ஜியம் என்ற | ஆர்ஸினலை நான்கு-பூஜ்ஜியம் என்ற | the written dash or slash left between the two numbers |
| wild4-0015 | D2 | ஆர்ஸினலை நான்கு பூஜ்ஜியம் என்ற | ஆர்ஸினலை நான்கு-பூஜ்ஜியம் என்ற | the written dash or slash left between the two numbers |
| wild4-0016 | C10 | ஏழு, ஏழுக்கு ஆறு | ஏழு, ஏழு ஆறு | a-b or a/b read as two plain numbers |
| wild4-0016 | C10 | ஆறு, ஐந்துக்கு ஏழு, | ஆறு, ஐந்து ஏழு, | a-b or a/b read as two plain numbers |
| wild4-0016 | C10 | ஆறு, ஐந்துக்கு ஏழு, ஏழுக்கு ஆறு | ஆறு, ஐந்து ஏழு, ஏழு ஆறு | a-b or a/b read as two plain numbers |
| wild4-0016 | C10 | கொண்டு ஏழுக்கு ஆறு, | கொண்டு ஏழு ஆறு, | a-b or a/b read as two plain numbers |
| wild4-0016 | C10 | கொண்டு ஏழுக்கு ஆறு, ஐந்துக்கு ஏழு, ஏழுக்கு ஆறு | கொண்டு ஏழு ஆறு, ஐந்துக்கு ஏழு, ஏழு ஆறு | a-b or a/b read as two plain numbers |
| wild4-0016 | C10 | கொண்டு ஏழுக்கு ஆறு, ஐந்துக்கு ஏழு, | கொண்டு ஏழு ஆறு, ஐந்து ஏழு, | a-b or a/b read as two plain numbers |
| wild4-0016 | D2 | ஏழு, ஏழு ஆறு என்ற | ஏழு, ஏழு-ஆறு என்ற | the written dash or slash left between the two numbers |
| wild4-0016 | D2 | ஆறு, ஐந்து ஏழு, ஏழு | ஆறு, ஐந்து-ஏழு, ஏழு | the written dash or slash left between the two numbers |
| wild4-0016 | D2 | ஆறு, ஐந்து ஏழு, ஏழு ஆறு என்ற | ஆறு, ஐந்து-ஏழு, ஏழு-ஆறு என்ற | the written dash or slash left between the two numbers |
| wild4-0016 | D2 | கொண்டு ஏழு ஆறு, ஐந்து | கொண்டு ஏழு-ஆறு, ஐந்து | the written dash or slash left between the two numbers |
| wild4-0016 | D2 | கொண்டு ஏழு ஆறு, ஐந்து ஏழு, ஏழு ஆறு என்ற | கொண்டு ஏழு-ஆறு, ஐந்து ஏழு, ஏழு-ஆறு என்ற | the written dash or slash left between the two numbers |
| wild4-0016 | D2 | கொண்டு ஏழு ஆறு, ஐந்து ஏழு, ஏழு | கொண்டு ஏழு-ஆறு, ஐந்து-ஏழு, ஏழு | the written dash or slash left between the two numbers |
| wild4-0016 | D2 | கொண்டு ஏழு ஆறு, ஐந்து ஏழு, ஏழு ஆறு என்ற | கொண்டு ஏழு-ஆறு, ஐந்து-ஏழு, ஏழு-ஆறு என்ற | the written dash or slash left between the two numbers |
| wild4-0016 | D2 | ஏழு, ஏழு ஆறு என்ற | ஏழு, ஏழு-ஆறு என்ற | the written dash or slash left between the two numbers |
| wild4-0016 | D2 | ஆறு, ஐந்து ஏழு, ஏழுக்கு | ஆறு, ஐந்து-ஏழு, ஏழுக்கு | the written dash or slash left between the two numbers |
| wild4-0016 | D2 | ஏழு, ஏழு ஆறு என்ற | ஏழு, ஏழு-ஆறு என்ற | the written dash or slash left between the two numbers |
| wild4-0016 | D2 | ஆறு, ஐந்து ஏழு, ஏழு | ஆறு, ஐந்து-ஏழு, ஏழு | the written dash or slash left between the two numbers |
| wild4-0016 | D2 | ஆறு, ஐந்து ஏழு, ஏழு ஆறு என்ற | ஆறு, ஐந்து-ஏழு, ஏழு-ஆறு என்ற | the written dash or slash left between the two numbers |
| wild4-0016 | D2 | கொண்டு ஏழு ஆறு, ஐந்துக்கு | கொண்டு ஏழு-ஆறு, ஐந்துக்கு | the written dash or slash left between the two numbers |
| wild4-0016 | D2 | ஏழு, ஏழு ஆறு என்ற | ஏழு, ஏழு-ஆறு என்ற | the written dash or slash left between the two numbers |
| wild4-0016 | D2 | கொண்டு ஏழு ஆறு, ஐந்துக்கு | கொண்டு ஏழு-ஆறு, ஐந்துக்கு | the written dash or slash left between the two numbers |
| wild4-0016 | D2 | கொண்டு ஏழு ஆறு, ஐந்துக்கு ஏழு, ஏழு ஆறு என்ற | கொண்டு ஏழு-ஆறு, ஐந்துக்கு ஏழு, ஏழு-ஆறு என்ற | the written dash or slash left between the two numbers |
| wild4-0016 | D2 | ஆறு, ஐந்து ஏழு, ஏழுக்கு | ஆறு, ஐந்து-ஏழு, ஏழுக்கு | the written dash or slash left between the two numbers |
| wild4-0016 | D2 | கொண்டு ஏழு ஆறு, ஐந்து | கொண்டு ஏழு-ஆறு, ஐந்து | the written dash or slash left between the two numbers |
| wild4-0016 | D2 | கொண்டு ஏழு ஆறு, ஐந்து ஏழு, ஏழுக்கு | கொண்டு ஏழு-ஆறு, ஐந்து-ஏழு, ஏழுக்கு | the written dash or slash left between the two numbers |
| wild4-0017 | D2 | பரிசை இரண்டு இரண்டு என்ற | பரிசை இரண்டு-இரண்டு என்ற | the written dash or slash left between the two numbers |
| wild4-0018 | C10 | ஆறு இரண்டுக்கு ஆறு | ஆறு இரண்டு ஆறு | a-b or a/b read as two plain numbers |
| wild4-0018 | C10 | விடம் இரண்டுக்கு ஆறு | விடம் இரண்டு ஆறு | a-b or a/b read as two plain numbers |
| wild4-0018 | D2 | ஆறு இரண்டு ஆறு என்ற | ஆறு இரண்டு-ஆறு என்ற | the written dash or slash left between the two numbers |
| wild4-0018 | D2 | விடம் இரண்டு ஆறு இரண்டு | விடம் இரண்டு-ஆறு இரண்டு | the written dash or slash left between the two numbers |
| wild4-0018 | D2 | விடம் இரண்டு ஆறு இரண்டு ஆறு என்ற | விடம் இரண்டு-ஆறு இரண்டு-ஆறு என்ற | the written dash or slash left between the two numbers |
| wild4-0018 | D2 | ஆறு இரண்டு ஆறு என்ற | ஆறு இரண்டு-ஆறு என்ற | the written dash or slash left between the two numbers |
| wild4-0018 | D2 | விடம் இரண்டு ஆறு இரண்டுக்கு | விடம் இரண்டு-ஆறு இரண்டுக்கு | the written dash or slash left between the two numbers |
| wild4-0019 | C10 | இருபத்தொன்று, பதின்மூன்றுக்கு இருபத்தொன்று | இருபத்தொன்று, பதின்மூன்று இருபத்தொன்று | a-b or a/b read as two plain numbers |
| wild4-0019 | C10 | பதின்மூன்றுக்கு இருபத்தொன்று, | பதின்மூன்று இருபத்தொன்று, | a-b or a/b read as two plain numbers |
| wild4-0019 | D2 | இருபத்தொன்று, பதின்மூன்று இருபத்தொன்று என்ற | இருபத்தொன்று, பதின்மூன்று-இருபத்தொன்று என்ற | the written dash or slash left between the two numbers |
| wild4-0019 | D2 | பதின்மூன்று இருபத்தொன்று, பதின்மூன்று | பதின்மூன்று-இருபத்தொன்று, பதின்மூன்று | the written dash or slash left between the two numbers |
| wild4-0019 | D2 | பதின்மூன்று இருபத்தொன்று, பதின்மூன்று இருபத்தொன்று என்ற | பதின்மூன்று-இருபத்தொன்று, பதின்மூன்று-இருபத்தொன்று என்ற | the written dash or slash left between the two numbers |
| wild4-0019 | D2 | இருபத்தொன்று, பதின்மூன்று இருபத்தொன்று என்ற | இருபத்தொன்று, பதின்மூன்று-இருபத்தொன்று என்ற | the written dash or slash left between the two numbers |
| wild4-0019 | D2 | பதின்மூன்று இருபத்தொன்று, பதின்மூன்றுக்கு | பதின்மூன்று-இருபத்தொன்று, பதின்மூன்றுக்கு | the written dash or slash left between the two numbers |
| wild4-0020 | D2 | கிரீஸிடம் ஒன்று பூஜ்ஜியம் என்ற | கிரீஸிடம் ஒன்று-பூஜ்ஜியம் என்ற | the written dash or slash left between the two numbers |
| wild4-0021 | D2 | தொடரை இரண்டு பூஜ்ஜியம் என்று | தொடரை இரண்டு-பூஜ்ஜியம் என்று | the written dash or slash left between the two numbers |
| wild4-0022 | D2 | போட்டியில் இரண்டு பூஜ்ஜியம் என்ற | போட்டியில் இரண்டு-பூஜ்ஜியம் என்ற | the written dash or slash left between the two numbers |
| wild4-0023 | D2 | லிவர்பூலை இரண்டு ஒன்று என்ற | லிவர்பூலை இரண்டு-ஒன்று என்ற | the written dash or slash left between the two numbers |
| wild4-0027 | SG | இரண்டாயிரத்து நான்காவது வருடம் | இரண்டாயிரத்து நான்காம் வருடம் | ordinal read with ஆம் (accepted by the style guide) |
| wild4-0028 | C1 | ஹெச் இரண்டாக மாற்றமடைவது | ஹெச் இரண்டு ஆக மாற்றமடைவது | case suffix kept apart from the number |
| wild4-0028 | D1 | இரண்டாயிரத்து ஏழாம் ஆண்டில் | இரண்டாயிரத்து ஏழு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild4-0028 | D1 | இரண்டாயிரத்து ஏழாம் ஆண்டில் டிரான்ஸ்ஃபார்மர்ஸ் திரைப்படத்தில் ராட்செட் ஆக அறியப்படும் ஆட்டோபாட் ஆனது தேடல் மற்றும் காப்பாற்றும் ஹம்மர் ஹெச் இரண்டாக மாற்றமடைவது | இரண்டாயிரத்து ஏழு ஆம் ஆண்டில் டிரான்ஸ்ஃபார்மர்ஸ் திரைப்படத்தில் ராட்செட் ஆக அறியப்படும் ஆட்டோபாட் ஆனது தேடல் மற்றும் காப்பாற்றும் ஹம்மர் ஹெச் இரண்டு ஆக மாற்றமடைவது | ordinal marker kept apart from the number |
| wild4-0028 | D1 | இரண்டாயிரத்து ஏழாம் ஆண்டில் | இரண்டாயிரத்து ஏழு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild4-0029 | C1 | இருப்பினும், எக்ஸ்ஃப்ரீ-எண்பத்தாறுக்கு உள்ளாகவே | இருப்பினும், எக்ஸ்ஃப்ரீ-எண்பத்தாறு க்கு உள்ளாகவே | case suffix kept apart from the number |
| wild4-0032 | C1 | எச்சிஎஃப்சி-இருபத்து மூன்றை நீக்குவதற்கு | எச்சிஎஃப்சி-இருபத்து மூன்று ஐ நீக்குவதற்கு | case suffix kept apart from the number |
| wild4-0032 | C1 | இருபத்து மூன்றை நீக்குவதற்கு | இருபத்து மூன்று ஐ நீக்குவதற்கு | case suffix kept apart from the number |
| wild4-0033 | C1 | இரண்டாயிரத்து ஒன்பதிலிருந்து டிவிபி-டி | இரண்டாயிரத்து ஒன்பது இலிருந்து டிவிபி-டி | case suffix kept apart from the number |
| wild4-0033 | C1 | இரண்டாயிரத்து ஒன்பதிலிருந்து டிவிபி-டி | இரண்டாயிரத்து ஒன்பது லிருந்து டிவிபி-டி | case suffix kept apart from the number |
| wild4-0033 | C1 | தொள்ளாயிரத்து தொண்ணூற்றெட்டில் டிவிபி-டி | தொள்ளாயிரத்து தொண்ணூற்றெட்டு இல் டிவிபி-டி | case suffix kept apart from the number |
| wild4-0033 | C1 | தொள்ளாயிரத்து தொண்ணூற்றெட்டில் டிவிபி-டி அறிமுகம் தொடங்கியது என்பதுடன், இரண்டாயிரத்து ஒன்பதிலிருந்து டிவிபி-டி | தொள்ளாயிரத்து தொண்ணூற்றெட்டு இல் டிவிபி-டி அறிமுகம் தொடங்கியது என்பதுடன், இரண்டாயிரத்து ஒன்பது இலிருந்து டிவிபி-டி | case suffix kept apart from the number |
| wild4-0033 | C1 | தொள்ளாயிரத்து தொண்ணூற்றெட்டில் டிவிபி-டி அறிமுகம் தொடங்கியது என்பதுடன், இரண்டாயிரத்து ஒன்பதிலிருந்து டிவிபி-டி | தொள்ளாயிரத்து தொண்ணூற்றெட்டு இல் டிவிபி-டி அறிமுகம் தொடங்கியது என்பதுடன், இரண்டாயிரத்து ஒன்பது லிருந்து டிவிபி-டி | case suffix kept apart from the number |
| wild4-0033 | C1 | இரண்டாயிரத்து ஒன்பதிலிருந்து டிவிபி-டி-இரண்டு | இரண்டாயிரத்து ஒன்பது இலிருந்து டிவிபி-டி-இரண்டு | case suffix kept apart from the number |
| wild4-0033 | C1 | இரண்டாயிரத்து ஒன்பதிலிருந்து டிவிபி-டி-இரண்டு | இரண்டாயிரத்து ஒன்பது லிருந்து டிவிபி-டி-இரண்டு | case suffix kept apart from the number |
| wild4-0033 | C1 | தொள்ளாயிரத்து தொண்ணூற்றெட்டில் டிவிபி-டி | தொள்ளாயிரத்து தொண்ணூற்றெட்டு இல் டிவிபி-டி | case suffix kept apart from the number |
| wild4-0033 | C1 | தொள்ளாயிரத்து தொண்ணூற்றெட்டில் டிவிபி-டி அறிமுகம் தொடங்கியது என்பதுடன், இரண்டாயிரத்து ஒன்பதிலிருந்து டிவிபி-டி-இரண்டு | தொள்ளாயிரத்து தொண்ணூற்றெட்டு இல் டிவிபி-டி அறிமுகம் தொடங்கியது என்பதுடன், இரண்டாயிரத்து ஒன்பது இலிருந்து டிவிபி-டி-இரண்டு | case suffix kept apart from the number |
| wild4-0033 | C1 | தொள்ளாயிரத்து தொண்ணூற்றெட்டில் டிவிபி-டி அறிமுகம் தொடங்கியது என்பதுடன், இரண்டாயிரத்து ஒன்பதிலிருந்து டிவிபி-டி-இரண்டு | தொள்ளாயிரத்து தொண்ணூற்றெட்டு இல் டிவிபி-டி அறிமுகம் தொடங்கியது என்பதுடன், இரண்டாயிரத்து ஒன்பது லிருந்து டிவிபி-டி-இரண்டு | case suffix kept apart from the number |
| wild4-0034 | C2 | எதிர்ப்பி-பி இருபத்தேழு ஆனது, பல | எதிர்ப்பி-பி இருபத்தேழானது, பல | verb merged onto the figure |
| wild4-0034 | C2 | வெள்ளையணு எதிர்ப்பி-பி-இருபத்தேழு ஆனது, பல | வெள்ளையணு எதிர்ப்பி-பி-இருபத்தேழானது, பல | verb merged onto the figure |
| wild4-0035 | C1 | ஹெச் இரண்டுக்களைப் பெற்று | ஹெச் இரண்டு க்களைப் பெற்று | case suffix kept apart from the number |
| wild4-0035 | D1 | இரண்டாயிரத்து எட்டாம் ஆண்டு | இரண்டாயிரத்து எட்டு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0035 | D1 | இரண்டாயிரத்து எட்டாம் ஆண்டு ஹெச் இரண்டுக்களைப் பெற்று | இரண்டாயிரத்து எட்டு ஆம் ஆண்டு ஹெச் இரண்டு க்களைப் பெற்று | ordinal marker kept apart from the number |
| wild4-0035 | C1 | ஆண்டு ஹெச்-இரண்டுக்களைப் பெற்று | ஆண்டு ஹெச்-இரண்டு க்களைப் பெற்று | case suffix kept apart from the number |
| wild4-0035 | D1 | இரண்டாயிரத்து எட்டாம் ஆண்டு | இரண்டாயிரத்து எட்டு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0035 | D1 | இரண்டாயிரத்து எட்டாம் ஆண்டு ஹெச்-இரண்டுக்களைப் பெற்று | இரண்டாயிரத்து எட்டு ஆம் ஆண்டு ஹெச்-இரண்டு க்களைப் பெற்று | ordinal marker kept apart from the number |
| wild4-0038 | SG | இரண்டாயிரத்து ஏழாவது வருடம் | இரண்டாயிரத்து ஏழாம் வருடம் | ordinal read with ஆம் (accepted by the style guide) |
| wild4-0038 | SG | இரண்டாயிரத்து ஏழாவது வருடம் | இரண்டாயிரத்து ஏழாம் வருடம் | ordinal read with ஆம் (accepted by the style guide) |
| wild4-0041 | C1 | பூஜ்ஜியம் பூஜ்ஜியத்தை தங்களுடைய | பூஜ்ஜியம் பூஜ்ஜியம் ஐ தங்களுடைய | case suffix kept apart from the number |
| wild4-0041 | C1 | பூஜ்ஜியம் பூஜ்ஜியத்தை தங்களுடைய | பூஜ்ஜியம் பூஜ்ஜியம் ஐ தங்களுடைய | case suffix kept apart from the number |
| wild4-0042 | C1 | தொள்ளாயிரத்து தொண்ணூற்றைந்திலிருந்து ஆயிரத்து | தொள்ளாயிரத்து தொண்ணூற்றைந்து இலிருந்து ஆயிரத்து | case suffix kept apart from the number |
| wild4-0042 | C1 | தொள்ளாயிரத்து தொண்ணூற்றைந்திலிருந்து ஆயிரத்து | தொள்ளாயிரத்து தொண்ணூற்றைந்து லிருந்து ஆயிரத்து | case suffix kept apart from the number |
| wild4-0042 | C1 | தொள்ளாயிரத்து தொண்ணூற்றைந்திலிருந்து ஆயிரத்து | தொள்ளாயிரத்து தொண்ணூற்றைந்து இலிருந்து ஆயிரத்து | case suffix kept apart from the number |
| wild4-0042 | C1 | தொள்ளாயிரத்து தொண்ணூற்றைந்திலிருந்து ஆயிரத்து | தொள்ளாயிரத்து தொண்ணூற்றைந்து லிருந்து ஆயிரத்து | case suffix kept apart from the number |
| wild4-0044 | C1 | பூஜ்ஜியம் பூஜ்ஜியத்துக்கு துணுக்கை | பூஜ்ஜியம் பூஜ்ஜியம் க்கு துணுக்கை | case suffix kept apart from the number |
| wild4-0053 | C2 | டிகிரி சென்டிகிரேட் ஆக இருப்பதுதான். | டிகிரி சென்டிகிரேட்டாக இருப்பதுதான். | verb merged onto the figure |
| wild4-0055 | C1 | ஆயிரத்து தொள்ளாயிரத்தெண்பதில், GE | ஆயிரத்து தொள்ளாயிரத்தெண்பது இல், GE | case suffix kept apart from the number |
| wild4-0057 | C1 | அமெரிக்க டாலருக்கு வாங்கியது. | அமெரிக்க டாலர் க்கு வாங்கியது. | case suffix kept apart from the number |
| wild4-0057 | D1 | தொள்ளாயிரத்து தொண்ணூற்றொன்பதாம் ஆண்டின் | தொள்ளாயிரத்து தொண்ணூற்றொன்பது ஆம் ஆண்டின் | ordinal marker kept apart from the number |
| wild4-0057 | D1 | தொள்ளாயிரத்து தொண்ணூற்றொன்பதாம் ஆண்டின் மார்ச் மாதத்தில் பிராடா, நியூ யார்க்கை அடிப்படையாகக் கொண்டு இயங்கிக்கொண்டிருந்த ஹெல்முட் லாங்க்கின் நிறுவனத்தில் ஐம்பத்தொரு சதவீதத்தை நாற்பது மில்லியன் அமெரிக்க டாலருக்கு வாங்கியது. | தொள்ளாயிரத்து தொண்ணூற்றொன்பது ஆம் ஆண்டின் மார்ச் மாதத்தில் பிராடா, நியூ யார்க்கை அடிப்படையாகக் கொண்டு இயங்கிக்கொண்டிருந்த ஹெல்முட் லாங்க்கின் நிறுவனத்தில் ஐம்பத்தொரு சதவீதத்தை நாற்பது மில்லியன் அமெரிக்க டாலர் க்கு வாங்கியது. | ordinal marker kept apart from the number |
| wild4-0059 | D1 | இரண்டாயிரத்து ஒன்பதாம் ஆண்டு | இரண்டாயிரத்து ஒன்பது ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0064 | D1 | இரண்டாயிரத்து ஒன்றாம் ஆண்டு | இரண்டாயிரத்து ஒன்று ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0064 | C1 | அமெரிக்க டாலருக்கும் மேலான | அமெரிக்க டாலர் க்கும் மேலான | case suffix kept apart from the number |
| wild4-0064 | D1 | அமெரிக்க டாலருக்கும் மேலான கடன்களை அடைப்பதற்காக, நிறுவனத்தின் முப்பது சதவீதத்தை மிலன் பங்குச் சந்தையில் பட்டியலிட நிறுவனம் இரண்டாயிரத்து ஒன்றாம் ஆண்டு | அமெரிக்க டாலர் க்கும் மேலான கடன்களை அடைப்பதற்காக, நிறுவனத்தின் முப்பது சதவீதத்தை மிலன் பங்குச் சந்தையில் பட்டியலிட நிறுவனம் இரண்டாயிரத்து ஒன்று ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0067 | C1 | மில்லியன் டாலருக்கு வாங்குவதாக | மில்லியன் டாலர் க்கு வாங்குவதாக | case suffix kept apart from the number |
| wild4-0067 | D1 | இரண்டாயிரத்து ஆறாம் ஆண்டு | இரண்டாயிரத்து ஆறு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0067 | D1 | இரண்டாயிரத்து ஆறாம் ஆண்டு அப்பலோ மேனேஜ்மெண்ட் என்ற தனியார் நேர்மை நெறி நிறுவனம் தனது செல்வாக்கை பயன்படுத்தி ஜக்குஸியின் வணிகக் குறியுள்ள பொருட்களை தொள்ளாயிரத்து தொண்ணூறு மில்லியன் டாலருக்கு வாங்குவதாக | இரண்டாயிரத்து ஆறு ஆம் ஆண்டு அப்பலோ மேனேஜ்மெண்ட் என்ற தனியார் நேர்மை நெறி நிறுவனம் தனது செல்வாக்கை பயன்படுத்தி ஜக்குஸியின் வணிகக் குறியுள்ள பொருட்களை தொள்ளாயிரத்து தொண்ணூறு மில்லியன் டாலர் க்கு வாங்குவதாக | ordinal marker kept apart from the number |
| wild4-0069 | D1 | இரண்டாயிரத்து இரண்டாம் ஆண்டு | இரண்டாயிரத்து இரண்டு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0071 | D1 | இரண்டாயிரத்து ஏழாம் ஆண்டு | இரண்டாயிரத்து ஏழு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0072 | C1 | மில்லியன் டாலருக்கும் அதிகமாக | மில்லியன் டாலர் க்கும் அதிகமாக | case suffix kept apart from the number |
| wild4-0073 | D1 | தொள்ளாயிரத்தெண்பத்து நான்காம் ஆண்டில் | தொள்ளாயிரத்தெண்பத்து நான்கு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild4-0076 | C1 | பத்து சதவீதத்திற்கும் குறைவான | பத்து சதவீதம் க்கும் குறைவான | case suffix kept apart from the number |
| wild4-0079 | C1 | முப்பத்திரண்டு சதவீதத்திற்கும் அதிகமாக | முப்பத்திரண்டு சதவீதம் க்கும் அதிகமாக | case suffix kept apart from the number |
| wild4-0079 | D1 | இரண்டாயிரமாம் ஆண்டு | இரண்டாயிரம் ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0079 | D1 | இரண்டாயிரமாம் ஆண்டு முதல், மன்ஹாட்டனில் வாழ்ந்துவரும் ஐந்து வயதுக்குட்பட்ட குழந்தைகளின் எண்ணிக்கை முப்பத்திரண்டு சதவீதத்திற்கும் அதிகமாக | இரண்டாயிரம் ஆம் ஆண்டு முதல், மன்ஹாட்டனில் வாழ்ந்துவரும் ஐந்து வயதுக்குட்பட்ட குழந்தைகளின் எண்ணிக்கை முப்பத்திரண்டு சதவீதம் க்கும் அதிகமாக | ordinal marker kept apart from the number |
| wild4-0081 | C1 | இருபது சதவீதத்துக்கும் மேலாக | இருபது சதவீதம் க்கும் மேலாக | case suffix kept apart from the number |
| wild4-0083 | C1 | பதினைந்து சதவீதத்திற்கும் அதிகமாக | பதினைந்து சதவீதம் க்கும் அதிகமாக | case suffix kept apart from the number |
| wild4-0083 | C1 | தொள்ளாயிரத்து தொண்ணூறுகளின் மத்தியில் | தொள்ளாயிரத்து தொண்ணூறு களின் மத்தியில் | case suffix kept apart from the number |
| wild4-0083 | C1 | தொள்ளாயிரத்து தொண்ணூறுகளின் மத்தியில் அதன் உச்சத்தில், இன்டெல் அனைத்து PCக்களிலும் பதினைந்து சதவீதத்திற்கும் அதிகமாக | தொள்ளாயிரத்து தொண்ணூறு களின் மத்தியில் அதன் உச்சத்தில், இன்டெல் அனைத்து PCக்களிலும் பதினைந்து சதவீதம் க்கும் அதிகமாக | case suffix kept apart from the number |
| wild4-0090 | D1 | மார்ச் முப்பதாம் நாள் | மார்ச் முப்பது ஆம் நாள் | ordinal marker kept apart from the number |
| wild4-0090 | D1 | தொள்ளாயிரத்திருபத்து நான்காம் ஆண்டு | தொள்ளாயிரத்திருபத்து நான்கு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0090 | D1 | தொள்ளாயிரத்திருபத்து நான்காம் ஆண்டு மார்ச் முப்பதாம் நாள் | தொள்ளாயிரத்திருபத்து நான்கு ஆம் ஆண்டு மார்ச் முப்பது ஆம் நாள் | ordinal marker kept apart from the number |
| wild4-0101 | D1 | நவம்பர் மூன்றாம் தேதி | நவம்பர் மூன்று ஆம் தேதி | ordinal marker kept apart from the number |
| wild4-0101 | D1 | இரண்டாயிரத்து மூன்றாம் ஆண்டு | இரண்டாயிரத்து மூன்று ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0101 | D1 | இரண்டாயிரத்து மூன்றாம் ஆண்டு நவம்பர் மூன்றாம் தேதி | இரண்டாயிரத்து மூன்று ஆம் ஆண்டு நவம்பர் மூன்று ஆம் தேதி | ordinal marker kept apart from the number |
| wild4-0102 | D1 | இரண்டாயிரத்து பத்தாம் ஆண்டு | இரண்டாயிரத்து பத்து ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0103 | D1 | நவம்பர் முப்பதாம் நாள் | நவம்பர் முப்பது ஆம் நாள் | ordinal marker kept apart from the number |
| wild4-0103 | D1 | ஆயிரத்து எண்ணூற்றெண்பத்தெட்டாம் ஆண்டு | ஆயிரத்து எண்ணூற்றெண்பத்தெட்டு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0103 | D1 | ஆயிரத்து எண்ணூற்றெண்பத்தெட்டாம் ஆண்டு நவம்பர் முப்பதாம் நாள் | ஆயிரத்து எண்ணூற்றெண்பத்தெட்டு ஆம் ஆண்டு நவம்பர் முப்பது ஆம் நாள் | ordinal marker kept apart from the number |
| wild4-0108 | SG | பெற்ற இருபத்திரண்டாவது மனிதர் | பெற்ற இருபத்திரண்டாம் மனிதர் | ordinal read with ஆம் (accepted by the style guide) |
| wild4-0108 | D1 | ஜனவரி ஏழாம் தேதி, | ஜனவரி ஏழு ஆம் தேதி, | ordinal marker kept apart from the number |
| wild4-0108 | D1 | இரண்டாயிரத்து பத்தாம் ஆண்டு | இரண்டாயிரத்து பத்து ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0108 | D1 | இரண்டாயிரத்து பத்தாம் ஆண்டு ஜனவரி ஏழாம் தேதி, | இரண்டாயிரத்து பத்து ஆம் ஆண்டு ஜனவரி ஏழு ஆம் தேதி, | ordinal marker kept apart from the number |
| wild4-0108 | D1 | பெற்ற இருபத்திரண்டாம் மனிதர் | பெற்ற இருபத்திரண்டு ஆம் மனிதர் | ordinal marker kept apart from the number |
| wild4-0108 | D1 | ஜனவரி ஏழாம் தேதி, | ஜனவரி ஏழு ஆம் தேதி, | ordinal marker kept apart from the number |
| wild4-0108 | D1 | ஜனவரி ஏழாம் தேதி, சேல்போஃர்ட் நகரத்தின் தன்னுரிமைக்கான விருதைப் பெற்ற இருபத்திரண்டாம் மனிதர் | ஜனவரி ஏழு ஆம் தேதி, சேல்போஃர்ட் நகரத்தின் தன்னுரிமைக்கான விருதைப் பெற்ற இருபத்திரண்டு ஆம் மனிதர் | ordinal marker kept apart from the number |
| wild4-0108 | D1 | இரண்டாயிரத்து பத்தாம் ஆண்டு | இரண்டாயிரத்து பத்து ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0108 | D1 | இரண்டாயிரத்து பத்தாம் ஆண்டு ஜனவரி ஏழாம் தேதி, சேல்போஃர்ட் நகரத்தின் தன்னுரிமைக்கான விருதைப் பெற்ற இருபத்திரண்டாம் மனிதர் | இரண்டாயிரத்து பத்து ஆம் ஆண்டு ஜனவரி ஏழாம் தேதி, சேல்போஃர்ட் நகரத்தின் தன்னுரிமைக்கான விருதைப் பெற்ற இருபத்திரண்டு ஆம் மனிதர் | ordinal marker kept apart from the number |
| wild4-0108 | D1 | இரண்டாயிரத்து பத்தாம் ஆண்டு ஜனவரி ஏழாம் தேதி, | இரண்டாயிரத்து பத்து ஆம் ஆண்டு ஜனவரி ஏழு ஆம் தேதி, | ordinal marker kept apart from the number |
| wild4-0108 | D1 | இரண்டாயிரத்து பத்தாம் ஆண்டு ஜனவரி ஏழாம் தேதி, சேல்போஃர்ட் நகரத்தின் தன்னுரிமைக்கான விருதைப் பெற்ற இருபத்திரண்டாம் மனிதர் | இரண்டாயிரத்து பத்து ஆம் ஆண்டு ஜனவரி ஏழு ஆம் தேதி, சேல்போஃர்ட் நகரத்தின் தன்னுரிமைக்கான விருதைப் பெற்ற இருபத்திரண்டு ஆம் மனிதர் | ordinal marker kept apart from the number |
| wild4-0114 | C1 | தொள்ளாயிரத்து தொண்ணூற்றாறில் அமெரிக்காவில் | தொள்ளாயிரத்து தொண்ணூற்றாறு இல் அமெரிக்காவில் | case suffix kept apart from the number |
| wild4-0115 | C1 | இரண்டாயிரத்து ஒன்பதில், நியூஜெர்ஸி | இரண்டாயிரத்து ஒன்பது இல், நியூஜெர்ஸி | case suffix kept apart from the number |
| wild4-0117 | C1 | இரண்டாயிரத்து ஏழில், இந்த | இரண்டாயிரத்து ஏழு இல், இந்த | case suffix kept apart from the number |
| wild4-0118 | D1 | டிசம்பர் மூன்றாம் தேதி | டிசம்பர் மூன்று ஆம் தேதி | ordinal marker kept apart from the number |
| wild4-0118 | D1 | ஆயிரத்து தொள்ளாயிரத்தறுபத்தொன்பதாம் ஆண்டு | ஆயிரத்து தொள்ளாயிரத்தறுபத்தொன்பது ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0118 | D1 | ஆயிரத்து தொள்ளாயிரத்தறுபத்தொன்பதாம் ஆண்டு டிசம்பர் மூன்றாம் தேதி | ஆயிரத்து தொள்ளாயிரத்தறுபத்தொன்பது ஆம் ஆண்டு டிசம்பர் மூன்று ஆம் தேதி | ordinal marker kept apart from the number |
| wild4-0119 | C1 | இரண்டாயிரத்து மூன்றில் எராகனை | இரண்டாயிரத்து மூன்று இல் எராகனை | case suffix kept apart from the number |
| wild4-0125 | C1 | எழுநூற்றறுபத்து நான்கில் இது | எழுநூற்றறுபத்து நான்கு இல் இது | case suffix kept apart from the number |
| wild4-0129 | C1 | ஆயிரத்து எண்ணூற்றெழுபத்தெட்டில் நெல்லையில் | ஆயிரத்து எண்ணூற்றெழுபத்தெட்டு இல் நெல்லையில் | case suffix kept apart from the number |
| wild4-0129 | D1 | ஆயிரத்து எண்ணூற்றைம்பத்தைந்தாம் ஆண்டு | ஆயிரத்து எண்ணூற்றைம்பத்தைந்து ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0129 | D1 | ஆயிரத்து எண்ணூற்றைம்பத்தைந்தாம் ஆண்டு பிறந்த சுந்தரனார் ஆயிரத்து எண்ணூற்றெழுபத்தேழு முதல் ஆயிரத்து எண்ணூற்றெழுபத்தெட்டில் நெல்லையில் | ஆயிரத்து எண்ணூற்றைம்பத்தைந்து ஆம் ஆண்டு பிறந்த சுந்தரனார் ஆயிரத்து எண்ணூற்றெழுபத்தேழு முதல் ஆயிரத்து எண்ணூற்றெழுபத்தெட்டு இல் நெல்லையில் | ordinal marker kept apart from the number |
| wild4-0129 | C1 | முதல் எழுபத்தெட்டில் நெல்லையில் | முதல் எழுபத்தெட்டு இல் நெல்லையில் | case suffix kept apart from the number |
| wild4-0129 | D1 | ஆயிரத்து எண்ணூற்றைம்பத்தைந்தாம் ஆண்டு | ஆயிரத்து எண்ணூற்றைம்பத்தைந்து ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0129 | D1 | ஆயிரத்து எண்ணூற்றைம்பத்தைந்தாம் ஆண்டு பிறந்த சுந்தரனார் ஆயிரத்து எண்ணூற்றெழுபத்தேழு முதல் எழுபத்தெட்டில் நெல்லையில் | ஆயிரத்து எண்ணூற்றைம்பத்தைந்து ஆம் ஆண்டு பிறந்த சுந்தரனார் ஆயிரத்து எண்ணூற்றெழுபத்தேழு முதல் எழுபத்தெட்டு இல் நெல்லையில் | ordinal marker kept apart from the number |
| wild4-0134 | C1 | ஆயிரத்து தொள்ளாயிரத்தறுபதுகளின் இசைக்குழுக்களான | ஆயிரத்து தொள்ளாயிரத்தறுபது களின் இசைக்குழுக்களான | case suffix kept apart from the number |
| wild4-0134 | C1 | ஆயிரத்து தொள்ளாயிரத்தறுபதுகளின் இசைக்குழுக்களான | ஆயிரத்து தொள்ளாயிரத்தறுபது களின் இசைக்குழுக்களான | case suffix kept apart from the number |
| wild4-0135 | D1 | தொள்ளாயிரத்து முப்பதாம் ஆண்டுகளில் | தொள்ளாயிரத்து முப்பது ஆம் ஆண்டுகளில் | ordinal marker kept apart from the number |
| wild4-0136 | D1 | பதினேழாம் நூற்றாண்டின் | பதினேழு ஆம் நூற்றாண்டின் | ordinal marker kept apart from the number |
| wild4-0137 | D1 | ஆளுநர் நான்காம் ஃப்ரெடெரிக் | ஆளுநர் நான்கு ஆம் ஃப்ரெடெரிக் | ordinal marker kept apart from the number |
| wild4-0138 | D1 | இரண்டாயிரமாம் ஆண்டுகளில் | இரண்டாயிரம் ஆம் ஆண்டுகளில் | ordinal marker kept apart from the number |
| wild4-0139 | D1 | தொள்ளாயிரத்து தொண்ணூற்றெட்டாம் வருட | தொள்ளாயிரத்து தொண்ணூற்றெட்டு ஆம் வருட | ordinal marker kept apart from the number |
| wild4-0140 | SG | அவர்களது முப்பதாவது தலைப்பாகும். | அவர்களது முப்பதாம் தலைப்பாகும். | ordinal read with ஆம் (accepted by the style guide) |
| wild4-0140 | SG | கோப்பையின் ஐம்பதாவது ஆண்டில் | கோப்பையின் ஐம்பதாம் ஆண்டில் | ordinal read with ஆம் (accepted by the style guide) |
| wild4-0140 | SG | கோப்பையின் ஐம்பதாவது ஆண்டில் இது அவர்களது முப்பதாவது தலைப்பாகும். | கோப்பையின் ஐம்பதாம் ஆண்டில் இது அவர்களது முப்பதாம் தலைப்பாகும். | ordinal read with ஆம் (accepted by the style guide) |
| wild4-0141 | D1 | இரண்டாயிரத்து மூன்றாம் ஆண்டு | இரண்டாயிரத்து மூன்று ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0142 | D1 | ஆயிரத்து தொள்ளாயிரத்தெண்பத்தேழாம் ஆண்டில் | ஆயிரத்து தொள்ளாயிரத்தெண்பத்தேழு ஆம் ஆண்டில் | ordinal marker kept apart from the number |
| wild4-0143 | D1 | அல்லது பதினொன்றாம் அத்தியாயத்தின் | அல்லது பதினொன்று ஆம் அத்தியாயத்தின் | ordinal marker kept apart from the number |
| wild4-0144 | D1 | பதினான்காம் நூற்றாண்டின்போது | பதினான்கு ஆம் நூற்றாண்டின்போது | ordinal marker kept apart from the number |
| wild4-0161 | C1 | ஆயிரத்து தொள்ளாயிரத்தெழுபத்தொன்பதில் வெளியான | ஆயிரத்து தொள்ளாயிரத்தெழுபத்தொன்பது இல் வெளியான | case suffix kept apart from the number |
| wild4-0163 | C1 | ஆயிரத்து எண்ணூற்றைம்பத்தெட்டில் மீண்டும் | ஆயிரத்து எண்ணூற்றைம்பத்தெட்டு இல் மீண்டும் | case suffix kept apart from the number |
| wild4-0163 | C1 | ஆயிரத்து எண்ணூற்றைம்பத்தைந்தில் அமெரிக்கா | ஆயிரத்து எண்ணூற்றைம்பத்தைந்து இல் அமெரிக்கா | case suffix kept apart from the number |
| wild4-0163 | C1 | ஆயிரத்து எண்ணூற்றைம்பத்தைந்தில் அமெரிக்கா சென்று, பின்னர் ஆயிரத்து எண்ணூற்றைம்பத்தெட்டில் மீண்டும் | ஆயிரத்து எண்ணூற்றைம்பத்தைந்து இல் அமெரிக்கா சென்று, பின்னர் ஆயிரத்து எண்ணூற்றைம்பத்தெட்டு இல் மீண்டும் | case suffix kept apart from the number |
| wild4-0165 | C1 | தொள்ளாயிரத்து நாற்பதுகளில் சம்மாந்தறையில் | தொள்ளாயிரத்து நாற்பது களில் சம்மாந்தறையில் | case suffix kept apart from the number |
| wild4-0166 | D1 | இரண்டாயிரத்து இருபத்திரண்டாம் ஆண்டு | இரண்டாயிரத்து இருபத்திரண்டு ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0168 | C1 | ஆயிரத்து தொள்ளாயிரத்தைம்பத்தொன்றில் மதுரை | ஆயிரத்து தொள்ளாயிரத்தைம்பத்தொன்று இல் மதுரை | case suffix kept apart from the number |
| wild4-0169 | D1 | ஆயிரத்து எண்ணூற்றறுபத்தைந்தாம் ஆண்டு | ஆயிரத்து எண்ணூற்றறுபத்தைந்து ஆம் ஆண்டு | ordinal marker kept apart from the number |
| wild4-0172 | C1 | இரண்டாயிரத்து மூன்றில் திறக்கப்பட்டது. | இரண்டாயிரத்து மூன்று இல் திறக்கப்பட்டது. | case suffix kept apart from the number |
| wild4-0173 | C1 | தொள்ளாயிரத்து நாற்பத்திரண்டில் திருப்பதி | தொள்ளாயிரத்து நாற்பத்திரண்டு இல் திருப்பதி | case suffix kept apart from the number |
| wild4-0179 | C9 | பஜனை - நாற்பத்தைந்து | பஜனை நாற்பத்தைந்து | the dash before the number dropped |
| wild4-0181 | D1 | இசுக்கண்டினேவியாவில் பத்தொன்பதாம் நூற்றாண்டின் | இசுக்கண்டினேவியாவில் பத்தொன்பது ஆம் நூற்றாண்டின் | ordinal marker kept apart from the number |
| wild4-0182 | SG | விஷ்ணுவின் ஏழாவது அவதாரமான | விஷ்ணுவின் ஏழாம் அவதாரமான | ordinal read with ஆம் (accepted by the style guide) |
| wild4-0182 | D1 | விஷ்ணுவின் ஏழாவது அவதாரமான | விஷ்ணுவின் ஏழு ஆவது அவதாரமான | ordinal marker kept apart from the number |
| wild4-0184 | C1 | கி.மு. எழுநூற்றில் வரி | கி.மு. எழுநூறு இல் வரி | case suffix kept apart from the number |
| wild4-0186 | D1 | ஆயிரத்து அறுநூறாம் ஆண்டுகளின் | ஆயிரத்து அறுநூறு ஆம் ஆண்டுகளின் | ordinal marker kept apart from the number |
| wild4-0187 | D1 | இருபத்து மூன்றாம் தேதிக்கு | இருபத்து மூன்று ஆம் தேதிக்கு | ordinal marker kept apart from the number |
| wild4-0187 | D1 | மாதம் இருபத்தைந்தாம் தேதியன்று | மாதம் இருபத்தைந்து ஆம் தேதியன்று | ordinal marker kept apart from the number |
| wild4-0187 | D1 | மாதம் இருபத்தைந்தாம் தேதியன்று நடைபெறும் என்று அறிவிக்கப்பட்டாலும், பிறகு போட்டி ஆகத்து மாதம் இருபத்து மூன்றாம் தேதிக்கு | மாதம் இருபத்தைந்து ஆம் தேதியன்று நடைபெறும் என்று அறிவிக்கப்பட்டாலும், பிறகு போட்டி ஆகத்து மாதம் இருபத்து மூன்று ஆம் தேதிக்கு | ordinal marker kept apart from the number |
| wild4-0188 | D1 | இருபதாம் நூற்றாண்டின் | இருபது ஆம் நூற்றாண்டின் | ordinal marker kept apart from the number |
