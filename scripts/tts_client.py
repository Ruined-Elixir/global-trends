"""Thin client for the local VoiceStudio desktop app (OpenAI-compatible speech API).

Environment:
    VOICESTUDIO_URL     default http://127.0.0.1:3900
    OMNIVOICE_API_KEY   sent as a Bearer token when set (optional for the desktop app)
    TTS_READ_TIMEOUT_S  seconds to wait for one sentence to render (default 3600;
                        CPU rendering is slow, roughly 40-50 s per second of speech)

CLI checks (run from the repo root):
    python scripts/tts_client.py --check
    python scripts/tts_client.py --voices            # short summary
    python scripts/tts_client.py --voices --raw      # full JSON (very long)
    python scripts/tts_client.py --say "Hello" --voice VOICE_ID --model audiocpp-dots
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CACHE = ROOT / ".cache" / "tts"


def base_url():
    return os.environ.get("VOICESTUDIO_URL", "http://127.0.0.1:3900").rstrip("/")


def _headers():
    key = os.environ.get("OMNIVOICE_API_KEY", "")
    return {"Authorization": f"Bearer {key}"} if key else {}


def _timeout():
    return (10, float(os.environ.get("TTS_READ_TIMEOUT_S", "3600")))


def _explain(resp):
    if resp.status_code == 401:
        return ("401: the server wants an API key. Set OMNIVOICE_API_KEY in this "
                "terminal to the key configured in VoiceStudio's API settings.")
    if resp.status_code == 403:
        return "403: request refused (host name, origin or admin gate). " + resp.text[:300]
    return f"HTTP {resp.status_code}: {resp.text[:500]}"


def check():
    """Fail fast with a readable message if the service is not usable."""
    try:
        r = requests.get(base_url() + "/health", timeout=10)
    except requests.RequestException as exc:
        sys.exit(f"VoiceStudio is not reachable at {base_url()} ({exc.__class__.__name__}). "
                 "Start the VoiceStudio app first, or use --tts edge.")
    if r.status_code == 503:
        sys.exit("VoiceStudio is still starting up (/health returned 503). Wait and retry.")
    if not r.ok:
        sys.exit("VoiceStudio /health: " + _explain(r))
    return r.json() if r.headers.get("content-type", "").startswith("application/json") else {}


def list_voices():
    r = requests.get(base_url() + "/v1/audio/voices", headers=_headers(), timeout=30)
    if not r.ok:
        sys.exit("Could not list voices: " + _explain(r))
    return r.json()


def _walk(obj):
    """Yield every dict inside a nested JSON structure."""
    if isinstance(obj, dict):
        yield obj
        for v in obj.values():
            yield from _walk(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _walk(v)


def summarize_voices(data):
    """Return printable lines: saved voices/profiles, then engines and their presets."""
    voices, engines, seen = [], [], set()
    for d in _walk(data):
        if "voice_id" in d or ("id" in d and "name" in d and "preset_voices" not in d
                               and "routing_status" not in d):
            vid = d.get("voice_id") or d.get("id")
            if vid and vid not in seen:
                seen.add(vid)
                voices.append(d)
        elif "preset_voices" in d or "routing_status" in d:
            engines.append(d)
    lines = ["VOICES (use the id as tts_voice):"]
    if voices:
        for v in voices:
            vid = v.get("voice_id") or v.get("id")
            by_name = "name works" if v.get("addressable_by_name") else "use id"
            lines.append(f"  {vid}   name={v.get('name')!r}   ({by_name})")
    else:
        lines.append("  (none listed: save your designed voice as a profile first)")
    lines.append("")
    lines.append("ENGINES (use the engine id as tts_model):")
    for e in engines:
        eid = e.get("id") or e.get("engine_id") or e.get("engine") or e.get("name") or "?"
        presets = e.get("preset_voices") or []
        names = [p if isinstance(p, str) else (p.get("id") or p.get("name") or "?")
                 for p in presets]
        status = "NEEDS SETUP" if e.get("last_error") else "ok"
        lines.append(f"  {eid}: {status}; presets: {', '.join(map(str, names[:10])) or '-'}")
    if not engines:
        lines.append("  (none found in response; run with --raw)")
    return lines


def generate_voice(text, *, model, voice, cache_dir=DEFAULT_CACHE, cache_tag="v1"):
    """Return a cached WAV path for this text/model/voice, generating it if needed.

    The cache key covers tag, model, voice and text, but not the reference clip:
    bump cache_tag (spec: tts_cache_tag) whenever you change the reference audio.
    """
    text = text.strip()
    if not text:
        raise ValueError("Narration text is empty.")
    payload = {"model": model, "voice": voice, "input": text, "response_format": "wav"}
    ident = json.dumps({"tag": cache_tag, "p": payload}, sort_keys=True, ensure_ascii=False)
    digest = hashlib.sha256(ident.encode("utf-8")).hexdigest()[:20]
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    dest = cache_dir / f"vs_{digest}.wav"
    if dest.exists() and dest.stat().st_size > 44:
        return dest

    try:
        r = requests.post(base_url() + "/v1/audio/speech", json=payload,
                          headers=_headers(), timeout=_timeout())
    except requests.RequestException as exc:
        raise RuntimeError(f"VoiceStudio request failed: {exc}") from exc
    if not r.ok:
        raise RuntimeError("VoiceStudio speech error - " + _explain(r))
    audio = r.content
    if len(audio) < 44 or audio[:4] != b"RIFF" or audio[8:12] != b"WAVE":
        raise RuntimeError("VoiceStudio did not return WAV audio "
                           f"(got {r.headers.get('content-type')}, {len(audio)} bytes).")
    tmp = dest.with_suffix(".tmp")
    tmp.write_bytes(audio)
    tmp.replace(dest)
    return dest


def split_sentences(text):
    """Split narration into sentences; skips splits after 'U.S.'-style abbreviations."""
    parts = re.split(r"(?<=[.!?])(?<!\b[A-Z]\.)\s+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def generate_voice_chunked(text, *, model, voice, cache_dir=DEFAULT_CACHE, cache_tag="v1"):
    """Render sentence by sentence (each cached), then join into one WAV.

    CPU rendering is slow, so editing one sentence only re-renders that sentence.
    """
    sentences = split_sentences(text)
    if not sentences:
        raise ValueError("Narration text is empty.")
    total = len(sentences)
    parts = []
    for n, s in enumerate(sentences, 1):
        print(f"  [tts {n}/{total}] {s[:60]}", flush=True)
        parts.append(generate_voice(s, model=model, voice=voice,
                                    cache_dir=cache_dir, cache_tag=cache_tag))
    if len(parts) == 1:
        return parts[0]
    key = hashlib.sha256("|".join(p.name for p in parts).encode("utf-8")).hexdigest()[:20]
    dest = Path(cache_dir) / f"vs_join_{key}.wav"
    if dest.exists() and dest.stat().st_size > 44:
        return dest
    lst = dest.with_suffix(".txt")
    lst.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in parts),
                   encoding="utf-8")
    try:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                        "-i", str(lst), "-c", "copy", str(dest)], check=True)
    finally:
        lst.unlink(missing_ok=True)
    return dest


def main():
    ap = argparse.ArgumentParser(description="VoiceStudio client checks")
    ap.add_argument("--check", action="store_true", help="ping /health")
    ap.add_argument("--voices", action="store_true", help="list voices and engines (summary)")
    ap.add_argument("--raw", action="store_true", help="with --voices: print the full JSON")
    ap.add_argument("--say", help="synthesize this text to output/tts_test.wav")
    ap.add_argument("--voice")
    ap.add_argument("--model", default="tts-1",
                    help="engine id (e.g. audiocpp-dots) or tts-1 for the active engine")
    a = ap.parse_args()
    if a.check or not (a.voices or a.say):
        print("health:", json.dumps(check()))
    if a.voices:
        data = list_voices()
        if a.raw:
            print(json.dumps(data, indent=2, ensure_ascii=False))
        else:
            print("\n".join(summarize_voices(data)))
    if a.say:
        if not a.voice:
            sys.exit("--say needs --voice (see --voices)")
        p = generate_voice_chunked(a.say, model=a.model, voice=a.voice)
        out = ROOT / "output" / "tts_test.wav"
        out.parent.mkdir(exist_ok=True)
        out.write_bytes(p.read_bytes())
        print("saved", out)


if __name__ == "__main__":
    main()
