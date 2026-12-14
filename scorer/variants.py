"""Accepted California GA variants that spike.gop.candidates() still scores.

Pre-nasal raising: California speakers raise ɪ before ŋ ("thing") and æ before a nasal ("hand"),
so a raised vowel there is native, not a contrast error.
"""
NASALS = {"n", "m", "ŋ"}


def accepted(tokens, i, category):
    """True when the candidate at tokens[i] sits where a native variant would read as an error."""
    following = tokens[i + 1] if i + 1 < len(tokens) else None
    if category == "i/ɪ":
        return tokens[i] == "ɪ" and following == "ŋ"
    if category == "æ/ɛ":
        return tokens[i] == "æ" and following in NASALS
    return False
