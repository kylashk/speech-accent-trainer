# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = [
#   "kokoro==0.9.4",
#   "soundfile",
#   "en-core-web-sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl",
# ]
# ///
"""Renders bank sentences with Kokoro-82M (Apache-2.0) to <out>/<id>.mp3: 24 kHz mono, 64 kbps.

Usage: uv run --python 3.12 bank/render_tts.py [VOICE [OUT_DIR [ID ...]]]
Defaults: the voice in sentences.json, bank/audio, every sentence.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from kokoro import KPipeline

BANK = Path(__file__).parent


def main(voice=None, out=None, *ids):
    bank = json.loads((BANK / "sentences.json").read_text())
    voice = voice or bank["voice"].split()[-1]
    out = Path(out or BANK / "audio")
    out.mkdir(parents=True, exist_ok=True)
    pipeline = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
    for s in bank["sentences"]:
        if ids and s["id"] not in ids:
            continue
        torch.manual_seed(0)  # Kokoro's vocoder draws random phase and noise; seed for stable clips.
        audio = np.concatenate([a.numpy() for _, _, a in pipeline(s["text"], voice=voice)])
        with tempfile.NamedTemporaryFile(suffix=".wav") as wav:
            sf.write(wav.name, audio, 24000)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav.name, "-ac", "1", "-ar", "24000",
                            "-b:a", "64k", out / f"{s['id']}.mp3"], check=True)
        print(s["id"], round(len(audio) / 24000, 2), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
