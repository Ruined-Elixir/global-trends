# PROJECT_TEMPLATE.md: How to make one video, end to end

Give this single document to an AI agent (or follow it yourself). Project overview, repo layout, setup, menu and commands are in `README.md`. Replace `NN` with the video number and `<topic>` with the topic slug.

## 0. Agent rules (read first)

1. Never invent a number. Every figure on screen or in narration must come from a file in `data/raw/` or `data/clean/` and have a row in `sources.md`.
2. If you cannot download or verify data, write `TODO: needs data` instead of guessing, and say so in your final report. Mark unverified facts `TO VERIFY`.
3. Create files only inside `videos/videoNN_<topic>/`. Do not edit anything in `scripts/` or `assets/`, and do not overwrite files that already contain content.
4. You cannot record the voice, run the renderer, or upload to YouTube. Stop after the files below are written and list the commands the human should run.
5. Return complete files, not fragments. State assumptions.
6. Final report: files created, sources used, numbers recomputed, open TODOs.

## 1. Folder structure

The human creates the project with `python scripts/menu.py` -> "Create new video project" (or `python scripts/new_video.py "<topic>"`). It builds:

```
videos/videoNN_<topic>/
  research.md         research dossier (section 3)
  sources.md          source log (section 4)
  data/raw/           downloaded files, never edited by hand
  data/clean/         world_indicators.csv and numbers.md are auto-generated
  narration/long.md   long-form script (section 5)
  narration/short.md  Shorts script
  specs/long.toml     chart spec, long video (section 6)
  specs/short.toml    chart spec, Short
  uploads/long.md     upload sheet (section 8)
  uploads/short.md
  audio/recordings/   optional own voice: <format>_sceneNN.wav|mp3 (git-ignored)
```

Renders go to `output/<project>/<format>/<draft|final>/<run_id>/` (a new folder every run; the upload file is `final.mp4`). Music lives in `assets/music/`, logged in `assets/music/LICENSES.md`.

## 2. Series context

- Channel: faceless, data-driven videos on long-run economic and demographic trends, 1800 to present. China is a recurring case study.
- Long-form: one 8-12 minute video per topic, plus 3-4 Shorts (25-45 s) cut from it. Shorts drive viewers to the long-form video.
- Every chart shows its source on screen. One message per chart. Consistent country colors. Readable on a phone, no label overlap.
- Backlog is in `README.md`.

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
- Secondary sources for causes (URL, access date)
- Fact-check status: `[ ] all numbers recomputed from raw data`

Workflow:

1. Write the one-sentence question.
2. Pull the data and look at the raw chart before deciding the story.
3. Find the twist: a crossover, an extreme multiple, or a reversal.
4. Read 2-3 credible secondary sources for context and causes (economic history papers, central bank or IMF notes).
5. Log sources, recompute key numbers, draft the narration.
6. Record caveats and put the main one on screen.

Example (Video 1, "Who got rich?"): World Bank NY.GDP.PCAP.KD, 1960-2024. China 241 -> 13,119 (~54x); Korea 1,038 -> 37,048 (~36x); Japan 6,481 -> 37,977 (~6x); USA 18,992 -> 66,857 (~3.5x); Canada 15,432 -> 45,061 (~2.9x). Twist: countries that started poor grew the most in multiples but have not necessarily overtaken the leaders in level. Caveat: constant 2015 US$, log scale.

## 4. Data and sources (`sources.md`)

Preferred sources, in order:

| Source | Best for | How to get it |
|---|---|---|
| World Bank WDI (api.worldbank.org) | GDP, population, fertility, life expectancy, 1960-2024 | Automatic: `make_video.py` runs `fetch_data.py` |
| Maddison Project Database (GGDC, Groningen) | GDP per capita and population before 1960 (1800+) | Download Excel/CSV into `data/raw/` |
| Our World in Data | Cleaned demographics, cross-checks | CSV from each chart page |
| UN World Population Prospects | Population projections | CSV from the UN Population Division |
| National statistics offices (China NBS, Statistics Canada) | Latest national figures, checks | Official data tables |

Use primary or official sources first. Blogs and calculators are for ideas only, never for numbers.

### How data is fetched

- The renderer draws only World Bank WDI indicators. Maddison, OWID and UN data are for research and cross-checks unless the scripts are extended.
- World Bank data is fetched by the human's first run of `make_video.py` (a silent test is enough). It writes raw JSON to `data/raw/worldbank_<indicator>.json`, appends a row to `sources.md`, builds `data/clean/world_indicators.csv`, and writes `data/clean/numbers.md` with start, end, multiple and annualized growth per country.
- Agent workflow: write the spec first, tell the human to run the silent test, then read `data/clean/numbers.md` and take every number from it. If it does not exist yet, write `TODO: needs data` for those numbers.
- Do not duplicate the auto-generated World Bank rows in `sources.md` by hand. Add rows only for manually downloaded sources (Maddison, OWID, UN, national offices) and for secondary sources.
- If you can download a file directly, save it untouched in `data/raw/` and log it. If you cannot, list the URL for the human.
- Add `--refresh` to force a re-download. Ask the human to check ISO3 codes if the run reports no data.

Log each manually added series in `sources.md` with one table row:
`| Source | URL | Accessed (YYYY-MM-DD) | Code | Unit | License | Reliability |`

### Methodology rules

- Use constant prices (e.g. constant 2015 US$) when showing change over time, and say so on screen.
- Do not mix sources in one line (Maddison before 1960, World Bank after) without a visible note.
- Use a log scale for growth comparisons and say so on screen.
- Distinguish GDP per capita from average personal income.
- Pick PPP or market exchange rates once per chart and label it.
- Pre-1960 and pre-1900 figures are estimates; mention the uncertainty, and show it when sources disagree.
- Report growth as multiples (e.g. 54x) or annualized rates, recomputed from the data, never copied from articles.

## 5. Narration (`narration/long.md`, `narration/short.md`)

Format the pipeline parses:

- Each `[CHART: ...]` cue starts one scene. The text after a cue is that scene's narration.
- The number of cues must equal the number of `[[scene]]` blocks in the matching spec, or the build stops.
- Text before the first cue (the hook) is added to scene 1.
- Lines starting with `#` are ignored. Text inside the cue brackets is never spoken.
- Chart length = narration length + 1 s, then a 2 s hold on the final frame.
- If no narration file exists, each scene's `narration` string in the spec is used. If the human supplies a recording for a scene, it replaces the TTS for that scene.

Writing rules:

- Write numbers as words ("two hundred forty-one dollars", "fifty-four times") so the voice reads them correctly.
- Short sentences, one idea each, plain spoken language, no filler. Every number must exist in `data/clean/numbers.md` or `sources.md`.
- Voice rendering is slow (~40-50 s compute per second of speech); keep scripts tight. Each sentence is cached separately.
- Long-form (roughly 1,300-1,800 words for 8-12 min): 3-second hook, question, data reveal, twist, causes (from cited secondary sources), one scene per chart, caveat scene, conclusion.
- Shorts: hook in the first sentence, one chart message, a question or pointer to the long-form video at the end. Same numbers as the long-form only.

Example:

```
# Short narration: Who got rich?
Since 1960, China's income per person grew about fifty-four times.

[CHART: scene 1]
Korea grew thirty-six times. The United States grew three and a half. So who actually got rich?
```

## 6. Chart spec (`specs/long.toml`, `specs/short.toml`)

Top-level keys first, then one `[[scene]]` block per chart:

```toml
slug = "short"

# Voiceover: tts_engine is "edge" (default) or "voicestudio"
tts_engine = "voicestudio"
tts_model = "audiocpp-dots"       # list ids: python scripts/tts_client.py --voices
tts_voice = "65dd7281"
tts_cache_tag = "dots-6s-v1"      # change when the voice reference clip changes
# voice = "en-US-AndrewNeural"    # edge-tts voice, used when tts_engine = "edge"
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

Indicators: `gdp_pc_const` (NY.GDP.PCAP.KD, constant 2015 US$, log), `population` (SP.POP.TOTL, millions), `fertility` (SP.DYN.TFRT.IN, births per woman), `life_expectancy` (SP.DYN.LE00.IN, years). The chart uses only the years where all listed countries have values, so avoid countries with gaps. Keep 3 to 5 countries per chart. Years outside 1960-2024 cannot be fetched. If a country is missing from `scripts/style.py`, it gets a fallback color and its ISO3 label, so tell the human to add it. Long = 1920x1080, Short = 1080x1920. The footer "Source: World Bank WDI (code)" is added automatically.

## 7. Verification checklist (before publishing)

- [ ] Every number on screen traces to `data/clean/` and a row in `sources.md`
- [ ] Units, price basis and years are on screen
- [ ] Rankings and "overtook" claims recomputed from the data
- [ ] Missing years or gaps noted
- [ ] No country dropped or added without a stated reason
- [ ] A second source checked for the key claim
- [ ] Music licensed and logged in `assets/music/LICENSES.md`
- [ ] Voice model license recorded in `assets/voice/LICENSES.md`
- [ ] `run.json` of the final render says `"status": "done"`

## 8. YouTube upload (`uploads/long.md`, `uploads/short.md`)

### Upload sheet (agent fills this in)

- Basics: file (`output/<project>/<format>/final/<run_id>/final.mp4`; the run id is in `output/<project>/<format>/LATEST.txt`), format, length, publish date/time, URL after publishing
- Title: max 100 characters, hook first, plus 5 alternative titles
- Description, one line each: (1) the finding in one sentence; (2) what the chart shows (metric, unit, years); (3) sources with URLs; (4) music credit; (5) 2-3 hashtags
- Long-form only: thumbnail text ideas (4 words max), chapters with timestamps
- Shorts only: end line pointing to the long-form video; add #Shorts
- Checklist: final render checked on a phone, music mixed and logged, numbers match `data/clean/`

### Format requirements

- Long: 1920x1080 (16:9), 8-12 min.
- Short: 1080x1920 (9:16), 25-45 s (YouTube allows longer; check current limits).
- Upload each Short separately.

### Manual upload steps (human)

1. Open YouTube Studio -> Create -> Upload videos.
2. Paste the title and description from the upload sheet.
3. Audience: "No, it's not made for kids".
4. Long-form: upload a custom thumbnail (needs a verified channel).
5. Answer the altered/synthetic content question honestly (TTS voice, generated visuals). Check YouTube's current policy.
6. Pick the category (e.g. Education) and add chapters to the long-form description.
7. Schedule the publish time. Link the Shorts to the long-form video, and put the long-form link in the Shorts' comments or descriptions.
8. Publish, then record the URL and date in the upload sheet.

### Optional: API upload (later)

- Enable YouTube Data API v3 in Google Cloud and create an OAuth client. Keep `client_secret.json` and `token.json` out of Git (they are in `.gitignore`).
- `videos.insert` costs about 1,600 quota units against a default of about 10,000 per day. Uploads from unverified API projects may be forced private until the project passes an audit. TO VERIFY in Google's current docs.
- For one long video plus 3-4 Shorts per topic, manual upload is fine.

### After publishing

Check analytics at 48 hours and 7 days: retention drop-offs, RPM, and Shorts-to-long-form click-through. Use prompt R5 below.

## 9. Order of work and commands

Agent:

1. Read this file and `README.md`; confirm the topic and the one-sentence question.
2. Write `specs/long.toml` and `specs/short.toml` (cue count must equal scene count).
3. Ask the human to run the silent test (below), then fill `research.md` and `sources.md` from `data/clean/numbers.md` and real sources only.
4. Write `narration/long.md` and `narration/short.md` using only those numbers.
5. Fill `uploads/long.md` and `uploads/short.md`.
6. Report using the format in section 0, rule 6.

Human (menu: `python scripts/menu.py`, or commands):

```
python scripts/new_video.py "<topic>"
python scripts/make_video.py videoNN_<topic> --format long --no-voice    # fetch data, read data/clean/numbers.md
python scripts/make_video.py videoNN_<topic> --format short --only 1     # one scene with voice
python scripts/make_video.py videoNN_<topic> --format long --final
python scripts/make_video.py videoNN_<topic> --format short --final
```

Then review `output/.../run.json`, tick section 7, and upload (section 8).

## 10. Reusable prompts

Give this file as context, then paste one prompt at a time. Replace `{{PLACEHOLDERS}}`.

- **R1. Topic ideation.** "Propose 15 new video topics on long-run economic or demographic trends not in the README backlog. For each: one-sentence question, hook, countries, indicators with exact World Bank/Maddison/OWID/UN codes, time range, likely twist, data availability risk (low/med/high), and search-demand rationale. Rank by twist strength x data availability. Mark unverified statistics 'TO VERIFY'."
- **R2. Research dossier.** "For the question '{{QUESTION}}', fill research.md and sources.md for videos/video{{NN}}_{{TOPIC}}. Give direct download URLs and indicator codes, 2-3 credible secondary sources with links and access dates, caveats and where sources disagree. No number without source and year."
- **R3. Fact-check.** "Act as an independent fact-checker. Given data/clean/ and narration/{{FORMAT}}.md, recompute every multiple, annualized growth rate, ranking and 'overtook' claim. Output a table: claim | recomputed value | source | pass/fail. Flag mixed-source series, price-basis mismatches and missing years. Suggest a second source for the key claim."
- **R4. Narration and Shorts.** "Write narration/long.md (~{{WORDS}} words) from research.md using section 5 rules and only numbers present in the dossier, then narration/short.md with 4 Shorts scripts (25-45 s each), each with one chart, one message, a 3-second hook, on-screen caption text and an end line pointing to the long-form video. Cue count must match the spec."
- **R5. Analytics review.** "Given this YouTube analytics export {{PASTE}}, analyze retention drop-offs, RPM and Shorts-to-long-form click-through. Recommend updates to the backlog and format. Treat earnings as rough planning ranges."
