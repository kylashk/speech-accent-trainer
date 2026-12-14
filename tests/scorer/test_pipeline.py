"""Pipeline tests on spike recordings.

The browser-format fixtures are the first 6 s of russian1.mp3 (Speech Accent Archive, CC BY-NC-SA 4.0):
  ffmpeg -i data/saa/russian/audio/russian1.mp3 -t 6 -ac 1 -ar 48000 -c:a libopus -b:a 32k russian1_6s.webm
  ffmpeg -i data/saa/russian/audio/russian1.mp3 -t 6 -ac 1 -ar 48000 -c:a aac -b:a 96k russian1_6s.mp4
The mp4 keeps ffmpeg's default layout, moov after the audio, which ffmpeg cannot read from a pipe.
"""
import json
from pathlib import Path

import librosa
import numpy as np
import pytest

from scorer import pipeline
from spike.thresholds import SEVEN

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = Path(__file__).parent / "fixtures"
RECORDINGS = {"russian1": "data/saa/russian/audio/russian1.mp3",
              "english32": "data/saa/english_ca/audio/english32.mp3"}


@pytest.fixture(scope="module")
def scorer():
    return pipeline.load()


@pytest.fixture(scope="module")
def stella(scorer, tmp_path_factory):
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("SCORER_BANK", str(tmp_path_factory.mktemp("bank") / "absent.json"))
        return [w["tokens"] for w in pipeline.sentences(scorer.vocab)["stella"]]


def librosa_load(path):
    return librosa.load(path, sr=16000, mono=True)[0]


def ffmpeg_decode(path):
    return pipeline.decode(path.read_bytes())


# russian1 is 32 s, over the decode limit, so only the spike's own loader reads it.
@pytest.mark.parametrize("speaker, load_audio", [("russian1", librosa_load), ("english32", librosa_load),
                                                 ("english32", ffmpeg_decode)])
def test_scores_reproduce_spike_gop(scorer, stella, speaker, load_audio):
    audio = load_audio(ROOT / RECORDINGS[speaker])
    words = scorer.score(audio, stella)
    got = [(w, c, s) for w, word in enumerate(words) for _, c, s in word.candidates]
    rows = [json.loads(line) for line in open(ROOT / "results/spike_gop_scores.jsonl")]
    want = [(r["word_idx"], r["category"], r["score"]) for r in rows
            if r["speaker"] == speaker and r["category"] in SEVEN]
    assert len(got) == len(want)
    assert [g[:2] for g in got] == [w[:2] for w in want]
    assert max(abs(round(1000 * g[2]) - round(1000 * w[2])) for g, w in zip(got, want, strict=True)) <= 1
    starts, ends = [w.start_s for w in words], [w.end_s for w in words]
    assert starts == sorted(starts) and ends[-1] <= len(audio) / 16000
    assert all(s < e for s, e in zip(starts, ends, strict=True))


def test_decode_resamples_like_librosa_load():
    path = ROOT / RECORDINGS["english32"]
    want, _ = librosa.load(path, sr=16000, mono=True)
    got = pipeline.decode(path.read_bytes())
    assert got.dtype == np.float32 and got.ndim == 1
    assert 0 <= len(got) - len(want) < 1000
    assert np.abs(got[:len(want) - 1000] - want[:-1000]).max() < 1e-4


@pytest.mark.parametrize("name", ["russian1_6s.webm", "russian1_6s.mp4"])
def test_decode_browser_formats(scorer, stella, name):
    audio = pipeline.decode((FIXTURES / name).read_bytes())
    assert len(audio) / 16000 == pytest.approx(6.0, abs=0.05)
    words = scorer.score(audio, stella[:3])
    assert len(words) == 3 and [c for _, c, _ in words[0].candidates] == ["i/ɪ", "final devoicing"]


def test_decode_rejects_garbage():
    with pytest.raises(pipeline.AudioError, match="undecodable"):
        pipeline.decode(b"not audio at all")


def test_decode_rejects_audio_over_the_limit():
    with pytest.raises(pipeline.AudioError, match="longer than 30 s"):
        pipeline.decode((ROOT / RECORDINGS["russian1"]).read_bytes())


def test_score_rejects_audio_too_short_for_the_sentence(scorer, stella):
    with pytest.raises(pipeline.AudioError, match="too short"):
        scorer.score(np.zeros(16000, dtype=np.float32), stella)


def test_bank_sentences_join_stella(scorer, tmp_path, monkeypatch):
    bank = tmp_path / "sentences.json"
    three = [{"text": "Three", "tokens": ["θ", "ɹ", "iː"]}]
    bank.write_text(json.dumps({"sentences": [{"id": "th-01", "words": three}]}))
    monkeypatch.setenv("SCORER_BANK", str(bank))
    sentences = pipeline.sentences(scorer.vocab)
    assert sentences.keys() == {"stella", "th-01"} and len(sentences["stella"]) == 69
    assert sentences["th-01"] == three


def test_missing_bank_leaves_only_stella(scorer, tmp_path, monkeypatch):
    monkeypatch.setenv("SCORER_BANK", str(tmp_path / "absent.json"))
    assert pipeline.sentences(scorer.vocab).keys() == {"stella"}
