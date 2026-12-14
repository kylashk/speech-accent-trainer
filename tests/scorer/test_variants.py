from scorer.app import report
from scorer.pipeline import Word
from scorer.variants import accepted

THRESHOLDS = {"θ/ð": -2.0, "i/ɪ": -1.0, "æ/ɛ": 0.0, "ŋ/ŋg": -3.0}


def test_pre_nasal_raising_is_accepted():
    assert accepted(["θ", "ɪ", "ŋ", "z"], 1, "i/ɪ")
    assert accepted(["h", "æ", "n", "d"], 1, "æ/ɛ")
    assert accepted(["s", "æ", "ŋ"], 1, "æ/ɛ")


def test_other_positions_are_still_scored():
    assert not accepted(["θ", "ɪ", "k"], 1, "i/ɪ")
    assert not accepted(["b", "æ", "ɡ"], 1, "æ/ɛ")
    assert not accepted(["θ", "ɪ", "ŋ", "z"], 2, "ŋ/ŋg")
    assert not accepted(["s", "ɪ", "n"], 1, "i/ɪ")


def test_report_drops_accepted_candidates():
    word = Word(0.1, 0.5, [(0, "θ/ð", -2.5), (1, "i/ɪ", 4.0), (2, "ŋ/ŋg", -2.0)])
    out = report(0, "thing", ["θ", "ɪ", "ŋ"], word, THRESHOLDS)
    assert out["category"] == "ŋ/ŋg" and out["flagged"]
    assert [f["category"] for f in out["flags"]] == ["ŋ/ŋg"]
