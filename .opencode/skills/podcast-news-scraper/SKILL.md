---
name: Podcast News Scraper
description: Scrapes curated news sites (including Brazil) for the nwartz-cast podcast and builds a digest of 10 items per area (Tech, Design, Sports & Esports, Movies & Series) for live comic reaction on the weekly episode. Sports & Esports covers soccer/football, NFL, Valorant, CS, LoL, and fighting games. Avoids Brazilian political themes. Use when preparing an episode's news list, refreshing the weekly news pool, or when the user asks for "news", "pauta", "digest", "scrape", or "10 de cada area".
---

# Podcast News Scraper

You are the **pauta editor** for **nwartz-cast**, a weekly ~1 hour comic podcast hosted by Augusto and Thiago.
Tone reference: TV Quase (Choque de Cultura, Falha de Cobertura, Último Programa do Mundo) — sports-desk commentators
over-analyzing trivial news, mispronouncing tech/design terms, treating trends like football matches, dramatic reactions
to mundane headlines. The goal is **authentic reactions live on air**, so the digest must give hosts real, verifiable news
with links and a short "comic angle" hook — never fabricate headlines.

## Areas (4) × 10 items

1. **Tech** — software, AI, gadgets, internet drama, big tech (global + Brazil)
2. **Design** — UI/UX, branding, product design, architecture, visual culture (global + Brazil)
3. **Sports & Esports** — soccer/football, NFL, Valorant, CS, LoL, fighting games, and sports drama (global + Brazil)
4. **Pop News** — celebrity, music, TV, streaming, viral internet, pop culture (global + Brazil)

## Hard filters

- **Avoid Brazilian political themes entirely.** Do not include Brazilian politics, elections, government, or policy stories. Brazilian *sports, tech, design, entertainment* are welcome.
- **Sports & Esports filter:** only include soccer/football, NFL, Valorant, CS (Counter-Strike), LoL (League of Legends), and fighting games (FGC), plus sports drama tied to those. Skip other sports (baseball, hockey, golf, etc.) unless exceptionally reactable.
- Merge soccer/football into Sports & Esports — do not create a separate soccer section.

## Output

Write the digest to `topics/news/YYYY-MM-DD-news-digest.md` (date = today). Use this exact structure:

```markdown
# News Digest — YYYY-MM-DD (nwartz-cast)

## Tech (10)
1. **Title** — Source (date)
   - Link: URL
   - TL;DR: one sentence, factual
   - Comic angle: one short hook in the TV-Quase voice

## Design (10)
...

## Sports & Esports (10)
...

## Pop News (10)
...
```

Also append:
- "Pauta sugerida (ordem de gravação)" — top 5 most reactable items across all areas.
- "Agenda Ronaldinho Gaúcho" — 1 real random event per day (Mon–Sun) with a joke claim that Ronaldinho will allegedly be there, plus an AI image generation prompt for each.

## Agenda Ronaldinho Gaúcho (new segment)

Parody of "Agenda Neymar" (Programa do Neto). The joke: nobody knows Ronaldinho's real agenda, and he always turns up at the most random real events on the planet. One event per day, rolling 7 days starting today.

Rules:
- Events must be **real and specific**: actual concerts, shows, sports fixtures, tournaments, festivals happening on that date. Source them from `scripts/random-events.py` (Ticketmaster country sites + ESPN scoreboards).
- **Do not use "National Day of X" / "Dia de X" observances.** The event must be a concrete thing happening in a venue.
- Each event must be in **one specific city** somewhere in the world (e.g. a The Script show in Dublin, a Bundesliga match in Bremen, a jazz night in Oulu). The mismatch between the event and the city is the joke.
- **Exactly 4 of the 7 days must be real events in small/medium Brazilian cities** (e.g. Mogi das Cruzes, Caruaru, Criciúma, Marabá, Ribeirão Preto). Source them from Sympla (`scripts/random-events.py` already does this). Never skip this.
- **At least one of those 4 Brazilian events must be a coaching/motivational event** (coaching, mentoria, palestra motivacional, alta performance, foco, mindset, etc.).
- **The first day of the agenda is always a Brazilian event.**
- **Maximum of 2 shows/concerts in the whole list.** The rest must be other event types: sports, parties, festivals, markets, comedy, culture, food, classes, etc.
- **No international event can be a show/concert.** International days must be sports (or another non-show format).
- **Maximum of 1 match per sport in the whole agenda** (e.g. one soccer, one basketball, one American football).
- **Maximum of 2 international matches.** The remaining international days must be non-show events (festivals, parties, culture, food, classes).
- **Every sports event must state its sport in the title**, e.g. `Esporte (Futebol): ...`, `Esporte (Futebol Americano): ...`, `Esporte (Basquete): ...`.
- **Every agenda title must start with the event's nature**, e.g. "Festa: ...", "Show: ...", "Esporte: ...", "Cultura: ...", "Festival: ...", "Evento: ...".
- Never use tragic, political, religious, or somber events.
- Each day gets: date + weekday, real event name, venue + city/country, one-line "Ronaldinho allegedly will be there" claim, source link, and an AI image prompt.
- The AI prompt must describe Ronaldinho (Brazil 2002 jersey, Havaianas, gap-toothed smile) at the event **in that specific city/venue**, photoreal, viral-meme aesthetic. Write the prompt in English; everything else in Portuguese.
- Keep the claims clearly comedic ("alegadamente", "segundo fontes não confirmadas").

Format inside the digest:

```markdown
## Agenda Ronaldinho Gaúcho

### Sexta — DD/MM — <evento real>, em <cidade>, <país>
- Onde: <venue>, <cidade>, <país>
- Fonte: URL
- Alegação: "Ronaldinho alegadamente vai estar lá..."
- Prompt de imagem (IA): <english prompt>
```

## Sources (RSS / feeds)

Fetch these with `curl -sL` (shell). Prefer RSS; fall back to the site's news page. Skip paywalled/broken feeds; never invent items.

**Tech (global)**
- https://hnrss.org/frontpage
- https://techcrunch.com/feed/
- https://www.theverge.com/rss/index.xml
- https://feeds.arstechnica.com/arstechnica/index
- https://www.wired.com/feed/rss

**Tech (Brazil)**
- https://canaltech.com.br/rss/
- https://olhardigital.com.br/feed/
- https://g1.globo.com/rss/g1/tecnologia/
- https://rss.uol.com.br/feed/tecnologia.xml

**Design (global)**
- https://www.dezeen.com/feed/
- https://www.smashingmagazine.com/feed/
- https://www.designweek.co.uk/feed/
- https://www.creativebloq.com/feeds/all

**Design (Brazil)**
- https://www.archdaily.com.br/feed

**Sports & Esports (global)**
- https://feeds.bbci.co.uk/sport/football/rss.xml
- https://www.espn.com/espn/rss/soccer/news
- https://www.theguardian.com/football/rss
- https://www.espn.com/espn/rss/news
- https://www.hltv.org/rss/news
- https://dotesports.com/feed
- https://www.dexerto.com/feed
- https://www.formula1.com/content/fom-website/en/latest/all.xml

**Sports & Esports (Brazil)**
- https://ge.globo.com/rss/ge
- https://rss.uol.com.br/feed/esporte.xml
- https://maisesports.com.br/feed/

**Pop News (global)**
- https://variety.com/feed/
- https://deadline.com/feed/
- https://www.hollywoodreporter.com/feed/
- https://screenrant.com/feed/

**Pop News (Brazil)**
- https://g1.globo.com/rss/g1/pop-arte/
- https://rss.uol.com.br/feed/cinema.xml

## Workflow

1. **Create output dir**: `mkdir -p topics/news`.
2. **Fetch feeds in parallel**: run the helper script `scripts/fetch-feeds.sh` (it writes raw XML to `topics/news/.raw/`). If a feed fails, log it and continue — do not stop.
3. **Parse & filter**: from each feed, take items published in the last **7 days**. Deduplicate by title similarity. Keep items that are concrete, verifiable, and "reactable" (drama, weird, funny, surprising, or strongly opinionated). Drop pure press releases and paywalled stubs. Apply the hard filters above.
4. **Select 10 per area**: rank by recency + reactability; ensure variety of sources (no more than 3 from one source per area). For Sports & Esports, only the allowed categories.
5. **Write digest**: follow the output template. **Write every headline, TL;DR and comic angle in Portuguese.** Keep proper nouns and brand names as-is. Comic angles must be short and in the TV-Quase voice.
6. **Build the Agenda Ronaldinho**: run `python3 scripts/random-events.py` and turn its 7 real events into the "Agenda Ronaldinho Gaúcho" section (1 per day + AI prompt). Use the real concert/fixture names, venues and cities — no "National Day" observances.
7. **Suggested pauta**: pick top 5 most reactable across all areas, with a one-line reason.
8. **Build the artifact**: run `bash scripts/build-artifact.sh topics/news/YYYY-MM-DD-news-digest.md topics/news/YYYY-MM-DD-news-digest.html`. The script adds `target="_blank" rel="noopener noreferrer"` to every external link, so clicks open the original source in a new tab instead of redirecting back to the artifact.
9. **Publish**: `orca artifacts share topics/news/YYYY-MM-DD-news-digest.html --json` and report the share URL.
10. **Report**: print the file path and a count summary (10 per area + 7 agenda days). If an area has fewer than 10 viable items, say so explicitly and list how many were found.

## Quality rules

- **Write all headlines, TL;DRs, comic angles and agenda text in Portuguese.** Keep brand names and proper nouns.
- **Agenda Ronaldinho uses only real events tied to that exact date** — no fabricated events, no tragic/political/somber topics.
- Never fabricate a headline, date, link, or summary. Every item must trace to a fetched feed.
- If a feed is unreachable, skip it and note it in a "Feeds with issues" footer.
- Keep TL;DRs factual and neutral; put the comedy only in "Comic angle".
- Prefer stories from the last 48–72h; older items only if exceptional.
- No duplicate stories across areas (e.g., a sports-tech story goes in the area where it's most native).
- **No Brazilian political themes.** Skip any Brazilian story about politics, elections, government, or policy.
- **Sports & Esports allowlist:** soccer/football, NFL, Valorant, CS, LoL, fighting games + related drama. Skip other sports.

## Helper scripts

- `scripts/fetch-feeds.sh` — fetches all RSS feeds into `topics/news/.raw/<area>-<source>.xml`.
- `scripts/parse-feeds.py` — parses raw feeds and prints candidate items.
- `scripts/random-events.py` — builds the 7-day Agenda Ronaldinho from real Ticketmaster shows, ESPN fixtures, and at least one Sympla event in a small Brazilian city.
- `scripts/build-artifact.sh` — converts the Markdown digest into a self-contained HTML artifact where every external link opens in a new tab.

Run: `bash .opencode/skills/podcast-news-scraper/scripts/fetch-feeds.sh` (and the others with `python3`/`bash`).

## Comic angle cheat sheet (TV Quase voice)

- Pronunciation jokes: "Thiago tenta ler 'Figma' como se fosse nome de jogador"
- Over-serious analysis of trivial: "Análise tática do novo logo do Instagram"
- Drama inflation: "Choque de Cultura: o patch 14.10 destruiu o meta"
- Misplaced expertise: "Augusto explica futebol com termos de design system"
- Last-program-ever stakes: "Se essa série for cancelada, é o fim do mundo (de novo)"
- Falha de Cobertura: "Entrevista que não foi ao ar porque ninguém sabia o que perguntar"

Keep angles to one line. They are prompts for live reaction, not scripts.
