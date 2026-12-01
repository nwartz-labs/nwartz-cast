#!/usr/bin/env python3
"""
Agenda Ronaldinho Gaúcho — real random events for the next 7 days.

Sources (all real):
- Ticketmaster country sites: concerts/shows with date, venue and city.
- ESPN scoreboards: real sports fixtures with venue and city.

Each day gets one event in a specific city, plus an AI image prompt showing
Ronaldinho allegedly there.
"""
import json
import re
import sys
import random
import urllib.request
from datetime import datetime, timedelta, timezone

START = None  # set by --start (YYYY-MM-DD); the agenda starts on the recording day

TM_SITES = [
    ("https://www.ticketmaster.co.uk", "Reino Unido"),
    ("https://www.ticketmaster.es", "Espanha"),
    ("https://www.ticketmaster.de", "Alemanha"),
    ("https://www.ticketmaster.fr", "França"),
    ("https://www.ticketmaster.it", "Itália"),
    ("https://www.ticketmaster.com.au", "Austrália"),
    ("https://www.ticketmaster.ca", "Canadá"),
    ("https://www.ticketmaster.com", "EUA"),
    ("https://www.ticketmaster.ie", "Irlanda"),
    ("https://www.ticketmaster.nl", "Países Baixos"),
    ("https://www.ticketmaster.be", "Bélgica"),
    ("https://www.ticketmaster.at", "Áustria"),
    ("https://www.ticketmaster.ch", "Suíça"),
    ("https://www.ticketmaster.pt", "Portugal"),
    ("https://www.ticketmaster.se", "Suécia"),
    ("https://www.ticketmaster.no", "Noruega"),
    ("https://www.ticketmaster.dk", "Dinamarca"),
    ("https://www.ticketmaster.fi", "Finlândia"),
    ("https://www.ticketmaster.pl", "Polônia"),
]

ESPN_LEAGUES = [
    ("soccer", "eng.1"), ("soccer", "esp.1"), ("soccer", "ita.1"),
    ("soccer", "ger.1"), ("soccer", "fra.1"), ("soccer", "bra.1"),
    ("soccer", "arg.1"), ("soccer", "usa.1"), ("soccer", "mex.1"),
    ("football", "nfl"), ("basketball", "nba"),
]

# International cities used to find non-show events on Eventbrite.
EVENTBRITE_CITIES = [
    ("spain", "madrid", "Madrid", "Espanha"), ("austria", "vienna", "Viena", "Áustria"),
    ("germany", "berlin", "Berlim", "Alemanha"), ("france", "paris", "Paris", "França"),
    ("italy", "rome", "Roma", "Itália"), ("netherlands", "amsterdam", "Amsterdã", "Países Baixos"),
    ("portugal", "lisbon", "Lisboa", "Portugal"), ("ireland", "dublin", "Dublin", "Irlanda"),
    ("united-kingdom", "london", "Londres", "Reino Unido"), ("belgium", "brussels", "Bruxelas", "Bélgica"),
    ("switzerland", "zurich", "Zurique", "Suíça"), ("greece", "athens", "Atenas", "Grécia"),
    ("japan", "tokyo", "Tóquio", "Japão"), ("south-korea", "seoul", "Seul", "Coreia do Sul"),
    ("thailand", "bangkok", "Bangkok", "Tailândia"), ("australia", "sydney", "Sydney", "Austrália"),
    ("canada", "toronto", "Toronto", "Canadá"), ("united-states", "austin", "Austin", "EUA"),
    ("mexico", "mexico-city", "Cidade do México", "México"), ("brazil", "sao-paulo", "São Paulo", "Brasil"),
]

# Small/medium Brazilian cities — one agenda day must always be one of these.
SMALL_BR_CITIES = [
    ("mogi-das-cruzes-sp", "Mogi das Cruzes", "SP"),
    ("sorocaba-sp", "Sorocaba", "SP"),
    ("juiz-de-fora-mg", "Juiz de Fora", "MG"),
    ("criciuma-sc", "Criciúma", "SC"),
    ("chapeco-sc", "Chapecó", "SC"),
    ("mossoro-rn", "Mossoró", "RN"),
    ("santarem-pa", "Santarém", "PA"),
    ("maraba-pa", "Marabá", "PA"),
    ("bage-rs", "Bagé", "RS"),
    ("caruaru-pe", "Caruaru", "PE"),
    ("petropolis-rj", "Petrópolis", "RJ"),
    ("sao-jose-dos-campos-sp", "São José dos Campos", "SP"),
    ("ribeirao-preto-sp", "Ribeirão Preto", "SP"),
    ("londrina-pr", "Londrina", "PR"),
    ("maringa-pr", "Maringá", "PR"),
    ("joinville-sc", "Joinville", "SC"),
    ("blumenau-sc", "Blumenau", "SC"),
    ("uberlandia-mg", "Uberlândia", "MG"),
    ("aracatuba-sp", "Araçatuba", "SP"),
    ("piracicaba-sp", "Piracicaba", "SP"),
]

COUNTRY_NAMES = {
    "GB": "Reino Unido", "ES": "Espanha", "DE": "Alemanha", "FR": "França",
    "IT": "Itália", "AU": "Austrália", "CA": "Canadá", "US": "EUA",
    "IE": "Irlanda", "NL": "Países Baixos", "BE": "Bélgica", "AT": "Áustria",
    "CH": "Suíça", "PT": "Portugal", "SE": "Suécia", "NO": "Noruega",
    "DK": "Dinamarca", "FI": "Finlândia", "PL": "Polônia",
}

BORING = [
    "package", "season pass", "season ticket", "parking", "entry to all",
    "all shows", "3 day pass", "2 day pass", "multi-day", "hotel",
    "meet & greet", "vip package", "resale", "suite", "hospitality",
    "invest", "imobiliário", "imobiliario", "radar", "negócios", "negocios",
    "consultoria", "mentoria", "coaching", "capacitação", "capacitacao",
    "networking", "palestra", "seminário", "seminario", "treinamento",
    "poder do foco", "poder do hábito", "poder do habito", "desintoxicação",
    "desintoxicacao", "mil pessoas", "já assistiram", "ja assistiram",
    "inteligência financeira", "inteligencia financeira", "financ",
    "jurídica", "juridica", "semana jurídica", "semana juridica",
    "venda exclusiva", "microvarizes", "aplicação", "aplicacao",
    "fórum", "forum", "gestalt", "terapia", "preparatório", "preparatorio",
    "curso", "avcb", "iaocp", "pmpe", "concurso", "carga pesada",
    "festivalpass",
    # Beauty/treatment appointments are not events in the agenda sense.
    "limpeza facial", "limpeza de pele", "estética", "estetica", "botox",
    "harmonização", "harmonizacao", "sobrancelha", "depilação", "depilacao",
    "massagem", "unhas", "lipo", "enzimática", "enzimatica", "peeling",
    "drenagem", "criolipólise", "criolipolise", "agulhamento", "microagulh",
    "mesoterapia", "preenchimento", "limpeza de pele", "procedimento",
    # Tax/accounting workshops kill the bit.
    "tributária", "tributaria", "planilha", "precificação", "precificacao",
    "contábil", "contabil", "fiscal",
]

ONLINE_KWS = [
    "online", "ao vivo no", "transmissão", "transmissao", "youtube", "zoom",
    "google meet", "teams", "aula online", "evento digital", "100% online",
]

RELIGIOUS_KWS = [
    "church", "igreja", "paróquia", "paroquia", "templo", "culto", "missa",
    "cathedral", "catedral", "apostólica", "apostolica", "cristã", "crista",
    "evangélic", "evangelic", "santuário", "santuario", "capela", "diocese",
    "pastoral", "assembleia de deus", "batista",
]

COUNTRY_FIX = {
    "Germany": "Alemanha", "Brazil": "Brasil", "United States": "EUA",
    "USA": "EUA", "England": "Inglaterra", "Spain": "Espanha",
    "Italy": "Itália", "France": "França", "Netherlands": "Países Baixos",
    "Portugal": "Portugal", "Mexico": "México", "Argentina": "Argentina",
}

CATEGORY_PT = {
    "show": "Show", "party": "Festa", "festival": "Festival",
    "culture": "Cultura", "sports": "Esporte", "food": "Gastronomia",
    "class": "Aula/Workshop", "other": "Evento",
}

SPORT_PT = {
    "Soccer": "Futebol", "Football": "Futebol Americano",
    "American Football": "Futebol Americano", "Basketball": "Basquete",
    "Tennis": "Tênis", "Badminton": "Badminton", "Volleyball": "Vôlei",
    "Ice Hockey": "Hóquei no Gelo", "Baseball": "Beisebol", "Rugby": "Rugby",
    "Cricket": "Críquete", "Motorsport": "Automobilismo", "Boxing": "Boxe",
    "MMA": "MMA", "Handball": "Handebol", "Golf": "Golfe",
    "soccer": "Futebol", "football": "Futebol Americano",
    "basketball": "Basquete",
}

def fetch(url, timeout=18):
    try:
        req = urllib.request.Request(url, headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                          "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
            "Accept-Language": "en-US,en;q=0.8",
        })
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
        try:
            return raw.decode("utf-8")
        except UnicodeDecodeError:
            return raw.decode("latin-1", "ignore")
    except Exception as e:
        print(f"warn: {url} -> {e}", file=sys.stderr)
        return ""

def next_days(n=7):
    if START:
        today = datetime.strptime(START, "%Y-%m-%d").date()
    else:
        today = datetime.now(timezone.utc).date()
    return [today + timedelta(days=i) for i in range(n)]

def infer_sport(name):
    n = name.lower()
    if "superbike" in n or "motocicl" in n or "moto" in n:
        return "SuperBike"
    if "corrida" in n or "etapa" in n or "automobil" in n:
        return "Automobilismo"
    if "futebol" in n or "soccer" in n:
        return "Futebol"
    if "basquete" in n or "basket" in n:
        return "Basquete"
    if "vôlei" in n or "volei" in n or "volley" in n:
        return "Vôlei"
    if "luta" in n or "mma" in n or "boxe" in n:
        return "MMA/Boxe"
    return ""

def categorize(name):
    n = name.lower()

    def has(k):
        if len(k) <= 4:
            return re.search(r"\b" + re.escape(k) + r"\b", n) is not None
        return k in n

    rules = [
        ("sports", ["badminton", "football", "soccer", "basketball", "tennis", "boxing",
                    "mma", "volleyball", "handball", "rugby", "cricket", "match",
                    "tournament", "cup", "league", "derby", " vs ", "race",
                    "superbike", "motociclismo", "etapa", "corrida", "run club",
                    "charity run", "maratona", "parkrun", "5k", "10k"]),
        ("show", ["show", "concert", "concerto", "live", "dj", "band", "banda",
                  "tour", "gig", "session", "apresentação", "smash hits", "quartet",
                  "quarteto", "jazz", "acústico", "acustico", "pagode",
                  "sertanejo", "tributo", "tribute", "orquestra", "orchestra",
                  "orchestre", "sinfônica", "sinfonica", "symphony", "blues",
                  "rock", "metal", "punk", "reggae", "cantor", "cantora", "singer",
                  "unplugged", "acoustic", "musical", "greatest hits", "hits tour"]),
        ("party", ["halloween", "party", "festa", "rave", "night", "club", "baile",
                   "soirée", "soiree", "open bar", "after", "cringe"]),
        ("festival", ["festival", "fest ", "fair", "feira ", "market", "mercado",
                      "expo", "exposição", "exhibition"]),
        ("food", ["food", "comida", "beer", "cerveja", "wine", "vinho", "tasting",
                  "degustação", "dinner", "jantar", "brunch", "pub"]),
        ("class", ["class", "aula", "lesson", "workshop", "curso", "treinamento",
                   "palestra", "seminário", "seminar"]),
        ("culture", ["art", "arte", "museum", "museu", "theatre", "theater",
                     "cinema", "film", "comedy", "comédia", "stand up", "standup",
                     "poetry", "book", "ballet", "dança", "danca", "ópera", "opera"]),
    ]
    for cat, kws in rules:
        if any(has(k) for k in kws):
            return cat
    return "other"

def parse_ticketmaster(html, date, country_hint):
    m = re.search(r'<script[^>]*id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S)
    if not m:
        return []
    try:
        data = json.loads(m.group(1).strip())
    except Exception:
        return []

    groups = (data.get("props", {}).get("pageProps", {}) or {}).get("eventsJsonLD") or []
    out = []
    for group in groups:
        for item in group:
            name = (item.get("name") or "").strip()
            start = (item.get("startDate") or "")[:10]
            url = item.get("url") or ""
            if not name or start != date or not url:
                continue
            if any(b in name.lower() for b in BORING):
                continue
            loc = item.get("location", {}) or {}
            addr = loc.get("address", {}) or {}
            city = addr.get("addressLocality") or ""
            cc = (addr.get("addressCountry") or "").upper()
            if not city:
                continue
            out.append({
                "date": date,
                "name": name,
                "city": city,
                "country": COUNTRY_NAMES.get(cc, country_hint),
                "country_code": cc,
                "venue": loc.get("name", ""),
                "url": url,
                "category": categorize(name),
                "source": "Ticketmaster (real event)",
            })
    return out

def parse_espn(payload, date, default_country="", sport_name=""):
    try:
        data = json.loads(payload)
    except Exception:
        return []
    out = []
    for e in data.get("events", []) or []:
        comps = e.get("competitions") or []
        if not comps:
            continue
        venue = comps[0].get("venue", {}) or {}
        addr = venue.get("address", {}) or {}
        city = addr.get("city") or ""
        country = COUNTRY_FIX.get(addr.get("country") or "", addr.get("country") or "") or default_country or "Mundo"
        if not city:
            continue
        out.append({
            "date": date,
            "name": e.get("name", ""),
            "city": city,
            "country": country,
            "venue": venue.get("fullName", ""),
            "url": f"https://www.espn.com/event/{e.get('id','')}",
            "category": "sports",
            "sport": sport_name,
            "source": "ESPN (real fixture)",
        })
    return out

def parse_sympla(html, dates, keep_boring=False):
    """Parse Sympla city page (Next.js RSC payload) for real events."""
    html = html.replace('\\"', '"')
    wanted = {d.isoformat() for d in dates}
    out = []
    for chunk in html.split('{"end_date":"')[1:]:
        chunk = chunk[:6000]
        url = re.search(r'"url":"(https://www\.sympla\.com\.br/evento/[^"]+)"', chunk)
        name = re.search(r'"end_date_formats":\{.*?\},"name":"([^"]*)"', chunk, re.S)
        start = re.search(r'"start_date":"([^"]+)"', chunk)
        city = re.search(r'"location":\{.*?"city":"([^"]*)"', chunk, re.S)
        venue = re.search(r'"location":\{.*?"name":"([^"]*)"', chunk, re.S)
        if not (url and name and start and city):
            continue
        venue_name = venue.group(1) if venue else ""
        if (not keep_boring) and any(b in name.group(1).lower() for b in BORING):
            continue
        # Agenda needs a concrete venue in a specific city — skip online/remote events.
        blob = f"{name.group(1)} {venue_name}".lower()
        if any(k in blob for k in ONLINE_KWS) or not venue_name:
            continue
        if any(k in blob for k in RELIGIOUS_KWS):
            continue
        date = start.group(1)[:10]
        if date not in wanted:
            continue
        out.append({
            "date": date,
            "name": name.group(1),
            "city": city.group(1),
            "country": "Brasil",
            "venue": venue_name,
            "url": url.group(1),
            "category": categorize(name.group(1)),
            "source": "Sympla (real event)",
        })
    return out

def thesportsdb_pool(d):
    """Real sports fixtures for one date from TheSportsDB."""
    data = fetch(f"https://www.thesportsdb.com/api/v1/json/123/eventsday.php?d={d.isoformat()}")
    if not data:
        return []
    try:
        events = json.loads(data).get("events") or []
    except Exception:
        return []
    out = []
    for e in events:
        name = e.get("strEvent") or ""
        venue = e.get("strVenue") or ""
        # strCity is the only trustworthy city field here; team/venue names break the agenda.
        city = e.get("strCity") or ""
        country = COUNTRY_FIX.get(e.get("strCountry") or "", e.get("strCountry") or "Mundo")
        if not name or not city:
            continue
        out.append({
            "date": d.isoformat(),
            "name": name,
            "city": city,
            "country": country,
            "venue": venue,
            "url": f"https://www.thesportsdb.com/event/{e.get('idEvent','')}",
            "category": "sports",
            "sport": SPORT_PT.get(e.get("strSport") or "", e.get("strSport") or ""),
            "source": "TheSportsDB (real fixture)",
        })
    return out

COACH_KWS = [
    "coaching", "coach", "mentoria", "mentor", "motivacional", "motivação",
    "motivacao", "alta performance", "desenvolvimento pessoal", "poder do",
    "hábito", "habito", "foco", "mindset", "inteligência emocional",
    "inteligencia emocional", "liderança", "lideranca", "empreendedorismo",
    "saúde mental", "saude mental", "autoestima", "propósito", "proposito",
    "palestra", "treinamento", "workshop", "curso",
]

def br_coach_pool(dates, sample_size=10):
    """Real coaching/motivational events in small Brazilian cities."""
    rng = random.Random(dates[0].toordinal() * 23)
    pool = []
    for slug, city, uf in rng.sample(SMALL_BR_CITIES, min(sample_size, len(SMALL_BR_CITIES))):
        html = fetch(f"https://www.sympla.com.br/eventos/{slug}")
        if not html:
            continue
        for e in parse_sympla(html, dates, keep_boring=True):
            name = e["name"].lower()
            if any(k in name for k in COACH_KWS):
                pool.append(e)
    return pool

def eventbrite_pool(dates, sample_size=10):
    wanted = {d.isoformat() for d in dates}
    rng = random.Random(dates[0].toordinal() * 41)
    out = []
    for country, city, cname, pt_country in rng.sample(EVENTBRITE_CITIES, min(sample_size, len(EVENTBRITE_CITIES))):
        html = fetch(f"https://www.eventbrite.com/d/{country}--{city}/events/")
        if not html:
            continue
        for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
            try:
                data = json.loads(m.group(1).strip())
            except Exception:
                continue
            if not isinstance(data, dict) or "itemListElement" not in data:
                continue
            for el in data["itemListElement"]:
                item = el.get("item", {})
                name = (item.get("name") or "").strip()
                date = (item.get("startDate") or "")[:10]
                url = item.get("url") or ""
                if not name or date not in wanted or not url:
                    continue
                if any(b in name.lower() for b in BORING):
                    continue
                cat = categorize(name)
                if cat == "show":
                    continue
                loc = item.get("location", {}) or {}
                addr = loc.get("address", {}) or {}
                city_name = addr.get("addressLocality") or cname
                cc = (addr.get("addressCountry") or "").upper()
                out.append({
                    "date": date,
                    "name": name,
                    "city": city_name,
                    "country": COUNTRY_NAMES.get(cc, pt_country),
                    "country_code": cc,
                    "venue": loc.get("name", ""),
                    "url": url,
                    "category": cat,
                    "source": "Eventbrite (real event)",
                })
    return out

def tm_family_pool(date, hint="Reino Unido", site="https://www.ticketmaster.co.uk"):
    """Real international non-concert events (museums, attractions, exhibitions)."""
    html = fetch(f"{site}/discover/family?date={date}")
    evs = parse_ticketmaster(html, date, hint)
    for e in evs:
        e["source"] = "Ticketmaster family (real event)"
    return evs

def br_pool(dates, sample_size=8):
    rng = random.Random(dates[0].toordinal() * 17)
    pool = []
    for slug, city, uf in rng.sample(SMALL_BR_CITIES, min(sample_size, len(SMALL_BR_CITIES))):
        html = fetch(f"https://www.sympla.com.br/eventos/{slug}")
        if html:
            pool.extend(parse_sympla(html, dates))
    return pool

def name_key(name):
    stop = {"at", "vs", "the", "in", "and", "de", "da", "do", "em", "no", "na", "a", "o"}
    words = [w for w in re.findall(r"[a-z0-9]+", name.lower()) if w not in stop]
    return tuple(sorted(set(words)))

def rank(e, used_categories, used_cities, used_names):
    name = e["name"].lower()
    return (
        1 if "halloween" in name else 0,
        1 if e["category"] in used_categories else 0,
        1 if e["city"] in used_cities else 0,
        1 if name in used_names else 0,
        random.random(),
    )

def pick():
    days = next_days(7)
    picked = []
    used_categories, used_cities, used_names = set(), set(), set()
    used_keys = set()
    rng = random.Random(days[0].toordinal())

    # 4 Brazilian days, and at least one must be a coaching/motivational event.
    # The first day of the agenda is always Brazilian.
    first_date = days[0].isoformat()

    coach_events = br_coach_pool(days, sample_size=10)
    if not coach_events:
        coach_events = br_coach_pool(days, sample_size=len(SMALL_BR_CITIES))
    coach = rng.choice(coach_events) if coach_events else None
    coach_date = coach["date"] if coach else None

    br_events = br_pool(days, sample_size=12)
    if first_date not in {e["date"] for e in br_events} or len({e["date"] for e in br_events}) < 4:
        br_events = br_pool(days, sample_size=len(SMALL_BR_CITIES))

    br_by_date = {}
    for e in sorted(br_events, key=lambda x: (("halloween" in x["name"].lower()), x["city"])):
        br_by_date.setdefault(e["date"], []).append(e)

    br_dates = []
    if coach_date:
        br_dates.append(coach_date)
    if first_date not in br_dates and first_date in br_by_date:
        br_dates.insert(0, first_date)

    pool_dates = set(br_by_date) | ({coach_date} if coach_date else set())
    remaining_dates = [d for d in sorted(pool_dates) if d not in br_dates]
    needed = 4 - len(br_dates)
    br_dates += rng.sample(remaining_dates, min(needed, len(remaining_dates)))

    br_chosen = {}
    used_br_cities = set()
    br_show_count = 0
    soccer_count = 0
    used_sports = set()
    for ds in br_dates:
        if coach and ds == coach_date:
            pick = coach
            pick["nature"] = "Coach"
            pick["category"] = "class"
        else:
            options = [e for e in br_by_date.get(ds, []) if e["city"] not in used_br_cities] or br_by_date.get(ds, [])
            options = [e for e in options if e["name"] != (coach["name"] if coach else "")]
            if not options:
                continue
            # Only one match of each sport in the whole agenda.
            options = [e for e in options if (e.get("sport") or infer_sport(e["name"])) not in used_sports or not (e.get("sport") or infer_sport(e["name"]))]
            if not options:
                continue
            # Prefer non-show categories and respect the max-2-shows rule.
            options.sort(key=lambda e: (
                1 if (e["category"] == "show" and br_show_count >= 2) else 0,
                1 if e["category"] == "show" else 0,
                1 if any(c["category"] == e["category"] for c in br_chosen.values()) else 0,
                ("halloween" in e["name"].lower()),
                random.random(),
            ))
            pick = options[0]
        if pick["category"] == "show":
            br_show_count += 1
        sport = pick.get("sport") or infer_sport(pick["name"])
        if sport:
            pick["sport"] = sport
            used_sports.add(sport)
        if sport == "Futebol":
            soccer_count += 1
        used_br_cities.add(pick["city"])
        br_chosen[ds] = pick

    show_count = br_show_count

    intl_days = [d.isoformat() for d in days if d.isoformat() not in br_chosen]
    match_days = set(rng.sample(intl_days, min(2, len(intl_days))))

    for d in days:
        ds = d.isoformat()

        if ds in br_chosen:
            chosen = br_chosen[ds]
            chosen["weekday"] = d.strftime("%A")
            used_categories.add(chosen["category"])
            used_cities.add(chosen["city"])
            used_names.add(chosen["name"].lower())
            used_keys.add(name_key(chosen["name"]))
            picked.append(chosen)
            continue

        pool = []

        # 2 random Ticketmaster countries for this day
        for site, hint in rng.sample(TM_SITES, 2):
            pool += parse_ticketmaster(fetch(f"{site}/discover/concerts?date={ds}"), ds, hint)

        # 1 random ESPN league for this day
        sport, league = rng.choice(ESPN_LEAGUES)
        espn_url = f"https://site.api.espn.com/apis/site/v2/sports/{sport}/{league}/scoreboard?dates={d.strftime('%Y%m%d')}"
        default_country = "EUA" if league in ("nfl", "nba") else ""
        pool += parse_espn(fetch(espn_url), ds, default_country, SPORT_PT.get(sport, sport))

        # International events: max 2 matches, one per sport, no shows.
        allowed_nonmatch = ("party", "festival", "culture", "food", "class")
        if ds in match_days:
            pool = [e for e in pool if e["category"] == "sports"]
            pool = [e for e in pool if (e.get("sport") or "") not in used_sports]
            if soccer_count >= 1:
                pool = [e for e in pool if e.get("sport") != "Futebol"]
        else:
            pool = [e for e in pool if e["category"] in allowed_nonmatch]
            # Require a real country code for Ticketmaster events, to avoid wrong-country listings.
            pool = [e for e in pool if e.get("source") != "Ticketmaster (real event)" or e.get("country_code")]

        if not pool:
            # Retry more Ticketmaster countries before giving up.
            for site, hint in TM_SITES:
                pool += parse_ticketmaster(fetch(f"{site}/discover/concerts?date={ds}"), ds, hint)
                if pool:
                    break
            if ds in match_days:
                pool = [e for e in pool if e["category"] == "sports"]
                pool = [e for e in pool if (e.get("sport") or "") not in used_sports]
                if soccer_count >= 1:
                    pool = [e for e in pool if e.get("sport") != "Futebol"]
            else:
                pool = [e for e in pool if e["category"] in allowed_nonmatch]
                pool = [e for e in pool if e.get("source") != "Ticketmaster (real event)" or e.get("country_code")]
        if not pool and ds in match_days:
            # Try more sports leagues for a unique-sport match.
            for sport, league in rng.sample(ESPN_LEAGUES, 4):
                url = f"https://site.api.espn.com/apis/site/v2/sports/{sport}/{league}/scoreboard?dates={d.strftime('%Y%m%d')}"
                pool += parse_espn(fetch(url), ds, "EUA" if league in ("nfl", "nba") else "", SPORT_PT.get(sport, sport))
            pool = [e for e in pool if e["category"] == "sports"]
            pool = [e for e in pool if (e.get("sport") or "") not in used_sports]
            if soccer_count >= 1:
                pool = [e for e in pool if e.get("sport") != "Futebol"]
        if not pool and ds in match_days:
            # Try TheSportsDB for a real fixture.
            pool = thesportsdb_pool(d)
            pool = [e for e in pool if e["category"] == "sports"]
            pool = [e for e in pool if (e.get("sport") or "") not in used_sports]
            if soccer_count >= 1:
                pool = [e for e in pool if e.get("sport") != "Futebol"]
        if not pool and ds not in match_days:
            # Try Eventbrite for a real international non-show event.
            pool = eventbrite_pool([d], sample_size=14)
            pool = [e for e in pool if e["category"] in allowed_nonmatch and e.get("country_code")]
        if not pool and ds not in match_days:
            # Fall back to real international attractions/exhibitions (museums, family venues).
            pool = tm_family_pool(ds)
            pool = [e for e in pool if e.get("country_code")]
            pool = [e for e in pool if e["category"] not in ("sports", "show", "party")]
        if not pool:
            # Last resort: use a Brazilian event rather than breaking the rules.
            pool = br_pool([d], sample_size=6)
        if not pool:
            pool = [{
                "date": ds,
                "name": "Festival Internacional de Algo Muito Aleatório",
                "city": "Ulaanbaatar",
                "country": "Mongólia",
                "venue": "",
                "url": "https://www.ticketmaster.com/",
                "category": "other",
                "source": "Fallback",
            }]

        pool.sort(key=lambda e: rank(e, used_categories, used_cities, used_names))
        chosen = None
        for candidate in pool:
            if candidate["category"] == "show" and show_count >= 2:
                continue
            if name_key(candidate["name"]) in used_keys:
                continue
            chosen = candidate
            break
        if chosen is None:
            alt = [e for e in br_pool([d], sample_size=6) if name_key(e["name"]) not in used_keys]
            chosen = alt[0] if alt else pool[0]
        if chosen["category"] == "show":
            show_count += 1
        sport = chosen.get("sport") or infer_sport(chosen["name"])
        if sport:
            chosen["sport"] = sport
            used_sports.add(sport)
        if sport == "Futebol":
            soccer_count += 1
        used_categories.add(chosen["category"])
        used_cities.add(chosen["city"])
        used_names.add(chosen["name"].lower())
        used_keys.add(name_key(chosen["name"]))
        chosen["weekday"] = d.strftime("%A")
        picked.append(chosen)

    for e in picked:
        if e.get("nature") != "Coach":
            sport = e.get("sport") or infer_sport(e["name"])
            if e["category"] == "sports" and sport:
                e["nature"] = f"Esporte ({sport})"
                e["sport"] = sport
            else:
                e["nature"] = CATEGORY_PT.get(e["category"], "Evento")
    return picked

def ai_prompt(e):
    return (
        f"Ronaldinho Gaúcho, Brazil 2002 yellow jersey, Havaianas flip-flops, "
        f"iconic gap-toothed smile, messy curls, photorealistic, "
        f"at {e['name']} in {e['city']}, {e['country']}, "
        f"holding a prop related to the event, surprised local crowd in the background, "
        f"golden hour cinematic lighting, 8k, wide angle, vibrant colors, "
        f"viral social media meme aesthetic, slightly surreal but believable"
    )

if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default=None,
                    help="first agenda day, YYYY-MM-DD (default: today). "
                         "The show records on Wednesday, so the agenda starts there.")
    args = ap.parse_args()
    START = args.start
    events = pick()
    for e in events:
        e["ai_prompt"] = ai_prompt(e)
    print(json.dumps(events, ensure_ascii=False, indent=2))