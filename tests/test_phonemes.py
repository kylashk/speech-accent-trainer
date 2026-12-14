from spike.phonemes import WORDS, ipa_units, model_units, score_word, segment, word_forms


def flags(word, realized, occurrence=0):
    w = [i for i, x in enumerate(WORDS) if x == word][occurrence]
    return sorted(c for c, _, _ in score_word(w, realized.split(), True)["flags"])


def test_paragraph_has_69_words_and_cmudict_forms():
    assert len(WORDS) == 69
    assert word_forms("brother") == [["b", "ɹ", "ʌ", "ð", "ə", "ɹ"]]
    assert word_forms("station") == [["s", "t", "eɪ", "ʃ", "ə", "n"]]


def test_russian_things():
    assert flags("things", "t i ŋ k s") == ["final devoicing", "i/ɪ", "ŋ/ŋg", "θ/ð"]


def test_russian_brother():
    assert flags("brother", "b r a z ɛ r") == ["r/ɹ", "r/ɹ", "vowel reduction", "ʌ/ɑ", "θ/ð"]


def test_w_v_and_h_x():
    assert flags("we", "v i") == ["w/v"]
    assert flags("her", "x ə ɹ") == ["h/x"]


def test_accepted_variants_are_never_flagged():
    assert flags("call", "k ɑ l") == []
    assert flags("meet", "m i ɾ") == []
    assert flags("at", "æ ʔ") == []
    assert flags("into", "ɪ n u") == []
    assert flags("her", "ə ɹ") == []
    assert flags("station", "s t eɪ ʃ n") == []
    assert flags("wednesday", "w ɛ n z d i") == []


def test_saa_transcription_units():
    assert ipa_units("pʰliz") == (["p", "l", "i", "z"], [True, False, False, False])
    assert ipa_units("ˈbɹʌðɚ")[0] == ["b", "ɹ", "ʌ", "ð", "ə", "ɹ"]
    assert ipa_units("t͡ʃiːz̥")[0] == ["tʃ", "i", "z"]
    assert ipa_units("steɪʃn̩")[0] == ["s", "t", "eɪ", "ʃ", "n"]


def test_model_units():
    assert model_units(["h", "ɜː", "f", "ɔːɹ", "iː", "ɐ", "kh"]) == ["h", "ə", "ɹ", "f", "ɔ", "ɹ", "i", "ə", "k"]


def test_segment_assigns_phones_to_words():
    canonical = [word_forms(w)[0] for w in WORDS]
    realized = [p for form in canonical for p in form]
    realized[realized.index("θ")] = "s"
    words = segment(realized)
    assert words[:3] == [["p", "l", "i", "z"], ["k", "ɔ", "l"], ["s", "t", "ɛ", "l", "ə"]]
    assert words[WORDS.index("things")] == ["s", "ɪ", "ŋ", "z"]


def test_saa_diacritics_are_dropped():
    assert ipa_units("[skup˺ hʲɜ˞ kɔlˠ]")[0] == ["s", "k", "u", "p", "h", "ə", "ɹ", "k", "ɔ", "l"]
    assert model_units(["ç", "ɚ"]) == ["ç", "ə", "ɹ"]
