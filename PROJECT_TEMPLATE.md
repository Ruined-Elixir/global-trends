# PROJECT_TEMPLATE.md: How to make one video, end to end

Give this single document to an AI agent (or follow it yourself). It describes the
research rules, the exact folder and file formats the pipeline reads, and the order of work.
Replace `NN` with the video number and `<topic>` with the topic slug.

## 0. Agent rules (read first)

1. Never invent a number. Every figure that appears on screen or in narration must come
   from a file in `data/raw/` or `data/clean/` and have a row in `sources.md`.
2. If you cannot download or verify data, write `TODO: needs data` in the file instead of
   guessing, and say so in your final report.
3. Create files only inside `videos/videoNN_<topic>/`. Do not edit anything in `scripts/`
   or `assets/`, and do not overwrite files that already contain content.
4. You cannot record the voice or run the renderer. Stop after the files below are written
   and list the commands the human should run.
5. Report at the end: files created, sources used, numbers recomputed, open TODOs.

## 1. Folder structure

Create the project with `python scripts/new_video.py "<topic>"`. It picks the next number
and builds `videos/videoNN_<topic>/`:

```
videos/videoNN_<topic>/
  research.md            research dossier (section 3)
  sources.md             source log (section 4)
  data/raw/              downloaded files, never edited by hand
  data/clean/            cleaned CSVs; world_indicators.csv and numbers.md are auto-generated
  narration/long.md      long-form script (section 5)
  narration/short.md     Shorts script
  specs/long.toml        chart spec for the long video (section 6)
  specs/short.toml       chart spec for the Short
  uploads/long.md        upload sheet (section 8)
  uploads/short.md
  audio/recordings/      optional own voice: <format>_sceneNN.wav|mp3 (git-ignored)
output/<project>/<format>/<draft|final>/<run_id>/   renders; a new folder every run
assets/music/            licensed music, logged in assets/music/LICENSES.md
assets/voice/            voice reference, README.md and LICENSES.md (reference clip git-ignored)
```

## 2. Series context

- Channel: faceless, data-driven videos on long-run economic and demographic trends,
  1800 to present. China is a recurring case study.
- Long-form: one 8-12 minute video per topic, plus 3-4 Shorts cut from it.
- Every chart shows its source on screen. One message per chart.
- Core questions: who got rich and when, how fast birth rates fell, who converged with the
  leaders, what aging does to growth, and the 1800-present picture (Maddison) versus the
  1960-present picture (World Bank).

## 3. Research (`research.md`)

Fill in this block:

- Working title
- One-sentence question
- Hook (first 3 seconds)
- Countries, and why these
- Indicators (code, unit, price basis)
- Time range
- Key numbers, each with source and year
- Surprising finding (the "twist")
- Caveats to mention on screen
- Sources (see `sources.md`)
- Fact-check status: `[ ] all numbers recomputed from raw data`

Workflow:

1. Write the one-sentence question.
2. Pull the data and look at the raw chart before deciding the story.
3. Find the twist: a crossover, an extreme multiple, or a reversal.
4. Read 2-3 credible secondary sources for context and causes (economic history papers,
   central bank or IMF notes).
5. Log sources, recompute key numbers, draft the narration.
6. Record caveats and put the main one on screen.

## 4. Data and sources (`sources.md`)

Preferred sources, in order:

| Source | Best for | How to get it |
|---|---|---|
| World Bank WDI (api.worldbank.org) | GDP, population, fertility, life expectancy, 1960+ | `scripts/fetch_data.py`, run by `make_video.py` |
| Maddison Project Database (GGDC) | GDP per capita and population before 1960 | download into `data/raw/` |
| Our World in Data | cleaned demographics, cross-checks | CSV from each chart page |
| UN World Population Prospects | population projections | CSV from the UN Population Division |
| National statistics offices | latest national figures, checks | official data tables |

Use primary or official sources first. Blogs and calculators are for ideas only.

Log every series in `sources.md` with one table row:
`| Source | URL | Accessed (YYYY-MM-DD) | Code | Unit | License | Reliability |`

The renderer currently draws World Bank WDI indicators from `data/clean/world_indicators.csv`.
Use other sources (Maddison, OWID, UN) for research and cross-checks unless the scripts are extended.

Methodology rules:

- Use constant prices (for example constant 2015 US$) when showing change over time, and say so on screen.
- Do not mix sources in one line (Maddison before 1960, World Bank after) without a visible note.
- Use a log scale for growth comparisons and say so on screen.
- Distinguish GDP per capita from average personal income.
- Pick PPP or market exchange rates once per chart and label it.
- Pre-1960 and pre-1900 figures are estimates; mention the uncertainty.
- Report growth as multiples (for example 54x) or annualized rates, recomputed from the data.
- Show uncertainty when sources disagree.

## 5. Narration (`narration/long.md`, `narration/short.md`)

Format the pipeline parses:

- Each `[CHART: ...]` cue starts one scene. The text after a cue is that scene's narration.
- The number of cues must equal the number of `[[scene]]` blocks in the matching spec, or the build stops.
- Text before the first cue is added to scene 1 (use it for the hook).
- Lines starting with `#` are ignored.
- Each scene's chart length is set by the length of its narration plus about 1 second, then a 2 second hold on the final frame.

Writing rules:

- Write numbers as words ("two hundred forty-one dollars", "fifty-four times") so the voice reads them correctly.
- Short sentences, one idea each. Every number must exist in `data/clean/numbers.md` or `sources.md`.
- Voice rendering is slow (about 40-50 seconds of compute per second of speech on the current CPU), so keep scripts tight and edit sentences rather than whole scenes. Each sentence is cached separately.
- Shorts: hook in the first sentence, one chart message, a clear question at the end.
- Long-form: hook, context, one scene per chart, caveat scene, conclusion.

Example:

```
# Short narration: Who got rich?
Since 1960, China's income per person grew about fifty-four times.

[CHART: scene 1]
Korea grew thirty-six times. The United States grew three and a half. So who actually got rich?
```

## 6. Chart spec (`specs/long.toml`, `specs/short.toml`)

Top-level keys come first, then one `[[scene]]` block per chart:

```toml
slug = "short"

# Voiceover (VoiceStudio). List ids: python scripts/tts_client.py --voices
tts_engine = "voicestudio"
tts_model = "audiocpp-dots"
tts_voice = "65dd7281"
tts_cache_tag = "dots-6s-v1"      # change when the voice reference clip changes
# music = "assets/music/Final_Boss.mp3"
# script = "narration/short.md"   # default is narration/<format>.md

[[scene]]
indicator = "gdp_pc_const"        # gdp_pc_const | population | fertility | life_expectancy
countries = ["CHN", "KOR", "USA"] # ISO3 codes
title = "Who got rich?"
subtitle = "GDP per capita, 1960-2024"
start = 1960                      # default 1960
end = 2024                        # default 2024
scale = "log"                     # optional; default comes from the indicator
note = "Constant 2015 US$, log scale."
seconds = 15                      # only used when a scene has no voice
```

Available indicators (`scripts/indicators.py`): `gdp_pc_const` (NY.GDP.PCAP.KD, constant 2015 US$, log),
`population` (SP.POP.TOTL, millions), `fertility` (SP.DYN.TFRT.IN, births per woman),
`life_expectancy` (SP.DYN.LE00.IN, years). Country colors and names live in `scripts/style.py`; a
country missing there gets a fallback color and its ISO3 code as its label, so tell the human to add it.
Formats: long is 1920x1080, Short is 1080x1920. The footnote "Source: World Bank WDI (code)" is added automatically.

## 7. Verification checklist (before publishing)

- [ ] Every number on screen traces to `data/clean/` and a row in `sources.md`
- [ ] Units, price basis and years are on screen
- [ ] Rankings and "overtook" claims recomputed from the data
- [ ] Missing years or gaps noted
- [ ] No country dropped or added without a stated reason
- [ ] A second source checked for the key claim
- [ ] Music licensed and logged in `assets/music/LICENSES.md`
- [ ] Voice model license recorded in `assets/voice/LICENSES.md`

## 8. Upload sheets (`uploads/long.md`, `uploads/short.md`)

- Basics: file (`output/<project>/<format>/final/<run_id>/final.mp4`), format, length, publish date/time
- Title: max 100 characters, hook first
- Description, one line each: the finding in one sentence; what the chart shows (metric, unit, years);
  sources; music credit if wanted; 2-3 hashtags
- Checklist: final render checked on a phone, music mixed and logged, numbers match `data/clean/`

## 9. Order of work and commands

Agent:

1. Read this file and `PROJECT.md`; confirm the topic and the one-sentence question.
2. Fill `research.md` and `sources.md` from real data only.
3. Write `narration/long.md` and `narration/short.md`.
4. Write `specs/long.toml` and `specs/short.toml`, with the cue count equal to the scene count.
5. Fill `uploads/long.md` and `uploads/short.md`.
6. Report using the format in section 0, rule 5.

Human:

```
python scripts/new_video.py "<topic>"                                         # create the project
python scripts/make_video.py videoNN_<topic> --format short --only 1 --no-voice   # fast silent test
python scripts/make_video.py videoNN_<topic> --format short --only 1              # one scene with voice
python scripts/make_video.py videoNN_<topic> --format long --final                # full render
```

Then review `output/.../run.json`, check the checklist in section 7, and upload.
