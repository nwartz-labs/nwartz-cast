# Episode Template

Copy `episodes/_template/` to `episodes/epXXX-<slug>/` for each new episode.

**Não existe pauta.** O episódio roda direto do digest da semana (`topics/news/YYYY-MM-DD-news-digest.md`)
mais a Agenda Ronaldinho. O brief é só identificação e logística — não há seleção de itens, tiers,
âncoras, cortáveis ou ordem de blocos.

## Files in an episode folder

- `brief.md` — data, hosts, convidado, cold open, thumbnail, agenda e no-go
- `notes.md` — recording notes, clip markers, post-mortem
- `assets/` — raw, edited, clips, thumbnails

## brief.md template

```markdown
# Episode XXX — <title>

- Record date: YYYY-MM-DD
- Publish target: YYYY-MM-DD
- Hosts: Augusto, Thiago
- Guest: none | <name>
- Cold open idea: <best clip/reaction of the week, 1 line>
- Thumbnail idea: <concept 1> / <concept 2>

## Agenda Ronaldinho Gaúcho (7 dias)
| Dia | Evento | Cidade | Fonte | Alegação |
|---|---|---|---|---|
| Qua |  |  |  |  |
| Qui |  |  |  |  |
| Sex |  |  |  |  |
| Sáb |  |  |  |  |
| Dom |  |  |  |  |
| Seg |  |  |  |  |
| Ter |  |  |  |  |

## No-go / sensitive topics
- ...
```

## notes.md template

```markdown
# Notes — Episode XXX

## Recording
- Date / start time:
- Real duration:
- Guest:

## Blocks: planned vs actual
| Bloco | Alvo | Real | Desvio |
|---|---:|---:|---|
| Tech | 13 |  |  |
| Design | 8 |  |  |
| Futebol | 8 |  |  |
| NFL | 6 |  |  |
| Esports | 7 |  |  |
| Pop | 7 |  |  |
| Agenda | 7 |  |  |

## Clip markers (timestamp — description)
- 

## What worked
- 

## What to fix next time
- 

## Metrics (fill after 7 days)
- Views:
- Watch time:
- CTR:
- New subs:
```
