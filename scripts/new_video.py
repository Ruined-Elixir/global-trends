"""Create a new video project folder: videos/video##_<topic>/

    python scripts/new_video.py                 # asks for the topic
    python scripts/new_video.py "Aging populations"

The number ## is the highest existing videoNN_* folder under videos/ plus one.
Never overwrites or deletes anything. Layout and file formats are described in
PROJECT_TEMPLATE.md.
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VIDEOS = ROOT / "videos"
NUM_RE = re.compile(r"^video(\d+)_", re.IGNORECASE)

DIRS = ["audio/recordings", "data/raw", "data/clean", "narration", "specs", "uploads"]

RESEARCH = """# Research dossier: {topic}

- Working title:
- One-sentence question:
- Hook (first 3 seconds):
- Countries (and why these):
- Indicators (code, unit, price basis):
- Time range:
- Key numbers (with source + year):
- Surprising finding (the "twist"):
- Caveats to mention on screen:
- Sources (URL, access date): see sources.md
- Fact-check status: [ ] all numbers recomputed from raw data
"""

SOURCES = """# Data sources: {topic}

| Source | URL | Accessed | Code | Unit | License | Reliability |
|---|---|---|---|---|---|---|
"""

NARRATION = """# {label} narration: {topic}
# Lines starting with # are ignored. Text before the first [CHART] cue is added to scene 1.
# Every [CHART] cue starts one scene, and the cue count must equal the number of
# [[scene]] blocks in specs/{fmt}.toml. Write numbers as words so the voice reads them well.

[CHART: scene 1]
"""

SPEC = """# {label} spec: {topic}
slug = "{fmt}"

# Voiceover (VoiceStudio). Ids: python scripts/tts_client.py --voices
tts_engine = "voicestudio"
tts_model = "audiocpp-dots"
tts_voice = "65dd7281"
tts_cache_tag = "dots-6s-v1"
# music = "assets/music/Final_Boss.mp3"

[[scene]]
indicator = "gdp_pc_const"   # gdp_pc_const | population | fertility | life_expectancy
countries = ["CHN", "USA"]
title = "Title"
subtitle = "Subtitle"
start = 1960
end = 2024
note = ""
"""

UPLOAD = """# Upload sheet ({fmt}): {topic}

## Basics
- File:
- Format: {label}
- Length:
- Publish date/time:

## Title (max 100 chars; front-load the hook)
-

## Description
Line 1: the hook/finding in one sentence.
Line 2: what the chart shows (metric, unit, years).
Line 3: sources.
Line 4: music credit (if required or wanted).
Line 5: hashtags (2-3).

## Checklist
- [ ] Final render checked (no label overlap, readable on a phone)
- [ ] Music mixed and logged in assets/music/LICENSES.md
- [ ] Numbers on screen match data/clean/ and are logged in sources.md
"""


def slugify(topic, limit=40):
    s = re.sub(r"[^a-z0-9]+", "_", topic.lower()).strip("_")
    return s[:limit].strip("_")


def next_number():
    nums = [int(m.group(1)) for p in VIDEOS.glob("*")
            if p.is_dir() and (m := NUM_RE.match(p.name))]
    return max(nums, default=0) + 1


def write(path, text):
    if path.exists():
        print(f"  [skip] {path.relative_to(ROOT)} exists")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print(f"  [file] {path.relative_to(ROOT)}")


def main():
    ap = argparse.ArgumentParser(description="Create videos/video##_<topic>/")
    ap.add_argument("topic", nargs="?", help="video topic (asked if omitted)")
    a = ap.parse_args()

    if not (ROOT / "scripts").is_dir():
        sys.exit("Run from inside the global-trends repo (scripts/ not found).")
    topic = (a.topic or input("Video topic: ")).strip()
    slug = slugify(topic)
    if not slug:
        sys.exit("Topic is empty after cleaning; use letters or numbers.")

    VIDEOS.mkdir(exist_ok=True)
    n = next_number()
    name = f"video{n:02d}_{slug}"
    base = VIDEOS / name
    if base.exists():
        sys.exit(f"{base.relative_to(ROOT)} already exists.")

    print(f"Creating videos/{name}/")
    for d in DIRS:
        p = base / d
        p.mkdir(parents=True, exist_ok=True)
        (p / ".gitkeep").touch()
        print(f"  [dir]  {p.relative_to(ROOT)}")
    write(base / "research.md", RESEARCH.format(topic=topic))
    write(base / "sources.md", SOURCES.format(topic=topic))
    for fmt, label in (("long", "Long-form"), ("short", "Short")):
        write(base / "narration" / f"{fmt}.md", NARRATION.format(topic=topic, fmt=fmt, label=label))
        write(base / "specs" / f"{fmt}.toml", SPEC.format(topic=topic, fmt=fmt, label=label))
        write(base / "uploads" / f"{fmt}.md", UPLOAD.format(topic=topic, fmt=fmt, label=label))
    print(f"\nDone. Next: python scripts/make_video.py {name} --format short --only 1 --no-voice")


if __name__ == "__main__":
    main()
