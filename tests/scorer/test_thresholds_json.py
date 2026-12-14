import json
import math
from pathlib import Path

from spike.thresholds import SEVEN

THRESHOLDS = Path(__file__).resolve().parents[2] / "scorer" / "thresholds.json"


def test_thresholds_cover_exactly_the_seven_categories():
    stored = json.loads(THRESHOLDS.read_text())
    assert list(stored["thresholds"]) == SEVEN
    assert all(math.isfinite(t) for t in stored["thresholds"].values())
    assert (stored["provenance"]["natives"], stored["provenance"]["russians"]) == (26, 31)
