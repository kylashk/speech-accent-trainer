"""Greedy CTC decoding of each clip with the scorer's checkpoint (as spike/recognize.py), and phone
error rate against the bank tokens. Writes one JSON line per sentence.

Usage: uv run --no-sync python -m bank.qa [AUDIO_DIR [OUT_JSONL]]
"""
import json
import sys
from pathlib import Path

import librosa
import torch
from transformers import Wav2Vec2FeatureExtractor, Wav2Vec2ForCTC

from bank.build import BANK, VOCAB
from spike.recognize import CHECKPOINT


def edit_distance(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, row[0] = row[0], i
        for j, y in enumerate(b, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (x != y))
    return row[-1]


def main(audio_dir=BANK.parent / "audio", out_path=BANK.parent / "qa.jsonl"):
    id_to_token = {i: t for t, i in VOCAB.items()}
    skip = {VOCAB["<pad>"], VOCAB["<s>"], VOCAB["</s>"], VOCAB["<unk>"]}
    extractor = Wav2Vec2FeatureExtractor.from_pretrained(CHECKPOINT)
    model = Wav2Vec2ForCTC.from_pretrained(CHECKPOINT).eval()
    with open(out_path, "w") as out:
        for s in json.loads(BANK.read_text())["sentences"]:
            path = Path(audio_dir) / f"{s['id']}.mp3"
            if not path.exists():
                continue
            audio, _ = librosa.load(path, sr=16000, mono=True)
            with torch.inference_mode():
                ids = model(extractor(audio, sampling_rate=16000, return_tensors="pt").input_values).logits[0].argmax(-1)
            ids = ids.tolist()
            heard = [id_to_token[i] for k, i in enumerate(ids) if i not in skip and (k == 0 or ids[k - 1] != i)]
            expected = [t for w in s["words"] for t in w["tokens"]]
            row = {"id": s["id"], "audio_s": round(len(audio) / 16000, 2),
                   "per": round(edit_distance(expected, heard) / len(expected), 3),
                   "expected": " ".join(expected), "heard": " ".join(heard)}
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(row["id"], row["audio_s"], row["per"], "|", row["expected"], "|", row["heard"], flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
