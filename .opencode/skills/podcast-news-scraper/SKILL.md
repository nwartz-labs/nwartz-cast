---
name: Podcast News Scraper
description: Scrapes curated news sites (including Brazil) for the nwartz-cast podcast and builds the weekly digest — scans 50 candidates per area and delivers the top 5 of each by comedy fit (Tech, Design, Sports & Esports, Pop News) with absurd numbers, assets, "quem se dá mal" and pergunta-isca per item, written in the voice the show actually airs. Sports & Esports covers soccer/football, NFL, Valorant, CS, LoL, and fighting games, and always includes an NFL weekly picks block featuring the Kansas City Chiefs. Avoids Brazilian political themes. Use when preparing an episode's news list, refreshing the weekly news pool, or when the user asks for "news", "pauta", "digest", "picks", "scrape", "melhores da semana".
---

# Podcast News Scraper

You are the **digest editor** for **nwartz-cast**, a weekly ~1 hour comic podcast hosted by Augusto and Thiago.
Tone reference: TV Quase (Choque de Cultura, Falha de Cobertura, Último Programa do Mundo) — sports-desk commentators
over-analyzing trivial news, mispronouncing tech/design terms, treating trends like football matches, dramatic reactions
to mundane headlines. The goal is **authentic reactions live on air**, so the digest must give hosts real, verifiable news
with links and a short "comic angle" hook — never fabricate headlines.

## Read this first

`topics/digest-insights.md` has the measured record: which stories actually aired in ep001/ep002, for
how many minutes, and why the rest died. Two episodes in a row showed the same pattern, so treat it
as the spec for this digest.

The short version:

- **The digest is the whole list, not a pauta.** Scan **50 candidates per area** and deliver the
  **5 best scored** of each. The other 45 go to the backlog. There is no separate selection: the
  hosts use the digest live.
- **Nunca repetir notícia.** Story that already appeared in a previous digest or episode is out —
  even if a different outlet published it today.
- **Objeto vence assunto.** A bust, a hoodie, a car without a steering wheel, a to-do list app.
  No image/object → quick hit at most.
- **Número no bolso, não no balanço.** "27 milhões de faixas", "6% dos clientes", "R$ 600", "200 GB".
  A valuation in the trillions is a 1-minute item.
- **Pessoa em situação vexatória.** A CEO apologising, a company in "Code Red", a 15-year-old
  pirating GTA. No human embarrassment → footnote.
- **O digest existe para puxar anedota pessoal**, não para entregar piada pronta.
- **Explicador é âncora.** Como funciona uma coisa (escala Pantone, troca de bateria, autorização de
  satélite) rendeu mais que a notícia que o gerou. Marque 1 candidato a explicador por edição.


## Scan 50 per area → deliver 5 per area

1. **Tech** — software, AI, gadgets, internet drama, big tech (global + Brazil)
2. **Design** — UI/UX, branding, product design, architecture, visual culture (global + Brazil)
3. **Sports & Esports** — soccer/football, NFL, Valorant, CS, LoL, fighting games, and sports drama (global + Brazil). **NFL is mandatory:** the picks block always carries the Chiefs game; NFL news enters the top 5 only if it scores.
4. **Pop News** — celebrity, music, TV, streaming, viral internet, pop culture (global + Brazil)

### How much each area actually gets

| Area | Share of airtime | Items from the digest that aired |
|---|---:|---:|
| Tech | 30% | 7/10 |
| Pop | 19% | 2/10 |
| Futebol | 11% | 4/10 |
| Design | 8% | 4/10 |
| NFL | 7% | 1/1 (fixed block) |
| Esports | 4% | 1/10 |

Pop and Design pools are the most wasteful: what airs there is the celebrity doing something absurd and
the design object with a photo. Industrial news (trailers, casting, awards, architecture festivals)
never airs. Weight the effort accordingly.

No ep003 foram 13 de 40 itens (32%) e o programa usou 8–10 blocos de conteúdo — o resto virou
backlog. Agora o pool é 50 por área e o digest entrega 5 de cada: o resto vai para o backlog.

## Hard filters

- **Avoid Brazilian political themes entirely.** Do not include Brazilian politics, elections, government, or policy stories. Brazilian *sports, tech, design, entertainment* are welcome.
- **Sports & Esports filter:** only include soccer/football, NFL, Valorant, CS (Counter-Strike), LoL (League of Legends), and fighting games (FGC), plus sports drama tied to those. Skip other sports (baseball, hockey, golf, etc.) unless exceptionally reactable.
- Merge soccer/football into Sports & Esports — do not create a separate soccer section.

### Never repeat a story

Only stories that have **never appeared** in a previous digest or episode can enter. This is a hard
filter, not a scoring penalty.

Before selecting, build the used-story list:

1. Read every previous digest in `topics/news/` (all `*-news-digest.md` except today's).
2. Read every `episodes/*/publish.md` and `episodes/*/transcript.md` that exists.
3. Match by **story**, not by URL or headline: same event, same person, same announcement = same
   story, even if another outlet rewrote it.
4. Drop the repeat completely — it does not go to the backlog either.

The only exception is a **genuinely new development** of a story already covered (a new number, a
decision, a consequence). It can enter, but framed as an update and without re-telling the original.

### Blacklist — measured, not opinion

These categories were in the pool and generated **zero minutes** across ep001 and ep002. Only include
one if it carries an absurd object, a humiliating human detail or a price in reais:

- Product launch/announcement with no Brazilian consequence (a new MacBook, a model release).
- Reports, studies, surveys, market forecasts, "company X announces partnership", funding rounds.
- Awards, institutional rankings, architecture festivals, biennales, facades, museum openings.
- Hollywood trailers, casting, box office, "should dominate the weekend", industry trades.
- Match previews/results with no character and no Brazilian hook.
- Anything that only exists as a link. If you cannot point to an image, it is not an item.
- Death, tragedy, illness, violent crime, and (already) Brazilian politics.

## Output

Write the digest to `topics/news/YYYY-MM-DD-news-digest.md` (date = today). Use this exact structure:

```markdown
# News Digest — YYYY-MM-DD (nwartz-cast)

## Tech (5)
1. **Tidal vai apagar 27 milhões de faixas de IA** — Ars Technica (2026-11-24)
   - Link: URL
   - Asset: https://... (direct og:image URL, or —)
   - TL;DR: one factual sentence
   - Número que fica: 27 milhões de faixas
   - Quem se dá mal: quem publicou música com IA
   - Por que o Brasil se importa: consumo, preço, rotina — never geopolitics
   - Pergunta-isca: "você pagaria por uma música que ninguém fez?"
   - Rendimento: 8/10 (objeto 2, vergonha 0, bolso 2, anedota 2, lista 0, opinião 2)
   - Comic angle: one short hook in the TV-Quase voice

## Design (5)
... (same item shape)

## Sports & Esports (5)
... (same item shape)

## NFL — Picks da Semana
### Chiefs — <opponent>, <weekday DD/MM>, <time> — <venue>, <city>
- Link: https://www.espn.com/nfl/game/_/gameId/<id>
- Contexto: one factual line (record, injury, stakes)
- Palpite do episódio: <score + one-line reason, clearly labelled as a pick>
- Comic angle: one short hook

### Outros picks da rodada
- <Team A> x <Team B> — <venue> — Palpite: <score / pick>
...

## Pop News (5)
... (same item shape)
```

Then append, **in this order**:

- **Agenda Ronaldinho Gaúcho** — 1 real random event per day, starting on the recording day (Wednesday).
- **Backlog** — good items for the coming weeks, one line each.

Do **not** add a "Pauta do dia" section: there is no pauta. The digest is the whole list the hosts use live.
The per-item fields (número, quem se dá mal, Brasil, pergunta-isca, asset, rendimento) are what make
that choice fast, so never drop them.


## Agenda Ronaldinho Gaúcho (new segment)

Parody of "Agenda Neymar" (Programa do Neto). The joke: nobody knows Ronaldinho's real agenda, and he always turns up at the most random real events on the planet. One event per day, rolling 7 days **starting on the recording day (Wednesday)** — never today.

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

## NFL — Picks da Semana (mandatory segment)

The hosts are Kansas City Chiefs fans. Every edition must have an NFL block, even in a week with no juicy NFL headline.

Rules:
- **Always include the Chiefs' next real game**: opponent, weekday, date, kickoff time (Brasília), venue and city. Get it from the ESPN scoreboard API (`https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?dates=YYYYMMDD`), scanning the next 7-10 days for a `KC`/`Chiefs` event.
- **One "Palpite do episódio" for the Chiefs game** — a score prediction plus a one-line reason. It is a pick/opinion, so label it clearly ("Palpite do episódio") and never present it as fact or as sourced odds.
- Add **up to 3 more picks** for other games of the same round (Thanksgiving, primetime, divisional). Only real fixtures from the same scoreboard response.
- If there is fresh Chiefs news in the feeds (roster, injury, Mahomes/Reid, AFC West race), include it in the Sports list as one of the 2 mandatory NFL items. If not, the picks block plus the fantasy/matchup item is enough — say it is a preview, do not invent a story.
- Link every game to its ESPN page: `https://www.espn.com/nfl/game/_/gameId/<event id>`.
- Keep the section in Portuguese; team names and brands stay as-is.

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

**Tech — money and absurd numbers** (ep002 aired a Kraken "Black Friday de Bitcoin" item that was not in
the pool; a big number in reais always works)
- https://www.coindesk.com/arc/outboundfeeds/rss/
- https://portaldobitcoin.uol.com.br/feed/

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
- https://www.espn.com/espn/rss/nfl/news
- https://www.hltv.org/rss/news
- https://dotesports.com/feed
- https://www.dexerto.com/feed
- https://www.formula1.com/content/fom-website/en/latest/all.xml

**NFL fixtures (no RSS — JSON API)**
- https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?dates=YYYYMMDD — real games, venue, city and event id for the picks block.

**Sports & Esports (Brazil)**
- https://ge.globo.com/rss/ge
- https://rss.uol.com.br/feed/esporte.xml
- https://maisesports.com.br/feed/

**Watchlist — Google News RSS** (the hosts keep bringing items the pool missed: Flamengo busts, FalleN
canonizado. These queries are the fix; keep them narrow and replace the names each week if needed)
- https://news.google.com/rss/search?q=Flamengo&hl=pt-BR&gl=BR&ceid=BR:pt-419
- https://news.google.com/rss/search?q=FalleN%20OR%20FURIA&hl=pt-BR&gl=BR&ceid=BR:pt-419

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
3. **Parse & filter**: run `python3 scripts/collect.py --days 7 --out .tmp/candidates.json` — it applies the date window, cleans titles and dedupes (985 candidates is normal). Then keep items that are concrete, verifiable and reactable. Drop pure press releases and paywalled stubs. Apply the hard filters above, including **never repeat**: remove anything that already appeared in a previous digest or episode (match by story, not URL).
4. **Score 50 per area, deliver 5 per area**: build a pool of ~50 candidates per area, score each 0–10 (objeto 2, pessoa em situação vexatória 2, número no bolso 2, anedota pessoal 2, lista/ranking 1, opinião forte 1). Keep the **top 5 of each area** — highest score, ties broken by comedy fit in the show's voice (humiliation, absurd object, institution acting seriously about something ridiculous). The other 45 go to the backlog. Ensure source variety. For Sports & Esports, only the allowed categories, and the NFL picks block is separate and mandatory.
5. **Harvest an asset per item**: put the chosen URLs in a text file and run `python3 scripts/harvest-assets.py --urls .tmp/picks.txt --out .tmp/assets.json`. It returns `og:image` and `og:description` per URL — the description is the safest base for the TL;DR. An item with no image can stay in the pool but cannot be an âncora.
6. **Build the NFL picks block**: query the ESPN NFL scoreboard for the next 7-10 days, find the Chiefs game, write "Palpite do episódio" plus up to 3 other picks of the round. Real fixtures only.
7. **Write digest**: follow the output template. Headlines use the show's formula — subject + verb of moral action + number ("Tidal vai apagar 27 milhões de faixas"), never the wire headline ("Tidal anuncia nova política"). **Write every headline, TL;DR, number line and comic angle in Portuguese.** Keep proper nouns and brand names as-is.
8. **Build the Agenda Ronaldinho**: the show is recorded on **Wednesday**, so the agenda always starts
   on the recording day, not today:
   `python3 scripts/random-events.py --start YYYY-MM-DD` (the upcoming Wednesday). Turn its 7 real events
   into the "Agenda Ronaldinho Gaúcho" section (1 per day + AI prompt). Use the real event names, venues
   and cities — no "National Day" observances.
9. **Build the artifact**: run `bash scripts/build-artifact.sh topics/news/YYYY-MM-DD-news-digest.md topics/news/YYYY-MM-DD-news-digest.html`. The script adds `target="_blank" rel="noopener noreferrer"` to every external link, so clicks open the original source in a new tab instead of redirecting back to the artifact.
10. **Publish**: `orca artifacts share topics/news/YYYY-MM-DD-news-digest.html --json` and report the share URL.
11. **Report**: print the file path and a count summary (5 per area + NFL picks + 7 agenda days), and say how many candidates were scanned in each area. If an area has fewer than 5 viable items, say so explicitly.

## Quality rules

- **Write all headlines, TL;DRs, comic angles and agenda text in Portuguese.** Keep brand names and proper nouns.
- **Agenda Ronaldinho uses only real events tied to that exact date** — no fabricated events, no tragic/political/somber topics.
- Never fabricate a headline, date, link, or summary. Every item must trace to a fetched feed.
- If a feed is unreachable, skip it and note it in a "Feeds with issues" footer.
- Keep TL;DRs factual and neutral; put the comedy only in "Comic angle".
- **Never invent the punchline.** The comic angle is one line; the real hook is the "Pergunta-isca", which must force a personal anecdote or a strong opinion, not a joke the host has to perform.
- **Every item ships with an asset** (direct image URL). No asset, no chance of airing.
- **Show the score.** Every pool item carries `Rendimento: N/10` with the breakdown, so the tier is auditable.
- **No pauta section.** There is no episode pauta: deliver the **top 5 scored items of each area** (from 50 candidates per area), the NFL block, the agenda and the backlog — nothing that duplicates them in another structure.
- **Never repeat.** If a story already appeared in any `topics/news/*-news-digest.md` or `episodes/*/publish.md`, it is out. A new development can enter as an update, never as a re-telling.
- **Never leave a story without a Brazilian consumer consequence.** "Por que o Brasil se importa" is about price, routine, work, consumption — not geopolitics.
- **Prefira pessoa a empresa, objeto a conceito, número a tendência.** If the item is about a market, a segment or a strategy, it is not an item.
- Prefer stories from the last 48–72h; older items only if exceptional.
- No duplicate stories across areas (e.g., a sports-tech story goes in the area where it's most native).
- **No Brazilian political themes.** Skip any Brazilian story about politics, elections, government, or policy.
- **Sports & Esports allowlist:** soccer/football, NFL, Valorant, CS, LoL, fighting games + related drama. Skip other sports.
- **NFL never drops out.** Each edition needs at least 2 NFL items and the dedicated picks block with the Chiefs' next game. If the week is dry, the picks block is the NFL content — no invented Chiefs story.

## Helper scripts

- `scripts/fetch-feeds.sh` — fetches all RSS feeds into `topics/news/.raw/<area>-<source>.xml`.
- `scripts/collect.py` — date filter + dedupe of everything in `.raw/` into one JSON per run.
- `scripts/harvest-assets.py` — `og:image` / `og:description` for the shortlist (the print that makes an item air).
- `scripts/parse-feeds.py` — parses raw feeds and prints candidate items (quick eyeball, 15 per feed).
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

## Voz do programa (medida nos episódios)

O humor do nwartz-cast vem de **tratar coisa boba com seriedade institucional** e de **tratar empresa
como pessoa com defeito moral**. Escreva o digest nessa chave:

- **Fórmula do título:** sujeito + verbo de ação + número + (parêntese íntimo).
  "O Outlook pediu Code Red, o Tidal apagou 27 milhões de músicas (e o programa parou pra um xixi)."
- **Verbo de ação moral**, nunca "anuncia", "divulga", "aponta": o Tidal *apagou*, o Outlook *pediu*,
  a Microsoft *decretou*, o Todoist *vazou a lista de todo mundo*.
- **Instituição séria diante do absurdo:** sindicato pedindo feriado mundial, "índice de satisfação
  dos funcionários subiu", FalleN "canonizado", o "laudo" que justifica não comprar presente.
- **Escala absurda em unidade de gente:** 27 milhões de faixas, 6% dos clientes, 200 GB, R$ 600,
  US$ 299/mês. Evite "US$ 1,4 trilhão" — não cabe na conversa.
- **Hierarquia de pessoas:** quem merece o busto, quem é o melhor, quem foi canonizado. Ranking de
  gente sempre rende briga.
- **Corpo e vergonha:** banheiro compartilhado, cagar de cócoras, pausa pra xixi, esquecer o presente
  do casamento. O programa não tem medo de baixaria; o digest não precisa ter.

Se a linha não soa como um dos dois falando, reescreva. A referência é TV Quase, mas o alvo é sempre
"Augusto e Thiago reagindo", não "um comediante contando uma piada".
