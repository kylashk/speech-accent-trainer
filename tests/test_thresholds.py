import collections

from spike import thresholds
from spike.thresholds import fit_global, fit_per_category, summarize


def row(speaker, group, w, c, score):
    return {"speaker": speaker, "group": group, "word_idx": w, "category": c, "score": score}


# Category A: one native flag buys two Russian detections. Category B: a native flag buys nothing.
SCORES = [
    row("ru", "russian", 0, "A", -0.5), row("ru", "russian", 1, "A", -0.6), row("ru", "russian", 2, "B", -3.0),
    row("en", "english_ca", 0, "A", 0.0), row("en", "english_ca", 1, "A", -1.0),
    row("en", "english_ca", 2, "B", -0.2), row("en", "english_ca", 3, "B", -0.4),
]
GT = collections.Counter({("ru", 0, "A"): 1, ("ru", 1, "A"): 1, ("ru", 2, "B"): 1})


def test_per_category_spends_budget_where_it_buys_detections(monkeypatch):
    monkeypatch.setattr(thresholds, "EXPECTED_PHONES", 100)
    taus = fit_per_category(SCORES, GT, ["A", "B"], 1.0)
    assert taus == {"A": -1.0, "B": -0.2}
    s = summarize(SCORES, GT, taus)
    assert (s["recall"], s["native_false_flags_per_100"]) == (round(2 / 3, 4), 1.0)


def test_global_threshold_admits_the_budgeted_native_flags(monkeypatch):
    monkeypatch.setattr(thresholds, "EXPECTED_PHONES", 100)
    assert fit_global(SCORES, ["A", "B"], 2.0) == {"A": -0.4, "B": -0.4}
