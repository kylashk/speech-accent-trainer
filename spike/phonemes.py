"""Expected phones, accepted variants, alignment and contrast categories for "Please call Stella"."""
import functools
import re
import unicodedata

import cmudict

PARAGRAPH = (
    "Please call Stella. Ask her to bring these things with her from the store: Six spoons of "
    "fresh snow peas, five thick slabs of blue cheese, and maybe a snack for her brother Bob. We "
    "also need a small plastic snake and a big toy frog for the kids. She can scoop these things "
    "into three red bags, and we will go meet her Wednesday at the train station."
)
WORDS = re.findall(r"[a-z]+", PARAGRAPH.lower())

ARPA = {
    "AA": "ɑ", "AE": "æ", "AH": "ʌ", "AO": "ɔ", "AW": "aʊ", "AY": "aɪ", "EH": "ɛ", "ER": "ə ɹ",
    "EY": "eɪ", "IH": "ɪ", "IY": "i", "OW": "oʊ", "OY": "ɔɪ", "UH": "ʊ", "UW": "u", "B": "b",
    "CH": "tʃ", "D": "d", "DH": "ð", "F": "f", "G": "ɡ", "HH": "h", "JH": "dʒ", "K": "k", "L": "l",
    "M": "m", "N": "n", "NG": "ŋ", "P": "p", "R": "ɹ", "S": "s", "SH": "ʃ", "T": "t", "TH": "θ",
    "V": "v", "W": "w", "Y": "j", "Z": "z", "ZH": "ʒ",
}

# Hand-checked against California General American read speech. The first form replaces CMUdict's
# first pronunciation; the rest are accepted and never flagged. Function words get weak and strong
# forms because natives use both when reading aloud.
OVERRIDES = {
    "a": ["ə", "eɪ", "e"],
    "and": ["ə n d", "æ n d", "ə n", "æ n", "n", "ɛ n d", "ɛ n"],
    "at": ["æ t", "ə t"],
    "can": ["k ə n", "k æ n", "k n"],
    "for": ["f ə ɹ", "f ɔ ɹ", "f o ɹ", "f ə"],
    "from": ["f ɹ ə m", "f ɹ ʌ m", "f ɹ ɑ m"],
    "her": ["h ə ɹ", "ə ɹ"],
    "into": ["ɪ n t u", "ɪ n t ə", "ɪ n t ʊ"],
    "of": ["ə v", "ʌ v", "ə"],
    "store": ["s t ɔ ɹ", "s t o ɹ"],
    "the": ["ð ə", "ð i"],
    "to": ["t ə", "t u", "t ʊ"],
    "wednesday": ["w ɛ n z d eɪ", "w ɛ n z d i"],
    "will": ["w ɪ l", "w ə l"],
    "with": ["w ɪ ð", "w ɪ θ"],
}
ASPIRATION_TARGETS = {"please", "call", "peas", "plastic", "kids", "toy", "train"}


CMU = cmudict.dict()


def cmu_ipa(word):
    return " ".join(ARPA[re.sub(r"\d", "", p)] if p != "AH0" else "ə" for p in CMU[word][0])


@functools.cache
def word_forms(word):
    return [f.split() for f in OVERRIDES.get(word, [cmu_ipa(word)])]


VOWELS = set("iɪeɛæaɑɒɔoʊuʌəɨyʉɵøœɯ")
VOICED_TO_VOICELESS = {"b": "p", "d": "t", "ɡ": "k", "v": "f", "z": "s", "ð": "θ", "ʒ": "ʃ", "dʒ": "tʃ"}
OBSTRUENTS = set(VOICED_TO_VOICELESS) | set(VOICED_TO_VOICELESS.values()) | {"x", "h"}
FULL_VOWELS = {"a", "ɑ", "æ", "ɛ", "e", "o", "ɔ", "u", "i", "ɒ", "oʊ", "eɪ"}
TARGETED = ["θ/ð", "w/v", "h/x", "i/ɪ", "æ/ɛ", "ʌ/ɑ", "final devoicing", "aspiration", "ŋ/ŋg",
            "vowel reduction", "r/ɹ"]
SUBSTITUTES = {  # expected phone -> realized phones that put it in a category
    "θ": ({"t", "s", "f", "ð", "d", "z"}, "θ/ð"),
    "ð": ({"d", "z", "v", "θ", "t", "s"}, "θ/ð"),
    "w": ({"v", "β", "ʋ", "f"}, "w/v"),
    "v": ({"w", "β", "ʋ"}, "w/v"),
    "h": ({"x", "χ", "ç", "ħ", "ʁ", "ɣ"}, "h/x"),
    "ɪ": ({"i"}, "i/ɪ"),
    "i": ({"ɪ"}, "i/ɪ"),
    "æ": ({"ɛ", "e", "a", "ɑ"}, "æ/ɛ"),
    "ɛ": ({"æ"}, "æ/ɛ"),
    "ʌ": ({"ɑ", "a", "ɔ", "o", "ɒ"}, "ʌ/ɑ"),
    "ɑ": ({"ʌ"}, "ʌ/ɑ"),
    "ŋ": ({"n", "ŋɡ", "ŋk"}, "ŋ/ŋg"),
    "ə": (FULL_VOWELS, "vowel reduction"),
    "ɹ": ({"r", "ɾ", "ʁ", "ʀ", "ɽ", None}, "r/ɹ"),
}


def is_vowel(p):
    return p is not None and p[0] in VOWELS


# --- IPA normalisation -------------------------------------------------------------------------

MODEL_TOKENS = {
    "ɜː": "ə ɹ", "ɚ": "ə ɹ", "ɔːɹ": "ɔ ɹ", "ɑːɹ": "ɑ ɹ", "ɪɹ": "ɪ ɹ", "ɛɹ": "ɛ ɹ", "ʊɹ": "ʊ ɹ",
    "oːɹ": "o ɹ", "əl": "ə l", "aɪɚ": "aɪ ə ɹ", "aɪə": "aɪ ə", "iə": "i ə", "əʊ": "oʊ",
    "kh": "k", "th": "t", "ph": "p",
}
SYMBOLS = {"ɜ": "ə", "ɝ": "ə ɹ", "ɐ": "ə", "ᵻ": "ɪ", "ɫ": "l", "g": "ɡ", "ʧ": "tʃ", "ʤ": "dʒ", "ɚ": "ə ɹ"}
DIPHTHONGS = {"eɪ": "eɪ", "ei": "eɪ", "ej": "eɪ", "aɪ": "aɪ", "ai": "aɪ", "aj": "aɪ", "ɔɪ": "ɔɪ",
              "ɔi": "ɔɪ", "ɔj": "ɔɪ", "oɪ": "ɔɪ", "oʊ": "oʊ", "ou": "oʊ", "ow": "oʊ", "əʊ": "oʊ",
              "aʊ": "aʊ", "au": "aʊ", "aw": "aʊ", "tʃ": "tʃ", "dʒ": "dʒ"}
ASPIRATION_MARKS = {"ʰ"}
RHOTIC_HOOK = "˞"


def ipa_units(text):
    """Splits an IPA string into phones. Returns (phones, aspirated) where aspirated[i] is True if
    phone i carried an aspiration mark. Drops stress, length, ties and other diacritics."""
    phones, aspirated = [], []
    # ç is a phone, not c plus a diacritic, so it must not be decomposed.
    for ch in "".join(c if c == "ç" else unicodedata.normalize("NFD", c) for c in unicodedata.normalize("NFC", text)):
        if ch in ASPIRATION_MARKS and phones:
            aspirated[-1] = True
        elif ch == RHOTIC_HOOK and phones:
            phones.append("ɹ")
            aspirated.append(False)
        elif unicodedata.combining(ch) or unicodedata.category(ch) in {"Lm", "Sk"} or not ch.strip() or ch in ".|‿[]":
            continue
        else:
            for p in SYMBOLS.get(ch, ch).split():
                pair = phones[-1] + p if phones else ""
                if pair in DIPHTHONGS:
                    phones[-1] = DIPHTHONGS[pair]
                else:
                    phones.append(p)
                    aspirated.append(False)
    return phones, aspirated


def model_units(tokens):
    """Maps wav2vec2 espeak tokens to the phone set used by the expected forms."""
    phones = []
    for tok in tokens:
        phones += MODEL_TOKENS[tok].split() if tok in MODEL_TOKENS else ipa_units(tok)[0]
    return phones


# --- Alignment ---------------------------------------------------------------------------------

def sub_cost(e, r):
    if e == r:
        return 0.0
    if e in SUBSTITUTES and r in SUBSTITUTES[e][0] or {e, r} in ({"ʌ", "ə"}, {"ɑ", "ɔ"}):
        return 0.5
    return 1.0 if is_vowel(e) == is_vowel(r) else 2.5


def align(expected, realized):
    """Levenshtein alignment. Returns (cost, [(expected index | None, realized index | None)])."""
    n, m = len(expected), len(realized)
    d = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        d[i][0] = float(i)
    for j in range(1, m + 1):
        d[0][j] = float(j)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i][j] = min(d[i - 1][j - 1] + sub_cost(expected[i - 1], realized[j - 1]),
                          d[i - 1][j] + 1, d[i][j - 1] + 1)
    pairs, i, j = [], n, m
    while i or j:
        if i and j and d[i][j] == d[i - 1][j - 1] + sub_cost(expected[i - 1], realized[j - 1]):
            pairs.append((i - 1, j - 1))
            i, j = i - 1, j - 1
        elif i and d[i][j] == d[i - 1][j] + 1:
            pairs.append((i - 1, None))
            i -= 1
        else:
            pairs.append((None, j - 1))
            j -= 1
    return d[n][m], pairs[::-1]


def segment(realized):
    """Assigns each realized phone to a paragraph word by aligning against the canonical forms."""
    canonical = [(w, p) for w, word in enumerate(WORDS) for p in word_forms(word)[0]]
    _, pairs = align([p for _, p in canonical], realized)
    words, current = [[] for _ in WORDS], 0
    for e, r in pairs:
        if e is not None:
            current = canonical[e][0]
        if r is not None:
            words[current].append(realized[r])
    return words


# --- Accepted variants and categories ----------------------------------------------------------

def accepted_by(e, r, prev, nxt, initial, final, extras):
    """Names the accepted-variant rule that licenses realizing e as r, or None. The first four rules
    are the spec's; extras adds the ones found necessary while hand-checking."""
    if e in {"ɑ", "ɔ"} and r in {"ɑ", "ɔ", "ɒ"}:
        return "cot-caught merger"
    if e in {"t", "d"} and not initial and (prev in {"ɹ"} or is_vowel(prev)) \
            and (is_vowel(nxt) or nxt == "h") and (r == "ɾ" or (e, r) == ("t", "d")):
        return "flapping"
    if e == "t" and r in {"ʔ", None} and not initial and (final or not is_vowel(nxt)):
        return "glottal T"
    if e == "t" and r is None and prev == "n":
        return "nasal-T deletion"
    if not extras:
        return None
    if {e, r} == {"ʌ", "ə"}:
        return "ʌ/ə stress-only difference"
    if e == "ə" and r is None and nxt in {"n", "l", "ɹ"}:
        return "syllabic consonant"
    if e == "ɹ" and r == "ɻ":
        return "retroflex r"
    return None


def category(e, r, final_cluster):
    if e in VOICED_TO_VOICELESS and final_cluster and r == VOICED_TO_VOICELESS[e]:
        return "final devoicing"
    if e in SUBSTITUTES and r in SUBSTITUTES[e][0]:
        return SUBSTITUTES[e][1]
    return "other"


def score_word(w, realized, extras):
    """Scores one word's realized phones against its best-matching accepted form. Without extras
    only the hand-checked first form and the spec's four rules are accepted.

    Returns dict with the chosen form, flags [(category, expected, realized)] and accepted
    [(rule, expected, realized)]."""
    word = WORDS[w]
    forms = word_forms(word) if extras else word_forms(word)[:1]
    if not realized:
        return {"form": forms[0], "flags": [("other", "word", None)], "accepted": []}
    form = min(forms, key=lambda f: align(f, realized)[0])
    _, pairs = align(form, realized)
    prev_word = word_forms(WORDS[w - 1])[0] if w else []
    next_word = word_forms(WORDS[w + 1])[0] if w + 1 < len(WORDS) else []
    context = prev_word + form + next_word
    offset = len(prev_word)
    final_start = len(form)
    while final_start and form[final_start - 1] in OBSTRUENTS:
        final_start -= 1
    flags, accepted = [], []
    last_e = None
    for e_i, r_i in pairs:
        r = realized[r_i] if r_i is not None else None
        if e_i is None:
            prev = form[last_e] if last_e is not None else None
            flags.append(("ŋ/ŋg" if prev == "ŋ" and r in {"ɡ", "k"} else "other", None, r))
            continue
        last_e = e_i
        e = form[e_i]
        if r == e:
            continue
        c = offset + e_i
        rule = accepted_by(e, r, context[c - 1] if c else None,
                           context[c + 1] if c + 1 < len(context) else None,
                           e_i == 0, e_i == len(form) - 1, extras)
        if rule:
            accepted.append((rule, e, r))
        else:
            flags.append((category(e, r, e_i >= final_start), e, r))
    return {"form": form, "flags": flags, "accepted": accepted}
