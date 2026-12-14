"""Probe: are the contrasts in the posteriors even where greedy decoding hides them?

Forced-aligns espeak's own tokens for the paragraph (the checkpoint's label convention), then scores
each targeted position as the best substitute's peak log-posterior minus the expected token's, over
the frames between its neighbours. Thresholds are fit in thresholds.py.

Usage: gop.py RECOGNIZED_JSONL SCORES_JSONL
"""
import json
import subprocess
import sys

import librosa
import torch
from huggingface_hub import hf_hub_download
from torchaudio.functional import forced_align, merge_tokens
from transformers import Wav2Vec2FeatureExtractor, Wav2Vec2ForCTC

from spike.phonemes import PARAGRAPH, WORDS
from spike.recognize import CHECKPOINT

FULL = ["a", "ɛ", "e", "o", "ɔ", "æ"]
SUBS = {
    "θ": [("θ/ð", ["t", "s", "f"])],
    "ð": [("θ/ð", ["d", "z", "v"])],
    "w": [("w/v", ["v", "β", "ʋ"])],
    "v": [("w/v", ["w"])],
    "h": [("h/x", ["x", "ç", "χ"])],
    "ɪ": [("i/ɪ", ["iː", "i"])],
    "iː": [("i/ɪ", ["ɪ"])],
    "æ": [("æ/ɛ", ["ɛ", "e", "a"])],
    "ɛ": [("æ/ɛ", ["æ"])],
    "ʌ": [("ʌ/ɑ", ["ɑː", "a", "ɔ", "o"])],
    "ɑː": [("ʌ/ɑ", ["ʌ"])],
    "ŋ": [("ŋ/ŋg", ["n", "k", "ɡ"])],
    "ə": [("vowel reduction", FULL)],
    "ɐ": [("vowel reduction", FULL)],
    "ɹ": [("r/ɹ", ["r", "ɾ", "ʁ"])],
    "ɚ": [("r/ɹ", ["ə", "ɐ", *FULL]), ("vowel reduction", FULL)],
    "ɜː": [("r/ɹ", ["ə", "ɐ", "ɛ", "e"])],
}
DEVOICE = {"z": "s", "v": "f", "d": "t", "b": "p", "ɡ": "k", "ð": "θ"}


def espeak_words(vocab):
    ipa = subprocess.run(["espeak-ng", "-v", "en-us", "-q", "--ipa", PARAGRAPH], capture_output=True, text=True,
                         check=True).stdout.replace("ˈ", "").replace("ˌ", "")
    words = ipa.replace("fɹʌmðə", "fɹʌm ðə").replace("fɚðə", "fɚ ðə").split()
    assert len(words) == len(WORDS), words
    out = []
    for word in words:
        tokens, i = [], 0
        while i < len(word):
            n = next(n for n in (4, 3, 2, 1) if word[i:i + n] in vocab)
            tokens.append(word[i:i + n])
            i += n
        out.append(tokens)
    return out


def candidates(word_tokens):
    """[(token index within word, category, substitute tokens)] for one word."""
    out = [(i, c, subs) for i, t in enumerate(word_tokens) for c, subs in SUBS.get(t, [])]
    i = len(word_tokens)
    while i and word_tokens[i - 1] in DEVOICE:
        i -= 1
        out.append((i, "final devoicing", [DEVOICE[word_tokens[i]]]))
    return out


def main(recognized_path, scores_path):
    vocab = json.loads(open(hf_hub_download(CHECKPOINT, "vocab.json")).read())
    words = espeak_words(vocab)
    targets = [vocab[t] for w in words for t in w]
    word_of = [(w, i) for w, tokens in enumerate(words) for i in range(len(tokens))]
    extractor = Wav2Vec2FeatureExtractor.from_pretrained(CHECKPOINT)
    model = Wav2Vec2ForCTC.from_pretrained(CHECKPOINT).eval()
    scores = []  # (speaker, group, word, category, score)
    for line in open(recognized_path):
        rec = json.loads(line)
        audio, _ = librosa.load(rec["file"], sr=16000, mono=True)
        with torch.inference_mode():
            logp = model(extractor(audio, sampling_rate=16000, return_tensors="pt").input_values).logits.log_softmax(-1)
        labels, frame_scores = forced_align(logp, torch.tensor([targets]), blank=vocab["<pad>"])
        spans = merge_tokens(labels[0], frame_scores[0].exp())
        assert len(spans) == len(targets)
        logp = logp[0]
        starts = {}
        for k, span in enumerate(spans):
            w, i = word_of[k]
            starts[w, i] = k
        for w, tokens in enumerate(words):
            for i, c, subs in candidates(tokens):
                k = starts[w, i]
                lo = spans[k - 1].end if k else 0
                hi = spans[k + 1].start if k + 1 < len(spans) else logp.shape[0]
                window = logp[lo:max(hi, spans[k].end)]
                score = window[:, [vocab[s] for s in subs if s in vocab]].max() - window[:, targets[k]].max()
                scores.append((rec["speaker"], rec["group"], w, c, round(score.item(), 3)))

    with open(scores_path, "w") as f:
        f.writelines(json.dumps(dict(zip(("speaker", "group", "word_idx", "category", "score"), s)),
                                ensure_ascii=False) + "\n" for s in scores)


if __name__ == "__main__":
    main(*sys.argv[1:])
