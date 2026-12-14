# Scorer service. Build from the repo root: docker build -f scorer/Dockerfile -t scorer .
# Trixie ships espeak-ng 1.52, the version the spike's "stella" tokens came from.
FROM --platform=linux/amd64 python:3.14-slim-trixie

RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg espeak-ng \
    && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/astral-sh/uv:0.13.9 /uv /usr/local/bin/uv

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never HF_HOME=/app/hf PATH=/app/.venv/bin:$PATH
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked --no-dev --no-install-project

# Bake the weights in so a cold start never calls Hugging Face. Without DISABLE_SAFETENSORS_CONVERSION,
# transformers also fetches a converted copy of the 1.2 GB checkpoint in a background thread.
COPY spike/ spike/
RUN DISABLE_SAFETENSORS_CONVERSION=1 python -c "\
from huggingface_hub import hf_hub_download; \
from transformers import Wav2Vec2FeatureExtractor, Wav2Vec2ForCTC; \
from spike.recognize import CHECKPOINT; \
hf_hub_download(CHECKPOINT, 'vocab.json'); \
Wav2Vec2FeatureExtractor.from_pretrained(CHECKPOINT); \
Wav2Vec2ForCTC.from_pretrained(CHECKPOINT)"
ENV HF_HUB_OFFLINE=1

COPY scorer/ scorer/
COPY bank/sentences.json bank/sentences.json

EXPOSE 8000
CMD ["uvicorn", "scorer.app:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
