"""Scorer HTTP API, as specified in docs/contracts.md.

Usage: uvicorn scorer.app:app --host 0.0.0.0 --port 8000 --workers 1
"""
import contextlib
import hmac
import io
import json
import os
import threading
from pathlib import Path
from typing import Annotated

import numpy as np
import soundfile
from fastapi import FastAPI, Form, Header, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse

from scorer import pipeline, variants
from spike.thresholds import SEVEN

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
THRESHOLDS = Path(__file__).parent / "thresholds.json"
INFERENCE = threading.Lock()


@contextlib.asynccontextmanager
async def lifespan(app):
    app.state.scorer = pipeline.load()
    # The first decode and inference on a cold Fly machine took over 30 s; pay them before /healthz passes.
    warmup = io.BytesIO()
    soundfile.write(warmup, np.zeros(48000, np.float32), 48000, format="WAV")
    app.state.scorer.score(pipeline.decode(warmup.getvalue()), [["ð", "ə"]])
    app.state.sentences = pipeline.sentences(app.state.scorer.vocab)
    app.state.thresholds = json.loads(THRESHOLDS.read_text())["thresholds"]
    assert list(app.state.thresholds) == SEVEN, app.state.thresholds
    yield


app = FastAPI(lifespan=lifespan)


@app.exception_handler(pipeline.AudioError)
async def audio_error(request, exc):
    return JSONResponse({"detail": str(exc)}, status_code=422)


@app.get("/healthz")
def healthz():
    return {"ok": True}


@app.post("/score")
def score(request: Request, audio: UploadFile, sentence_id: Annotated[str, Form()],
          x_scorer_token: Annotated[str, Header()] = ""):
    """Sync, so FastAPI runs it in its threadpool, off the event loop."""
    token = os.environ.get("SCORER_TOKEN")
    if token and not hmac.compare_digest(x_scorer_token.encode(), token.encode()):
        raise HTTPException(401, "wrong X-Scorer-Token")
    state = request.app.state
    if sentence_id not in state.sentences:
        raise HTTPException(404, f"unknown sentence {sentence_id!r}")
    if audio.size > MAX_UPLOAD_BYTES:
        raise HTTPException(413, f"audio over {MAX_UPLOAD_BYTES} bytes")
    sentence = state.sentences[sentence_id]
    samples = pipeline.decode(audio.file.read())
    with INFERENCE:
        words = state.scorer.score(samples, [w["tokens"] for w in sentence])
    return {"sentence_id": sentence_id, "duration_s": round(len(samples) / pipeline.SAMPLE_RATE, 2),
            "words": [report(i, w["text"], w["tokens"], word, state.thresholds)
                      for i, (w, word) in enumerate(zip(sentence, words, strict=True))]}


def report(index, text, tokens, word, thresholds):
    """One word of the response: its top candidate by score - threshold, and every candidate over threshold.

    Candidates at accepted native variants are dropped before either is chosen."""
    scored = sorted(({"category": c, "score": s, "threshold": thresholds[c]} for i, c, s in word.candidates
                     if not variants.accepted(tokens, i, c)),
                    key=lambda f: f["score"] - f["threshold"], reverse=True)
    flags = [f for f in scored if f["score"] > f["threshold"]]
    top = scored[0] if scored else dict.fromkeys(("category", "score", "threshold"))
    return {"index": index, "text": text, **top, "flagged": bool(flags), "start_s": word.start_s,
            "end_s": word.end_s, "flags": flags}
