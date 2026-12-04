# AGENT_BRIEF.md: Research + Production Prompts for Data-Driven Economic/Demographic Videos

## 0. How to use this file
Give this whole file to an AI agent (with web/code access) as context, then paste ONE prompt from Section 5 at a time. Replace {{PLACEHOLDERS}}. Agents must follow the rules in Sections 1-4.

## 1. Channel summary
Faceless, data-driven YouTube channel on worldwide long-run economic and demographic trends (1800-present). Per topic: one 8-12 min long-form video (1920x1080) plus 3-4 Shorts (1080x1920) cut from it. Shorts drive viewers to long-form. China is a recurring case study.
Reference example (Video 1, "Who got rich?"): World Bank NY.GDP.PCAP.KD, 1960-2024, 5 countries. GDP per capita multiples: China 241 -> 13,119 (~54x); Korea 1,038 -> 37,048 (~36x); Japan 6,481 -> 37,977 (~6x); USA 18,992 -> 66,857 (~3.5x); Canada 15,432 -> 45,061 (~2.9x). Twist: countries starting poor grew the most in multiples but have not necessarily overtaken leaders in level. Caveat: constant 2015 US$, log scale.

## 2. Tech stack
Python 3.11+, pandas, requests; matplotlib (FuncAnimation, FFMpegWriter); bar-chart-race; Manim Community Edition; FFmpeg; voiceover (own/TTS); DaVinci Resolve or Kdenlive; Git/GitHub.

Repo layout:
```
global-trends/
  data/raw/ (never edited)   data/clean/   data/SOURCES.md   data/research/videoNN.md
  scripts/fetch_data.py  clean_data.py  style.py  charts/  manim_scenes/
  scripts_narration/  uploads/videoNN.md  assets/music/LICENSES.md
  output/ (git-ignored)  archive/
```

## 3. Research rules (non-negotiable)
Sources, in order of preference:
1. World Bank WDI (api.worldbank.org): GDP, population, fertility, life expectancy, 1960+
2. Maddison Project Database (GGDC, Groningen): GDP per capita/population 1800+
3. Our World in Data: cleaned demographics, cross-checks
4. UN World Population Prospects: projections
5. National statistics offices (China NBS, Statistics Canada): latest figures, checks

Rules:
- Use primary/official sources for numbers. Blogs/calculators only for ideas.
- Save raw files untouched in data/raw/; clean only via scripts.
- Log every source in data/SOURCES.md: name, URL, access date, indicator code, unit, license, reliability.
- Constant-price GDP per capita (e.g. 2015 US$) for change over time; state it on screen.
- Do not mix sources in one line (Maddison pre-1960 + World Bank after) without a visible note.
- Log scale for growth comparisons; say so on screen.
- Distinguish GDP per capita from average personal income.
- Pick PPP or market exchange rates per chart and label it.
- Pre-1960 / pre-1900 figures are estimates; show uncertainty.
- Report growth as multiples or annualized rates, recomputed from data, never copied from articles.
- Never invent numbers. If data is unavailable, say so.

Per-video research template (save as data/research/videoNN.md):
- Working title / One-sentence question / Hook (first 3 s) / Countries (and why) / Indicators (code, unit, price basis) / Time range / Key numbers (source + year) / Surprising finding (twist) / Caveats for screen / Sources (URL, access date) / Fact-check status

Research workflow: question -> pull data and view raw chart before deciding story -> find the twist (crossover, extreme multiple, reversal) -> read 2-3 credible secondary sources (economic history papers, central bank/IMF notes) -> log sources, recompute numbers, draft narration -> record caveats.

## 4. Video standards
- One message per chart; source on screen in every chart; units, price basis, years on screen.
- Show uncertainty when sources disagree.
- Consistent country colors (scripts/style.py), 16:9 and 9:16 variants.
- Readable on a phone; no label overlap.
- Music licensed and logged.
- Verification checklist: numbers trace to data/clean/ and a logged source; rankings/"overtook" claims recomputed; gaps noted; no country added/dropped without reason; second source for key claim.

Backlog: 1 Which countries got rich, and when? 2 Falling birth rates (Japan, Korea, China, Italy) 3 Why some countries grew fast after 1960 4 Aging populations and growth 5 China's long stagnation vs Europe's rise (Tang to 1970) 6 Song vs Ming income gap

## 5. Prompts

### P1. Topic ideation
"You are a research assistant for the channel described in AGENT_BRIEF.md. Propose 15 new video topics on long-run economic or demographic trends not already in the backlog. For each: one-sentence question, hook, countries, indicators with exact World Bank/Maddison/OWID/UN codes, time range, the likely twist, data availability risk (low/med/high), and search-demand rationale. Rank by (twist strength x data availability). Do not state any statistic you have not verified; mark unverified items 'TO VERIFY'."

### P2. Research dossier
"Using AGENT_BRIEF.md, produce data/research/video{{NN}}.md for the question: '{{QUESTION}}'. Follow the per-video template exactly. Find the primary data sources and give direct download URLs and indicator codes. Browse 2-3 credible secondary sources (economic history papers, IMF/central bank notes) for causes, with links and access dates. List caveats and where sources disagree. Output a SOURCES.md table block. Do not include any number without source and year."

### P3. Data pipeline
"Write complete Python 3.11 files for global-trends/: scripts/fetch_data.py (World Bank API for {{INDICATOR_CODES}} for {{COUNTRIES}} {{YEARS}}, Maddison and OWID downloads into data/raw/, logging to data/SOURCES.md) and scripts/clean_data.py (tidy CSVs in data/clean/ with columns country, iso3, year, indicator, value, unit, source). Handle missing years and API errors. Give exact run commands."

### P4. Fact-check
"Act as an independent fact-checker. Given data/clean/ files and scripts_narration/video{{NN}}.md, recompute every multiple, annualized growth rate, ranking and 'overtook' claim. Output a table: claim | recomputed value | source | pass/fail. Flag mixed-source series, price-basis mismatches and missing years. Suggest a second source for the key claim."

### P5. Chart code
"Write a complete matplotlib script scripts/charts/video{{NN}}.py using scripts/style.py to produce: (a) a 1920x1080 animated line chart (log scale, endpoint labels, on-screen source/unit/price-basis footer) and (b) a 1080x1920 version for Shorts, exported with FFMpegWriter. One message per chart: '{{MESSAGE}}'. Use consistent country colors. Include run command."

### P6. Bar-chart race / Manim
"Write a complete {{bar-chart-race | Manim CE}} script for {{CONCEPT}} using data/clean/{{FILE}}.csv, matching style.py, with source and units on screen, 1080p, plus the render command."

### P7. Narration script
"Write an 8-12 minute narration (~{{WORDS}} words) in scripts_narration/video{{NN}}.md from data/research/video{{NN}}.md. Structure: 3-second hook, question, data reveal, twist, causes (from cited secondary sources), caveats, close. Mark [CHART: file/timestamp] cues. Use only numbers present in the dossier. Plain spoken language, no filler. Include a visible-caveat line."

### P8. Shorts cutdown
"From scripts_narration/video{{NN}}.md, write 4 Shorts scripts (25-45 s each), each with one chart and one message, a hook in the first 3 seconds, on-screen caption text, and an end line pointing to the long-form video. Same numbers as the long-form only."

### P9. Upload sheet
"Fill uploads/video{{NN}}.md. Title <=100 chars, front-load the hook. Description: line 1 hook finding; line 2 what the chart shows (metric, unit, years); line 3 sources; line 4 music credit; line 5 2-3 hashtags. Add 5 alternative titles and thumbnail text ideas (<=4 words)."

### P10. Analytics review
"Given this YouTube analytics export {{PASTE}}, analyze retention drop-offs, RPM, and Shorts-to-long-form click-through. Recommend updates to the backlog and format. Treat earnings as rough planning ranges."

## 6. Output rules for agents
- Return complete files, not fragments; give exact commands.
- State assumptions; mark unverified facts 'TO VERIFY'.
- Never fabricate sources or numbers.
