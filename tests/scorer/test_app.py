import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from scorer.app import MAX_UPLOAD_BYTES, app
from spike.thresholds import SEVEN

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = Path(__file__).parent / "fixtures"
WORD_KEYS = ["index", "text", "category", "score", "threshold", "flagged", "start_s", "end_s", "flags"]
PLEASE_CALL_STELLA = [{"text": "Please", "tokens": ["p", "l", "iː", "z"]}, {"text": "call", "tokens": ["k", "ɔː", "l"]},
                      {"text": "Stella.", "tokens": ["s", "t", "ɛ", "l", "ə"]}]


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    bank = tmp_path_factory.mktemp("bank") / "sentences.json"
    bank.write_text(json.dumps({"sentences": [{"id": "test-01", "words": PLEASE_CALL_STELLA}]}))
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("SCORER_BANK", str(bank))
        mp.delenv("SCORER_TOKEN", raising=False)
        with TestClient(app) as client:
            yield client


def post(client, sentence_id, audio, headers=None):
    return client.post("/score", data={"sentence_id": sentence_id}, files={"audio": ("clip", audio)}, headers=headers)


def test_healthz(client):
    assert client.get("/healthz").json() == {"ok": True}


def test_full_stella_reading(client):
    r = post(client, "stella", (ROOT / "data/saa/english_ca/audio/english32.mp3").read_bytes())
    assert r.status_code == 200
    body = r.json()
    assert list(body) == ["sentence_id", "duration_s", "words"]
    assert body["sentence_id"] == "stella" and body["duration_s"] == pytest.approx(22.5, abs=0.1)
    words = body["words"]
    assert len(words) == 69 and [w["index"] for w in words] == list(range(69))
    assert all(list(w) == WORD_KEYS for w in words)
    assert words[2]["text"] == "Stella."
    for w in words:
        assert w["start_s"] < w["end_s"]
        assert all(list(f) == ["category", "score", "threshold"] and f["score"] > f["threshold"] for f in w["flags"])
        if w["category"] is None:
            assert (w["score"], w["threshold"], w["flagged"], w["flags"]) == (None, None, False, [])
            continue
        assert w["category"] in SEVEN and w["flagged"] == (w["score"] > w["threshold"]) == bool(w["flags"])
        assert not w["flags"] or w["flags"][0] == {k: w[k] for k in ("category", "score", "threshold")}
    assert any(w["category"] is None for w in words) and any(w["category"] for w in words)


def test_bank_sentence_from_webm(client):
    r = post(client, "test-01", (FIXTURES / "russian1_6s.webm").read_bytes())
    assert r.status_code == 200
    assert [w["text"] for w in r.json()["words"]] == ["Please", "call", "Stella."]


def test_unknown_sentence_is_404(client):
    assert post(client, "nope", b"x").status_code == 404


def test_garbage_bytes_are_422(client):
    assert post(client, "stella", b"definitely not audio").status_code == 422


def test_audio_over_30_s_is_422(client):
    assert post(client, "stella", (ROOT / "data/saa/russian/audio/russian1.mp3").read_bytes()).status_code == 422


def test_upload_over_10_mb_is_413(client):
    assert post(client, "stella", bytes(MAX_UPLOAD_BYTES + 1)).status_code == 413


def test_token_is_checked_when_set(client, monkeypatch):
    monkeypatch.setenv("SCORER_TOKEN", "s3cret")
    assert post(client, "stella", b"x", {"X-Scorer-Token": "wrong"}).status_code == 401
    assert post(client, "stella", b"x").status_code == 401
    assert post(client, "stella", b"x", {"X-Scorer-Token": "s3cret"}).status_code == 422
