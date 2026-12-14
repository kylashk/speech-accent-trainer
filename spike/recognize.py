"""Greedy phone recognition with a wav2vec2 espeak CTC checkpoint. Writes one JSON line per file."""
import json
import sys
import time
from pathlib import Path

import librosa
import torch
from huggingface_hub import hf_hub_download
from transformers import Wav2Vec2FeatureExtractor, Wav2Vec2ForCTC

CHECKPOINT = "facebook/wav2vec2-lv-60-espeak-cv-ft"
AUDIO_SUFFIXES = {".mp3", ".wav", ".m4a", ".flac"}


def main(out_path, *dirs):
    vocab = json.loads(Path(hf_hub_download(CHECKPOINT, "vocab.json")).read_text())
    id_to_token = {i: t for t, i in vocab.items()}
    skip = {vocab["<pad>"], vocab["<s>"], vocab["</s>"], vocab["<unk>"]}
    extractor = Wav2Vec2FeatureExtractor.from_pretrained(CHECKPOINT)
    model = Wav2Vec2ForCTC.from_pretrained(CHECKPOINT).eval()
    torch.set_num_threads(8)
    with open(out_path, "w") as out:
        for d in dirs:
            for path in sorted(p for p in Path(d).rglob("*") if p.suffix in AUDIO_SUFFIXES):
                audio, _ = librosa.load(path, sr=16000, mono=True)
                start = time.perf_counter()
                inputs = extractor(audio, sampling_rate=16000, return_tensors="pt")
                with torch.inference_mode():
                    ids = model(inputs.input_values).logits[0].argmax(-1).tolist()
                tokens = [id_to_token[i] for k, i in enumerate(ids) if i not in skip and (k == 0 or ids[k - 1] != i)]
                row = {"file": str(path), "speaker": path.stem, "group": path.parent.parent.name
                       if path.parent.name == "audio" else path.parent.name,
                       "audio_s": round(len(audio) / 16000, 2), "cpu_s": round(time.perf_counter() - start, 2),
                       "tokens": tokens}
                out.write(json.dumps(row, ensure_ascii=False) + "\n")
                print(row["speaker"], row["audio_s"], row["cpu_s"], " ".join(tokens), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
