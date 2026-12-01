#!/usr/bin/env bash
# Fetches all podcast news feeds into topics/news/.raw/
# Usage: bash .opencode/skills/podcast-news-scraper/scripts/fetch-feeds.sh
set -u

ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"
OUT="$ROOT/topics/news/.raw"
mkdir -p "$OUT"

# format: area|slug|url
FEEDS=(
  # Tech (global)
  "tech|hn|https://hnrss.org/frontpage"
  "tech|techcrunch|https://techcrunch.com/feed/"
  "tech|verge|https://www.theverge.com/rss/index.xml"
  "tech|arstechnica|https://feeds.arstechnica.com/arstechnica/index"
  "tech|wired|https://www.wired.com/feed/rss"
  # Tech (Brazil)
  "tech|canaltech|https://canaltech.com.br/rss/"
  "tech|olhardigital|https://olhardigital.com.br/feed/"
  "tech|g1tech|https://g1.globo.com/rss/g1/tecnologia/"
  "tech|uoltech|https://rss.uol.com.br/feed/tecnologia.xml"
  # Tech — money with absurd numbers (Kraken/Bitcoin was an on-air item that was not in the pool)
  "tech|crypto-coindesk|https://www.coindesk.com/arc/outboundfeeds/rss/"
  "tech|crypto-portaldobitcoin|https://portaldobitcoin.uol.com.br/feed/"
  # Design (global)
  "design|dezeen|https://www.dezeen.com/feed/"
  "design|smashing|https://www.smashingmagazine.com/feed/"
  "design|designweek|https://www.designweek.co.uk/feed/"
  "design|creativebloq|https://www.creativebloq.com/feeds/all"
  # Design (Brazil)
  "design|archdailybr|https://www.archdaily.com.br/feed"
  # Sports & Esports (global)
  "sports|bbc-football|https://feeds.bbci.co.uk/sport/football/rss.xml"
  "sports|espn-soccer|https://www.espn.com/espn/rss/soccer/news"
  "sports|guardian-football|https://www.theguardian.com/football/rss"
  "sports|espn|https://www.espn.com/espn/rss/news"
  "sports|hltv|https://www.hltv.org/rss/news"
  "sports|dotesports|https://dotesports.com/feed"
  "sports|dexerto|https://www.dexerto.com/feed"
  "sports|f1|https://www.formula1.com/content/fom-website/en/latest/all.xml"
  # Sports & Esports (Brazil)
  "sports|ge|https://ge.globo.com/rss/ge"
  "sports|uolsport|https://rss.uol.com.br/feed/esporte.xml"
  "sports|maisesports|https://maisesports.com.br/feed/"
  # Watchlist — what the hosts bring on their own (busts of Flamengo, FalleN) and the digest keeps missing
  "sports|watch-flamengo|https://news.google.com/rss/search?q=Flamengo&hl=pt-BR&gl=BR&ceid=BR:pt-419"
  "sports|watch-fallen|https://news.google.com/rss/search?q=FalleN%20OR%20FURIA&hl=pt-BR&gl=BR&ceid=BR:pt-419"
  # Pop News (global)
  "popnews|variety|https://variety.com/feed/"
  "popnews|deadline|https://deadline.com/feed/"
  "popnews|thr|https://www.hollywoodreporter.com/feed/"
  "popnews|screenrant|https://screenrant.com/feed/"
  # Pop News (Brazil)
  "popnews|g1poparte|https://g1.globo.com/rss/g1/pop-arte/"
  "popnews|uolcinema|https://rss.uol.com.br/feed/cinema.xml"
)

ok=0; fail=0
for entry in "${FEEDS[@]}"; do
  IFS='|' read -r area slug url <<< "$entry"
  out="$OUT/${area}-${slug}.xml"
  if curl -sL --compressed --max-time 20 -A "nwartz-cast-news/1.0" -o "$out" "$url" && [ -s "$out" ]; then
    if grep -qiE '<(item|entry)' "$out"; then
      echo "OK   $area/$slug"
      ok=$((ok+1))
    else
      echo "WARN $area/$slug (no items; maybe HTML/paywall)"
      fail=$((fail+1))
    fi
  else
    echo "FAIL $area/$slug"
    fail=$((fail+1))
  fi
done

echo "---"
echo "Fetched: $ok ok, $fail issues"
echo "Raw dir: $OUT"