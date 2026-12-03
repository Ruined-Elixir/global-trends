# Global Economic & Demographic Trends

## Goal
Faceless, data-driven YouTube channel on worldwide long-run economic
and demographic trends (1800-present). Format: one 8-12 min long-form
video per topic, plus 3-4 Shorts cut from it. China remains a recurring
case study.

## Why this scope
- Finance/macro niches have higher RPMs than general history
- Shorts pay very little (~$0.03-$0.20 per 1,000 views), so Shorts
  are used to drive viewers to long-form
- Charts and code make production cheap and repeatable

## Tools
- Python 3.11+, pandas, requests
- matplotlib (+ FuncAnimation, FFMpegWriter) for main charts
- bar-chart-race for ranking videos
- Manim Community Edition for polished intro/concept scenes
- FFmpeg for encoding
- Voiceover: own recording or TTS
- Editor: DaVinci Resolve / Kdenlive (final assembly, subtitles)
- Git + GitHub for version control

## Data sources
- Maddison Project Database (GDP per capita, 1800+)
- World Bank API (GDP, population, fertility, life expectancy, 1960+)
- Our World in Data (demographics)
- UN World Population Prospects (projections)
- Rule: log each series' source, URL, date accessed, and reliability

## Repo structure
china-econ-trends/  (rename to global-trends/)
  data/raw/          downloaded files, never edited
  data/clean/        cleaned CSVs
  data/SOURCES.md    source log
  scripts/
    fetch_data.py    download World Bank / Maddison / OWID
    clean_data.py    normalize into tidy CSVs
    style.py         shared colors, fonts, sizes (16:9 and 9:16)
    charts/          one script per video
    manim_scenes/    Manim scenes
  scripts_narration/ video scripts (.md)
  output/            renders (git-ignored)
  archive/           old China-history material
  PROJECT.md

## Video format standards
- Resolution: 1920x1080 (long-form), 1080x1920 (Shorts)
- One message per chart
- Source shown on screen in every chart
- Show uncertainty when sources disagree (e.g., Maddison vs World Bank)
- Consistent country colors across all videos

## Video backlog
1. Which countries got rich, and when? (GDP per capita since 1800)
2. Falling birth rates: Japan, Korea, China, Italy
3. Why some countries grew fast after 1960
4. Aging populations and what they mean for growth
5. China's long stagnation vs Europe's rise (Tang to 1970)
6. Song vs Ming income gap

## Workflow per video
1. Pick question -> find data -> log sources
2. Clean data -> make charts -> check numbers
3. Write script -> record voiceover
4. Render charts -> assemble in editor -> add subtitles
5. Cut 3-4 Shorts -> publish
6. Review analytics (retention, RPM) and update backlog

## Monetization notes
- Need YouTube Partner Program eligibility
- Shorts: creators keep 45% of their pool allocation
- Long-form: 55% of ad revenue
- Possible extras: sponsorships, Patreon, selling datasets/notes
- Treat all earnings estimates as rough planning ranges

## Milestones
- [ ] Rename repo, create branch, archive old material
- [ ] fetch_data.py: World Bank + Maddison
- [ ] style.py + reusable line-chart and bar-race templates
- [ ] Video 1: script, charts, voiceover, edit
- [ ] Publish video 1 + Shorts
- [ ] Review analytics and adjust

## Risks
- Competitive niche
- Historical data is uncertain
- Shorts alone will not generate meaningful income