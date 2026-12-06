# Global Economic & Demographic Trends

Faceless, data-driven YouTube channel on worldwide long-run economic and demographic trends (1800 to present). Each topic gets one 8-12 minute long-form video (1920x1080) plus 3-4 Shorts (1080x1920). China is a recurring case study.

- How to make one video (agent + human workflow): [PROJECT_TEMPLATE.md](PROJECT_TEMPLATE.md)
- This file: what the project is, repo layout, setup, commands, reference, troubleshooting.

## 1. Goal and scope

- Finance/macro niches have higher RPMs than general history.
- Shorts pay very little (~$0.03-$0.20 per 1,000 views), so they drive viewers to long-form.
- Charts and code make production cheap and repeatable.
- Core questions: who got rich and when; how fast birth rates fell; who converged with the leaders; what aging does to growth; the 1800-present picture (Maddison) vs the 1960-present picture (World Bank).

## 2. Tech stack

Python 3.11+ (uses built-in `tomllib`), pandas, numpy, scipy, requests, matplotlib, FFmpeg + ffprobe, Git/GitHub. Voiceover: edge-tts (default) or VoiceStudio (local TTS), or your own recordings. Final assembly/subtitles: DaVinci Resolve or Kdenlive. Planned: bar-chart-race, Manim CE.

## 3. Repository layout

```
global-trends/
  README.md                 this file
  PROJECT_TEMPLATE.md       how to make one video (give this to the AI agent)
  scripts/
    menu.py                 interactive menu (make / create / delete video project)
    new_video.py            create videos/videoNN_<topic>/
    make_video.py           MAIN ENTRY POINT: project -> finished video
    fetch_data.py           World Bank download (cached per country), logs sources
    clean_data.py           raw JSON -> data/clean/world_indicators.csv
    indicators.py           indicator registry (codes, labels, scale)
    render_lib.py           animated line-chart renderer
    style.py                country colors and names
    add_audio.py            music + voice mixing (ffmpeg)
    tts_client.py           VoiceStudio client (--voices lists engines/ids)
    charts/                 legacy per-video chart scripts
  videos/videoNN_<topic>/   ALL per-video work (git-ignored)
    research.md  sources.md
    data/raw/               worldbank_<indicator>.json (never edited by hand)
    data/clean/             world_indicators.csv, numbers.md (both auto-generated)
    narration/long.md  narration/short.md
    specs/long.toml    specs/short.toml
    uploads/long.md    uploads/short.md
    audio/recordings/       optional own voice: <format>_sceneNN.wav|mp3|m4a|flac
  output/<project>/<format>/<draft|final>/<run_id>/   renders (git-ignored)
  output/<project>/<format>/LATEST.txt                id of the newest successful run
  assets/music/             licensed mp3 + LICENSES.md
  assets/voice/             README.md, LICENSES.md (reference clip git-ignored)
  .cache/tts/               cached voice clips (safe to delete)
  data/                     legacy shared folder, used only by running fetch_data.py directly
  archive/                  old China-history material
```

A folder under `videos/` counts as a project only if it has a `specs/` folder; names starting with `_` are ignored.

## 4. Setup (one time)

Requirements: Python 3.11+, FFmpeg and ffprobe on PATH (`ffmpeg -version`), internet (World Bank API, and edge-tts if used).

```bash
pip install edge-tts scipy pandas matplotlib requests numpy
```

- Put at least one licensed mp3 in `assets/music/` and log it in `assets/music/LICENSES.md`. Music is optional (`--no-music`).
- VoiceStudio is optional: it must be running locally; list engines and voice ids with `python scripts/tts_client.py --voices`. Record the voice license in `assets/voice/LICENSES.md`.

## 5. Quick start

Easiest: run the menu.

```bash
python scripts/menu.py
```

- **Make video from project:** pick a project, then format (short/long), quality (draft/final), voice (with/no voice), scenes (all/one). It runs `make_video.py` and tells you the output folder.
- **Create new video project:** runs `scripts/new_video.py`.
- **Delete video project:** two confirmations (y, then type the exact folder name). It permanently deletes `videos/<project>/` (no Recycle Bin) but does NOT delete `output/<project>/` renders.

Or use the commands directly:

```bash
python scripts/new_video.py "<topic>"
python scripts/make_video.py videoNN_<topic> --format short --only 1 --no-voice   # fast silent test
python scripts/make_video.py videoNN_<topic> --format short --only 1              # one scene with voice
python scripts/make_video.py videoNN_<topic> --format long --final                # full render
python scripts/make_video.py videoNN_<topic> --format short --final
```

## 6. Fetching data

Only World Bank WDI indicators (years 1960-2024, fixed in `fetch_data.py`) can be rendered today. You normally do not run the fetch yourself: `make_video.py` does it.

What a `make_video.py` run does:

1. Reads `specs/<format>.toml` and splits `narration/<format>.md` into one text per scene.
2. Fetches the indicators and countries used by the spec (`fetch_data.ensure`). Raw JSON goes to `videos/<project>/data/raw/worldbank_<indicator>.json`. Only countries not already cached are downloaded.
3. Logs each download as a row in `videos/<project>/sources.md` (World Bank, CC BY 4.0, reliability high).
4. Rebuilds `data/clean/world_indicators.csv` and writes `data/clean/numbers.md` (start, end, multiple, annualized growth per country, recomputed from the data).
5. For each scene: voice (your recording, else TTS, else silence), chart length = voice length + 1 s, plus a 2 s frozen final frame, then renders the clip.
6. Concatenates clips and voice, mixes in music, writes `final.mp4`.

Notes:
- `--refresh` re-downloads everything for the spec's countries. Each download appends a new row to `sources.md`, so refreshed series appear more than once; tidy the log by hand.
- A chart uses only the years where ALL its countries have values.
- Running `python scripts/fetch_data.py` directly is legacy: it fetches 8 default countries (CHN, USA, JPN, IND, DEU, CAN, KOR, GBR) into the shared root `data/` folder, not into a video project.
- Maddison, OWID and UN WPP are downloaded manually into the project's `data/raw/` and logged in `sources.md`. They are for research and cross-checks until fetchers exist.
- Fetch errors: an unknown ISO3 code or no data raises an error; check the codes.

## 7. Reference

### Indicators (`scripts/indicators.py`)

| Key | World Bank code | Unit shown | Default scale |
|---|---|---|---|
| `gdp_pc_const` | NY.GDP.PCAP.KD | Constant 2015 US$ | log |
| `population` | SP.POP.TOTL | Millions | linear |
| `fertility` | SP.DYN.TFRT.IN | Births per woman | linear |
| `life_expectancy` | SP.DYN.LE00.IN | Years | linear |

### Spec top-level keys

| Key | Meaning |
|---|---|
| `slug` | Output name prefix. |
| `script` | Narration path inside the project. Default `narration/<format>.md`. |
| `tts_engine` | `edge` (default) or `voicestudio`. Override with `--tts`. |
| `voice` | edge-tts voice. Default `en-US-AndrewNeural`. |
| `tts_model`, `tts_voice` | Required for voicestudio (ids from `tts_client.py --voices`). |
| `tts_cache_tag` | Voice cache key; change it when the reference clip changes. |
| `music` | mp3 path from repo root. Default: first mp3 in `assets/music/`. |

### Scene keys (`[[scene]]`, one per chart)

| Key | Required | Meaning |
|---|---|---|
| `indicator` | yes | One of the indicators above. |
| `countries` | yes | ISO3 codes, e.g. `["CHN", "USA"]`. |
| `title` | yes | Large chart title. |
| `subtitle` | no | Second line. Defaults to the year range. |
| `start`, `end` | no | Year range. Defaults 1960 to 2024. |
| `scale` | no | `"log"` or `"linear"`. Overrides the indicator default. |
| `note` | no | Footer text (price basis, caveat). |
| `narration` | no | Inline narration, used only when there is no narration file. |
| `seconds` | no | Length of a scene with no voice. Default 15. |

The footer "Source: World Bank WDI (code)" is added automatically. Colors and names come from `scripts/style.py`; unknown countries get a fallback color and show the ISO3 code, so add them to `COLORS` and `NAMES`.

### make_video.py options

```bash
python scripts/make_video.py PROJECT [options]
```

| Option | Effect |
|---|---|
| `--format long` / `short` | 1920x1080 (default long) or 1080x1920. |
| `--final` | Full quality (30 fps, 100 dpi). Default is draft (15 fps, 50 dpi). |
| `--only N` | Render only scene N. |
| `--no-voice` | Skip voice entirely, including your own recordings. Scenes last `seconds`. |
| `--tts edge\|voicestudio` | Override the spec's `tts_engine`. |
| `--no-music` | Skip the music mix. |
| `--music PATH` | Use a specific mp3. |
| `--refresh` | Re-download data. |

Voice priority per scene: your recording > TTS > silence. Recordings are `audio/recordings/<format>_scene01.wav` (also .mp3, .m4a, .flac).

### Outputs

Every run creates a NEW folder `output/<project>/<format>/<draft|final>/<run_id>/` containing:

| File | Meaning |
|---|---|
| `final.mp4` | The file to upload (video + voice + music). |
| `silent.mp4`, `narration.wav` | Video-only and voice-only tracks. |
| `run.json` | Run manifest: args, status (running/done/failed), per-scene audio type, TTS settings, music. |
| `spec_used.toml`, `narration_used.md` | Copies of the inputs used for this run. |
| `work/` | Scene clips. Safe to delete. |

`output/<project>/<format>/LATEST.txt` holds the id of the newest successful run. Old runs are never overwritten, so clean up `output/` occasionally.

## 8. Troubleshooting

| Symptom | Fix |
|---|---|
| `ffmpeg`/`ffprobe` not found | Install FFmpeg and add it to PATH. |
| `Voiceover needs: pip install edge-tts` | Install it, or use `--no-voice`. |
| `tts_engine = voicestudio needs tts_voice / tts_model` | Add both to the spec; list ids with `python scripts/tts_client.py --voices`. |
| VoiceStudio check fails | Start the VoiceStudio server, then rerun. |
| `Script has X [CHART] cues but the spec has Y scenes` | Make the counts match. |
| `Project 'X' not found. Available: ...` | Use the folder name under `videos/`; it must contain `specs/`. |
| `Missing spec: videos/.../specs/<format>.toml` | Create the spec for that format. |
| `No data returned for ...` / no data for a country | Check ISO3 codes. Try `--refresh`. |
| Not enough overlapping years | Narrow `start`/`end` or drop a country with gaps. |
| Stale data | Run with `--refresh`. |
| Labels overlap | Use 3 to 5 countries per chart. |
| Voice sounds wrong | Change `voice` (edge) or `tts_voice` (VoiceStudio). |
| Changed reference clip but old voice plays | Change `tts_cache_tag`. |
| Voice rendering slow | Expect ~40-50 s compute per second of speech on the current CPU. Each sentence is cached in `.cache/tts/`; edit sentences, not whole scenes. |
| Menu step failed (exit N) | Read the error printed above it; the menu keeps running. |

## 9. Extending

- New indicator: add an entry to `scripts/indicators.py` (code, label, prefix, div, decimals, scale).
- New country style: `scripts/style.py`.
- New chart type: add a renderer in `scripts/render_lib.py`, add `type = "..."` to the scene, and dispatch it in `make_video.py`.
- New data source: add a fetcher next to `fetch_data.py`, log it in `sources.md`, keep source notes on screen.

Current limits: World Bank line charts only, 1960-2024 (the date range is hard-coded in `fetch_data.py`); no Maddison in the renderer; no bar-chart race or Manim scenes; no auto captions; edge-tts needs internet.

## 10. Backlog

1. Which countries got rich, and when? (GDP per capita since 1800)
2. Falling birth rates: Japan, Korea, China, Italy
3. Why some countries grew fast after 1960
4. Aging populations and what they mean for growth
5. China's long stagnation vs Europe's rise (Tang to 1970)
6. Song vs Ming income gap

## 11. Monetization notes

- Needs YouTube Partner Program eligibility.
- Shorts: creators keep 45% of their pool allocation; long-form: 55% of ad revenue.
- Possible extras: sponsorships, Patreon, selling datasets/notes.
- Treat all earnings estimates as rough planning ranges.

## 12. Milestones

- [ ] Rename repo to `global-trends`, create branch, archive old material
- [ ] Maddison fetcher
- [ ] Bar-chart race and Manim templates
- [ ] Video 1: script, charts, voiceover, edit
- [ ] Publish video 1 + Shorts
- [ ] Review analytics and adjust backlog

## 13. Risks

- Competitive niche; historical data is uncertain; Shorts alone will not generate meaningful income.
- `videos/` is git-ignored, so research, sources, narration, specs and upload sheets are NOT backed up by Git. Back them up separately.
- The menu's delete option is permanent for `videos/<project>/`.
