"""Decodes uploads and scores contrast candidates with the forced-alignment posterior score of spike/gop.py."""
import functools
import io
import itertools
import json
import math
import os
import subprocess
import tempfile
from pathlib import Path
from typing import NamedTuple

import librosa
import soundfile
import torch
from huggingface_hub import hf_hub_download
from torchaudio.functional import forced_align, merge_tokens
from transformers import Wav2Vec2FeatureExtractor, Wav2Vec2ForCTC

from spike.gop import candidates, espeak_words
from spike.phonemes import PARAGRAPH
from spike.recognize import CHECKPOINT
from spike.thresholds import SEVEN

SAMPLE_RATE = 16000
MAX_AUDIO_S = 30
DEFAULT_BANK = Path(__file__).resolve().parent.parent / "bank" / "sentences.json"


class AudioError(ValueError):
    """The audio is undecodable, longer than MAX_AUDIO_S, or too short for its sentence."""


class Word(NamedTuple):
    start_s: float
    end_s: float
    candidates: list[tuple[int, str, float]]  # (token index in word, category, score), spike.gop.candidates order.


def decode(audio_bytes):
    """Returns float32 mono 16 kHz audio, downmixed and resampled with librosa.load's own steps (soxr HQ).

    ffmpeg reads a temporary file rather than stdin: an mp4 whose moov box follows the audio needs seeking.
    """
    with tempfile.NamedTemporaryFile() as f:
        f.write(audio_bytes)
        f.flush()
        proc = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-i", f.name,
                               "-t", str(MAX_AUDIO_S + 1), "-vn", "-c:a", "pcm_f32le", "-f", "wav", "pipe:1"],
                              capture_output=True)
    if proc.returncode:
        raise AudioError(f"undecodable audio: {proc.stderr.decode(errors='replace').strip()}")
    audio, sr = soundfile.read(io.BytesIO(proc.stdout), dtype="float32", always_2d=True)
    if not len(audio):
        raise AudioError("undecodable audio: no samples")
    audio = librosa.resample(librosa.to_mono(audio.T), orig_sr=sr, target_sr=SAMPLE_RATE)
    if len(audio) > MAX_AUDIO_S * SAMPLE_RATE:
        raise AudioError(f"audio longer than {MAX_AUDIO_S} s")
    return audio


class Scorer:
    """The spike's wav2vec2 espeak checkpoint, its vocabulary and its frame rate."""

    def __init__(self):
        self.vocab = json.loads(Path(hf_hub_download(CHECKPOINT, "vocab.json")).read_text())
        self.extractor = Wav2Vec2FeatureExtractor.from_pretrained(CHECKPOINT)
        self.model = Wav2Vec2ForCTC.from_pretrained(CHECKPOINT).eval()
        self.seconds_per_frame = math.prod(self.model.config.conv_stride) / self.extractor.sampling_rate

    def score(self, audio, words):
        """Scores every candidate in the seven categories, per word of checkpoint tokens, as spike/gop.py does."""
        assert all(words) and all(t in self.vocab for w in words for t in w), words
        targets = [self.vocab[t] for w in words for t in w]
        with torch.inference_mode():
            logp = self.model(self.extractor(audio, sampling_rate=SAMPLE_RATE, return_tensors="pt").input_values
                              ).logits.log_softmax(-1)
        if logp.shape[1] < len(targets) + sum(a == b for a, b in itertools.pairwise(targets)):
            raise AudioError("audio too short for this sentence")
        labels, frame_scores = forced_align(logp, torch.tensor([targets]), blank=self.vocab["<pad>"])
        spans = merge_tokens(labels[0], frame_scores[0].exp())
        assert len(spans) == len(targets)
        logp = logp[0]
        out, first = [], 0
        for tokens in words:
            scored = []
            for i, c, subs in candidates(tokens):
                if c not in SEVEN:
                    continue
                k = first + i
                lo = spans[k - 1].end if k else 0
                hi = spans[k + 1].start if k + 1 < len(spans) else logp.shape[0]
                window = logp[lo:max(hi, spans[k].end)]
                score = window[:, [self.vocab[s] for s in subs if s in self.vocab]].max() - window[:, targets[k]].max()
                scored.append((i, c, round(score.item(), 3)))
            last = first + len(tokens) - 1
            out.append(Word(round(spans[first].start * self.seconds_per_frame, 2),
                            round(spans[last].end * self.seconds_per_frame, 2), scored))
            first = last + 1
        return out


@functools.cache
def load():
    """One Scorer per process, shared by the app and the tests."""
    return Scorer()


def sentences(vocab):
    """Sentence id to [{"text", "tokens"}]: the spike paragraph as "stella", plus the bank file if it exists."""
    out = {"stella": [{"text": text, "tokens": tokens}
                      for text, tokens in zip(PARAGRAPH.split(), espeak_words(vocab), strict=True)]}
    bank = Path(os.environ.get("SCORER_BANK", DEFAULT_BANK))
    if not bank.exists():
        return out
    for s in json.loads(bank.read_text())["sentences"]:
        assert s["id"] not in out, s["id"]
        assert s["words"] and all(w["tokens"] and set(w["tokens"]) <= vocab.keys() for w in s["words"]), s["id"]
        out[s["id"]] = [{"text": w["text"], "tokens": w["tokens"]} for w in s["words"]]
    return out
