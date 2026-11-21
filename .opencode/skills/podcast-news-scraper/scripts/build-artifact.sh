#!/usr/bin/env bash
# Build a self-contained HTML artifact from a Markdown digest.
# All external links open in a new tab (target="_blank").
# Usage: bash scripts/build-artifact.sh <input.md> <output.html>
set -euo pipefail

IN="${1:?input.md required}"
OUT="${2:?output.html required}"
TMP="$(mktemp -t nwartz-digest.XXXXXX).html"

npx --yes marked "$IN" -o "$TMP"

python3 - "$TMP" "$OUT" <<'PY'
import re, sys, html

src, dst = sys.argv[1], sys.argv[2]
body = open(src, encoding="utf-8").read()

# Every external link opens in a new tab.
def add_target(m):
    tag = m.group(0)
    if 'target=' in tag:
        return tag
    return tag[:-1] + ' target="_blank" rel="noopener noreferrer">'

body = re.sub(r'<a\s[^>]*href="https?://[^"]*"[^>]*>', add_target, body)

page = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>nwartz-cast — News Digest</title>
<style>
  :root {{ color-scheme: dark; }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; background:#0b0d10; color:#e7e7ea;
         font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; }}
  main {{ max-width: 860px; margin: 0 auto; padding: 48px 22px 80px; }}
  h1 {{ font-size: 2rem; line-height:1.15; margin:0 0 .4em; }}
  h2 {{ font-size:1.35rem; margin:2.2em 0 .6em; padding-bottom:.25em;
        border-bottom:1px solid #23262d; }}
  h3 {{ font-size:1.05rem; margin:1.6em 0 .3em; color:#ffd76a; }}
  a {{ color:#7cc4ff; text-decoration:none; }}
  a:hover {{ text-decoration:underline; }}
  ol {{ padding-left:1.3em; }}
  li {{ margin:.55em 0; }}
  li > ul {{ margin:.35em 0 .8em; padding-left:1.1em; }}
  code {{ background:#171a20; padding:.1em .35em; border-radius:4px; }}
  blockquote {{ margin:1em 0; padding:.6em 1em; border-left:3px solid #ffd76a;
               background:#14171d; color:#c9c9cf; }}
  hr {{ border:0; border-top:1px solid #23262d; margin:2.5em 0; }}
</style>
</head>
<body><main>
{body}
</main></body></html>
"""
open(dst, "w", encoding="utf-8").write(page)
print(f"wrote {dst}")
PY
rm -f "$TMP"