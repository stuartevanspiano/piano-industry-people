#!/usr/bin/env python3
"""Builds the website into site/ from the register's files.
Usage: python3 scripts/build_site.py      (needs PyYAML and Pillow)
Then open site/index.html, or publish the site/ folder.
"""
import datetime, html, json, re, shutil
from PIL import Image
from pirlib import ROOT
from graph import load, WORK_ROLES, HONOR_GROUPS, SERVICE_GROUPS

SITE = ROOT / 'site'
TPL = ROOT / 'templates'
CROPS = {'hero': (440, 550)}  # card.jpg dropped 11/28 (home page uses hero; artifact file limit)
NAV = [('index.html', 'People', 'people'), ('awards/index.html', 'Awards', 'awards'), ('positions/index.html', 'Positions', 'positions'),
       ('organizations/index.html', 'Organizations', 'organizations'), ('events/index.html', 'Events', 'events')]
KIND_TAG = {'awards': 'hon', 'positions': 'svc', 'organizations': 'org', 'events': 'evt', 'people': ''}
g = None


def e(s):
    return html.escape(str(s if s is not None else ''), quote=True)


def inline(s):
    """Bio text: escape, then **bold** and *italics*; drop Notion's backslash escapes."""
    s = re.sub(r'\\([$\[\]])', r'\1', s)
    s = e(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])', r'<i>\1</i>', s)
    return s.replace('&lt;br /&gt;', '<br>').replace('&lt;br&gt;', '<br>')



def bio_para(x):
    """A bio paragraph; a block whose lines all start with "- " is a bulleted list (Brooks 2006 speech)."""
    lines = [l.strip() for l in x.strip().split('\n') if l.strip()]
    if lines and all(l.startswith('- ') for l in lines):
        return '<ul>' + ''.join(f'<li>{inline(l[2:])}</li>' for l in lines) + '</ul>'
    return f'<p>{inline(" ".join(lines))}</p>'

def url(kind, id, depth):
    pre = '../' * depth
    return f'{pre}{kind}/{id}.html'


# committees and minor offices: plain text in the Service box, no page or link (Sean 11/25)
NO_PAGE_GROUPS = ('Chapter office', 'Committee', 'Local office', 'Service role')


def no_page(kind, ent):
    return kind == 'positions' and ent and ent.get('group') in NO_PAGE_GROUPS


def link(kind, id, depth, label=None):
    ent = g.get(kind, id)
    name = label or (ent['name'] if ent else id)
    if no_page(kind, ent):
        return e(name)
    return f'<a href="{url(kind, id, depth)}">{e(name)}</a>'


def src_label(sid):
    if not sid:
        return 'Source missing'
    s = g.sources.get(sid, {})
    t = s.get('title', sid)
    return t.replace('Piano Technicians Journal, ', 'PTJ ').replace(' biography', '').replace('Award lines in the Notion register', 'Award lines')


def when(row):
    w = row.get('when') or (str(row['year']) if row.get('year') else '')
    if w and re.fullmatch(r'\d{4}-\d{2}-\d{2}', w):
        w = w[:4]
    w = re.sub(r'\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+(?:\d{1,2},\s*)?(\d{4})', r'\1', w or '')
    return w


def when_html(row):
    w = when(row)
    if not w:
        return '<span class="faint">No year</span>'
    return e(w) + (' <span class="approx">approx.</span>' if row.get('approx') else '')


def page(title, body, depth, active):
    pre = '../' * depth
    nav = ''.join(f'<a href="{pre}{href}"{" aria-current=\"page\"" if key == active else ""}>{label}</a>' for href, label, key in NAV)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} · Piano Industry Register</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{pre}site.css">
</head>
<body>
<header class="top"><div class="wrap"><nav aria-label="Main"><a class="brand" href="{pre}index.html">Piano Industry Register</a>{nav}</nav></div></header>
<main class="wrap">
{body}
</main>
<script>/* Back goes to the page you were on before, using our own trail of pages (kept in window.name, which survives page loads in this tab). */
(function(){{var K='pir-trail:',trail=[];
try{{if(window.name.indexOf(K)===0)trail=JSON.parse(window.name.slice(K.length));}}catch(x){{trail=[];}}
var here=location.href.split('#')[0],n=trail.length;
if(n&&trail[n-1]===here){{}}else if(n>1&&trail[n-2]===here){{trail.pop();}}else{{trail.push(here);}}
if(trail.length>50)trail=trail.slice(-50);
function save(){{try{{window.name=K+JSON.stringify(trail);}}catch(x){{}}}}save();
document.querySelectorAll('a.back').forEach(function(a){{a.textContent='← Back';
a.addEventListener('click',function(ev){{if(trail.length>1){{ev.preventDefault();trail.pop();save();location.href=trail[trail.length-1];}}}});}});}})();</script>
</body>
</html>
'''


# ---------------------------------------------------------------- images
def crop(src, dest, size, focus):
    im = Image.open(src).convert('RGB')
    w, h = im.size
    tw, th = size
    fx, fy = (focus or [50, 50])
    if w / h > tw / th:
        cw, ch = int(h * tw / th), h
    else:
        cw, ch = w, int(w * th / tw)
    x = min(max(int(w * fx / 100 - cw / 2), 0), w - cw)
    y = min(max(int(h * fy / 100 - ch / 2), 0), h - ch)
    im.crop((x, y, x + cw, y + ch)).resize(size, Image.LANCZOS).save(dest, quality=85)


def images(p):
    """Returns {'hero': rel} for a person with a portrait, making crops when missing."""
    port = (p.get('photos') or {}).get('portrait')
    if not port:
        return {}
    out = {}
    for kind, size in CROPS.items():
        rel = f'media/{p["id"]}/{kind}.jpg'
        if not (SITE / rel).is_file():
            crop(ROOT / port['file'], SITE / rel, size, port.get('focus'))
        out[kind] = rel
    return out



def _fingerprint(rel):
    im = Image.open(ROOT / rel).convert('L').resize((17, 16), Image.LANCZOS)
    px = list(im.getdata())
    return [px[r * 17 + c] > px[r * 17 + c + 1] for r in range(16) for c in range(16)]


def same_picture(a, b):
    """True when two photo files show the same picture (difference hash, tolerant of resizing, recompression and small crops)."""
    try:
        fa, fb = _fingerprint(a), _fingerprint(b)
    except Exception:
        return False
    return sum(x != y for x, y in zip(fa, fb)) <= 40


def short_name(p):
    n = re.sub(r'^J\. C\. “Jess”', 'Jess', p['name'])
    n = re.sub(r'“([^”]+)” ', r'\1 ', n) if 'Nicholas' in n else n
    return n.replace('Nicholas Nick Vincent ', 'Nick ')


# ---------------------------------------------------------------- pages
def life(p):
    return years_text(p)


def active_text(p):
    a = p['active']
    if a[0] is None:
        return ''
    return f'{a[0]}–{"present" if a[1] is None else a[1]}'


def card_tags(p):
    t = []
    for r in sorted(p['honors'], key=lambda r: -(r.get('year') or 0)):
        name = g.awards[r['award']]['name'] if r.get('award') else r['title']
        t.append(('hon', f'{name} {r["year"]}' if r.get('year') else name))
    for r in p['service']:
        label = g.row_label(r)
        if r['position'] == 'ptg-regional-vice-president':   # NERVP, SERVP, ... ; plain RVP if the region is unknown (Sean 11/25)
            label = 'PTG ' + (g.organizations.get(r.get('org') or '', {}).get('abbr') or '') + 'RVP'
        t.append(('svc', label + (f' {when(r)}' if when(r) else '')))
    for r in p['roles']:
        t.append(('', r))
    # collapse repeated awards (Examiner of the Year ×4)
    out, counts = [], {}
    for k, v in t:
        base = re.sub(r' \d{4}$', '', v)
        if k == 'hon' and sum(1 for kk, vv in t if kk == 'hon' and re.sub(r' \d{4}$', '', vv) == base) > 1:
            if base in counts:
                continue
            counts[base] = 1
            v = f'{base} ×{sum(1 for kk, vv in t if kk == "hon" and re.sub(r" \d{4}$", "", vv) == base)}'
        out.append((k, v))
    return out


def front_page(people, imgs):
    data = []
    for p in people:
        wtd = g.what_they_did(p)
        years = {}
        for r in p['honors']:
            gname = g.honor_group(r)
            if r.get('year') and (gname not in years or r['year'] < years[gname]):
                years[gname] = r['year']
        for r in p['service'] + [l for l in p['links'] if l['link'] == 'held']:
            gname = g.service_group(r)
            if not gname:
                continue
            y = r.get('year') or (int(when(r)[:4]) if re.match(r'\d{4}', when(r) or '') else None)
            if y and (gname not in years or y < years[gname]):
                years[gname] = y
        orgs = [{'name': g.organizations[o]['name'], 'url': url('organizations', o, 0)} for o in g.person_orgs(p)]
        search = ' '.join([p['name'], p['sort']] + [o['name'] for o in orgs] + wtd['Work'] + wtd['Honors'] + wtd['Service'] +
                          [r['title'] for r in p['honors'] + p['service']]).lower()
        data.append({'id': p['id'], 'name': p['name'], 'sort': p['sort'], 'init': p.get('initials', ''), 'born': p.get('born'),
                     'died': p.get('died'), 'country': p.get('country', ''), 'regions': g.ptg_regions(p),
                     'orgs': orgs, 'wtd': wtd, 'years': years, 'active': p['active'], 'activeText': active_text(p), 'life': life(p),
                     'url': url('people', p['id'], 0), 'img': imgs.get(p['id'], {}).get('hero'), 'tags': card_tags(p), 'search': search})
    body = f'''<div><h1>Notable People in the Piano Industry</h1></div>
<div class="search"><label for="q" class="faint" style="position:absolute;left:-9999px">Search</label>
<input id="q" type="search" placeholder="Search names, chapters, schools, companies, awards, positions">
<div class="seg" id="viewSeg" role="group" aria-label="View"><button type="button" data-v="cards">Cards</button> <button type="button" data-v="table">Table</button></div></div>
<div class="controls">
{"".join(f'<details class="pop" data-g="{k}"><summary id="sum{k}">{k}</summary><div class="panel"><div style="display:flex;justify-content:space-between;align-items:center"><b style="font-size:14px">{k}</b>'
         f'<span class="mode" style="display:flex;gap:4px"><button type="button" class="chip" data-m="any" style="height:26px">Any</button><button type="button" class="chip" data-m="all" style="height:26px">All</button></span></div>'
         f'<div class="grp" data-g="{k}" style="display:flex;flex-direction:column;gap:12px"></div><button type="button" class="chip clr" style="align-self:flex-start;height:26px">Clear</button></div></details>' for k in ("Work", "Honors", "Service"))}
<details class="pop" id="colsPop"><summary>Show/Hide</summary><div class="panel" style="width:220px"><b style="font-size:14px">Table columns</b><div id="colsBox" style="display:flex;flex-direction:column;gap:12px"></div></div></details>
<span style="margin-left:auto;display:flex;gap:8px;align-items:center"><label>Sort <select id="sortKey"></select></label><button type="button" class="chip" id="sortDir"></button><button type="button" class="chip" id="compact" aria-pressed="false" hidden>Compact rows</button><button type="button" class="chip" id="reset">Reset</button></span>
</div>
<div class="count" id="count" aria-live="polite"></div>
<div class="grid" id="grid"></div>
<div class="scroll" id="table" hidden></div>
<script>var DATA={json.dumps(data, ensure_ascii=False)};var GROUPS={json.dumps({"Work": WORK_ROLES, "Honors": HONOR_GROUPS, "Service": SERVICE_GROUPS})};</script>
<script src="front.js"></script>'''
    (SITE / 'index.html').write_text(page('People', body, 0, 'people'), encoding='utf-8')


ICONS = {
    'gh': '<polygon points="7,0.5 13.5,7 7,13.5 0.5,7" fill="currentColor"/>',
    'hof': '<circle cx="7" cy="7" r="6" fill="currentColor"/>',
    'mon': '<circle cx="7" cy="7" r="5.1" fill="none" stroke="currentColor" stroke-width="2.2"/>',
    'office': '<rect x="1.5" y="1.5" width="11" height="11" fill="currentColor"/>',
    'office-sm': '<rect x="4" y="4" width="6" height="6" fill="currentColor"/>',
    'exam': '<polygon points="7,1 13,12.5 1,12.5" fill="currentColor"/>',
    'other': '<circle cx="7" cy="7" r="3.2" fill="currentColor"/>',
}
HONOR_ICON = {'Golden Hammer': 'gh', 'Hall of Fame': 'hof', 'Member of Note': 'mon', 'Examiner of the Year': 'exam'}


MAJOR_OFFICES = {'ptg-president', 'ptg-vice-president', 'ptg-regional-vice-president', 'ptg-secretary-treasurer'}


def office_icon(r):
    return 'office' if (r.get('position') or r.get('to')) in MAJOR_OFFICES else 'office-sm'


def icon(k, size=13):
    return f'<svg class="ic t-{k.split("-")[0]}" viewBox="0 0 14 14" width="{size}" height="{size}" aria-hidden="true" focusable="false">{ICONS[k]}</svg>'


def honor_icon(r):
    return HONOR_ICON.get(g.honor_group(r), 'other')


def chip(sid):
    if not sid:
        return ''
    return f'<span class="src">{e(src_label(sid))}</span>'


def ykey(row):
    if row.get('year'):
        return row['year']
    m = re.search(r'\d{4}', when(row) or '')
    return int(m.group()) if m else None


def years_text(p):
    b, d = p.get('born'), p.get('died')
    if b and d:
        return f'{b}–{d}'
    if d:
        return f'Died {d}'
    if b:
        return f'Born {b}'
    return ''


def entry_li(row, ic, inner, source):
    return (f'<li><span class="when">{when_html(row)}</span><span class="body c-{ic}">{icon(ic)}'
            f'<span class="nm">{inner}</span>{chip(source) if source else ""}</span></li>')


def person_page(p, imgs):
    d = 1
    img = imgs.get(p['id'], {}).get('hero')
    port = f'<img alt="Portrait of {e(p["name"])}" src="../{img}">' if img else e(p.get('initials', ''))
    wtd = g.what_they_did(p)
    work = ''.join(f'<span class="tag">{e(r)}</span>' for r in wtd['Work'])

    # honors and service (kept as data so the timeline can reuse them)
    hon = []
    for r in sorted(p['honors'], key=lambda r: (ykey(r) is None, ykey(r) or 0)):
        at = (' · at ' + link('events', r['at'], d)) if r.get('at') else ''
        if not r.get('award'):   # non-PTG awards have no award page: plain text on the person's page (Sean 11/30)
            hon.append((r, honor_icon(r), f'{e(r["title"])}{at}', r.get('source')))
            continue
        nm = g.awards[r['award']]['name']
        extra = '' if r['title'] in (nm, nm + ' Award') else ' · ' + e(r['title'])
        hon.append((r, honor_icon(r), f'{link("awards", r["award"], d)}{extra}{at}', r.get('source')))
    svc = []
    for r in p['service']:
        org = (', ' + link('organizations', r['org'], d)) if r.get('org') and g.organizations[r['org']]['kind'] != 'PTG' else ''
        svc.append((r, office_icon(r), f'{link("positions", r["position"], d, g.row_role(r))}{org}', r.get('source')))
    for l in p['links']:
        if l['link'] == 'held':
            at = l.get('at')
            where = (', ' + link('organizations', at, d)) if at and g.organizations[at]['kind'] != 'PTG' else ''
            extra = ''.join(' · ' + e(l[f]) for f in ('as', 'note') if l.get(f))
            svc.append((l, office_icon(l), f'{link("positions", l["to"], d)}{where}{extra}', l.get('source')))
    svc.sort(key=lambda x: (ykey(x[0]) is None, ykey(x[0]) or 0))

    # connections (links to organizations and people)
    groups = {}
    for l in p['links']:
        if l['link'] == 'held':
            continue
        kind = 'organizations' if l['to'] in g.organizations else 'events' if l['to'] in g.events else 'people'
        bits = [link(kind, l['to'], d)]
        if l.get('at'):
            bits.append('at ' + link('organizations' if l['at'] in g.organizations else 'events', l['at'], d))
        if l.get('as'):
            bits.append(e(l['as']))
        if l.get('what'):
            bits.append(e(l['what']))
        if l.get('note'):
            bits.append(f'<span class="mute">{e(l["note"])}</span>')
        groups.setdefault(l['link'], []).append(f'<li><span class="when">{when_html(l)}</span><span>{" · ".join(bits)} {chip(l.get("source"))}</span></li>')
    for kind_, other, l, dr in g.person_links(p['id']):
        if dr == 'in':
            lab = {'trained under': 'trained', 'trained alongside': 'trained alongside', 'worked with': 'worked with'}[kind_]
            groups.setdefault(lab, []).append(f'<li><span class="when">{when_html(l)}</span><span>{link("people", other, d)} {chip(l.get("source"))}</span></li>')
    for a in g.awards_named_after(p['id']):
        na = a['named_after']
        groups.setdefault('awards named after', []).append(
            f'<li><span class="when">{e("from " + str(na["from"]) if na.get("from") else (str(a.get("first_given")) if a.get("first_given") else ""))}</span>'
            f'<span>{link("awards", a["id"], d)} {chip(na["source"])}</span></li>')
    order = ['member of', 'worked for', 'studied at', 'taught at', 'trained under', 'trained', 'trained alongside', 'worked with', 'awards named after']
    conn = ''.join(f'<div class="box"><h3>{e(k[0].upper() + k[1:])}</h3><ul class="rows">{"".join(groups[k])}</ul></div>' for k in order if k in groups)
    weblinks = ''.join(f'<li><a href="{e(l["u"])}" target="_blank" rel="noopener">{e(l["t"])}</a></li>' for l in p['web_links'])

    # year-by-year timeline
    tl = []
    if p.get('born'):
        tl.append((p['born'], {'year': p['born']}, 'other', 'Born', None))
    for r, ic, inner, s in hon + svc:
        tl.append((ykey(r), r, ic, inner, s))
    for l in p['links']:
        k, to = l['link'], l['to']
        if k == 'member of' and to == 'ptg':
            tl.append((ykey(l), l, 'other', 'Joined the ' + link('organizations', 'ptg', d), l.get('source')))
        elif k in ('worked for', 'taught at', 'studied at') and to in g.organizations:
            verb = {'worked for': 'Worked for', 'taught at': 'Taught at', 'studied at': 'Studied at'}[k]
            extra = ''.join(' · ' + e(l[f]) for f in ('as', 'note') if l.get(f))
            tl.append((ykey(l), l, 'other', f'{verb} {link("organizations", to, d)}{extra}', l.get('source')))
    for x in p.get('timeline') or []:
        tl.append((ykey(x), x, 'other', e(x['text']), x.get('source')))
    if p.get('died'):
        do = p.get('died_on') or {}
        md = ''
        if do.get('date'):
            y, m, dd = str(do['date']).split('-')
            md = ' ' + ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'][int(m) - 1] + f' {int(dd)}, {y}'
        tl.append((p['died'], {'year': p['died']}, 'other', 'Died' + e(md), do.get('source')))
    if p['active'][0] and not any(t[0] == p['active'][0] for t in tl):
        tl.append((p['active'][0], {'year': p['active'][0]}, 'other', 'First active in piano work', None))
    dated = sorted([t for t in tl if t[0] is not None], key=lambda t: t[0])
    undated = [t for t in tl if t[0] is None]
    def rail_li(r, ic, inner, s):
        big = ' big' if ic in ('gh', 'hof', 'mon', 'exam') else ''
        return (f'<li class="c-{ic}{big}"><span class="yr">{when_html(r)}</span><span class="rail">{icon(ic, 15 if big or ic == "office" else 13)}</span>'
                f'<span class="body"><span class="nm">{inner}</span>{chip(s) if s else ""}</span></li>')
    tl_html = f'<ol class="tl">{"".join(rail_li(r, ic, inner, s) for _, r, ic, inner, s in dated)}</ol>'
    # undated items stay in the Honors / Service / Connections boxes; the timeline shows known dates only

    # bios as drop-downs
    bios = ''.join(f'<details class="dd bio"><summary><span class="src big">{e(b["t"])}</span></summary>'
                   + ''.join(bio_para(x) for x in b['p']) + '</details>' for b in p['bios'])
    ph_ = p.get('photos') or {}
    gal = list(ph_.get('gallery') or [])
    if ph_.get('portrait'):   # header photo also in Photos (Sean 11/25), but never twice: keep the captioned copy
        same = [x for x in gal if same_picture(ph_['portrait']['file'], x['file'])]
        if not same:
            gal = [ph_['portrait']] + gal
        elif not any(x.get('caption') for x in same) and ph_['portrait'].get('caption'):
            gal = [ph_['portrait']] + [x for x in gal if x not in same]
    photos = ''.join(f'<figure><img alt="{e(x.get("caption") or "Photo of " + p["name"])}" src="../{e(x["file"])}"'
                     + (f' style="object-position:{x["focus"][0]}% {x["focus"][1]}%"' if x.get('focus') else '')
                     + f'><figcaption>{e(x.get("caption") or "")}</figcaption></figure>' for x in gal)
    disputes = ''.join(f'<div class="callout"><b>{e(x["fact"])}</b><ul class="rows" style="margin-top:6px">'
                       + ''.join(f'<li><span class="when">{e(v["value"])}</span><span>{chip(v["source"])}</span></li>' for v in x['versions'])
                       + f'</ul><div class="small mute" style="margin-top:6px">Shown: {e(x["shown"])} ({e(x["status"])})</div></div>' for x in p.get('disputes') or [])
    notes = ''.join(f'<div class="note"><b>Check</b>{e(n)}</div>' for n in p.get('editor_notes') or [])
    used = []
    for r in p['honors'] + p['service'] + p['links'] + (p.get('timeline') or []):
        if r.get('source') and r.get('source') not in used:
            used.append(r.get('source'))
    srcs = ''.join(f'<li>{e(g.sources[s]["title"])} <span class="faint">· {e(g.sources[s].get("note", ""))}</span></li>' for s in used)

    secs = []   # (anchor, tab label, html)
    hs = ''
    if hon:
        hs += f'<div class="box" id="honors"><h2>Honors</h2><ul class="rows hrows">{"".join(entry_li(x[0], x[1], x[2], x[3]) for x in hon)}</ul></div>'
    if svc:
        hs += f'<div class="box" id="service"><h2>Service</h2><ul class="rows hrows">{"".join(entry_li(x[0], x[1], x[2], x[3]) for x in svc)}</ul></div>'
    if hs:
        secs.append(('honors' if hon else 'service', 'Honors' if hon else 'Service', f'<section class="hs">{hs}</section>'))
        if hon and svc:
            secs.append(('service', 'Service', ''))
    if conn:
        secs.append(('connections', 'Connections', f'<section id="connections"><h2>Connections</h2><div class="cols3">{conn}</div></section>'))
    if bios:
        secs.append(('bios', 'Bios', f'<section id="bios"><h2>Bios</h2>{bios}</section>'))
    if tl:
        secs.append(('timeline', 'Year by year', f'<section id="timeline"><h2>Year by year</h2><p class="small faint" style="margin:-6px 0 14px">For known dates</p>{tl_html}</section>'))
    if weblinks:
        secs.append(('links', 'Links', f'<section id="links"><h2>Links</h2><ul>{weblinks}</ul></section>'))
    if photos:
        secs.append(('photos', 'Photos', f'<section id="photos"><h2>Photos</h2><div class="gal">{photos}</div></section>'))
    note_html = (f'<h3>Sources disagree</h3><div style="display:flex;flex-direction:column;gap:10px;margin-bottom:16px">{disputes}</div>' if disputes else '')
    note_html += (f'<h3>For editors</h3><p class="small mute" style="margin:0 0 10px">Hidden in a public version.</p><div style="display:flex;flex-direction:column;gap:8px;margin-bottom:16px">{notes}</div>' if notes else '')
    secs.append(('notes', 'Notes', f'<section id="notes"><h2>Notes</h2>{note_html}<h3>Sources</h3><ul class="small">{srcs}</ul></section>'))
    tabs = ''.join(f'<a href="#{a}">{lab}</a>' for a, lab, _ in secs)
    body = f'''<div class="hero"><div class="portrait">{port}</div><div style="flex:1 1 400px;min-width:0;display:flex;flex-direction:column;gap:8px">
<a class="back" href="../index.html">← People</a><h1>{e(p["name"])}</h1>
{f'<p class="mute" style="margin:0;font-size:15px">{e(years_text(p))}</p>' if years_text(p) else ''}
{f'<span class="tags">{work}</span>' if work else ''}</div></div>
<nav class="ptabs" aria-label="On this page">{tabs}</nav>
{"".join(h for _, _, h in secs)}
<script>(function(){{var tabs=document.querySelectorAll('.ptabs a'),secs=[];
tabs.forEach(function(a){{var s=document.getElementById(a.getAttribute('href').slice(1));secs.push(s);
a.onclick=function(ev){{ev.preventDefault();var d=s.querySelector('details.dd:not(.bio)');if(d)d.open=true;s.scrollIntoView({{behavior:'smooth',block:'start'}});}};}});
function spy(){{var cur=0;secs.forEach(function(s,i){{if(s.getBoundingClientRect().top<120)cur=i;}});tabs.forEach(function(a,i){{if(i===cur)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current');}});}}
window.addEventListener('scroll',spy,{{passive:true}});spy();}})();</script>'''
    (SITE / 'people' / f'{p["id"]}.html').write_text(page(p['name'], body, d, 'people'), encoding='utf-8')


def stub_page(p):
    d = 1
    items = ''.join(f'<li><span class="when">{when_html(l)}</span><span>{link("people", other, d)} · {e(k)} '
                    f'{chip(l.get("source"))}</span></li>' for k, other, l, _ in g.person_links(p['id']))
    body = f'''<div style="display:flex;flex-direction:column;gap:8px"><a class="back" href="../index.html">← People</a><h1>{e(p["name"])}</h1>
<p class="mute" style="margin:0">Named in other people’s bios, without an entry of their own yet.</p></div>
<section><h2>Linked to</h2><ul class="rows">{items or "<li class=faint>No links yet</li>"}</ul></section>'''
    (SITE / 'people' / f'{p["id"]}.html').write_text(page(p['name'], body, d, 'people'), encoding='utf-8')


def award_page(a):
    d = 1
    rec = g.recipients(a['id'])
    rows = ''.join(f'<tr><td>{when_html(r)}</td><td>{link("people", p["id"], d)}</td>'
                   f'<td>{link("events", r["at"], d) if r.get("at") else ""}</td><td class="mute">{e(src_label(r.get("source")))}</td></tr>' for p, r in rec)
    dl = []
    if a.get('given_by'):
        dl.append(('Given by', link('organizations', a['given_by'], d)))
    if a.get('first_given'):
        dl.append(('First given', e(a['first_given'])))
    na = a.get('named_after')
    if na:
        dl.append(('Named after', link('people', na['person'], d) + (f' <span class="mute">from {na["from"]}</span>' if na.get('from') else '')))
    if a.get('former_names'):
        dl.append(('Earlier names', e(', '.join(a['former_names']))))
    facts = ''.join(f'<div class="box"><div class="small mute">{k}</div><div style="font-weight:500">{v}</div></div>' for k, v in dl)
    origin = a.get('origin')
    body = f'''<div style="display:flex;flex-direction:column;gap:10px"><a class="back" href="index.html">← Awards</a>
<span class="tags"><span class="tag hon">{e(a.get("group", "Honors"))}</span></span><h1>{e(a["name"])}</h1>
{f'<p class="lede">{e(a["body"])}</p>' if a.get("body") else ''}
{f'<p class="lede">{e(origin["text"])} {chip(origin["source"])}</p>' if origin else ''}</div>
{f'<div class="cols3">{facts}</div>' if facts else ''}
<section><h2>Recipients</h2><div class="scroll"><table class="list"><thead><tr><th>Year</th><th>Recipient</th><th>Where</th><th>Source</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="small faint">Newest first; recipients with no year on record come last.</p></section>'''
    (SITE / 'awards' / f'{a["id"]}.html').write_text(page(a['name'], body, d, 'awards'), encoding='utf-8')


def group_photos(ent, d):
    """Captioned group photos on a position or organization page (Notion group photos, Stuart 12/5): newest first, never cropped."""
    gal = sorted((ent.get('photos') or {}).get('gallery') or [], key=lambda x: -(x.get('year') or 0))
    if not gal:
        return ''
    figs = ''.join(f'<figure><a class="zoom" href="{"../" * d}{e(x["file"])}" title="Click to enlarge"><img loading="lazy" alt="{e(x.get("caption") or ent["name"])}" src="{"../" * d}{e(x["file"])}"></a>'
                   f'<figcaption><b>{e(x.get("label") or x.get("year") or "")}</b> {e(x.get("caption") or "")} {chip(x.get("source"))}</figcaption></figure>' for x in gal)
    # click a photo to see it full screen; click again, or press Esc, to close (Stuart 12/5)
    box = ('<dialog class="lightbox" onclick="this.close()"><img alt=""><p></p></dialog>'
           '<script>(function(){var dl=document.querySelector(\'.lightbox\'),im=dl.querySelector(\'img\'),cap=dl.querySelector(\'p\');'
           'document.querySelectorAll(\'a.zoom\').forEach(function(a){a.onclick=function(ev){ev.preventDefault();im.src=a.href;'
           'var fc=a.parentNode.querySelector(\'figcaption\');cap.textContent=fc?fc.textContent:\'\';dl.showModal();};});})();</script>')
    return f'<section id="photos"><h2>Photos</h2><div class="gal wide">{figs}</div></section>{box}'


def part_html(pos, d):
    """'Part of' line: the parent seat or board page if there is one, else the organization."""
    if pos.get('parent'):
        return f' Part of {link("positions", pos["parent"], d)}.'
    return f' Part of {link("organizations", pos["part_of"], d)}.' if pos.get('part_of') else ''


def seat_children(pos):
    kids = [p for p in g.positions.values() if p.get('parent') == pos['id']]
    order = pos.get('seats') or []
    return sorted(kids, key=lambda k: (order.index(k['id']) if k['id'] in order else len(order), k['name']))


def seat_holders(pos):
    hs = g.holders(pos.get('of') or pos['id'])
    return [h for h in hs if h[2] == pos['region']] if pos.get('region') else hs


def seats_html(pos, d):
    kids = seat_children(pos)
    if not kids:
        return ''
    title = 'Regions' if all(k.get('region') for k in kids) else 'Seats'
    items = ''.join(f'<li><span>{link("positions", k["id"], d)} <span class="mute small">{len({h[0]["id"] for h in seat_holders(k)})} in the register</span></span></li>' for k in kids)
    return f'<section><h2>{title}</h2><ul class="rows">{items}</ul></section>'


def term_years(r):
    """Term start years a row covers: 'when: 1997–2000' -> 1997, 1998, 1999; 'from 2020' runs to this year."""
    y = r.get('year')
    if not isinstance(y, int):
        return []
    w = str(r.get('when') or '')
    nums = [int(x) for x in re.findall(r'\b(?:19|20)\d\d\b', w)]
    if w.startswith('from'):
        return list(range(y, datetime.date.today().year + 1))
    end = max([y] + nums)
    return list(range(y, end)) if end > y else [y]


def board_years_html(pos, d):
    """The whole board, term by term, from the seat pages under this one (PTG Board of Directors, Stuart 12/5)."""
    cols = {}
    def walk(p):
        for k in seat_children(p):
            if seat_children(k):
                walk(k)
            elif not k.get('region'):
                cols.setdefault(k['id'], k)
            else:
                cols.setdefault(k['id'], k)
    walk(pos)
    main = ['ptg-president', 'ptg-vice-president', 'ptg-secretary-treasurer']
    into = {'ptg-recording-secretary': 'ptg-secretary-treasurer', 'ptg-treasurer': 'ptg-secretary-treasurer'}   # one column (Stuart 12/5)
    grid = {}
    for sid, k in cols.items():
        for p, r, at in seat_holders(k):
            for y in term_years(r):
                key = into.get(sid, sid if sid in main else ('rvp' if k.get('region') else 'other'))
                label = link('people', p['id'], d)
                if key == 'rvp':
                    label = f'<span class="mute">{e(re.sub(r"^PTG (Region \d )?| (Regional Vice President|RVP)$", "", k["name"]))}:</span> {label}'
                elif sid in into:
                    label = f'<span class="mute">{e(k["name"].replace("PTG ", ""))}:</span> {label}'
                elif key == 'other':
                    label = f'<span class="mute">{e(k["name"].replace("PTG ", ""))}:</span> {label}'
                cell = grid.setdefault(y, {}).setdefault(key, [])
                if label not in cell:
                    cell.append(label)
    if not grid:
        return ''
    heads = ['President', 'Vice President', 'Secretary-Treasurer', 'Regional Vice Presidents', 'Board Director']
    keys = main + ['rvp', 'other']
    body = ''.join(f'<tr><td class="when">{y}–{str(y + 1)[2:]}</td>' + ''.join(f'<td>{"<br>".join(grid[y].get(k, []))}</td>' for k in keys) + '</tr>'
                   for y in sorted(grid, reverse=True))
    return (f'<section id="by-year"><h2>The board by year</h2><p class="small mute">Terms run from one convention to the next. '
            f'Read from the dated rows on each seat page; a gap means the register has no dated row for that seat that year.</p>'
            f'<div class="scroll"><table class="list"><thead><tr><th>Term</th>{"".join(f"<th>{h}</th>" for h in heads)}</tr></thead><tbody>{body}</tbody></table></div></section>')


def with_ptabs(head, sections):
    """Floating 'on this page' menu above a position page's sections, like the people pages (Stuart 12/5)."""
    found = re.findall(r'<section(?: id="([^"]*)")?><h2>([^<]+)</h2>', sections)
    if len(found) < 2:
        return head + sections
    def ident(title):
        return re.sub(r'[^a-z0-9]+', '-', html.unescape(title).lower()).strip('-')
    sections = re.sub(r'<section><h2>([^<]+)</h2>', lambda m: f'<section id="{ident(m.group(1))}"><h2>{m.group(1)}</h2>', sections)
    tabs = ''.join(f'<a href="#{i or ident(tl)}">{tl}</a>' for i, tl in found)
    return (head + f'<nav class="ptabs" aria-label="On this page">{tabs}</nav>' + sections +
            """<script>(function(){var tabs=document.querySelectorAll('.ptabs a'),secs=[];
tabs.forEach(function(a){var s=document.getElementById(a.getAttribute('href').slice(1));secs.push(s);
a.onclick=function(ev){ev.preventDefault();s.scrollIntoView({behavior:'smooth',block:'start'});};});
function spy(){var cur=0;secs.forEach(function(s,i){if(s.getBoundingClientRect().top<120)cur=i;});tabs.forEach(function(a,i){if(i===cur)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current');});}
window.addEventListener('scroll',spy,{passive:true});spy();})();</script>""")


def position_page(pos):
    d = 1
    ptg = pos.get('part_of') == 'ptg'   # PTG pages: no Source column; Region only on the RVP page (Stuart 12/5)
    show_src = not ptg
    show_at = not ptg or pos['id'] == 'ptg-regional-vice-president'
    at_head = 'Region' if pos['id'] == 'ptg-regional-vice-president' else 'Region or chapter'
    ncol = 2 + show_src + show_at
    def table_rows(holders):
        return ''.join(f'<tr><td>{when_html(r)}</td><td>{link("people", p["id"], d)}</td>'
                       + (f'<td>{link("organizations", at, d) if at and g.organizations[at]["kind"] != "PTG" else ""}</td>' if show_at else '')
                       + (f'<td class="mute">{e(src_label(r.get("source")))}</td>' if show_src else '') + '</tr>'
                       for p, r, at in holders)
    thead = ('<thead><tr><th>Years</th><th>Person</th>' + (f'<th>{at_head}</th>' if show_at else '')
             + ('<th>Source</th>' if show_src else '') + '</tr></thead>')
    holders = g.holders(pos.get('of') or pos['id'])   # `of` + `region`: a region sub-page of the RVP seat (Stuart 12/5)
    if pos.get('region'):
        holders = [h for h in holders if h[2] == pos['region']]
    rows = table_rows(holders)
    extra = seats_html(pos, d) + (board_years_html(pos, d) if pos.get('board_years') else '') + group_photos(pos, d)
    if pos.get('roles'):   # one page, one table per role (PTJ Editorial, Stuart 12/5)
        order = list(pos['roles']) + sorted({g.row_role(r) for _, r, _ in holders} - set(pos['roles']))
        head = thead
        secs = ''.join(f'<section><h2>{e(role)}</h2><div class="scroll"><table class="list">{head}<tbody>{table_rows(hs)}</tbody></table></div></section>'
                       for role in order for hs in [[h for h in holders if g.row_role(h[1]) == role]] if hs)
        body = with_ptabs(f'''<div style="display:flex;flex-direction:column;gap:10px"><a class="back" href="index.html">← Positions</a>
<span class="tags"><span class="tag svc">{e(pos.get("group", "Service"))}</span><span class="tag">{e(pos.get("level", "").capitalize())} level</span></span>
<h1>{e(pos["name"])}</h1><p class="lede">{e(pos.get("body", ""))}{part_html(pos, d)}</p></div>''', secs + extra)
        (SITE / 'positions' / f'{pos["id"]}.html').write_text(page(pos['name'], body, d, 'positions'), encoding='utf-8')
        return
    part = part_html(pos, d)
    body = with_ptabs(f'''<div style="display:flex;flex-direction:column;gap:10px"><a class="back" href="index.html">← Positions</a>
<span class="tags"><span class="tag svc">{e(pos.get("group", "Service"))}</span><span class="tag">{e(pos.get("level", "").capitalize())} level</span></span>
<h1>{e(pos["name"])}</h1><p class="lede">{e(pos.get("body", ""))}{part}</p></div>
''', f'''{'' if pos.get('board_years') and not rows else f'''<section><h2>Who held it</h2><div class="scroll"><table class="list">{thead}<tbody>{rows or f'<tr><td colspan={ncol} class="faint">No one in the register yet</td></tr>'}</tbody></table></div></section>'''}{extra}''')
    (SITE / 'positions' / f'{pos["id"]}.html').write_text(page(pos['name'], body, d, 'positions'), encoding='utf-8')


def org_page(o):
    d = 1
    groups = g.org_people(o['id'])
    order = ['Offices held here', 'Members', 'Worked here', 'Taught here', 'Studied here', 'Trained here']
    secs = ''
    for k in order:
        if k not in groups:
            continue
        items = ''
        for p, r in sorted(groups[k], key=lambda x: (x[1].get('year') is None, x[0]['sort'])):
            extra = []
            if r.get('position') or (r.get('link') == 'held'):
                extra.append(link('positions', r.get('position') or r['to'], d))
            if r.get('link') in ('trained under', 'trained alongside'):
                extra.append(f'{e(r["link"])} {link("people", r["to"], d)}')
            for f in ('as', 'note'):
                if r.get(f):
                    extra.append(f'<span class="mute">{e(r[f])}</span>')
            items += (f'<li><span class="when">{when_html(r)}</span><span>{link("people", p["id"], d)}'
                      f'{" · " + " · ".join(extra) if extra else ""} {chip(r.get("source"))}</span></li>')
        secs += f'<div class="box"><h3>{k}</h3><ul class="rows">{items}</ul></div>'
    kids = g.child_orgs(o['id'])
    kids_html = ', '.join(link('organizations', k['id'], d) for k in sorted(kids, key=lambda k: k['name']))
    pos = [p for p in g.positions.values() if p.get('part_of') == o['id']]
    given = [a for a in g.awards.values() if a.get('given_by') == o['id']]
    evs = [ev for ev in g.events.values() if ev.get('organization') == o['id']]
    also = o.get('other_names', []) + ([o['short']] if o.get('short') else [])
    body = f'''<div style="display:flex;flex-direction:column;gap:10px"><a class="back" href="index.html">← Organizations</a>
<span class="tags"><span class="tag org">{e(o["kind"])}</span></span><h1>{e(o["name"])}</h1>
{f'<p class="mute" style="margin:0">Also known as {e(", ".join(also))}</p>' if also else ''}
{f'<p style="margin:0">Part of {link("organizations", o["part_of"], d)}</p>' if o.get("part_of") else ''}</div>
{f'<section><h2>People</h2><div class="cols3">{secs}</div></section>' if secs else '<p class="faint">No one in the register is linked here yet.</p>'}
{f'<section><h2>Within it</h2><p>{kids_html}</p></section>' if kids else ''}
{f'<section><h2>Positions</h2><p>{", ".join(link("positions", p["id"], d) for p in pos)}</p></section>' if pos else ''}
{f'<section><h2>Awards it gives</h2><p>{", ".join(link("awards", a["id"], d) for a in given)}</p></section>' if given else ''}
{f'<section><h2>Events</h2><p>{", ".join(link("events", ev["id"], d) for ev in evs)}</p></section>' if evs else ''}{group_photos(o, d)}'''
    (SITE / 'organizations' / f'{o["id"]}.html').write_text(page(o['name'], body, d, 'organizations'), encoding='utf-8')


def event_page(ev):
    d = 1
    items = ''.join(f'<li><span class="when">{when_html(r)}</span><span>{link("people", p["id"], d)} · '
                    f'{link("awards", r["award"], d) if r.get("award") else e(r.get("title") or r.get("link", ""))} {chip(r.get("source"))}</span></li>'
                    for p, r in g.event_people(ev['id']))
    body = f'''<div style="display:flex;flex-direction:column;gap:10px"><a class="back" href="index.html">← Events</a>
<span class="tags"><span class="tag evt">Event</span></span><h1>{e(ev["name"])}</h1>
<p class="mute" style="margin:0">{e(" · ".join(str(x) for x in [ev.get("year"), ev.get("place")] if x))}{(" · " + link("organizations", ev["organization"], d)) if ev.get("organization") else ""}</p></div>
<section><h2>What happened here</h2><ul class="rows">{items or "<li class=faint>Nothing recorded yet</li>"}</ul></section>'''
    (SITE / 'events' / f'{ev["id"]}.html').write_text(page(ev['name'], body, d, 'events'), encoding='utf-8')


def browse_page(kind, title, entries, sub):
    def table(xs):
        rows = ''.join(f'<tr><td><a href="{x["id"]}.html">{e(x["name"])}</a></td><td class="mute">{sub(x)}</td></tr>'
                       for x in sorted(xs, key=lambda x: x['name'].lower()))
        return f'<div class="scroll"><table class="list"><tbody>{rows}</tbody></table></div>'
    if kind == 'positions':   # PTG positions in their own section at the top (Stuart 12/5)
        ptg = [x for x in entries if x.get('part_of') == 'ptg']
        rest = [x for x in entries if x.get('part_of') != 'ptg']
        body = (f'<h1>{title}</h1><section><h2>Piano Technicians Guild</h2>{table(ptg)}</section>'
                + (f'<section><h2>Other positions</h2>{table(rest)}</section>' if rest else ''))
    else:
        body = f'<h1>{title}</h1>{table(entries)}'
    (SITE / kind / 'index.html').write_text(page(title, body, 1, kind), encoding='utf-8')


def main():
    global g
    g = load()
    if SITE.exists():
        shutil.rmtree(SITE)
    for k in ('people', 'awards', 'positions', 'organizations', 'events'):
        (SITE / k).mkdir(parents=True)
    shutil.copytree(ROOT / 'media', SITE / 'media')
    shutil.copy(TPL / 'site.css', SITE / 'site.css')
    shutil.copy(TPL / 'front.js', SITE / 'front.js')
    people = sorted(g.full_people().values(), key=lambda p: p['sort'].lower())
    imgs = {p['id']: images(p) for p in people}
    front_page(people, imgs)
    for p in g.people.values():
        (stub_page if p.get('stub') else lambda q: person_page(q, imgs))(p)
    for a in g.awards.values():
        award_page(a)
    for pos in g.positions.values():
        if not no_page('positions', pos):
            position_page(pos)
    for o in g.organizations.values():
        org_page(o)
    for ev in g.events.values():
        event_page(ev)
    browse_page('awards', 'Awards', g.awards.values(), lambda a: e(a.get('group', '')))
    browse_page('positions', 'Positions', [x for x in g.positions.values() if not no_page('positions', x) and not x.get('of')], lambda p: e(p.get('group', '')))   # region seats are listed on their parent page only (Stuart 12/6)
    browse_page('organizations', 'Organizations', g.organizations.values(), lambda o: e(o['kind']))
    browse_page('events', 'Events', g.events.values(), lambda ev: e(ev.get('year', '')))
    print(f'built site/ with {len(people)} people, {len(g.awards)} awards, {len(g.positions)} positions, '
          f'{len(g.organizations)} organizations, {len(g.events)} events')


if __name__ == '__main__':
    main()
