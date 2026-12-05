#!/usr/bin/env python3
"""Build the Impact Business Solutions site from data.py and shell.html.

Usage: python3 -I build.py <out_dir> [--local-font <woff2>] [--local-three <three.min.js>]

The two --local options are for the offline preview build only: the published
build links the font from Google Fonts and three.js from cdnjs.
"""
import html
import os
import pathlib
import re
import sys
import unicodedata

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data as D  # noqa: E402
import bring as BR  # noqa: E402

LANG = os.environ.get("IBS_LANG", "en")   # "es" builds the Spanish page (es/index.html); see es.py
if LANG == "es":
    import es as ES  # noqa: E402
    ES.apply(D, BR)


def _(text):
    """English text, or its Spanish version on the Spanish page."""
    return ES.t(text) if LANG == "es" else text


def typo(s):
    return s.replace("'", "’")


def esc(s):
    return html.escape(typo(s), quote=False)


def attr(s):
    return html.escape(s, quote=True)


def money(n):
    return "$" + format(n, ",")


def span(lo, hi):
    return f"{money(lo)}–{money(hi)}"


def join(parts, word="and"):
    if len(parts) == 1:
        return parts[0]
    return ", ".join(parts[:-1]) + f" {_(word)} " + parts[-1]


def hay(*parts):
    s = " ".join(p for p in parts if p).lower()
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))   # "resenas" finds "reseñas"
    for a, b in (("“", '"'), ("”", '"'), ("’", "'")):
        s = s.replace(a, b)
    return s


def pct(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")


def icon(name):
    return f'<svg class="ico" aria-hidden="true"><use href="#i-{name}"/></svg>'


AREA_NAME = {a[0]: a[1] for a in D.AREAS}
ONE = {s[0]: s for s in D.ONE_TIME}
MON = {m[0]: m for m in D.MONTHLY}

# One-time service -> the monthly services that build on it
follow = {}
for m in D.MONTHLY:
    for key in m[7]:
        if not key.startswith("M"):
            follow.setdefault(int(key), []).append(m[0])

# Service key ("23" or "M3") -> bundles that include it
in_bundle = {}
for b in D.BUNDLES:
    for key in b[7]:
        in_bundle.setdefault(key, []).append(b[0])

BUNDLE_SHORT = {b[0]: b[1].split(" (")[0] for b in D.BUNDLES}


def short(name):
    """Name without its bracketed detail, for cross-references."""
    return name.split(" (")[0]


def part_name(key):
    return MON[int(key[1:])][2] if key.startswith("M") else ONE[int(key)][2]


def ref(key):
    if key.startswith("M"):
        n = int(key[1:])
        return f'<a href="#m{n}">M{n} {esc(short(MON[n][2]))}</a>'
    n = int(key)
    return f'<a href="#s{n}">{n} {esc(short(ONE[n][2]))}</a>'


def bref(n):
    return f'<a href="#b{n}">B{n} {esc(BUNDLE_SHORT[n])}</a>'


# ---------- Graphics that are drawn from the numbers ----------

ONE_SCALE = max(s[4] for s in D.ONE_TIME)   # the dearest one-time service tops out here
MON_SCALE = max(m[4] for m in D.MONTHLY)    # the dearest monthly service tops out here
BARS = {}         # class -> (left %, width %)


def pbar(lo, hi, monthly=False):
    """A small meter under a price: where the range sits among all the prices."""
    scale = MON_SCALE if monthly else ONE_SCALE
    assert 0 < lo < hi <= scale, (lo, hi)
    name = f"{'pm' if monthly else 'pb'}-{lo}-{hi}"
    BARS[name] = (100 * lo / scale, 100 * (hi - lo) / scale)
    return f'<span class="pbar {name}" aria-hidden="true"></span>'


def saved(lo, hi, slo, shi, monthly):
    assert 0 < slo - lo <= shi - hi
    return span(slo - lo, shi - hi) + (_(" a month") if monthly else "")


def compare(sep, bundle, save, tag="dl"):
    """A bundle's price in three labelled lines: the parts bought separately, the bundle, and the saving."""
    row = "span" if tag == "span" else "div"
    dt, dd = ("span", "span") if tag == "span" else ("dt", "dd")
    return (
        f'<{tag} class="cmp">'
        f'<{row}><{dt}>{_("Separately")}</{dt}><{dd}>{sep}</{dd}></{row}>'
        f'<{row} class="cmp-bun"><{dt}>{_("As a bundle")}</{dt}><{dd}><strong>{bundle}</strong></{dd}></{row}>'
        f'<{row} class="cmp-save"><{dt}>{_("You save")}</{dt}><{dd}>{save}</{dd}></{row}>'
        f"</{tag}>"
    )


def gen_css():
    out = [".pb-key::after{left:18%;width:34%}"]
    tallest = max(sum(1 for s in D.ONE_TIME if s[3] == v) for v in {s[3] for s in D.ONE_TIME})
    out += [f".stack i:nth-child({n}){{transition-delay:{n * 14}ms}}" for n in range(1, tallest + 1)]
    for name, (left, width) in sorted(BARS.items()):
        out.append(f".{name}::after{{left:{pct(left)}%;width:{pct(width)}%}}")
    return "\n".join(out)


# ---------- Services ----------

HAYS = []


BRING = {}
for _phrase, _keys in BR.BRING:
    for _k in _keys.split():
        BRING.setdefault(_k, []).append(_phrase)
if getattr(D, "BRING_BY_KEY", None):      # a catalog published from the operations sheet carries its own lists
    BRING = D.BRING_BY_KEY


DEV_NOTE = typo(_("This service is in development and can't be ordered yet. The price shown is an indicative range, "
                "not an offer or a quote, and there is no delivery date."))


def listing(el_id, key, lo, hi, id_html, name, price_html, problem, get, also, haystack):
    HAYS.append(haystack)
    blurb = (f"<b>{esc(problem)}</b> " if problem else "") + esc(get)
    vh = f'<span class="vh">: {esc(short(name))}</span>'
    bring = "".join(f"<li>{esc(p)}</li>" for p in BRING[key])
    also_html = f'\n          <p class="also">{" ".join(also)}</p>' if also else ""
    dev = D.STATUS.get(key) == "in_development"
    status = ' data-status="in_development"' if dev else ""
    if dev:
        price_html = f'<small class="ind">{_("Indicative")}</small> ' + price_html + f'<span class="st-dev">{_("In development")}</span>'
    dev_note = f'\n          <p class="dev-note">{esc(DEV_NOTE)}</p>' if dev else ""
    pick = (f'<a class="ask-svc" href="#book" data-ask="{key}">{_("Ask about this service")}{vh}</a>' if dev else
            f'<button class="pick" type="button" data-pick="{key}" aria-pressed="false"><span>{_("Add to cart")}</span>{vh}</button>')
    return (
        f'      <li class="listing" id="{el_id}" data-hay="{attr(haystack)}" data-key="{key}" data-lo="{lo}" data-hi="{hi}"{status}>\n'
        f"        {id_html}\n"
        f"        <h3>{esc(name)}</h3>\n"
        f'        <p class="price">{price_html}</p>\n'
        f'        <p class="blurb">{blurb}</p>\n'
        f'        <p class="acts">{pick}'
        f'<button class="tog" type="button" aria-expanded="false" aria-controls="d-{el_id}">{_("Details")}{vh}</button></p>\n'
        f'        <div class="det" id="d-{el_id}" hidden>{dev_note}\n'
        f"          <p><b>{_('You bring')}</b></p>\n"
        f"          <ul>{bring}</ul>{also_html}\n"
        f"        </div>\n"
        f"      </li>"
    )


def one_time_li(s):
    n, area, name, lo, hi, unit, problem, get = s
    also = []
    if n in D.ONE_BUILDS:
        also.append(_("Builds on ") + join([ref(k) for k in D.ONE_BUILDS[n]]) + ".")
    if n in follow:
        also.append(_("Keep it going with ") + join([ref(f"M{m}") for m in follow[n]], "or") + ".")
    if str(n) in in_bundle:
        also.append(_("Costs less in ") + join([bref(b) for b in in_bundle[str(n)]]) + ".")
    price = span(lo, hi) + (f" <small>{esc(unit)}</small>" if unit else "") + pbar(lo, hi)
    id_html = f'<span class="id"><span class="vh">{_("Service ")}</span>{n}</span>'
    h = hay(str(n), name, problem, get, AREA_NAME[area], _("one-time service"))
    return listing(f"s{n}", str(n), lo, hi, id_html, name, price, problem, get, also, h)


def monthly_li(m):
    n, area, name, lo, hi, problem, get, builds = m
    also = []
    if builds:
        also.append(_("Builds on ") + join([ref(k) for k in builds]) + ".")
    if f"M{n}" in in_bundle:
        also.append(_("Costs less in ") + join([bref(b) for b in in_bundle[f"M{n}"]]) + ".")
    price = span(lo, hi) + f" <small>{_('a month')}</small>" + pbar(lo, hi, True)
    id_html = f'<span class="id m"><span class="vh">{_("Monthly service ")}</span>M{n}</span>'
    h = hay(f"m{n}", name, problem, get, AREA_NAME[area], _("monthly service every month"))
    return listing(f"m{n}", f"M{n}", lo, hi, id_html, name, price, problem, get, also, h)


def section(sec_id, icon_name, title, intro, body):
    return (
        f'    <section class="sec" id="{sec_id}" data-group aria-labelledby="h-{sec_id}">\n'
        f'      <header class="sec-head">\n'
        f'        <span class="sec-ico">{icon(icon_name)}</span>\n'
        f'        <h2 class="d" id="h-{sec_id}">{esc(title)}</h2>\n'
        f"        <p>{esc(intro)}</p>\n"
        f"      </header>\n"
        f"{body}\n"
        f"    </section>"
    )


# ---------- Areas with a page of their own ----------

NUMBER_WORDS = dict(enumerate(_("zero one two three four five six seven eight nine ten eleven twelve").split()))


def area_href(aid):
    """Where an area's tile and tab lead: its own page, or its section on the Services page."""
    return D.OWN_PAGES[aid][0] if aid in D.OWN_PAGES else aid


def pointer(aid, aname, intro, view, rows):
    """On the Services page, where an area with its own page would be listed: a short section that leads there."""
    return (
        f'    <section class="sec away" id="to-{view}" data-spy aria-labelledby="h-to-{view}">\n'
        f'      <header class="sec-head">\n'
        f'        <span class="sec-ico">{icon(aid)}</span>\n'
        f'        <h2 class="d" id="h-to-{view}">{esc(aname)}</h2>\n'
        f"        <p>{esc(intro)} {_('Services {a} to {b} have a page of their own.').format(a=rows[0][0], b=rows[-1][0])}</p>\n"
        f"      </header>\n"
        f'      <p class="away-go"><a class="btn" href="#{view}">{_("See {name}").format(name=esc(aname))}</a></p>\n'
        f"    </section>"
    )


def own_page(view, title, lede, sec):
    """A page for one area, built from the same section and listings as the areas on the Services page."""
    return (
        f"<!-- {esc(title)} -->\n"
        f'<section class="view" id="{view}" data-view>\n'
        '  <div class="page-head">\n'
        '    <div class="wrap">\n'
        f'      <h1 class="d" tabindex="-1">{esc(title)}</h1>\n'
        f"      <p>{esc(lede)}</p>\n"
        "    </div>\n"
        "  </div>\n"
        '  <div class="wrap">\n'
        f"{sec}\n"
        f'    <p class="after">{_("Buying several? Every one-time service, these included, is part of <a href=\"#b1\">B1 Turnkey</a> at 10–20% less than buying each one.")}</p>\n'
        "  </div>\n"
        "</section>"
    )


# ---------- Bundles ----------

def part_chip(key):
    if key.startswith("M"):
        n = int(key[1:])
        return f'          <li><a href="#m{n}"><b>M{n}</b> {esc(short(MON[n][2]))}</a></li>'
    n = int(key)
    return f'          <li><a href="#s{n}"><b>{n}</b> {esc(short(ONE[n][2]))}</a></li>'


def ad(n, name, pitch, parts_html, bars, price_html, saved_text, sep_text, haystack, wide=False, data="", btn=""):
    cls = "ad wide" if wide else "ad"
    label = typo(f"B{n} {short(name)}")
    return (
        f'      <li class="{cls}" id="b{n}" data-hay="{attr(haystack)}" data-label="{attr(label)}"{data}>\n'
        f'        <span class="id b"><span class="vh">{_("Bundle ")}</span>B{n}</span>\n'
        f"        <h3>{esc(name)}</h3>\n"
        f'        <p class="pitch">{esc(pitch)}</p>\n'
        f'        <ul class="parts" aria-label="{_("Included services")}">\n{parts_html}\n        </ul>\n'
        f"        {compare(sep_text, price_html, saved_text)}\n{btn}"
        f"      </li>"
    )


def bundle_li(b):
    n, name, lo, hi, slo, shi, monthly, parts, pitch = b
    per = _(" a month") if monthly else ""
    price = span(lo, hi) + (f" <small>{_('a month')}</small>" if monthly else "")
    sep = f"{span(slo, shi)}{per}"
    parts_html = "\n".join(part_chip(k) for k in parts)
    names = " ".join(part_name(k) for k in parts)
    h = hay(f"b{n}", name, pitch, names, "bundle", "monthly" if monthly else "one-time")
    data = (f' data-parts="{" ".join(parts)}" data-lo="{lo}" data-hi="{hi}" data-slo="{slo}" data-shi="{shi}"'
            + (" data-monthly" if monthly else ""))
    btn = (f'        <p class="acts"><button class="pick" type="button" data-bundle="b{n}" aria-pressed="false">'
           f'<span>{_("Add all to cart")}</span><span class="vh">: {esc(short(name))}</span></button></p>\n')
    return ad(n, name, pitch, parts_html, "", price,
              saved(lo, hi, slo, shi, monthly), sep, h, data=data, btn=btn)


def turnkey_li():
    t = D.TURNKEY
    n_one = len(D.ONE_TIME)
    price = f"<small>{_('About')}</small> {span(t['low'], t['high'])}"
    sep = f"{span(t['sep_low'], t['sep_high'])} <small>{_('if all {n} apply').format(n=n_one)}</small>"
    parts_html = f'          <li><a href="#services"><b>1–{n_one}</b> {_("Every one-time service that fits")}</a></li>'
    h = hay("b1", t["name"], t["pitch"], _("bundle one-time everything"))
    save = f"{_('About')} {saved(t['low'], t['high'], t['sep_low'], t['sep_high'], False)}"
    note = ""
    if D.STATUS.get(f"B{t['id']}") == "in_development":
        price = price.replace(f"<small>{_('About')}</small>", f"<small>{_('Indicative')}</small>")
        save = save.replace(_("About"), _("Indicative"))
        note = (f'        <p class="dev-note"><span class="st-dev">{_("In development")}</span>'
                + esc(typo(_("Turnkey includes the AI systems services, which are in development, so it can't be ordered yet. "
                "Its prices are indicative ranges, not an offer or a quote, and it has no delivery date."))) + "</p>\n"
                + f'        <p><a class="ask-svc" href="#book" data-ask="B{t["id"]}">{_("Ask about Turnkey")}</a></p>\n')
    return ad(t["id"], t["name"], t["pitch"], parts_html, "", price, save, sep, h, wide=True, btn=note)


def mini_li(b):
    """A bundle as a small card on the home page."""
    n, name, lo, hi, slo, shi, monthly, parts, _pitch = b
    names = join([esc(short(part_name(k))) for k in parts])
    return (
        f'        <li><a class="mini" href="#b{n}">\n'
        f'          <span class="id b"><span class="vh">{_("Bundle ")}</span>B{n}</span>\n'
        f'          <h3 class="d">{esc(short(name))}</h3>\n'
        f"          <p>{names}.</p>\n"
        f'          {compare(span(slo, shi), span(lo, hi), saved(lo, hi, slo, shi, monthly), tag="span")}\n'
        f"        </a></li>"
    )


# ---------- Monthly plans ----------

def plan_card(n):
    _n, area, name, lo, hi, problem, get, builds = MON[n]
    notes = []
    if builds:
        notes.append(_("Builds on ") + join([ref(k) for k in builds]) + ".")
    if f"M{n}" in in_bundle:
        notes.append(_("Costs less in ") + join([bref(b) for b in in_bundle[f"M{n}"]]) + ".")
    notes_html = f'\n          <p class="plan-also">{" ".join(notes)}</p>' if notes else ""
    lead = f"<b>{esc(problem)}</b> " if problem else ""
    return (
        f'        <li class="plan">\n'
        f'          <span class="id m"><span class="vh">{_("Monthly service ")}</span>M{n}</span>\n'
        f'          <p class="plan-pr">{span(lo, hi)}<small>{_("a month")}</small></p>\n'
        f'          <h3 class="d">{esc(name)}</h3>\n'
        f'          <p class="plan-get">{lead}<span class="vh">{_("Every month: ")}</span>{esc(get)}</p>{notes_html}\n'
        f'          <p class="plan-act"><button class="pick" type="button" data-pick="M{n}" data-on="{_("In my month")}" '
        f'data-off="{_("Add to my month")}" aria-pressed="false"><span>{_("Add to my month")}</span>'
        f'<span class="vh">: {esc(short(name))}</span></button></p>\n'
        f"        </li>"
    )


def plan_groups():
    out = []
    for i, (title, line, ids) in enumerate(D.PLAN_GOALS, 1):
        out.append(
            f'    <section class="goal" aria-labelledby="goal-{i}">\n'
            f'      <div class="goal-head"><h2 class="d" id="goal-{i}">{esc(title)}</h2><p>{esc(line)}</p></div>\n'
            f'      <ul class="plans">\n' + "\n".join(plan_card(n) for n in ids) + "\n      </ul>\n"
            f"    </section>"
        )
    return "\n".join(out)


def plan_sets():
    out = []
    for n, name, lo, hi, slo, shi, monthly, parts, pitch in D.BUNDLES:
        if not monthly:
            continue
        chips = "".join(f'<li><span class="id m">{k}</span> {esc(short(part_name(k)))}</li>' for k in parts)
        out.append(
            f'        <li class="set">\n'
            f'          <span class="id b"><span class="vh">{_("Bundle ")}</span>B{n}</span>\n'
            f'          <h3 class="d">{esc(name)}</h3>\n'
            f'          <p class="pitch">{esc(pitch)}</p>\n'
            f'          <ul class="set-parts" aria-label="{_("Included plans")}">{chips}</ul>\n'
            f'          {compare(span(slo, shi) + _(" a month"), span(lo, hi) + "<small>" + _(" a month") + "</small>", saved(lo, hi, slo, shi, True))}\n'
            f'          <p class="plan-act"><button class="pick" type="button" data-bundle="b{n}" data-on="{_("In my month")}" '
            f'data-off="{_("Add the set to my month")}" aria-pressed="false"><span>{_("Add the set to my month")}</span>'
            f'<span class="vh">: {esc(short(name))}</span></button></p>\n'
            f"        </li>"
        )
    assert len(out) == 2
    return "\n".join(out)


# ---------- Home ----------

def area_tile(aid, aname, intro):
    ones = sum(1 for s in D.ONE_TIME if s[1] == aid)
    mons = sum(1 for m in D.MONTHLY if m[1] == aid)
    count = _("{n} one-time").format(n=ones) + (_(", {n} monthly").format(n=mons) if mons else "")
    dots = "<i></i>" * ones + '<i class="m"></i>' * mons
    return (
        f'        <li><a class="area" href="#{area_href(aid)}">\n'
        f"          {icon(aid)}\n"
        f'          <h3 class="d">{esc(aname)}</h3>\n'
        f'          <p class="intro">{esc(intro)}</p>\n'
        f'          <p class="num">{count}</p>\n'
        f'          <span class="dots" aria-hidden="true">{dots}</span>\n'
        f"        </a></li>"
    )


BUNDLE_DOT = '<i class="b"></i>'


def bundles_tile(n_bundles):
    return (
        '        <li><a class="area inv" href="#bundles">\n'
        f'          {icon("bundle")}\n'
        f'          <h3 class="d">{_("Bundles")}</h3>\n'
        f'          <p class="intro">{_("Services sold together for less.")}</p>\n'
        f'          <p class="num">{_("{n} bundles, 10–20% off").format(n=n_bundles)}</p>\n'
        f'          <span class="dots" aria-hidden="true">{BUNDLE_DOT * n_bundles}</span>\n'
        "        </a></li>"
    )


def histogram():
    """One dot per one-time service, stacked at the price it starts from."""
    lows = sorted({s[3] for s in D.ONE_TIME})
    counts = [sum(1 for s in D.ONE_TIME if s[3] == v) for v in lows]
    assert len(lows) == 7, "the chart is laid out for seven starting prices"
    assert sum(counts) == len(D.ONE_TIME)
    cheap = sum(c for v, c in zip(lows, counts) if v <= 150)
    fact = _("{a} of the {b} one-time services start at $150 or less.").format(a=cheap, b=len(D.ONE_TIME))
    bins = "\n".join(
        f'          <div class="bin"><b class="d">{c}</b><span class="stack">{"<i></i>" * c}</span></div>'
        for c in counts
    )
    vals = "".join(f"<span>{money(v)}</span>" for v in lows)
    said = join([_("{c} at {v}").format(c=c, v=money(v)) for v, c in zip(lows, counts)])
    fig = (
        '      <figure class="histo">\n'
        f'        <p class="vh">{_("One-time services by starting price:")} {said}.</p>\n'
        '        <div class="bins" aria-hidden="true">\n'
        f"{bins}\n"
        "        </div>\n"
        f'        <div class="vals" aria-hidden="true">{vals}</div>\n'
        f"        <figcaption>{_('Each dot is a one-time service, stacked at the price it starts from.')}</figcaption>\n"
        "      </figure>"
    )
    return fact, fig


STEPS = [
    ("call", "Talk for 15 to 20 minutes",
     "Tell us what's getting in your way. We match each problem to a listed service."),
    ("quote", "Get a written quote",
     "It lists each service, what you get, the timeline and the price. It's good for 14 days."),
    ("deposit", "Start with a 50% deposit",
     "The other 50% is due on delivery. Two rounds of revisions are included."),
    ("monthly", "Add monthly help if you want it",
     "Monthly services bill on the 1st. Cancel with 30 days' notice."),
]


def flow():
    items = "\n".join(
        f'        <li><span class="flow-ico">{icon(ic)}</span><h3>{esc(_(title))}</h3><p>{esc(_(text))}</p></li>'
        for ic, title, text in STEPS
    )
    return f'      <ol class="flow">\n{items}\n      </ol>'


# ---------- Checks ----------

def check():
    ids = [s[0] for s in D.ONE_TIME]
    assert ids == list(range(1, 79)), "one-time IDs must run 1 to 78"
    assert [m[0] for m in D.MONTHLY] == list(range(1, 13)), "monthly IDs must run M1 to M12"
    assert len(D.BUNDLES) + 1 == 7, "seven bundles"
    # areas are contiguous blocks in catalog order
    seen = []
    for s in D.ONE_TIME:
        if not seen or seen[-1] != s[1]:
            seen.append(s[1])
    assert seen == [a[0] for a in D.AREAS], "areas out of order"
    for n, deps in D.ONE_BUILDS.items():
        assert n in ONE and deps and all(int(k) in ONE and int(k) < n for k in deps), f"{n} must come after what it builds on"
    assert set(D.OWN_PAGES) <= set(AREA_NAME), "a page of its own for an area that doesn't exist"
    lo = sum(s[3] for s in D.ONE_TIME)
    hi = sum(s[4] for s in D.ONE_TIME)
    t = D.TURNKEY
    assert (lo, hi) == (t["sep_low"], t["sep_high"]), (lo, hi)
    assert (round(lo * 0.8), round(hi * 0.9)) == (t["low"], t["high"])
    for b in D.BUNDLES:
        n, name, blo, bhi, slo, shi, monthly, parts, _pitch = b
        plo = phi = 0
        for k in parts:
            row = MON[int(k[1:])] if k.startswith("M") else ONE[int(k)]
            plo += row[3]
            phi += row[4]
            assert k.startswith("M") == monthly, f"B{n} mixes kinds"
        assert (plo, phi) == (slo, shi), f"B{n} separate total {plo}-{phi}"
        for part, whole in ((blo, slo), (bhi, shi)):
            off = 1 - part / whole
            assert 0.10 <= off <= 0.20 + 1e-9, f"B{n} discount {off:.3f}"
    for m in D.MONTHLY:
        for k in m[7]:
            assert (int(k[1:]) in MON) if k.startswith("M") else (int(k) in ONE)
    assert max(s[4] for s in D.ONE_TIME) == ONE_SCALE
    assert max(m[4] for m in D.MONTHLY) == MON_SCALE
    every = [str(s[0]) for s in D.ONE_TIME] + [f"M{m[0]}" for m in D.MONTHLY]
    assert all(BRING.get(k) for k in every), [k for k in every if not BRING.get(k)]
    assert set(BRING) <= set(every), set(BRING) - set(every)
    grouped = [n for g in D.PLAN_GOALS for n in g[2]]
    assert sorted(grouped) == list(range(1, 13)), "every monthly service in exactly one plan group"
    return lo, hi


def verify(page):
    """Checks on the finished page: every link lands, every icon exists, no ID is used twice."""
    ids = re.findall(r'\sid="([^"]+)"', page)
    twice = sorted({i for i in ids if ids.count(i) > 1})
    assert not twice, f"duplicate ids: {twice}"
    idset = set(ids)
    for target in sorted(set(re.findall(r'href="#([A-Za-z0-9-]+)"', page))):
        assert target in idset, f"link to #{target} lands nowhere"
    for ref_id in sorted(set(re.findall(r'aria-(?:labelledby|describedby|controls)="([^"]+)"', page))):
        for one in ref_id.split():
            assert one in idset, f"aria reference to #{one} lands nowhere"
    for label_for in re.findall(r'<label[^>]*\sfor="([^"]+)"', page):
        assert label_for in idset, f"label for #{label_for}"
    reserved = {"settings", "sidebar", "customize", "upgrade", "downloads"}
    assert not (idset & reserved) and not any(i.startswith("comment-") for i in idset)
    for i in idset:
        assert re.fullmatch(r"[A-Za-z][A-Za-z0-9-]*", i), f"id {i!r}"
    assert page.count("data-view") - page.count("[data-view]") == 8, "eight pages"
    assert 'id="orders"' in page and 'id="sign-in"' in page, "orders and sign-in sit on the cart page"
    for view in ("home", "services", "ai", "bundles", "plans", "how-it-works", "my-list", "book"):
        assert re.search(rf'<section class="view[^"]*" id="{view}" data-view>', page), view
    # An area with a page of its own: its services are listed there and nowhere else, and every way in leads there
    for area, (view, _lede) in D.OWN_PAGES.items():
        start = page.index(f'<section class="view" id="{view}" data-view>')
        end = page.index('<section class="view"', start + 1)
        keys = re.findall(r'<li class="listing" id="[^"]+" data-hay="[^"]*" data-key="(\w+)"', page[start:end])
        want = [str(s[0]) for s in D.ONE_TIME if s[1] == area] + [f"M{m[0]}" for m in D.MONTHLY if m[1] == area]
        assert keys == want, f"the {view} page lists {keys}, not {want}"
        assert page.count(f'<a href="#{view}" data-nav="{view}">') == 2, f"{view}: one link in the header nav and one in the menu"
        assert f'<li><a class="area" href="#{view}">' in page, f"{view}: the Home tile leads to the page"
        assert re.search(rf'<a href="#{view}" data-mark="to-{view}">{re.escape(esc(AREA_NAME[area]))}</a>', page), f"{view}: the Services area index leads to the page"
    n_areas = _("services in {n} areas").format(n=NUMBER_WORDS[len(D.AREAS)])
    assert n_areas in page, n_areas
    assert len(re.findall(r'<li class="listing"', page)) == len(D.ONE_TIME) + len(D.MONTHLY)
    assert len(re.findall(r'<li class="ad', page)) == len(D.BUNDLES) + 1
    for cls in set(re.findall(r'class="pbar ([a-z]+-[0-9a-z-]+)"', page)) | set(re.findall(r'sv (?:sv-sep|sv-bun) (sv-b\d[sb])', page)):
        assert f".{cls}::after{{" in page, f"no rule for {cls}"
    assert "style=" not in page, "inline style attribute"
    assert page.lstrip().startswith("<!DOCTYPE html>")


# ---------- Languages ----------

def alternates():
    """hreflang links: the English page at the site root, the Spanish one in es/."""
    return (f'<link rel="alternate" hreflang="en" href="{attr(D.SITE_URL)}">\n'
            f'<link rel="alternate" hreflang="es" href="{attr(D.SITE_URL)}es/">\n'
            f'<link rel="alternate" hreflang="x-default" href="{attr(D.SITE_URL)}">\n'
            f'<link rel="canonical" href="{attr(D.SITE_URL)}{"es/" if LANG == "es" else ""}">')


def lang_switch(cls):
    """The link to the same page in the other language. It keeps the part of the page you are on (#services, #book)."""
    if LANG == "es":
        href, code, word, say = "../", "en", "English", ": see this page in English"
    else:
        href, code, word, say = "es/", "es", "Español", ": ver esta página en español"
    short = (f'<span class="lang-l">{word}</span><span class="lang-s" aria-hidden="true">{code.upper()}</span>'
             if cls == "lang" else word)
    return f'<a class="{cls}" href="{href}" hreflang="{code}" lang="{code}" data-lang>{short}<span class="vh">{say}</span></a>'


def build(out_dir, local_font=None, local_three=None):
    lo, hi = check()
    n_services = len(D.ONE_TIME) + len(D.MONTHLY)
    n_bundles = len(D.BUNDLES) + 1

    tabs = [f'        <a href="#{a[0]}">{esc(a[1])}</a>' if a[0] not in D.OWN_PAGES else
            f'        <a href="#{area_href(a[0])}" data-mark="to-{area_href(a[0])}">{esc(a[1])}</a>' for a in D.AREAS]
    tabs.append(f'        <a href="#monthly">{_("Monthly")}</a>')
    own = [(D.OWN_PAGES[a[0]][0], a[1]) for a in D.AREAS if a[0] in D.OWN_PAGES]
    nav_pages = "".join(f'\n      <a href="#{v}" data-nav="{v}">{esc(t)}</a>' for v, t in own)
    menu_pages = "".join(f'\n    <a href="#{v}" data-nav="{v}">{esc(t)}</a>' for v, t in own)
    foot_pages = "".join(f'\n        <li><a href="#{v}">{esc(t)}</a></li>' for v, t in own)
    own_note = "".join(_(", with {name} on a page of their own").format(name=esc(t)) for v, t in own)

    chips = [
        f'          <li><button class="chip" type="button" data-q="{attr(q)}">{esc(label)}</button></li>'
        for label, q in D.STARTERS
    ]

    areas, own_views = [], []
    for aid, aname, intro in D.AREAS:
        rows = [s for s in D.ONE_TIME if s[1] == aid]
        body = '      <ul class="list">\n' + "\n".join(one_time_li(s) for s in rows) + "\n      </ul>"
        if aid in D.OWN_PAGES:
            view, lede = D.OWN_PAGES[aid]
            areas.append(pointer(aid, aname, intro, view, rows))
            own_views.append(own_page(view, aname, lede, section(
                aid, aid, _("Step by step"), intro + " " + _("Services {a} to {b}, each after the ones it builds on.").format(a=rows[0][0], b=rows[-1][0]), body)))
        else:
            areas.append(section(aid, aid, aname, intro + " " + _("Services {a} to {b}.").format(a=rows[0][0], b=rows[-1][0]), body))

    monthly = section(
        "monthly", "monthly", _("Monthly services"),
        _("Work done every month to keep something running. Billed on the 1st; cancel with 30 days' notice. "
          "Services M1 to M12."),
        '      <ul class="list monthly">\n' + "\n".join(monthly_li(m) for m in D.MONTHLY) + "\n      </ul>",
    )

    for label, q in D.STARTERS:
        words = q.split()
        hits = sum(1 for h in HAYS if all(w in h for w in words))
        assert hits >= 1, f"starter {label!r} matches nothing"

    ads = [bundle_li(b) for b in D.BUNDLES] + [turnkey_li()]
    home_bundles = [mini_li(b) for b in D.BUNDLES if not b[6]]
    assert len(home_bundles) == 4
    tiles = [area_tile(*a) for a in D.AREAS] + [bundles_tile(n_bundles)]
    fact, histo = histogram()

    if local_font:
        # Preview build only: embed the font file so the page renders offline.
        import base64
        b64 = base64.b64encode(pathlib.Path(local_font).read_bytes()).decode("ascii")
        fonts = (
            '<style>@font-face{font-family:"Bricolage Grotesque";font-style:normal;font-display:block;'
            f'font-weight:200 800;font-stretch:75% 100%;src:url(data:font/woff2;base64,{b64}) format("woff2-variations")}}</style>'
        )
    else:
        fonts = (
            '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
            '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:'
            'opsz,wdth,wght@12..96,75..100,200..800&amp;display=swap">'
        )

    if local_three:
        three = f'<script src="{pathlib.Path(local_three).resolve().as_uri()}"></script>'
    else:
        three = '<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>'

    page = (HERE / "shell.html").read_text(encoding="utf-8")
    if LANG == "es":
        page = ES.translate_shell(page)
    for key, value in {
        "{{FONTS}}": fonts,
        "{{GEN_CSS}}": gen_css(),
        "{{CHIPS}}": "\n".join(chips),
        "{{AREA_TILES}}": "\n".join(tiles),
        "{{HISTO_FACT}}": fact,
        "{{HISTO}}": histo,
        "{{HOME_BUNDLES}}": "\n".join(home_bundles),
        "{{FLOW}}": flow(),
        "{{TABS}}": "\n".join(tabs),
        "{{AREAS}}": "\n\n".join(areas),
        "{{OWN_VIEWS}}": "\n\n".join(own_views),
        "{{NAV_PAGES}}": nav_pages,
        "{{MENU_PAGES}}": menu_pages,
        "{{FOOT_PAGES}}": foot_pages,
        "{{OWN_NOTE}}": own_note,
        "{{N_AREAS}}": NUMBER_WORDS[len(D.AREAS)],
        "{{MONTHLY}}": monthly,
        "{{PLANS}}": plan_groups(),
        "{{PLAN_SETS}}": plan_sets(),
        "{{N_PLANS}}": str(len(D.MONTHLY)),
        "{{RELAY_URL}}": attr(D.RELAY_URL),
        "{{SITE_URL}}": attr(D.SITE_URL),
        "{{GOOGLE_CLIENT_ID}}": attr(D.GOOGLE_CLIENT_ID),
        "{{ADS}}": "\n".join(ads),
        "{{THREE}}": three,
        "{{HERO}}": (HERE / "hero.js").read_text(encoding="utf-8").rstrip(),
        "{{AS_OF}}": D.AS_OF,
        "{{N_SERVICES}}": str(n_services),
        "{{N_BUNDLES}}": str(n_bundles),
        "{{LANG}}": LANG,
        "{{ALTERNATES}}": alternates(),
        "{{LANG_SWITCH}}": lang_switch("lang"),
        "{{LANG_SWITCH_MENU}}": lang_switch("lang-m"),
    }.items():
        assert key in page, key
        page = page.replace(key, value)
    assert "{{" not in page
    verify(page)
    if LANG == "es":
        ES.check_page(page)

    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page, encoding="utf-8")
    if LANG == "es":
        ES.report()
        print(f"{out / 'index.html'}: {len(page):,} bytes (Spanish)")
        return
    track = (HERE / "track.html").read_text(encoding="utf-8")
    track = track.replace("{{FONTS}}", fonts).replace("{{RELAY_URL}}", attr(D.RELAY_URL))
    assert "{{" not in track
    (out / "track.html").write_text(track, encoding="utf-8")
    print(
        f"{out / 'index.html'}: {len(page):,} bytes; {len(D.ONE_TIME)} one-time, {len(D.MONTHLY)} monthly, "
        f"{n_bundles} bundles, {len(HAYS)} listings; one-time total {span(lo, hi)}; "
        f"{len(BARS)} price meters; {fact}"
    )


if __name__ == "__main__":
    args = sys.argv[1:]
    opts = {}
    for flag in ("--local-font", "--local-three"):
        if flag in args:
            i = args.index(flag)
            opts[flag] = args[i + 1]
            del args[i:i + 2]
    build(args[0], opts.get("--local-font"), opts.get("--local-three"))
    if LANG == "en":
        # The Spanish page is built in its own run, because the Spanish catalog replaces the English one at import.
        import subprocess
        es_args = [str(pathlib.Path(args[0]) / "es")] + sum(([f, v] for f, v in opts.items()), [])
        subprocess.run([sys.executable, "-I", __file__, *es_args], check=True, env={**os.environ, "IBS_LANG": "es"})
