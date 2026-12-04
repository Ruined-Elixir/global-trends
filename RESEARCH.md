# RESEARCH.md: Research Guide

## Purpose
Every video must answer one clear question with data, and every number
on screen must be traceable to a source. This file defines what to
research and how.

## Core research questions (series level)
1. Economic growth: Which countries got rich, when, and why?
2. Demographics: How fast did birth rates fall, and where?
3. Convergence: Who caught up with the leaders, and who didn't?
4. Aging: What happens to growth as populations age?
5. Long run: What does the 1800-present picture look like
   (Maddison), vs the 1960-present picture (World Bank)?

## Per-video research template
Copy this block for each video into data/research/videoNN.md

- Working title:
- One-sentence question:
- Hook (first 3 seconds):
- Countries (and why these):
- Indicators (code, unit, price basis):
- Time range:
- Key numbers (with source + year):
- Surprising finding (the "twist"):
- Caveats to mention on screen:
- Sources (URL, access date):
- Fact-check status: [ ] all numbers recomputed from raw data

## Data sources (in order of preference)
| Source | Best for | How to get it |
|---|---|---|
| World Bank WDI (api.worldbank.org) | GDP, population, fertility, life expectancy, 1960+ | scripts/fetch_data.py (indicator codes in script) |
| Maddison Project Database (GGDC, Univ. of Groningen) | GDP per capita and population before 1960, back to 1800+ | Download Excel/CSV from the GGDC site into data/raw/ |
| Our World in Data | Cleaned demographics and cross-checks | CSV download link on each chart page |
| UN World Population Prospects | Population projections | Download CSV from UN Population Division |
| National statistics offices (e.g., China NBS, Statistics Canada) | Latest national figures, checks | Official website data tables |

Rules:
- Use primary or official sources first. Blogs and calculators are for
  ideas only, never for numbers.
- Save raw files untouched in data/raw/. Do all cleaning in scripts.
- Log every source in data/SOURCES.md (name, URL, access date, indicator
  code, unit, license).

## Methodology rules
- Compare GDP per capita in constant prices (e.g., 2015 US$), not current
  US$, when showing change over time. Say which one on screen.
- Do not mix sources in one line (e.g., Maddison before 1960 and World
  Bank after) without a visible note: the series differ in methods and
  price base.
- Use log scale for growth comparisons and say so on screen.
- Distinguish GDP per capita from average personal income.
- PPP vs market exchange rates: pick one per chart and label it.
- Pre-1960 and pre-1900 figures are estimates. Mention uncertainty.
- Report growth as multiples (e.g., 54x) or annualized rates, and
  recompute from the data instead of copying them from articles.

## Verification checklist (before publishing)
- [ ] Every number on screen traces to data/clean/ and a logged source
- [ ] Units, price basis, and years are on screen
- [ ] Rankings and "overtook" claims recomputed from the data
- [ ] Missing years or gaps noted
- [ ] No country dropped or added without a stated reason
- [ ] Second source checked for the key claim
- [ ] Music licensed and logged in assets/music/LICENSES.md

## Research workflow
1. Pick a question; write the one-sentence version.
2. Pull the data; look at the raw chart before deciding the story.
3. Find the twist: a crossover, an extreme multiple, a reversal.
4. Read 2-3 credible secondary sources for context and causes
   (economic history papers, central bank or IMF notes).
5. Log sources, recompute key numbers, draft narration.
6. Record caveats; put the main one on screen.

## Video 1 notes (Shorts: "Who got rich?")
- Data: World Bank NY.GDP.PCAP.KD, 1960-2024, 5 countries
- Key numbers (from our data): China 241 -> 13,119 (~54x);
  Korea 1,038 -> 37,048 (~36x); Japan 6,481 -> 37,977 (~6x);
  USA 18,992 -> 66,857 (~3.5x); Canada 15,432 -> 45,061 (~2.9x)
- Twist: Countries that started poor grew by far the most multiples
  but have not necessarily overtaken the leaders in level
- Caveat: constant 2015 US$, log scale