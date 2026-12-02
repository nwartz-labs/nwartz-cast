# Shorts Workflow — Que Parada

Goal: 10 vertical clips (9:16) per episode, ≤40s, published within 24h of the full episode.

**Editorial rule:** every short is an anecdote — a story with setup and punchline. Not a news item, not analysis, not a ranking. If there's no "eu..." or a character story, it's not a short.

## Pipeline

1. During recording, mark "clip" moments (hand signal + chat timestamp).
2. After edit, export clip ranges with 2s head/tail padding.
3. Add captions (auto + manual fix), brand overlay (logo + handle).
4. Hook in first 2s: the punchline or the absurd claim; don't start with context.
5. End with CTA: "episódio completo no link" + like/subscribe.
6. Schedule: 1 on publish day, 2–4 over the following week (stagger).

## Clip archetypes (TV Quase energy)

**Priority: personal anecdote.** The host tells a story about himself — work, family, cinema, football, a purchase, a trip. Setup + turn + punchline.

Secondary, only if the anecdote is already carrying the clip:

- Pronunciation fail / misread term
- Over-serious tactical analysis of trivial news
- Dramatic hot take ("isso é o fim")
- Falha de Cobertura: awkward moment / dead air
- Guest reaction shot

## Specs

- 1080×1920, 30fps, H.264
- Loudness -14 LUFS
- Max 40s for TikTok/Shorts/Reels
- Burned-in captions, safe zone for UI (top 15% / bottom 20%)

## Naming

`epXXX-clipNN-<slug>.mp4` in `episodes/epXXX/assets/clips/`.