import argparse
import asyncio
import hashlib
import math
import re
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import clean_data  # noqa: E402
import fetch_data  # noqa: E402
import render_lib  # noqa: E402

OUT = ROOT / "output"
WORK = OUT / "work"
PAD, HOLD = 1, 2  # seconds of chart after the voice ends / frozen final frame


def sh(*cmd):
    subprocess.run([str(c) for c in cmd], check=True, cwd=ROOT)


def duration(path):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)], text=True))


def tts(text, voice):
    try:
        import edge_tts
    except ImportError:
        sys.exit("Voiceover needs: pip install edge-tts   (or use --no-voice)")
    (WORK / "voice").mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(f"{voice}|{text}".encode()).hexdigest()[:12]
    mp3 = WORK / "voice" / f"{key}.mp3"
    if not mp3.exists():
        asyncio.run(edge_tts.Communicate(text, voice).save(str(mp3)))
    return mp3


def clean_text(s):
    s = re.sub(r"(?m)^\s*#.*$", "", s)
    return " ".join(s.split())


def scene_texts(spec, scenes):
    if "script" in spec:
        raw = (ROOT / spec["script"]).read_text(encoding="utf-8")
        parts = re.split(r"\[CHART[^\]]*\]", raw)
        head, segs = parts[0], parts[1:]
        if len(segs) != len(scenes):
            sys.exit(f"Script has {len(segs)} [CHART] cues but spec has "
                     f"{len(scenes)} scenes.")
        segs[0] = head + " " + segs[0]
        texts = [clean_text(s) for s in segs]
    else:
        texts = [clean_text(s.get("narration", "")) for s in scenes]
    return texts


def write_numbers(slug, scenes):
    lines = [f"# {slug}: key numbers (auto-generated from data/clean/)\n"]
    for k, sc in enumerate(scenes, 1):
        p = render_lib.series(sc)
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
    out = ROOT / "data" / "research" / f"{slug}_numbers.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("[numbers]", out)


def concat(files, out, kind):
    lst = WORK / f"concat_{kind}.txt"
    lst.write_text("".join(f"file '{Path(f).resolve().as_posix()}'\n" for f in files),
                   encoding="utf-8")
    sh("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
       "-i", lst, "-c", "copy", out)


def main():
    ap = argparse.ArgumentParser(description="Build a video from a spec.")
    ap.add_argument("spec")
    ap.add_argument("--format", choices=["short", "long"], default="long")
    ap.add_argument("--final", action="store_true", help="full quality")
    ap.add_argument("--only", type=int, help="render just this scene number")
    ap.add_argument("--no-voice", action="store_true")
    ap.add_argument("--no-music", action="store_true")
    ap.add_argument("--music", help="path to mp3 (default: spec or first in assets/music)")
    ap.add_argument("--refresh", action="store_true", help="re-download data")
    a = ap.parse_args()

    spec = tomllib.loads((ROOT / a.spec).read_text(encoding="utf-8"))
    slug = spec.get("slug", Path(a.spec).stem)
    scenes = spec["scene"]
    texts = scene_texts(spec, scenes)
    q = "final" if a.final else "draft"
    WORK.mkdir(parents=True, exist_ok=True)

    fetch_data.ensure({s["indicator"] for s in scenes},
                      sorted({c for s in scenes for c in s["countries"]}),
                      force=a.refresh)
    clean_data.main(quiet=True)
    write_numbers(slug, scenes)

    picks = [a.only] if a.only else range(1, len(scenes) + 1)
    voice = spec.get("voice", "en-US-AndrewNeural")
    has_voice = not a.no_voice and any(texts[i - 1] for i in picks)
    clips, wavs = [], []
    for i in picks:
        sc, text = scenes[i - 1], texts[i - 1]
        if text and not a.no_voice:
            mp3 = tts(text, voice)
            dur = duration(mp3)
        else:
            mp3, dur = None, sc.get("seconds", 15)
        secs = math.ceil(dur + PAD)
        total = secs + HOLD
        print(f"[scene {i}/{len(scenes)}] {sc['title']} ({total}s)")
        clip = WORK / f"{slug}_s{i:02d}_{a.format}_{q}.mp4"
        render_lib.render(sc, a.format, secs, HOLD, not a.final, clip)
        wav = WORK / f"{slug}_s{i:02d}.wav"
        if mp3:
            sh("ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-af", "apad",
               "-t", total, "-ar", 44100, "-ac", 1, wav)
        else:
            sh("ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
               "anullsrc=r=44100:cl=mono", "-t", total, wav)
        clips.append(clip)
        wavs.append(wav)

    silent = OUT / f"{slug}_{a.format}_{q}.mp4"
    concat(clips, silent, "video")
    voice_wav = WORK / f"{slug}_voice.wav"
    concat(wavs, voice_wav, "audio")

    music = None
    if not a.no_music:
        m = a.music or spec.get("music")
        if m:
            music = ROOT / m
        else:
            found = sorted((ROOT / "assets" / "music").glob("*.mp3"))
            music = found[0] if found else None

    if music:
        args = [sys.executable, "scripts/add_audio.py", silent, music]
        if has_voice:
            args += ["--voice", voice_wav]
        sh(*args)
        final = silent.with_name(silent.stem + "_music.mp4")
    elif has_voice:
        final = silent.with_name(silent.stem + "_voice.mp4")
        sh("ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", voice_wav,
           "-c:v", "copy", "-c:a", "aac", "-shortest", final)
    else:
        final = silent
    print("\nDONE ->", final)


if __name__ == "__main__":
    main()