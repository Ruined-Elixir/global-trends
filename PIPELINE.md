# PIPELINE.md: Video Pipeline Guide

Turn a **spec** (what to chart) and a **script** (what to say) into a finished
video: data download, charts, voiceover, music and final render.

```
specs/videoNN.toml + scripts_narration/videoNN.md
        |
        v
python scripts/make_video.py specs/videoNN.toml --format long --final
        |
        v
output/videoNN_long_final_music.mp4
```

## 1. Setup (one time)

Requirements:
- Python 3.11+ (uses built-in `tomllib`)
- FFmpeg and ffprobe on PATH (`ffmpeg -version` must work)
- Internet (World Bank API; edge-tts voiceover)

```bash
pip install edge-tts scipy pandas matplotlib requests numpy
```

Put at least one licensed track in `assets/music/` (mp3) and log it in
`assets/music/LICENSES.md`. Music is optional (`--no-music`).

## 2. Repository layout

```
global-trends/
  specs/                  one .toml per video (what to chart)
  scripts_narration/      one .md per video (what to say)
  scripts/
    make_video.py         MAIN ENTRY POINT
    menu.py               interactive menu wrapper
    indicators.py         indicator registry (codes, labels, scale)
    fetch_data.py         World Bank download, cached, logs SOURCES.md
    clean_data.py         raw JSON -> data/clean/world_indicators.csv
    render_lib.py         generic animated line-chart renderer
    style.py              colors, names, sizes
    add_audio.py          music + voice mixing (ffmpeg)
    charts/               legacy per-video chart scripts
  data/raw/               untouched API responses
  data/clean/             tidy CSV
  data/SOURCES.md         auto-appended source log
  data/research/          videoNN_numbers.md (auto-generated)
  assets/music/           mp3 + LICENSES.md
  output/                 final videos (git-ignored)
  output/work/            per-scene clips, voice cache (safe to delete)
  uploads/                per-video upload sheets (see UPLOAD.md)
```

## 3. Quick start

```bash
# 1. Create the spec and the script (sections 4 and 5)
# 2. Silent test: no voice, fast draft
python scripts/make_video.py specs/video02.toml --format long --no-voice
# 3. Full draft with voice
python scripts/make_video.py specs/video02.toml --format long
# 4. Final renders
python scripts/make_video.py specs/video02.toml --format long  --final
python scripts/make_video.py specs/video02.toml --format short --final
```

Or run `python scripts/menu.py` and pick "Make video from spec".

## 4. Spec file (`specs/videoNN.toml`)

### Top-level keys

| Key | Required | Meaning |
|---|---|---|
| `slug` | no | Output name prefix. Defaults to the spec filename. |
| `script` | no | Path to the narration `.md` (section 5). |
| `voice` | no | edge-tts voice. Default `en-US-AndrewNeural`. |
| `music` | no | mp3 path. Default: first mp3 in `assets/music/`. |

### Scene keys (`[[scene]]`, one per chart)

| Key | Required | Meaning |
|---|---|---|
| `indicator` | yes | One of the indicators in section 6. |
| `countries` | yes | ISO3 codes, e.g. `["CHN", "USA"]`. |
| `title` | yes | Large chart title. |
| `start`, `end` | no | Year range. Defaults 1960 to 2024. |
| `subtitle` | no | Second title line. Defaults to the year range. |
| `note` | no | Extra footer text (price basis, caveat). |
| `scale` | no | `"log"` or `"linear"`. Overrides the indicator default. |
| `narration` | no | Inline narration, used only when no `script` is set. |
| `seconds` | no | Length when a scene has no voice. Default 15. |

### Example

```toml
slug   = "video02"
voice  = "en-US-AndrewNeural"
script = "scripts_narration/video02.md"
# music = "assets/music/track.mp3"

[[scene]]
indicator = "gdp_pc_const"
countries = ["CHN", "KOR", "JPN", "USA", "CAN"]
start     = 1960
end       = 2024
title     = "Who got rich?"
subtitle  = "GDP per capita since 1960"
note      = "Constant 2015 US$, log scale."

[[scene]]
indicator = "fertility"
countries = ["JPN", "KOR", "CHN", "USA"]
start     = 1960
end       = 2023
title     = "Falling birth rates"
subtitle  = "Births per woman"
```

Rules:
- Every country must have data for the indicator. The chart uses only the
  years where all listed countries have values (the run reports the range).
- Colors and display names come from `scripts/style.py`. Unknown codes get a
  fallback color and show the ISO3 code. Add new countries to `COLORS` and
  `NAMES` to keep colors consistent across videos.

## 5. Narration script (`scripts_narration/videoNN.md`)

Plain text. A `[CHART]` cue starts the next scene.

```
# Notes (lines starting with # are ignored)
Hook sentence here.
[CHART: scene 1]
Narration for the first chart.
[CHART: scene 2]
Narration for the second chart.
```

- The number of `[CHART]` cues must equal the number of `[[scene]]` blocks,
  or the run stops with an error.
- Text before the first cue (the hook) is read at the start of scene 1.
- Text inside the cue brackets is never spoken.
- Write numbers from `data/research/videoNN_numbers.md`, not from articles.
- With no `script` key, each scene's own `narration` string is used.

## 6. Indicators

| Key | World Bank code | Unit shown | Default scale |
|---|---|---|---|
| `gdp_pc_const` | NY.GDP.PCAP.KD | Constant 2015 US$ | log |
| `population` | SP.POP.TOTL | Millions | linear |
| `fertility` | SP.DYN.TFRT.IN | Births per woman | linear |
| `life_expectancy` | SP.DYN.LE00.IN | Years | linear |

To add one, add an entry to `scripts/indicators.py` (code, label, prefix, div,
decimals, scale). Nothing else changes.

## 7. Command reference

```bash
python scripts/make_video.py SPEC [options]
```

| Option | Effect |
|---|---|
| `--format long` or `short` | 1920x1080 (long, default) or 1080x1920 (Short). |
| `--final` | Full quality (30 fps, 100 dpi). Default is draft (15 fps, 50 dpi). |
| `--only N` | Render only scene N. |
| `--no-voice` | Skip TTS. Scenes last `seconds` (default 15). |
| `--no-music` | Skip the music mix. |
| `--music PATH` | Use a specific mp3. |
| `--refresh` | Re-download data even if cached. |

Individual steps:

```bash
python scripts/fetch_data.py     # default countries, all indicators
python scripts/clean_data.py     # rebuild data/clean/world_indicators.csv
python scripts/menu.py           # interactive menu
```

## 8. What each run does

1. Reads the spec and splits the script into one text per scene.
2. Downloads only the missing indicator/country data and logs it in
   `data/SOURCES.md`.
3. Rebuilds `data/clean/world_indicators.csv`.
4. Writes `data/research/videoNN_numbers.md`: start, end, multiple and
   annualized growth per country, recomputed from the data.
5. For each scene: generates the voiceover (cached by text and voice),
   sets the chart length to voice length + 1 s, adds a 2 s final hold, and
   renders the clip.
6. Concatenates clips and voice track, then mixes in the music.

## 9. Outputs

| File | Meaning |
|---|---|
| `output/videoNN_<fmt>_<quality>.mp4` | Video without music (quality = draft or final). |
| `output/videoNN_<fmt>_<quality>_music.mp4` | Final file for upload. |
| `output/videoNN_<fmt>_<quality>_voice.mp4` | Voice only (no music found). |
| `output/work/` | Scene clips, voice cache. Delete anytime. |
| `data/research/videoNN_numbers.md` | Numbers to use in narration. |

## 10. Per-video workflow

1. Copy the research template into `data/research/videoNN.md`. Pick the question.
2. Write the spec. Run once with `--no-voice` and read `videoNN_numbers.md`.
3. Write the narration from those numbers. Add `[CHART]` cues.
4. Run a draft with voice and check pacing and label overlap on a phone.
5. Run the fact-check (AGENT_BRIEF.md, prompt P4) on the numbers file and the script.
6. Render `--final` for long and short. Copy `UPLOAD.md` into `uploads/videoNN.md`.
7. Tick the verification checklist in RESEARCH.md before publishing.

## 11. Troubleshooting

| Symptom | Fix |
|---|---|
| `ffmpeg`/`ffprobe` not found | Install FFmpeg and add it to PATH. |
| `Voiceover needs: pip install edge-tts` | Install it, or use `--no-voice`. |
| `Script has X [CHART] cues but spec has Y scenes` | Make the counts match. |
| `No data for [...]` | Check ISO3 codes. Try `--refresh`. |
| `Not enough overlapping years` | Narrow `start`/`end` or drop a country with gaps. |
| Chart range shorter than expected | One country lacks early/late data. Remove it or add a note. |
| Stale data | Run with `--refresh`. |
| Labels overlap | Fewer countries per chart (3 to 5), or use `--format long`. |
| Voice sounds wrong | Change `voice` in the spec to another edge-tts voice. |

## 12. Current limits

- World Bank data and line charts only (1960 onward).
- No Maddison (pre-1960) data yet. When added, a scene must show a visible
  note wherever sources change (see RESEARCH.md methodology rules).
- No bar-chart race or Manim scenes yet.
- Captions/subtitles are not generated.
- Voiceover needs internet (edge-tts).

## 13. Extending

- **New indicator:** edit `scripts/indicators.py`.
- **New country style:** add to `COLORS` and `NAMES` in `scripts/style.py`.
- **New chart type:** add a renderer in `scripts/render_lib.py`, then add a
  `type = "..."` key to the scene and dispatch on it in `make_video.py`.
- **New data source:** add a fetcher next to `fetch_data.py`, log it in
  `data/SOURCES.md`, and keep source notes on screen.
