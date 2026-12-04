# Que Parada

Podcast organization repository for **Que Parada** (repo: `nwartz-cast`) — a weekly ~1 hour comic podcast hosted by **Augusto** and **Thiago**.

Concept: react live to the week's news from our areas — **Tech, Design, Sports & Esports
(soccer/football, NFL, Valorant, CS, LoL, fighting games), Pop News** — in a comic
voice inspired by TV Quase
(Choque de Cultura, Falha de Cobertura, Último Programa do Mundo). Sports-desk
commentators over-analyzing trivial headlines, mispronouncing tech/design terms,
treating trends like football matches. Authentic reactions, not scripted bits.

## Outputs

- **Video + audio** every episode.
- **Short clips** (30–90s) cut from the episode for Reels/Shorts/TikTok.
- Distributed on as many networks as possible (YouTube, Spotify, Apple Podcasts,
  Instagram, TikTok, X, Threads).

## Distribution

| Platform | Status | Link |
|---|---|---|
| Spotify | **Live** | https://open.spotify.com/show/5zWEVVKcFonoAeGemRXf5R |
| YouTube | Handle reserved: `@queparadashow` | — |
| Apple Podcasts | Pending | — |
| Instagram / TikTok / X | `@queparadashow` (reservar) | — |

Detalhes em `production/distribution.md`.

## Structure

| Path | Purpose |
|---|---|
| `episodes/` | One folder per episode: brief, script, notes, assets |
| `guests/` | Guest profiles, outreach, and prep notes |
| `topics/` | Topic backlog, research, weekly news digests |
| `schedule/` | Recording/publishing calendar |
| `production/` | Templates, checklists, and workflows |
| `assets/` | Cover art, audio, and promo material (large files via Git LFS) |

## Cadence

- 1 episode / week, ~60 min.
- Record: same weekday each week (suggest Wednesday evening).
- Publish: Thursday or Friday.

## Workflow

1. Run the `podcast-news-scraper` skill to build the weekly news digest (scans 10 per area, delivers the 3 most comical).
2. Create the episode folder using `production/episode-template.md` — the digest is the content; there is no pauta.
3. Prep hosts (and any guest) using `production/prep-checklist.md`.
4. Record from the weekly digest + Agenda Ronaldinho — no fixed order, no item selection.
5. Post-production: run the `episode-media-pipeline` skill on the raw folder — it aligns the cameras
   against the room audio, transcribes, labels the speakers and renders the master + podcast audio.
6. Edit + cut shorts per `production/shorts-workflow.md`.
7. Publish per `production/publishing-checklist.md`.
8. Track dates in `schedule/`.

## Status

- Stage: live
- First episode: `ep001 — Tudo é GTA` (Spotify, 2026-12-01)
- Latest: `ep003 — Um milhão de satélites` (master pronto, 2026-12-03)
- Cadence: weekly, 90–130 min, publish on Friday