#!/usr/bin/env python3
"""Build a workshop's front from one cohort file.

    python3 scripts/build-kit.py kit/cohorts/<slug>.yaml --out <folder outside this repo>
        [--secrets <private secrets.yaml>] [--dataset <demo dataset folder>]
        [--draft] [--write-event-md]

Reads the cohort file (city, dates, sessions, venue, host, offers text, home market, demo market),
a private secrets file (promo links, codes, WiFi: never in this repo), a market pack per market and
the demo dataset (a real Clay + lemlist run, kept private), and writes:

    guide.html         attendee guide / access card (holds the codes: private, publish as an artifact)
    deck.html          slides + replayed demo in one page
    host-message.md    note to the local organiser with the guide link
    event.md           the engine settings the skills read (with --write-event-md also copied to the
                       repo's event.md and forks/<slug>.md)
    build-report.md    every value still unknown (<...>) and every check that ran

Strict by default: an unknown value (<...>) or a missing secret stops the build. --draft renders
them visibly as ⟪missing: key⟫ so a draft can be reviewed. See kit/README.md.
"""
import argparse, base64, csv, datetime as dt, html, json, os, re, sys

try:
    import yaml
except ImportError:
    sys.exit("needs PyYAML: pip install pyyaml")
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = os.path.join(ROOT, "kit")
UNKNOWN = re.compile(r"<[^<>\n]*\.\.\.[^<>\n]*>")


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


def truthy(v):
    return bool(v) and not (isinstance(v, str) and UNKNOWN.search(v) and False)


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
                    v = v.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                    v = v.replace("&amp;amp;", "&amp;")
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
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def rel(base, p):
    if not p:
        return None
    p = os.path.expanduser(str(p))
    return p if os.path.isabs(p) else os.path.normpath(os.path.join(os.path.dirname(base), p))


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
        d = dt.date.today() + dt.timedelta(days=len(DRAFT_DATES) + 30)
        DRAFT_DATES.add(d)
        return d
    return dt.date.fromisoformat(str(v))


def hm(s):
    return dt.datetime.strptime(str(s), "%H:%M")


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
def build_context(cfg, cohort_path, secrets, market, home, data, run, assets_ok, missing):
    c = dict(cfg)
    online = bool(cfg.get("online"))
    c["online"] = online
    c["p"] = PHRASES[online]
    tz = cfg["timezone"]
    days = []
    for i, s in enumerate(cfg["sessions"]):
        d = parse_date(s["date"], missing)
        items = []
        for it in s.get("agenda", []):
            a, b = it.get("at"), None
            items.append({
                "key": it.get("key", ""), "at": it["at"], "label": it["label"],
                "flex": it.get("flex", it.get("minutes", 15)), "acc": bool(it.get("acc", it.get("key") == "start_here")),
                "aria": it.get("aria", DEFAULT_ARIA.get(it.get("key"), str(it["label"]).lower())),
            })
        mins = int((hm(s["end"]) - hm(s["start"])).total_seconds() // 60)
        days.append({
            "n": i + 1, "date": "<date...>" if d in DRAFT_DATES else d.isoformat(), "date_obj": d, "start": s["start"], "end": s["end"],
            "kind": s.get("kind", "build"), "items": items, "minutes": mins,
            "aria": ", ".join(f"{x['at']} {x['aria']}" for x in items),
            "title": f"Day {i + 1} · {day_short(d)}, {s['start']} to {s['end']}",
            "notes_html": s.get("notes_html", ""),
        })
    c["days"] = days
    c["multi_day"] = len(days) > 1
    c["day1"] = days[0]
    c["later_days"] = days[1:]
    keyed = {x["key"]: x["at"] for x in days[0]["items"]}
    mins = days[0]["minutes"]
    c["t"] = {
        "start": days[0]["start"], "end": days[0]["end"],
        "setup": keyed.get("setup", days[0]["start"]), "start_here": keyed.get("start_here", days[0]["start"]),
        "stop": keyed.get("stop", days[0]["end"]),
        "length_words": "one-hour" if mins == 60 else f"{mins}-minute",
    }
    d0 = days[0]["date_obj"]
    utc = utc_label(tz, d0, days[0]["start"])
    hint = ""
    if online and cfg.get("timezone_compare"):
        base = dt.datetime.combine(d0, hm(c["t"]["start_here"]).time()).replace(tzinfo=ZoneInfo(tz))
        parts = [f"{base.astimezone(ZoneInfo(z)):%H:%M} in {city_of(z)}" for z in cfg["timezone_compare"]]
        hint = f"{c['t']['start_here']} {cfg['timezone_label']} is " + ", ".join(parts)
    c["tz"] = {"label": cfg["timezone_label"], "utc": utc, "hint": hint,
               "suffix": (" " + cfg["timezone_label"]) if online else ""}
    if len(days) == 1:
        guide_when = f"{day_short(d0)}, {days[0]['start']} to {days[0]['end']}"
        deck_when = day_short(d0) + ("" if d0 in DRAFT_DATES else f" {d0.year}")
    else:
        guide_when = " and ".join(f"{day_short(x['date_obj'])}, {x['start']} to {x['end']}" for x in days)
        deck_when = " and ".join(day_short(x["date_obj"]) for x in days) + f" {d0.year}"
    if online:
        guide_when += f" {cfg['timezone_label']} ({utc})"
    c["when"] = {"guide": guide_when, "deck": deck_when}
    c["venue"] = {"guide": cfg["venue"], "deck": cfg.get("venue_deck") or ("Online" if online else cfg["city"])}
    c["secret"] = secrets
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
    with open(os.path.join(folder, "companies.csv"), encoding="utf-8") as f:
        comps = list(csv.DictReader(f))
    with open(os.path.join(folder, "people.csv"), encoding="utf-8") as f:
        people = list(csv.DictReader(f))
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
        "score_line": score_line, "people_line": people_line,
        "shown_companies": str(shown_c), "shown_people": str(shown_p),
        "mail_first": first["name"].split()[0], "mail_company": first["company"],
        "mail_to": f"{first['name']}, {first['company']}",
        "n5": str(counts.get(5, 0)),
    }
    credits = str(run.get("credits_spent", 0))
    blocks = {
        "company_stats": [[d["found"], "found on page 1"], [d["companies"], "pass both checks"], [d["n5"], "score 5"], [credits, "credits spent"]],
        "company_rows": [[r["company"], r["city"], r["employees"], r["what"], int(r["score"])] for r in comps[:shown_c]],
        "people_stats": [[d["companies"], "companies"], [d["people"], run.get("people_label", "finance leaders")], [d["linkedin"], "on LinkedIn"], [credits, "credits spent"]],
        "people_rows": [[p["name"], p["title"], p["company"], p.get("email", "to find") or "to find",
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
    import qrcode
    q = qrcode.QRCode(border=1, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data(url); q.make(fit=True)
    mtx = q.get_matrix(); n = len(mtx)
    d = "".join(f"M{x} {y}h1v1h-1z" for y, row in enumerate(mtx) for x, v in enumerate(row) if v)
    return f'<svg viewBox="0 0 {n} {n}" xmlns="http://www.w3.org/2000/svg" shape-rendering="crispEdges" role="img" aria-label="{label}"><rect width="{n}" height="{n}" fill="#FFFFFF"/><path fill="#070E34" d="{d}"/></svg>'


def js(o):
    return json.dumps(o, ensure_ascii=False).replace("</", "<\\/")


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cohort")
    ap.add_argument("--out", required=True)
    ap.add_argument("--private", default=os.environ.get("WORKSHOP_KIT_PRIVATE"), help="private folder: secrets/, datasets/, assets/ (default $WORKSHOP_KIT_PRIVATE)")
    ap.add_argument("--secrets")
    ap.add_argument("--dataset")
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--write-event-md", action="store_true")
    ap.add_argument("--only", default="guide,deck,event,message", help="comma list of outputs")
    a = ap.parse_args()

    cohort_path = os.path.abspath(a.cohort)
    cfg = deep_merge(load_yaml(os.path.join(KIT, "defaults.yaml")), load_yaml(cohort_path))
    cfg["event"].setdefault("eyebrow", f"{cfg['event']['series']} · {cfg['event']['partner_line']} · {cfg['city']}")
    cfg["guide"].setdefault("storage_key", f"{cfg['slug']}-checks")
    cfg["deck"].setdefault("title", f"GTM Sprint {cfg['city']} Deck")
    cfg.setdefault("contact", {"first": "<organiser first name...>", "audience": "the founders"})
    out = os.path.abspath(a.out)
    priv = os.path.abspath(os.path.expanduser(a.private)) if a.private else None
    def P(sub, name):
        return os.path.join(priv, sub, str(name)) if (priv and name) else None
    secrets_path = a.secrets or P("secrets", f"{cfg['slug']}.yaml")
    if os.path.commonpath([out, ROOT]) == ROOT and not a.draft:
        sys.exit("--out is inside the public repo: the guide holds promo codes. Write to a private folder (or use --draft without --secrets).")
    secrets = load_yaml(secrets_path) if secrets_path and os.path.exists(secrets_path) else {}
    if secrets and os.path.commonpath([out, ROOT]) == ROOT:
        sys.exit("refusing to write a guide with secrets inside the public repo")
    # artifact links (guide, question board) can open pages holding codes: keep them in the private secrets file
    if isinstance(secrets.get("links"), dict):
        cfg["links"] = deep_merge(cfg.get("links", {}), secrets["links"])
    os.makedirs(out, exist_ok=True)
    only = set(a.only.split(","))

    demo = cfg.get("demo", {})
    market = load_yaml(os.path.join(KIT, "markets", f"{demo['market']}.yaml"))
    home = load_yaml(os.path.join(KIT, "markets", f"{cfg['home_market']}.yaml"))
    ds_path = a.dataset or P("datasets", demo.get("dataset"))
    if not ds_path or not os.path.isdir(ds_path):
        if not a.draft:
            sys.exit(f"demo dataset folder not found: {ds_path}")
        ds_path = os.path.join(KIT, "demo", "clausemate", "datasets", "sample-fictional")
        print("NOTE: no private demo dataset: using the FICTIONAL sample (draft only)")
    missing = set() if a.draft else None
    d0 = parse_date(cfg["sessions"][0]["date"], missing)
    for s_ in cfg["sessions"]:
        s_["date"] = d0 if s_ is cfg["sessions"][0] else parse_date(s_["date"], missing)
    data, run, blocks, comps, people = load_dataset(ds_path, d0)
    if d0 in DRAFT_DATES:
        run["when"], run["when_paren"] = f"on {run['date_short']}", f"on {run['date_short']}"
    ctx = build_context(cfg, cohort_path, secrets, market, home, data, run, True, missing)
    brand = dict(cfg.get("brand", {}))
    logos_path = P("assets", brand.get("logos"))
    if logos_path and os.path.exists(logos_path):
        lg = json.load(open(logos_path))["logos"]
        brand.update({"logo_dark": lg[brand.get("logo_dark_key", "pnp-logo-dark")], "logo_light": lg[brand.get("logo_light_key", "pnp-logo-light")]})
    else:
        if not a.draft:
            sys.exit(f"brand logos not found: {logos_path}")
        brand.update({"logo_dark": "", "logo_light": ""})
    ctx["brand"] = brand
    report = [f"# Build report: {cfg['slug']}", "", f"- cohort: {a.cohort}", f"- dataset: {ds_path} (run {run['date']}, {data['companies']} companies, {data['people']} people)",
              f"- secrets: {'loaded' if secrets else 'none'}", f"- mode: {'draft' if a.draft else 'strict'}"]
    if run["age_days"] > 30:
        report.append(f"- WARNING: the demo run is {run['age_days']} days older than the session; check the Clay tables and lemlist draft still exist (kit/README.md, dry run).")

    def strict_check(name, text):
        hits = sorted(set(m.group(0) for m in UNKNOWN.finditer(text)))
        if hits and not a.draft:
            sys.exit(f"{name}: unknown values left ({', '.join(hits)}). Fill them in the cohort file or build with --draft.")
        if "⟪missing" in text:
            report.append(f"- {name}: has missing values (draft)")

    wrote = []
    if "guide" in only:
        tpl = open(os.path.join(KIT, "templates", "guide.html"), encoding="utf-8").read()
        g = render(tpl, ctx, esc=True, missing=missing)
        strict_check("guide.html", g)
        open(os.path.join(out, "guide.html"), "w", encoding="utf-8").write(g); wrote.append("guide.html")
    if "deck" in only:
        tpl = open(os.path.join(KIT, "templates", "deck.html"), encoding="utf-8").read()
        rounds = json.load(open(os.path.join(KIT, "demo", demo.get("pack", "clausemate"), "rounds.json"), encoding="utf-8"))
        rounds = render_obj(fill_blocks(rounds, blocks), ctx, missing)
        notes = render_obj(json.load(open(os.path.join(KIT, "templates", "deck-notes.json"), encoding="utf-8")), ctx, missing)
        notes = {k: [x for x in v if x.strip()] for k, v in notes.items()}
        for k, extra in (cfg.get("deck", {}).get("extra_notes") or {}).items():
            notes.setdefault(k, []).extend(extra)
        s = render(tpl, ctx, esc=True, missing=missing)
        s = s.replace("__ROUNDS__", js(rounds)).replace("__NOTES__", js(notes))
        guide_url = cfg.get("links", {}).get("guide") or "<guide link...>"
        s = s.replace("__GUIDE_QR__", qr_svg(guide_url, "QR code to the GTM Sprint Guide")).replace("__GUIDE_URL__", guide_url)
        photo = P("assets", cfg["host"].get("photo"))
        if photo and os.path.exists(photo):
            s = s.replace("__PHOTO__", "data:image/jpeg;base64," + base64.b64encode(open(photo, "rb").read()).decode())
        elif a.draft:
            s = s.replace("__PHOTO__", ""); report.append("- deck: host photo missing (draft)")
        else:
            sys.exit(f"host photo not found: {photo}")
        s = s.replace("__LI_QR__", qr_svg(cfg["host"]["linkedin"], "QR code to the GTM Sprint Guide"))
        s = s.replace("__LOGO_DARK__", brand["logo_dark"]).replace("__LOGO_LIGHT__", brand["logo_light"])
        left = [x for x in re.findall(r"__[A-Z_]+__", s) if x != "__proto__"]
        assert not left, left
        strict_check("deck.html", s)
        open(os.path.join(out, "deck.html"), "w", encoding="utf-8").write(s); wrote.append("deck.html")
    if "event" in only:
        e = render(open(os.path.join(KIT, "templates", "event.md"), encoding="utf-8").read(), ctx, missing=missing)
        for bad in ("promoCode=", (secrets or {}).get("clay_code"), (secrets or {}).get("lemlist_code")):
            if bad and bad in e:
                sys.exit("event.md would contain a promo code: stopped")
        open(os.path.join(out, "event.md"), "w", encoding="utf-8").write(e); wrote.append("event.md")
        if a.write_event_md:
            open(os.path.join(ROOT, "event.md"), "w", encoding="utf-8").write(e)
            open(os.path.join(ROOT, "forks", f"{cfg['slug']}.md"), "w", encoding="utf-8").write(e)
            report.append(f"- wrote event.md and forks/{cfg['slug']}.md in the repo")
    if "message" in only:
        m = render(open(os.path.join(KIT, "templates", "host-message.md"), encoding="utf-8").read(), ctx, missing=missing)
        open(os.path.join(out, "host-message.md"), "w", encoding="utf-8").write(m); wrote.append("host-message.md")
    if missing:
        report.append("- missing values: " + ", ".join(sorted(missing)))
    report.append("- wrote: " + ", ".join(wrote))
    open(os.path.join(out, "build-report.md"), "w", encoding="utf-8").write("\n".join(report) + "\n")
    print("\n".join(report))


if __name__ == "__main__":
    main()
