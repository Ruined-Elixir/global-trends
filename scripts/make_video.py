"""Build a video (long or short) from a project folder.

    python scripts/make_video.py video02_fertility --format long
    python scripts/make_video.py video02_fertility --format short --final
    python scripts/make_video.py video02_fertility --format long --only 2 --no-voice
    python scripts/make_video.py video02_fertility --format short --tts voicestudio

Reads  : videos/<project>/specs/<format>.toml
         videos/<project>/narration/<format>.md   (unless the spec sets `script`)
         videos/<project>/audio/recordings/<format>_sceneNN.wav|mp3  (optional, your own voice)
Writes : output/<project>/<format>/<draft|final>/<run_id>/   (a NEW folder every run)

Voice priority per scene: your recording > TTS engine > silence.
TTS engine (spec `tts_engine` or --tts): "edge" (default) or "voicestudio".

VoiceStudio spec keys (all top-level in the .toml):
    tts_engine    = "voicestudio"
    tts_model     = "audiocpp-dots"      # engine id, see: python scripts/tts_client.py --voices
    tts_voice     = "65dd7281"           # voice id
    tts_cache_tag = "dots-6s-v1"         # bump when the reference clip changes
"""
import argparse
import asyncio
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
import tomllib
from datetime import datetime
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import clean_data  # noqa: E402
import fetch_data  # noqa: E402
import render_lib  # noqa: E402
import tts_client  # noqa: E402

TTS_CACHE = ROOT / ".cache" / "tts"
AUDIO_EXT = (".wav", ".mp3", ".m4a", ".flac")
PAD, HOLD = 1, 2  # seconds of chart after the voice ends / frozen final frame


def sh(*cmd):
    subprocess.run([str(c) for c in cmd], check=True, cwd=ROOT)


def duration(path):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)], text=True))


def find_project(arg):
    for cand in (Path(arg), ROOT / "videos" / arg):
        if (cand / "specs").is_dir():
            return cand.resolve()
    names = sorted(p.name for p in (ROOT / "videos").glob("*")
                   if (p / "specs").is_dir() and not p.name.startswith("_"))
    sys.exit(f"Project '{arg}' not found. Available: {', '.join(names) or '(none)'}")


def edge_speech(text, voice):
    try:
        import edge_tts
    except ImportError:
        sys.exit("Voiceover needs: pip install edge-tts   (or use --no-voice)")
    TTS_CACHE.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(f"edge|{voice}|{text}".encode()).hexdigest()[:16]
    mp3 = TTS_CACHE / f"{key}.mp3"
    if not mp3.exists():
        asyncio.run(edge_tts.Communicate(text, voice).save(str(mp3)))
    return mp3


def tts_settings(spec, args):
    engine = args.tts or spec.get("tts_engine", "edge")
    if engine not in ("edge", "voicestudio"):
        sys.exit(f"Unknown tts_engine '{engine}' (use 'edge' or 'voicestudio').")
    if engine == "voicestudio":
        if not spec.get("tts_voice"):
            sys.exit("tts_engine = voicestudio needs `tts_voice` in the spec "
                     "(list ids with: python scripts/tts_client.py --voices).")
        if not spec.get("tts_model"):
            sys.exit("tts_engine = voicestudio needs `tts_model` in the spec, e.g. "
                     "tts_model = \"audiocpp-dots\" (list engines with: "
                     "python scripts/tts_client.py --voices).")
    return engine


def speak(text, spec, engine):
    if engine == "voicestudio":
        return tts_client.generate_voice_chunked(
            text, model=spec["tts_model"], voice=spec["tts_voice"],
            cache_dir=TTS_CACHE, cache_tag=spec.get("tts_cache_tag", "v1"))
    return edge_speech(text, spec.get("voice", "en-US-AndrewNeural"))


def recording(proj, fmt, i):
    for ext in AUDIO_EXT:
        p = proj / "audio" / "recordings" / f"{fmt}_scene{i:02d}{ext}"
        if p.exists():
            return p
    return None


def clean_text(s):
    s = re.sub(r"(?m)^\s*#.*$", "", s)
    return " ".join(s.split())


def scene_texts(spec, scenes, proj, fmt):
    script = proj / spec["script"] if "script" in spec else proj / "narration" / f"{fmt}.md"
    if script.exists():
        raw = script.read_text(encoding="utf-8")
        parts = re.split(r"\[CHART[^\]]*\]", raw)
        head, segs = parts[0], parts[1:]
        if len(segs) != len(scenes):
            sys.exit(f"{script.name} has {len(segs)} [CHART] cues but the spec has "
                     f"{len(scenes)} scenes.")
        segs[0] = head + " " + segs[0]
        return [clean_text(s) for s in segs], script
    return [clean_text(s.get("narration", "")) for s in scenes], None


def write_numbers(proj, scenes, data_csv):
    lines = [f"# {proj.name}: key numbers (auto-generated from data/clean/)\n"]
    for k, sc in enumerate(scenes, 1):
        p = render_lib.series(sc, data_csv)
        ind = render_lib.INDICATORS[sc["indicator"]]
        y0, y1 = int(p.index.min()), int(p.index.max())
        lines += [f"\n## Scene {k}: {sc['title']} ({ind['label']}, {y0}-{y1})\n",
                  "| Country | Start | End | Multiple | Annualized |",
                  "|---|---|---|---|---|"]
        for c in p.columns:
            a, b = p[c].iloc[0], p[c].iloc[-1]
            cagr = (b / a) ** (1 / (y1 - y0)) - 1 if a > 0 else float("nan")
            d = ind["decimals"]
            lines.append(f"| {render_lib.name(c)} | {ind['prefix']}{a:,.{d}f} | "
                         f"{ind['prefix']}{b:,.{d}f} | {b / a:.2f}x | {cagr:.2%} |")
    out = proj / "data" / "clean" / "numbers.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("[numbers]", out.relative_to(ROOT))


def concat(files, out, work, kind):
    lst = work / f"concat_{kind}.txt"
    lst.write_text("".join(f"file '{Path(f).resolve().as_posix()}'\n" for f in files),
                   encoding="utf-8")
    sh("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
       "-i", lst, "-c", "copy", out)


def main():
    ap = argparse.ArgumentParser(description="Build a video from a project folder.")
    ap.add_argument("project", help="folder name under videos/ (e.g. video02_fertility)")
    ap.add_argument("--format", choices=["short", "long"], default="long")
    ap.add_argument("--final", action="store_true", help="full quality")
    ap.add_argument("--only", type=int, help="render just this scene number")
    ap.add_argument("--no-voice", action="store_true")
    ap.add_argument("--tts", choices=["edge", "voicestudio"],
                    help="override the spec's tts_engine")
    ap.add_argument("--no-music", action="store_true")
    ap.add_argument("--music", help="path to mp3 (default: spec or first in assets/music)")
    ap.add_argument("--refresh", action="store_true", help="re-download data")
    a = ap.parse_args()

    proj = find_project(a.project)
    fmt = a.format
    q = "final" if a.final else "draft"
    spec_path = proj / "specs" / f"{fmt}.toml"
    if not spec_path.exists():
        sys.exit(f"Missing spec: {spec_path.relative_to(ROOT)}")
    spec = tomllib.loads(spec_path.read_text(encoding="utf-8"))
    scenes = spec["scene"]
    texts, script_path = scene_texts(spec, scenes, proj, fmt)
    engine = tts_settings(spec, a)
    needs_tts = not a.no_voice and any(
        t and not recording(proj, fmt, i) for i, t in enumerate(texts, 1))
    if needs_tts and engine == "voicestudio":
        tts_client.check()

    raw, clean = proj / "data" / "raw", proj / "data" / "clean"
    data_csv = clean / "world_indicators.csv"
    fetch_data.ensure({s["indicator"] for s in scenes},
                      sorted({c for s in scenes for c in s["countries"]}),
                      raw_dir=raw, sources_path=proj / "sources.md", force=a.refresh)
    clean_data.main(raw_dir=raw, clean_dir=clean, quiet=True)
    write_numbers(proj, scenes, data_csv)

    run_id = datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid4().hex[:4]
    if a.only:
        run_id += f"_scene{a.only:02d}"
    run = ROOT / "output" / proj.name / fmt / q / run_id
    work = run / "work"
    work.mkdir(parents=True)
    shutil.copy(spec_path, run / "spec_used.toml")
    if script_path:
        shutil.copy(script_path, run / "narration_used.md")
    manifest = {"project": proj.name, "format": fmt, "quality": q, "run_id": run_id,
                "only_scene": a.only, "started": datetime.now().isoformat(timespec="seconds"),
                "args": sys.argv[1:], "status": "running", "scenes": [],
                "tts_engine": engine if needs_tts else None,
                "tts_voice": spec.get("tts_voice") if engine == "voicestudio" else spec.get("voice"),
                "tts_model": spec.get("tts_model") if engine == "voicestudio" else None,
                "tts_cache_tag": spec.get("tts_cache_tag", "v1") if engine == "voicestudio" else None}
    mpath = run / "run.json"
    mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"[run] {run.relative_to(ROOT)}")

    try:
        picks = [a.only] if a.only else range(1, len(scenes) + 1)
        clips, wavs, voiced = [], [], False
        for i in picks:
            sc, text = scenes[i - 1], texts[i - 1]
            rec = None if a.no_voice else recording(proj, fmt, i)
            if rec:
                src, kind = rec, "recording"
            elif text and not a.no_voice:
                src, kind = speak(text, spec, engine), f"tts:{engine}"
            else:
                src, kind = None, "silent"
            dur = duration(src) if src else sc.get("seconds", 15)
            voiced = voiced or src is not None
            secs = math.ceil(dur + PAD)
            total = secs + HOLD
            print(f"[scene {i}/{len(scenes)}] {sc['title']} ({total}s, {kind})")
            clip = work / f"scene{i:02d}.mp4"
            render_lib.render(sc, fmt, secs, HOLD, not a.final, clip, data_csv)
            wav = work / f"scene{i:02d}.wav"
            if src:
                sh("ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af", "apad",
                   "-t", total, "-ar", 44100, "-ac", 1, wav)
            else:
                sh("ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                   "anullsrc=r=44100:cl=mono", "-t", total, wav)
            clips.append(clip)
            wavs.append(wav)
            manifest["scenes"].append({"scene": i, "audio": kind, "seconds": total})

        silent = run / "silent.mp4"
        voice_wav = run / "narration.wav"
        final = run / "final.mp4"
        concat(clips, silent, work, "video")
        concat(wavs, voice_wav, work, "audio")

        music = None
        if not a.no_music:
            m = a.music or spec.get("music")
            if m:
                music = ROOT / m
            else:
                found = sorted((ROOT / "assets" / "music").glob("*.mp3"))
                music = found[0] if found else None
        manifest["music"] = str(music.relative_to(ROOT)) if music else None

        if music:
            args = [sys.executable, "scripts/add_audio.py", silent, music, "--out", final]
            if voiced:
                args += ["--voice", voice_wav]
            sh(*args)
        elif voiced:
            sh("ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", voice_wav,
               "-c:v", "copy", "-c:a", "aac", "-shortest", final)
        else:
            shutil.copy(silent, final)
        manifest["status"] = "done"
        (run.parent / "LATEST.txt").write_text(run_id + "\n", encoding="utf-8")
        print("\nDONE ->", final.relative_to(ROOT))
    finally:
        if manifest["status"] != "done":
            manifest["status"] = "failed"
        manifest["finished"] = datetime.now().isoformat(timespec="seconds")
        mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
