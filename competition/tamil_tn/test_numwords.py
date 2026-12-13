"""Inflection checks for numwords: python test_numwords.py (or pytest)."""

from numwords import inflect, sandhi


def test_final_consonant_doubles_before_vowel():
    # a hard consonant after a vowel doubles; after a consonant cluster it does not
    assert sandhi("சென்டிகிரேட்", "ஆக") == "சென்டிகிரேட்டாக"
    assert sandhi("விக்கெட்", "ஆக") == "விக்கெட்டாக"
    assert sandhi("வாட்", "இல்") == "வாட்டில்"
    assert sandhi("போர்ட்", "இல்") == "போர்டில்"
    assert sandhi("டன்", "ஆக") == "டன்னாக"
    assert sandhi("டாலர்", "ஆக") == "டாலராக"
    assert sandhi("ரூபாய்", "ஐ") == "ரூபாயை"


def test_inflect_suffixes():
    cases = {("சென்டிகிரேட்", "aaga"): "சென்டிகிரேட்டாக", ("விக்கெட்", "kku"): "விக்கெட்டுக்கு",
             ("டன்", "kku"): "டன்னுக்கு", ("கிராம்", "kku"): "கிராமுக்கு", ("விழுக்காடு", "kku"): "விழுக்காட்டுக்கு",
             ("ரூபாய்", "ilirunthu"): "ரூபாயிலிருந்து", ("ஆயிரம்", "kkaana"): "ஆயிரத்துக்கான",
             ("நூறு", "aam"): "நூறாம்", ("யென்", "kku"): "யென்னுக்கு", ("டிகிரி செல்சியஸ்", "aaga"): "டிகிரி செல்சியஸாக"}
    for (word, tag), want in cases.items():
        assert inflect(word, tag) == want, (word, tag, inflect(word, tag))


if __name__ == "__main__":
    test_final_consonant_doubles_before_vowel()
    test_inflect_suffixes()
    print("ok")
