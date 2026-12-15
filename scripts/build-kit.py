#!/usr/bin/env python3
"""Build a workshop's front from one cohort file.

    python3 scripts/build-kit.py [kit/cohorts/<slug>.yaml] --out <folder outside this repo>
        [--private <private folder>] [--secrets <secrets.yaml>] [--dataset <demo dataset folder>]
        [--draft] [--write-event-md] [--only guide,deck,event,message]

The cohort defaults to kit/cohorts/madrid.yaml (the default workshop).

Reads the cohort file (city, dates, sessions, venue, host, offers text, home market, demo market),
a private secrets file (promo links, codes, WiFi: never in this repo), a market pack per market and
the demo dataset (a real Clay + lemlist run, kept private), and writes:

    guide.html         attendee guide / access card (holds the codes: private, publish as an artifact)
    deck.html          slides + replayed demo in one page
    host-message.md    note to the local organiser with the guide link
    event.md           the engine settings the skills read (with --write-event-md also copied to the
                       repo's event.md and forks/<slug>.md)
    build-report.md    every value still unknown (<...>) and every check that ran

Strict by default: every unknown value (<...>) or missing secret is listed and the build stops
before writing anything. --draft renders them visibly as ⟪missing: key⟫ so a draft can be reviewed.
Needs: pip install pyyaml qrcode. See kit/README.md.
"""
import argparse, base64, csv, datetime as dt, json, os, re, sys

try:
    import yaml
    import qrcode
except ImportError as e:
    sys.exit(f"needs {e.name}: pip install pyyaml qrcode")
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = os.path.join(ROOT, "kit")
UNKNOWN = re.compile(r"<[^<>\n]*\.\.\.[^<>\n]*>")
UNKNOWN_ESC = re.compile(r"&lt;(?:(?!&lt;|&gt;)[^\n])*?\.\.\.(?:(?!&lt;|&gt;)[^\n])*?&gt;")
# kept as two halves so scripts/build-claudeai.py's leak scan doesn't flag this file
PROMO_PARAM = "promo" + "Code="


class Missing(Exception):
    pass


# ---------------------------------------------------------------- template engine
# ⟦path⟧ value · ⟦.field⟧ field of the current each-item · ⟦if path⟧…⟦else⟧…⟦end⟧ · ⟦if not path⟧
# ⟦each path⟧…⟦endeach⟧. Values are HTML-escaped (& < >) when esc is on, except keys ending in _html.
TOK = re.compile(r"⟦([^⟧]*)⟧")


def parse(src):
    pos, root, stack = 0, [], []
    cur = root
    for m in TOK.finditer(src):
        if m.start() > pos:
            cur.append(("text", src[pos:m.start()]))
        t = m.group(1).strip()
        pos = m.end()
        if t.startswith("if "):
            node = ["if", t[3:].strip(), [], []]
            cur.append(node); stack.append((cur, node, "then")); cur = node[2]
        elif t == "else":
            parent, node, _ = stack[-1]
            stack[-1] = (parent, node, "else"); cur = node[3]
        elif t == "end":
            parent, node, _ = stack.pop(); cur = parent
        elif t.startswith("each "):
            node = ["each", t[5:].strip(), []]
            cur.append(node); stack.append((cur, node, "each")); cur = node[2]
        elif t == "endeach":
            parent, node, _ = stack.pop(); cur = parent
        else:
            cur.append(("var", t))
    if stack:
        raise SyntaxError("unclosed block in template")
    cur.append(("text", src[pos:]))
    return root


def lookup(ctx, item, path, strict=True):
    if path.startswith("."):
        obj, parts = item, path[1:].split(".")
    else:
        obj, parts = ctx, path.split(".")
    for p in parts:
        if isinstance(obj, dict) and p in obj:
            obj = obj[p]
        else:
            if strict:
                raise Missing(path)
            return None
    return obj


def render(src, ctx, esc=False, missing=None):
    def run(nodes, item):
        out = []
        for n in nodes:
            if n[0] == "text":
                out.append(n[1])
            elif n[0] == "var":
                try:
                    v = lookup(ctx, item, n[1])
                except Missing:
                    if missing is None:
                        raise
                    missing.add(n[1]); out.append("⟪missing: %s⟫" % n[1]); continue
                if v is None:
                    v = ""
                if isinstance(v, bool):
                    v = "yes" if v else "no"
                v = str(v)
                if missing is not None and UNKNOWN.search(v):
                    missing.add(n[1])
                if esc and not n[1].endswith("_html"):
                    v = re.sub(r"&(?!(?:amp|lt|gt|quot|#\d+);)", "&amp;", v)
                    v = v.replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
                out.append(v)
            elif n[0] == "if":
                expr, neg = n[1], False
                if expr.startswith("not "):
                    neg, expr = True, expr[4:].strip()
                v = bool(lookup(ctx, item, expr, strict=False))
                out.append(run(n[2] if v != neg else n[3], item))
            elif n[0] == "each":
                for it in lookup(ctx, item, n[1], strict=False) or []:
                    out.append(run(n[2], it))
        return "".join(out)
    return run(parse(src), None)


def render_obj(o, ctx, missing):
    if isinstance(o, dict):
        return {k: render_obj(v, ctx, missing) for k, v in o.items()}
    if isinstance(o, list):
        return [render_obj(v, ctx, missing) for v in o]
    if isinstance(o, str):
        return render(o, ctx, missing=missing)
    return o


# ---------------------------------------------------------------- helpers
def deep_merge(base, over):
    out = dict(base)
    for k, v in (over or {}).items():
        out[k] = deep_merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def load_yaml(path):
    try:
        with open(path, encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except yaml.YAMLError as e:
        sys.exit(f"{path}: not valid YAML ({str(e).splitlines()[0]}). Check the indentation and quotes near the line it names.")


DRAFT_DATES = set()


def day_short(d):  # Tue 1 Dec
    return "⟪date to set⟫" if d in DRAFT_DATES else f"{d:%a} {d.day} {d:%b}"


def parse_date(v, missing, what="sessions.date"):
    if isinstance(v, dt.date):
        return v
    if isinstance(v, str) and UNKNOWN.search(v):
        if missing is None:
            sys.exit(f"{what} is unknown ({v}). Set it in the cohort file or build with --draft.")
        missing.add(what)
        d = dt.date(2099, 1, 5) + dt.timedelta(days=len(DRAFT_DATES))   # far from any real date
        DRAFT_DATES.add(d)
        return d
    try:
        return dt.date.fromisoformat(str(v))
    except ValueError:
        sys.exit(f"{what}: '{v}' is not a date like 2027-01-20")


def hhmm(v, what="time"):
    # YAML reads an unquoted 10:00 as the number 600 (minutes): turn it back into "10:00"
    if isinstance(v, int) and not isinstance(v, bool):
        v = f"{v // 60:02d}:{v % 60:02d}"
    v = str(v).strip()
    try:
        dt.datetime.strptime(v, "%H:%M")
    except ValueError:
        sys.exit(f"{what}: '{v}' is not a time like 10:00")
    return v


def hm(s):
    return dt.datetime.strptime(hhmm(s), "%H:%M")


def utc_label(tz, day, at):
    t = dt.datetime.combine(day, hm(at).time()).replace(tzinfo=ZoneInfo(tz))
    off = t.utcoffset()
    mins = int(off.total_seconds() // 60)
    sign = "+" if mins >= 0 else "-"
    h, m = divmod(abs(mins), 60)
    return f"UTC{sign}{h}" + (f":{m:02d}" if m else "")


def city_of(zone):
    return zone.split("/")[-1].replace("_", " ")


def plural(n, one, many):
    return one if n == 1 else many


PHRASES = {
    True: {  # online
        "Ask": "Ask in the session chat", "ask": "ask in the session chat",
        "in_chat": " in the session chat", "during": "during the session",
        "thumbs": "Thumbs up in the chat.", "guide_where": "the link in the chat", "share_where": "in the chat", "react_where": "in the chat",
        "blockers_note": "Mentors: unmute for questions; I'll go through blockers in the order they come in the chat.",
    },
    False: {  # in person
        "Ask": "Raise a hand", "ask": "raise a hand",
        "in_chat": "", "during": "in the room",
        "thumbs": "Hands up.", "guide_where": "the link on the screen", "share_where": "on the screen", "react_where": "with a show of hands",
        "blockers_note": "Walk the room: raised hands first, then anyone still on tab 1.",
    },
}
DEFAULT_ARIA = {"talk": "talk and demo", "setup": "set up", "start_here": "type start here in your assistant", "stop": "wrap"}


# ---------------------------------------------------------------- context
def build_context(cfg, secrets, market, home, data, run, missing):
    c = dict(cfg)
    online = bool(cfg.get("online"))
    c["online"] = online
    c["p"] = PHRASES[online]
    tz = cfg["timezone"]
    days = []
    timed = all(x.get("timed") for x in cfg["sessions"])   # real times known (event.md gets them)
    clock = timed and bool(cfg.get("show", {}).get("when"))   # times shown in published copy
    for i, s in enumerate(cfg["sessions"]):
        d = parse_date(s["date"], missing)
        items = []
        for it in s.get("agenda") or []:
            items.append({
                "key": it.get("key", ""), "at": it["at"], "off": it["off"], "label": it["label"], "deck_label": it.get("short") or it["label"],
                "flex": it.get("flex", it.get("minutes", 15)), "acc": bool(it.get("acc", it.get("key") == "start_here")),
                "aria": it.get("aria", DEFAULT_ARIA.get(it.get("key"), str(it["label"]).lower())),
            })
        mins = s["minutes"]
        start, end = (s["start"], s["end"]) if timed else ("<...>", "<...>")
        if not clock:
            for x in items:
                x["at"] = f"min {x['off']}"
        when_t = day_short(d) + " · " if cfg.get("show", {}).get("when") else ""
        days.append({
            "n": i + 1, "date": "<date...>" if d in DRAFT_DATES else d.isoformat(), "date_obj": d, "start": start, "end": end,
            "kind": s.get("kind", "build"), "launch": s.get("kind") == "launch", "items": items, "minutes": mins,
            "aria": ", ".join(f"{x['at']} {x['aria']}" for x in items),
            "title": f"Day {i + 1} · {day_short(d)}, {s['start']} to {s['end']}" if clock else f"Day {i + 1} · {when_t}{mins} min",
            "notes_html": s.get("notes_html", ""),
        })
    c["timed"] = timed
    c["clock"] = clock
    c["days"] = days
    c["multi_day"] = len(days) > 1
    c["day1"] = days[0]
    c["later_days"] = days[1:]
    c["day2"] = days[1] if len(days) > 1 else {}
    c["guide"].setdefault("dnc_langs", home.get("dnc_langs") or "English, Spanish, French, German, Arabic")
    c["guide"].setdefault("example_country", "your target country")
    c["guide"].setdefault("mixed_lang_example", "a country with two business languages: titles in both")
    c["has_launch_day"] = any(x["launch"] for x in days)
    # long-one-day: the launch session is after a break on the same date
    same = bool(cfg.get("same_day")) and c["multi_day"]   # set by a same_date format (long-one-day) or the cohort itself
    c["same_day"] = same
    pc = str(cfg.get("progress_checkin") or "").strip()
    c["checkins"] = bool(pc) and pc.lower() != "none"
    c["ld"] = ({"tonight": "in the break", "Tonight": "In the break", "tomorrow": "after the break", "Tomorrow": "After the break",
                "yesterday": "before the break", "Yesterday": "Before the break", "last_night": "in the break",
                "yesterdays": "the first session’s", "Day1": "Session 1", "Day2": "Session 2", "day1": "session 1", "day2": "session 2", "on_day1": "in session 1", "on_day2": "in session 2"} if same else
               {"tonight": "tonight", "Tonight": "Tonight", "tomorrow": "tomorrow", "Tomorrow": "Tomorrow",
                "yesterday": "yesterday", "Yesterday": "Yesterday", "last_night": "last night",
                "yesterdays": "yesterday’s", "Day1": "Day 1", "Day2": "Day 2", "day1": "day 1", "day2": "day 2", "on_day1": "on day 1", "on_day2": "on day 2"})
    if same:
        for x in days:
            x["title"] = "Session" + x["title"][3:]
    for x in days:   # the deck agenda shows "Day N" big, then only what follows it
        x["sub"] = x["title"].split(" · ", 1)[1]
    keyed = {x["key"]: x for x in days[0]["items"]}
    mins = days[0]["minutes"]
    # hands-on minutes follow the agenda unless the cohort sets them
    def span(a, b):
        return keyed[b]["off"] - keyed[a]["off"] if a in keyed and b in keyed else None
    for part, a_, b_ in (("guide", "setup", "stop"), ("deck", "start_here", "stop")):
        if not c[part].get("hands_on_minutes"):
            c[part]["hands_on_minutes"] = span(a_, b_) or c[part].get("hands_on_default", 30)
    def mark(key, fallback):
        if clock:
            return keyed[key]["at"] if key in keyed else fallback
        return f"minute {keyed[key]['off']}" if key in keyed else fallback
    c["t"] = {
        "start": days[0]["start"] if clock else "the start", "end": days[0]["end"] if clock else "the end",
        "setup": mark("setup", days[0]["start"] if clock else "the start"),
        "start_here": mark("start_here", days[0]["start"] if clock else "the start"),
        "stop": mark("stop", days[0]["end"] if clock else "the end"),
        "length_words": "one-hour" if mins == 60 else f"{mins}-minute",
    }
    d0 = days[0]["date_obj"]
    utc = utc_label(tz, d0, days[0]["start"] if timed else "12:00")
    hint = ""
    if online and clock and cfg.get("timezone_compare"):
        base = dt.datetime.combine(d0, hm(c["t"]["start_here"]).time()).replace(tzinfo=ZoneInfo(tz))
        parts = [f"{base.astimezone(ZoneInfo(z)):%H:%M} in {city_of(z)}" for z in cfg["timezone_compare"]]
        hint = f"{c['t']['start_here']} {cfg['timezone_label']} is " + ", ".join(parts)
    c["tz"] = {"label": cfg["timezone_label"], "utc": utc, "hint": hint,
               "suffix": (" " + cfg["timezone_label"]) if (online and clock) else ""}
    def when_day(x):
        return f"{day_short(x['date_obj'])}, {x['start']} to {x['end']}" if clock else f"{day_short(x['date_obj'])}, {x['minutes']} min"
    guide_when = " and ".join(when_day(x) for x in days)
    if len(days) == 1:
        deck_when = day_short(d0) + ("" if d0 in DRAFT_DATES else f" {d0.year}")
    else:
        deck_when = " and ".join(day_short(x["date_obj"]) for x in days) + ("" if d0 in DRAFT_DATES else f" {d0.year}")
    if online and clock:
        guide_when += f" {cfg['timezone_label']} ({utc})"
    c["when"] = {"guide": guide_when, "deck": deck_when}
    c["venue"] = {"guide": cfg.get("venue") or "", "deck": cfg.get("venue_deck") or ("Online" if online else cfg.get("city") or "In person")}
    c["secret"] = secrets
    # header strip (Geoffrey, 9 Dec 2026): shown only when it has session details; a strip with "Help" alone is dropped
    sh = cfg.get("show", {})
    c["strip"] = bool(sh.get("when") or (sh.get("where") and c["venue"]["guide"]) or (not online and secrets.get("wifi")))
    c["m"] = dict(market)
    if cfg.get("demo", {}).get("deck_note"):
        c["m"]["deck_note"] = cfg["demo"]["deck_note"]
    c["demo"] = cfg.get("demo", {})
    c["home"] = home
    c["d"] = data
    c["run"] = run
    eng = dict(cfg.get("engine", {}))
    eng.setdefault("timezone_line", f"{tz} ({utc})")
    c["engine"] = eng
    c.setdefault("prior", {})
    c["slug"] = cfg["slug"]
    return c


def load_dataset(folder, session_date):
    run = load_yaml(os.path.join(folder, "run.yaml"))
    def rows(name, cols):
        path = os.path.join(folder, name)
        if not os.path.exists(path):
            sys.exit(f"dataset: {path} is missing")
        with open(path, encoding="utf-8-sig") as f:   # -sig: CSVs saved by Excel start with a BOM
            r = list(csv.DictReader(f))
        if not r:
            sys.exit(f"dataset: {name} has no rows")
        miss = [c for c in cols if c not in r[0]]
        if miss:
            sys.exit(f"dataset: {name} lacks column(s) {', '.join(miss)}")
        return r
    comps = rows("companies.csv", ("company", "city", "employees", "what", "score"))
    people = rows("people.csv", ("name", "title", "company", "fit_note"))
    for i, r in enumerate(comps, 2):
        if not str(r["score"]).strip().isdigit():
            sys.exit(f"dataset: companies.csv line {i}: score '{r['score']}' is not a whole number")
    for k in ("date", "found"):
        if k not in run:
            sys.exit(f"dataset: run.yaml lacks '{k}'")
    score = {r["company"]: int(r["score"]) for r in comps}
    for p in people:
        if p["company"] not in score:
            raise SystemExit(f"dataset: person {p['name']} works at {p['company']}, not in companies.csv")
    n, np_ = len(comps), len(people)
    counts = {}
    for r in comps:
        counts[int(r["score"])] = counts.get(int(r["score"]), 0) + 1
    score_line = " · ".join(f"{counts[k]} score {k}" for k in sorted(counts, reverse=True))
    covered = {p["company"] for p in people}
    none = n - len(covered)
    people_line = f"{np_} people · " + (f"{none} {plural(none, 'company has', 'companies have')} none listed" if none else "one per company")
    linked = sum(1 for p in people if p.get("linkedin", "").strip().lower() in ("yes", "y", "1", "true", "✓"))
    for p in people:
        if any("@" in (v or "") for v in p.values()):
            raise SystemExit(f"dataset: people.csv holds an @ for {p['name']}. In the email column write yes or leave it blank: the deck is public and never shows addresses.")
        if (p.get("email") or "").strip().lower() not in ("", "yes", "y", "1", "true", "✓", "no", "n", "0", "false"):
            raise SystemExit(f"dataset: people.csv email for {p['name']} must be yes or blank.")
    emailed = sum(1 for p in people if (p.get("email") or "").strip().lower() in ("yes", "y", "1", "true", "✓"))
    shown_c, shown_p = min(7, n), min(7, np_)
    first = people[0]
    rd = dt.date.fromisoformat(str(run["date"]))
    gap = (session_date - rd).days
    run_ctx = dict(run)
    run_ctx.update({
        "date_short": f"{rd.day} {rd:%b}", "date_long": f"{rd.day} {rd:%b} {rd.year}",
        "when": "yesterday" if gap == 1 else f"on {rd.day} {rd:%b}",
        "when_paren": f"yesterday ({rd.day} {rd:%b})" if gap == 1 else f"on {rd.day} {rd:%b}",
        "age_days": gap,
    })
    d = {
        "found": str(run["found"]), "companies": str(n), "people": str(np_), "linkedin": str(linked),
        "emails": str(emailed), "has_emails": emailed > 0, "any_no_email": 0 < emailed < np_, "campaign_leads": str(emailed or np_), "no_email": str(np_ - emailed),
        "score_line": score_line, "people_line": people_line,
        "shown_companies": str(shown_c), "shown_people": str(shown_p),
        "mail_first": first["name"].split()[0], "mail_company": first["company"],
        "mail_to": f"{first['name']}, {first['company']}",
        "n5": str(counts.get(5, 0)),
        "coverage": "one per company" if (none == 0 and np_ == n) else f"at {len(covered)} of {n} companies",
    }
    credits = str(run.get("credits_spent", 0))
    blocks = {
        "company_stats": [[d["found"], "found on page 1"], [d["companies"], "pass both checks"], [d["n5"], "score 5"], [credits, "credits spent"]],
        "company_rows": [[r["company"], r["city"], r["employees"], r["what"], int(r["score"])] for r in comps[:shown_c]],
        "people_stats": [[d["companies"], "companies"], [d["people"], run.get("people_label", "finance leaders")], [d["linkedin"], "on LinkedIn"]] + ([[d["emails"], "with work email"]] if emailed else []) + [[str(run.get("credits_spent_people", credits)), "credits spent"]],
        "people_rows": [[p["name"], p["title"], p["company"], "✓ found" if (p.get("email") or "").strip().lower() in ("yes", "y", "1", "true", "✓") else ("none found" if emailed else "to find"),
                         "✓" if p.get("linkedin", "").strip().lower() in ("yes", "y", "1", "true", "✓") else "–",
                         f"Fit {score[p['company']]} · {p['fit_note']}"] for p in people[:shown_p]],
    }
    return d, run_ctx, blocks, comps, people


def fill_blocks(o, blocks):
    if isinstance(o, dict):
        return {k: fill_blocks(v, blocks) for k, v in o.items()}
    if isinstance(o, list):
        return [fill_blocks(v, blocks) for v in o]
    if isinstance(o, str):
        m = re.fullmatch(r"⟦data:(\w+)⟧", o)
        if m:
            return blocks[m.group(1)]
    return o


def qr_svg(url, label):
    q = qrcode.QRCode(border=1, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data(url); q.make(fit=True)
    mtx = q.get_matrix(); n = len(mtx)
    d = "".join(f"M{x} {y}h1v1h-1z" for y, row in enumerate(mtx) for x, v in enumerate(row) if v)
    return f'<svg viewBox="0 0 {n} {n}" xmlns="http://www.w3.org/2000/svg" shape-rendering="crispEdges" role="img" aria-label="{label}"><rect width="{n}" height="{n}" fill="#FFFFFF"/><path fill="#070E34" d="{d}"/></svg>'


def js(o):
    return json.dumps(o, ensure_ascii=False).replace("</", "<\\/")


def apply_format(cfg):
    """format: one-day | two-day (kit/formats/<id>.yaml) + dates (+ optional starts) -> sessions."""
    f = cfg.get("format")
    if not f or cfg.get("sessions"):
        return []
    fp = os.path.join(KIT, "formats", f"{f}.yaml")
    if not os.path.exists(fp):
        return [f"format '{f}': no kit/formats/{f}.yaml"]
    fy = load_yaml(fp)
    days = fy.get("sessions") or []
    dates = cfg.get("dates") or []
    if fy.get("same_date"):
        if not isinstance(dates, list) or len(dates) != 1:
            return [f"format {f} runs on one date: give dates as a list of 1 (dates: [yyyy-mm-dd])"]
        dates = dates * len(days)   # e.g. long-one-day: both sessions on the one date
        cfg["same_day"] = True
    starts = cfg.get("starts") or []
    if not isinstance(dates, list) or len(dates) != len(days):
        n = 1 if fy.get("same_date") else len(days)
        return [f"format {f} needs {n} date(s): give dates as a list of {n} (dates: [yyyy-mm-dd, ...])"]
    if starts and (not isinstance(starts, list) or len(starts) != len(days)):
        return [f"starts: give {len(days)} start times, or leave starts out"]
    out = []
    for i, d in enumerate(days):
        day = json.loads(json.dumps(d))
        day["date"] = dates[i]
        if starts:
            day["start"] = starts[i]
        out.append(day)
    cfg["sessions"] = out
    return []


def check_cohort(cfg):
    """Stop early, with a message a host can act on, on a cohort file that can't build."""
    errs = []
    for k in ("slug", "timezone", "timezone_label", "sessions"):
        if k not in cfg:
            errs.append(f"missing key '{k}' (give format + dates, or sessions; see kit/cohorts/madrid.yaml and kit/README.md)")
    if errs:
        return errs
    try:
        ZoneInfo(str(cfg["timezone"]))
    except Exception:
        errs.append(f"timezone '{cfg['timezone']}' is unknown: use a name like Europe/Madrid (pip install tzdata on Windows)")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", str(cfg["slug"])):
        errs.append(f"slug '{cfg['slug']}': use lowercase letters, digits and dashes only")
    for k in ("online", "prework"):
        if not isinstance(cfg.get(k, False), bool):
            errs.append(f"{k}: write true or false without quotes (got {cfg.get(k)!r})")
    if not cfg["sessions"]:
        errs.append("sessions: at least one day is needed")
    for i, ss in enumerate(cfg["sessions"] or [], 1):
        if "date" not in ss:
            errs.append(f"sessions day {i}: missing 'date'")
        # times are optional (Geoffrey, 7 Dec 2026): without start/end a day is shown by its length and minute marks
        if "start" in ss:
            ss["start"] = hhmm(ss["start"], f"day {i} start")
            if "end" not in ss and ss.get("minutes"):
                h, m = map(int, ss["start"].split(":")); e = h * 60 + m + int(ss["minutes"])
                ss["end"] = f"{e // 60 % 24:02d}:{e % 60:02d}"
        if "end" in ss:
            ss["end"] = hhmm(ss["end"], f"day {i} end")
        ss["timed"] = "start" in ss and "end" in ss
        if ("start" in ss) != ("end" in ss):
            errs.append(f"sessions day {i}: give both start and end (or minutes), or neither")
        if ss["timed"]:
            if ss["end"] <= ss["start"]:
                errs.append(f"sessions day {i}: end {ss['end']} is not after start {ss['start']}")
            ss["minutes"] = int((hm(ss["end"]) - hm(ss["start"])).total_seconds() // 60)
        elif not isinstance(ss.get("minutes"), int) or ss["minutes"] <= 0:
            errs.append(f"sessions day {i}: with no start and end, give minutes (the length of the day)")
        if ss.get("kind", "build") not in ("build", "launch"):
            errs.append(f"sessions day {i}: kind must be build or launch")
        if not ss.get("agenda"):
            errs.append(f"sessions day {i}: agenda is empty (use format: one-day or two-day, or copy a format's agenda)")
        for it in ss.get("agenda") or []:
            if "label" not in it or ("at" not in it and "offset" not in it):
                errs.append(f"sessions day {i}: every agenda item needs a label and an offset (or at) ({it})")
                continue
            what = f"day {i} agenda {it.get('key', it['label'])}"
            if "offset" in it:
                if not isinstance(it["offset"], int) or it["offset"] < 0:
                    errs.append(f"{what}: offset must be whole minutes from the start")
                    continue
                it["off"] = it["offset"]
                if ss["timed"]:
                    h, m = map(int, ss["start"].split(":")); t_ = h * 60 + m + it["off"]
                    it["at"] = f"{t_ // 60 % 24:02d}:{t_ % 60:02d}"
            else:
                if not ss["timed"]:
                    errs.append(f"{what}: a clock time needs the day's start and end; use offset instead")
                    continue
                it["at"] = hhmm(it["at"], what)
                it["off"] = int((hm(it["at"]) - hm(ss["start"])).total_seconds() // 60)
            if not ss["timed"]:
                it["at"] = f"min {it['off']}"
            if isinstance(ss.get("minutes"), int) and not (0 <= it["off"] <= ss["minutes"]):
                errs.append(f"{what}: {it['at']} is outside the day")
    if len({bool(x.get("timed")) for x in cfg["sessions"] or []}) > 1:
        errs.append("sessions: give start times for every day or for none")
    dates = [x.get("date") for x in cfg["sessions"] or [] if isinstance(x.get("date"), dt.date)]
    if dates != sorted(dates):
        errs.append("sessions: dates must be in order")
    elif len(dates) != len(set(dates)) and not cfg.get("same_day"):
        errs.append("sessions: two sessions on the same date: use format: long-one-day, or set same_day: true in the cohort")
    ss_ = cfg["sessions"] or []
    for a_, b_ in zip(ss_, ss_[1:]):
        if a_.get("date") == b_.get("date") and a_.get("end") and b_.get("start") and str(b_["start"]) < str(a_["end"]):
            errs.append(f"sessions: on {a_.get('date')} the next session starts at {b_['start']}, before the previous one ends at {a_['end']}")
    return errs


# ---------------------------------------------------------------- main
def inside(path, root):
    path, root = os.path.realpath(path), os.path.realpath(root)
    return os.path.commonpath([path, root]) == root


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cohort", nargs="?", default=os.path.join(KIT, "cohorts", "madrid.yaml"), help="default: kit/cohorts/madrid.yaml")
    ap.add_argument("--out", required=True, help="a folder outside this repo")
    ap.add_argument("--private", default=os.environ.get("WORKSHOP_KIT_PRIVATE"), help="private folder: secrets/, datasets/, assets/ (default $WORKSHOP_KIT_PRIVATE)")
    ap.add_argument("--secrets", help="secrets file (default <private>/secrets/<slug>.yaml)")
    ap.add_argument("--dataset", help="demo dataset folder (default <private>/datasets/<demo.dataset>)")
    ap.add_argument("--draft", action="store_true", help="render unknown values as ⟪missing⟫ instead of stopping")
    ap.add_argument("--write-event-md", action="store_true", help="also write the repo's event.md and forks/<slug>.md (strict builds only)")
    ap.add_argument("--only", default="guide,deck,event,message", help="comma list of outputs")
    a = ap.parse_args()

    # every output can hold private data (codes, real demo people, workspace links): never inside the repo
    if inside(a.out, ROOT):
        sys.exit(f"--out {a.out} is inside the public repo. Write to a private folder, for example <private>/out/<slug>.")
    if a.write_event_md and a.draft:
        sys.exit("--write-event-md needs a strict build: the repo's event.md must not get draft values.")
    cohort_path = os.path.abspath(a.cohort)
    if not os.path.exists(cohort_path):
        sys.exit(f"cohort file not found: {a.cohort}")
    cfg = deep_merge(load_yaml(os.path.join(KIT, "defaults.yaml")), load_yaml(cohort_path))
    errs = apply_format(cfg) or check_cohort(cfg)
    if errs:
        sys.exit("cohort file problems:\n- " + "\n- ".join(errs))
    # agnostic by default (Geoffrey, 7 Dec 2026): no city, date or time in published copy unless show.where / show.when
    show = cfg.setdefault("show", {})
    show.setdefault("when", False); show.setdefault("where", False)
    cfg["event"].setdefault("eyebrow", f"{cfg['event']['series']} · {cfg['event']['partner_line']}" + (f" · {cfg['city']}" if show["where"] and cfg.get("city") else ""))
    cfg["guide"].setdefault("storage_key", f"{cfg['slug']}-checks")
    cfg["deck"].setdefault("title", "GTM Sprint Deck")   # one permanent deck artifact: the title doesn't change per city
    cfg.setdefault("contact", {"audience": "the founders"})   # contact.first is optional: "Hi," without it
    out = os.path.abspath(a.out)
    priv = os.path.abspath(os.path.expanduser(a.private)) if a.private else None
    if priv and not os.path.isdir(priv):
        sys.exit(f"private folder not found: {priv}")
    def P(sub, name):
        return os.path.join(priv, sub, str(name)) if (priv and name) else None
    secrets_path = a.secrets or P("secrets", f"{cfg['slug']}.yaml")
    secrets = load_yaml(secrets_path) if secrets_path and os.path.exists(secrets_path) else {}
    if not secrets and not a.draft:
        sys.exit(f"secrets file not found: {secrets_path or '(no --private)'}. Create <private>/secrets/{cfg['slug']}.yaml (see kit/README.md) or build with --draft.")
    # artifact links (guide, question board) can open pages holding codes: keep them in the private secrets file
    if isinstance(secrets.get("links"), dict):
        cfg["links"] = deep_merge(cfg.get("links", {}), secrets["links"])
    # lean portfolio (Geoffrey, 7 Dec 2026): one permanent guide and deck, republished per cohort
    pub_path = P("", "publish.yaml")
    pub = (load_yaml(pub_path) if pub_path and os.path.exists(pub_path) else {}).get("artifacts") or {}
    cfg.setdefault("links", {})
    perm_guide = pub.get("guide.html")
    early = []
    if perm_guide:
        g = cfg["links"].get("guide")
        if not g or UNKNOWN.search(str(g)):
            cfg["links"]["guide"] = perm_guide
        elif g != perm_guide:
            early.append(f"links.guide in the secrets file ({g}) is not the permanent guide in publish.yaml ({perm_guide})")
    # required secrets must hold a real value in a strict build (a blank code ships an empty access card)
    for k in ("clay_signup_url", "clay_code", "lemlist_signup_url", "lemlist_code"):
        v = secrets.get(k)
        if v is None or not str(v).strip() or str(v).strip().upper() in ("TBD", "TODO", "XXX", "?"):
            early.append(f"secret {k} is empty or a placeholder ({v!r})")
    w = secrets.get("wifi")   # optional (Geoffrey, 7 Dec 2026): no wifi, no WiFi row
    if w is not None and str(w).strip().upper() in ("", "TBD", "TODO", "XXX", "?"):
        early.append(f"secret wifi is a placeholder ({w!r}): give the real one or remove the key")
    only = set(x.strip() for x in a.only.split(","))
    bad_only = only - {"guide", "deck", "event", "message"}
    if bad_only:
        sys.exit(f"--only: unknown output(s) {', '.join(sorted(bad_only))}; use guide, deck, event, message")
    if os.path.exists(a.out) and not os.path.isdir(a.out):
        sys.exit(f"--out {a.out} is a file: give a folder")

    demo = cfg.get("demo", {})
    def market_pack(mid, what):
        mp = os.path.join(KIT, "markets", f"{mid}.yaml")
        if not os.path.exists(mp):
            sys.exit(f"{what} '{mid}': no kit/markets/{mid}.yaml (copy one of the market packs there)")
        return load_yaml(mp)
    market = market_pack(demo["market"], "demo.market")
    home = market_pack(cfg["home_market"], "home_market") if cfg.get("home_market") else {}
    ds_path = a.dataset or P("datasets", demo.get("dataset"))
    if not ds_path or not os.path.isdir(ds_path):
        if not a.draft:
            sys.exit(f"demo dataset not found: {ds_path or '(no --private folder given)'}. Pass --private <folder> or set $WORKSHOP_KIT_PRIVATE (kit/README.md, private folder), or build with --draft for the fictional sample.")
        ds_path = os.path.join(KIT, "demo", "clausemate", "datasets", "sample-fictional")
        print("NOTE: no private demo dataset: using the FICTIONAL sample (draft only)")
    missing = set() if a.draft else None
    unknown_dates = []
    def date_of(v, what):
        try:
            return parse_date(v, missing if a.draft else set(), what)
        finally:
            if not a.draft and isinstance(v, str) and UNKNOWN.search(v):
                unknown_dates.append(f"{what} {v}")
    for i, s_ in enumerate(cfg["sessions"], 1):
        s_["date"] = date_of(s_["date"], f"sessions day {i} date")
    d0 = cfg["sessions"][0]["date"]
    real = [x["date"] for x in cfg["sessions"] if x["date"] not in DRAFT_DATES]
    if real != sorted(real):
        sys.exit("cohort file problems:\n- sessions: dates must be in order")
    data, run, blocks, comps, people = load_dataset(ds_path, d0)
    if d0 in DRAFT_DATES:
        run["when"], run["when_paren"] = f"on {run['date_short']}", f"on {run['date_short']}"
    ctx = build_context(cfg, secrets, market, home, data, run, missing)
    brand = dict(cfg.get("brand", {}))
    logos_path = P("assets", brand.get("logos"))
    if logos_path and os.path.exists(logos_path):
        lg = json.load(open(logos_path))["logos"]
        brand.update({"logo_dark": lg[brand.get("logo_dark_key", "pnp-logo-dark")], "logo_light": lg[brand.get("logo_light_key", "pnp-logo-light")]})
    else:
        if not a.draft:
            sys.exit(f"brand logos not found: {logos_path or '(no --private folder given)'}")
        brand.update({"logo_dark": "", "logo_light": ""})
    ctx["brand"] = brand
    report = [f"# Build report: {cfg['slug']}", "", f"- cohort: {a.cohort}", f"- dataset: {ds_path} (run {run['date']}, {data['companies']} companies, {data['people']} people)",
              f"- secrets: {'loaded (the guide holds the codes: keep it private)' if secrets else 'none'}", f"- mode: {'draft' if a.draft else 'strict'}"]
    if run.get("fictional"):
        report.append("- demo: FICTIONAL sample data, not the real Clay run: never present this deck")
    if run["age_days"] > 30 and d0 not in DRAFT_DATES:
        report.append(f"- WARNING: the demo run is {run['age_days']} days older than the session; before the event open the Clay tables and the lemlist draft from the deck and check they still exist (kit/README.md, dry run).")

    problems = [f"unknown value: {x}" for x in unknown_dates] + early
    if not ctx.get("timed"):
        report.append("- event.md: session times left as <...> on purpose (no start times in the cohort). The skill then says \"the time your host gave you\" and sets no stop time. Add `starts:` to the cohort to give it real times.")
    def collect(name, text, escaped=False):
        hits = set(m.group(0) for m in UNKNOWN.finditer(text) if '="' not in m.group(0))   # skip HTML tags
        if escaped:
            hits |= set(m.group(0).replace("&lt;", "<").replace("&gt;", ">") for m in UNKNOWN_ESC.finditer(text))
        hits.discard("<...>")   # event.md's header explains the <...> convention itself
        problems.extend(f"{name}: unknown value {h}" for h in sorted(hits))
        if "⟪missing" in text:
            report.append(f"- {name}: has missing values (draft)")

    def rend(src, esc=False):
        try:
            return render(src, ctx, esc=esc, missing=missing)
        except Missing as e:
            sys.exit(f"missing value: {e} (set it in the cohort file, kit/defaults.yaml or the secrets file, or build with --draft)")

    outputs = {}
    if "guide" in only:
        g = rend(open(os.path.join(KIT, "templates", "guide.html"), encoding="utf-8").read(), esc=True)
        collect("guide.html", g, escaped=True)
        outputs["guide.html"] = g
    if "deck" in only:
        rounds = json.load(open(os.path.join(KIT, "demo", demo.get("pack", "clausemate"), "rounds.json"), encoding="utf-8"))
        if data.get("has_emails"):  # as in the skill: the email lookup runs with the people search, with no question
            rounds["people"]["asks"] = []
        else:  # no email run in this dataset: the replay skips the email step
            rounds["people"]["steps2"] = [x for x in rounds["people"]["steps2"] if x[1] != "Finding work emails"]
        # Day 2 replay (two-session formats only): a made-up week of replies for the same demo campaign.
        d2_path = os.path.join(KIT, "demo", demo.get("pack", "clausemate"), "rounds-day2.json")
        ctx["has_d2_replay"] = bool(ctx.get("has_launch_day")) and os.path.exists(d2_path)
        if ctx.get("has_launch_day") and not ctx["has_d2_replay"]:
            report.append("- deck.html: no Day 2 replay (this demo pack has no rounds-day2.json)")
        if ctx["has_d2_replay"]:
            d2 = json.load(open(d2_path, encoding="utf-8"))
            exp = d2.pop("expects", None)
            want = exp.get("people") if isinstance(exp, dict) else None
            if want is None:
                problems.append("deck.html: rounds-day2.json needs \"expects\": {\"people\": N}, the lead count its story is written for")
            elif run.get("fictional"):
                report.append(f"- deck.html: Day 2 replay included; it tells its own made-up story of {want} leads (the fictional sample has {data['people']})")
            elif str(want) != str(data["people"]):
                problems.append(f"deck.html: the Day 2 replay is written for {want} leads but the demo dataset has {data['people']}: rewrite the numbers in rounds-day2.json (its stats, paths and the deck notes) or use the matching dataset")
            else:
                report.append(f"- deck.html: Day 2 replay included ({want} leads)")
            rounds.update(d2)
        # Part 3 replay (two-session formats only): the founder profile check on a made-up profile.
        p3_path = os.path.join(KIT, "demo", demo.get("pack", "clausemate"), "rounds-part3.json")
        ctx["has_p3_replay"] = bool(ctx.get("has_launch_day")) and os.path.exists(p3_path)
        if ctx["has_p3_replay"]:
            rounds.update(json.load(open(p3_path, encoding="utf-8")))
            report.append("- deck.html: Part 3 profile check replay included")
        try:
            rounds = render_obj(fill_blocks(rounds, blocks), ctx, missing)
            notes = render_obj(json.load(open(os.path.join(KIT, "templates", "deck-notes.json"), encoding="utf-8")), ctx, missing)
        except Missing as e:
            sys.exit(f"missing value: {e} (set it in the cohort file or kit/defaults.yaml, or build with --draft)")
        notes = {k: [x for x in v if x.strip()] for k, v in notes.items()}
        notes = {k: v for k, v in notes.items() if v}
        for k, extra in (cfg.get("deck", {}).get("extra_notes") or {}).items():
            notes.setdefault(k, []).extend(extra)
        s = rend(open(os.path.join(KIT, "templates", "deck.html"), encoding="utf-8").read(), esc=True)
        s = s.replace("__ROUNDS__", js(rounds)).replace("__NOTES__", js(notes))
        guide_url = cfg.get("links", {}).get("guide") or "<guide link...>"
        s = s.replace("__GUIDE_QR__", qr_svg(guide_url, "QR code to the " + cfg["guide"]["title"])).replace("__GUIDE_URL__", js(guide_url)[1:-1])
        photo = P("assets", cfg["host"].get("photo"))
        if photo and os.path.exists(photo):
            s = s.replace("__PHOTO__", "data:image/jpeg;base64," + base64.b64encode(open(photo, "rb").read()).decode())
        elif a.draft:
            s = s.replace("__PHOTO__", ""); report.append("- deck: host photo missing (draft)")
        else:
            problems.append(f"deck.html: host photo not found: {photo or '(no --private folder given)'}")
        s = s.replace("__LI_QR__", qr_svg(cfg["host"]["linkedin"], "QR code to the host's LinkedIn"))
        s = s.replace("__LOGO_DARK__", brand["logo_dark"]).replace("__LOGO_LIGHT__", brand["logo_light"])
        left = sorted(set(x for x in re.findall(r"__[A-Z_]+__", s) if x != "__proto__"))
        if left:
            sys.exit(f"deck template placeholders not filled: {', '.join(left)} (a template bug: tell the kit owner)")
        collect("deck.html", s, escaped=True)
        outputs["deck.html"] = s
    secret_values = [v for k, v in secrets.items() if isinstance(v, str) and len(v) >= 6 and k != "wifi"]
    secret_values += [v for v in (secrets.get("links") or {}).values() if isinstance(v, str) and len(v) >= 6]
    def no_secrets(name, text):
        for bad in [PROMO_PARAM, "get.lemlist.com/"] + secret_values:
            if bad in text:
                sys.exit(f"{name} would contain a promo code, promo link or private link: stopped (nothing written)")
    if "deck.html" in outputs:
        _gl = cfg.get("links", {}).get("guide")
        no_secrets("deck.html", outputs["deck.html"].replace(_gl, "") if _gl else outputs["deck.html"])
    if "event" in only:
        e = rend(open(os.path.join(KIT, "templates", "event.md"), encoding="utf-8").read())
        collect("event.md", e)
        no_secrets("event.md", e)
        outputs["event.md"] = e
    if "message" in only:
        m = rend(open(os.path.join(KIT, "templates", "host-message.md"), encoding="utf-8").read())
        collect("host-message.md", m)
        guide_link = cfg.get("links", {}).get("guide")
        no_secrets("host-message.md", m.replace(guide_link, "") if guide_link else m)
        outputs["host-message.md"] = m

    if problems and not a.draft:
        sys.exit("strict build stopped, nothing written. Fill these in the cohort or secrets file, or build with --draft:\n- " + "\n- ".join(problems))
    for x in problems:
        report.append(f"- {x} (draft)")
    if missing:
        report.append("- missing values: " + ", ".join(sorted(missing)))
    os.makedirs(out, exist_ok=True)
    for name, text in outputs.items():
        open(os.path.join(out, name), "w", encoding="utf-8").write(text)
    if a.write_event_md and "event.md" in outputs:
        if not os.path.isdir(os.path.join(ROOT, "forks")):
            sys.exit("--write-event-md: no forks/ folder in the repo")
        # git keeps the previous versions: review with git diff, undo with git checkout -- <file>
        for target in (os.path.join(ROOT, "event.md"), os.path.join(ROOT, "forks", f"{cfg['slug']}.md")):
            open(target, "w", encoding="utf-8").write(outputs["event.md"])
        report.append(f"- wrote event.md and forks/{cfg['slug']}.md in the repo: review with git diff (undo: git checkout -- event.md)")
    report.append("- wrote: " + ", ".join(outputs))
    if a.draft or run.get("fictional"):
        report.append("- NOT FOR PUBLISHING: draft build" + (" with fictional demo data" if run.get("fictional") else ""))
    else:
        for name in ("guide.html", "deck.html"):
            if name in outputs:
                url = pub.get(name)
                report.append(f"- publish {name}: new version of {url} (never a new artifact), once the previous cohort is over"
                              if url else f"- WARNING: no permanent artifact for {name} in <private>/publish.yaml: add it before publishing")

    open(os.path.join(out, "build-report.md"), "w", encoding="utf-8").write("\n".join(report) + "\n")
    print("\n".join(report))


if __name__ == "__main__":
    main()
