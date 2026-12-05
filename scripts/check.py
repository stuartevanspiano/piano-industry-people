#!/usr/bin/env python3
"""Checks every file in the register against the format rules. Exit code 1 if anything is wrong.
Usage: python3 scripts/check.py
"""
import re, sys
from pirlib import ROOT, load_vocab
from graph import load, LINK_TARGET, WORK_ROLES

vocab = load_vocab()
HONOR = set(vocab['honors']) | set(vocab['either'])
SERVICE = set(vocab['service']) | set(vocab['either'])
KNOWN_SOURCES = r'^(PTJ|WESTPAC|SCRC|MRCO|NAMM Oral History Interview|Steinway|SERC|APTTA|Europiano|My\.ptg Bio|Website|NBSS|Obituary|Notion note|Introduction|Kawai Bio|Posterboard Bio|Tribute|Personal Website|Other|Feature in|Laura Lee Smith Article|Queen of Parts Article)\b'
errors, warnings = [], []


def err(f, msg): errors.append(f'{f}: {msg}')
def warn(f, msg): warnings.append(f'{f}: {msg}')
def year_ok(y): return isinstance(y, int) and not isinstance(y, bool) and 1800 <= y <= 2100


try:
    g = load()
except Exception as e:  # a file that will not parse stops everything
    print('ERROR: cannot read the register:', e)
    sys.exit(1)

for kind in ('people', 'awards', 'positions', 'organizations', 'events'):
    for f in (ROOT / kind).glob('*.md'):
        if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*\.md', f.name):
            err(f'{kind}/{f.name}', 'file name must be lowercase letters, digits and hyphens')
    for e in getattr(g, kind).values():
        if not e.get('name'):
            err(f'{kind}/{e["id"]}.md', 'missing "name"')


def check_source(where, row):
    s = row.get('source')
    if not s:
        warn(where, 'no source (flag for review)')
    elif s not in g.sources:
        err(where, f'source "{s}" is not listed in data/sources.yml')


for a in g.awards.values():
    where = f'awards/{a["id"]}.md'
    if a.get('given_by') and a['given_by'] not in g.organizations:
        err(where, f'given_by "{a["given_by"]}" has no organization file')
    na = a.get('named_after')
    if na:
        if na.get('person') not in g.people:
            err(where, f'named_after person "{na.get("person")}" has no file')
        check_source(where + ' named_after', na)
    if a.get('origin'):
        check_source(where + ' origin', a['origin'])

for o in g.organizations.values():
    if o.get('part_of') and o['part_of'] not in g.organizations:
        err(f'organizations/{o["id"]}.md', f'part_of "{o["part_of"]}" has no organization file')
for kind in ('positions', 'organizations'):   # group photos (Stuart 12/5)
    for x in getattr(g, kind).values():
        for ref in (x.get('photos') or {}).get('gallery') or []:
            if not (ROOT / ref.get('file', '')).is_file():
                err(f'{kind}/{x["id"]}.md', f'photo file not found: {ref.get("file")}')
            if ref.get('source') and ref['source'] not in g.sources:
                err(f'{kind}/{x["id"]}.md', f'source "{ref["source"]}" is not listed in data/sources.yml')
for p in g.positions.values():   # board hub and region sub-pages (Stuart 12/5)
    where = f'positions/{p["id"]}.md'
    for key in ('parent', 'of'):
        if p.get(key) and p[key] not in g.positions:
            err(where, f'{key} "{p[key]}" has no position file')
    if p.get('region') and p['region'] not in g.organizations:
        err(where, f'region "{p["region"]}" has no organization file')
    if p.get('region') and not p.get('of'):
        err(where, 'a region sub-page needs "of" (the seat it narrows)')
    for s in p.get('seats') or []:
        if g.positions.get(s, {}).get('parent') != p['id']:
            err(where, f'seat "{s}" is not a position with parent: {p["id"]}')
for p in g.positions.values():
    if p.get('part_of') and p['part_of'] not in g.organizations:
        err(f'positions/{p["id"]}.md', f'part_of "{p["part_of"]}" has no organization file')

for p in g.people.values():
    name = f'people/{p["id"]}.md'
    if p.get('stub'):
        continue
    for key in ('name', 'sort', 'initials'):
        if key not in p:
            err(name, f'missing "{key}"')
    for r in p.get('roles', []):
        if r not in WORK_ROLES:
            err(name, f'role "{r}" is not one of: {", ".join(WORK_ROLES)}')
    for k in ('born', 'died'):
        if k in p and not year_ok(p[k]):
            err(name, f'{k} must be a four-digit year')
    a = p.get('active')
    if not (isinstance(a, list) and len(a) == 2 and (a[0] is None or year_ok(a[0])) and (a[1] is None or year_ok(a[1]))):
        err(name, 'active must be [start year or null, end year or null]; leave it out if unknown')
    for key, allowed, ref, folder in (('honors', HONOR, 'award', 'awards'), ('service', SERVICE, 'position', 'positions')):
        for i, row in enumerate(p.get(key) or []):
            where = f'{name} {key}[{i + 1}]'
            if row.get('type') not in allowed:
                err(where, f'type "{row.get("type")}" is not allowed in {key} (see schema/award-types.yml)')
            if not row.get('title'):
                err(where, 'missing title')
            if key == 'honors' and not row.get(ref):
                if row.get('type') != 'Other':
                    err(where, 'PTG honors need an award file (only non-PTG awards of type Other go without one)')
            elif row.get(ref) not in getattr(g, folder):
                err(where, f'{ref} "{row.get(ref)}" has no file in {folder}/')
            if key == 'service' and g.row_role(row) and g.row_role(row) not in g.positions[row['position']]['roles']:
                err(where, f'role "{g.row_role(row)}" is not in the roles list of positions/{row["position"]}.md')
            if 'year' in row and not year_ok(row['year']):
                err(where, 'year must be a four-digit year (leave it out if unknown)')
            for k in ('org', 'at'):
                if row.get(k) and not (row[k] in g.organizations or row[k] in g.events):
                    err(where, f'{k} "{row[k]}" has no organization or event file')
            t = str(row.get('title', ''))
            if 'Crowl-Travis' in t:
                err(where, 'drop "Crowl-Travis" from award titles')
            if 'PTGF' in t:
                err(where, 'spell out "PTG Foundation" instead of PTGF')
            if 'year' not in row:
                warn(where, f'no year for "{t}" (flag for review)')
            check_source(where, row)
    for i, l in enumerate(p.get('links') or []):
        where = f'{name} links[{i + 1}]'
        kinds = LINK_TARGET.get(l.get('link'))
        if not kinds:
            err(where, f'link type "{l.get("link")}" is not one of: {", ".join(LINK_TARGET)}')
            continue
        if not any(l.get('to') in getattr(g, k) for k in kinds):
            err(where, f'"{l.get("to")}" has no file in {" or ".join(kinds)}/')
        if l.get('at') and not (l['at'] in g.organizations or l['at'] in g.events):
            err(where, f'at "{l["at"]}" has no organization or event file')
        if l['link'] == 'held' and not l.get('at') and g.positions.get(l.get('to'), {}).get('group') not in ('Committee', 'Chapter office', 'Local office', 'Service role'):
            err(where, 'a held link needs "at" (the chapter or body)')
        check_source(where, l)
    if p.get('died_on'):
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(p['died_on'].get('date', ''))) or str(p['died_on']['date'])[:4] != str(p.get('died')):
            err(name, 'died_on.date must be YYYY-MM-DD and match died')
        check_source(name + ' died_on', p['died_on'])
    for i, x in enumerate(p.get('timeline') or []):
        where = f'{name} timeline[{i + 1}]'
        if not year_ok(x.get('year')):
            err(where, 'needs a four-digit year')
        if not x.get('text'):
            err(where, 'needs text')
        check_source(where, x)
    for i, d in enumerate(p.get('disputes') or []):
        for v in d.get('versions', []):
            check_source(f'{name} disputes[{i + 1}]', v)
    if not p['bios']:
        warn(name, 'no bios')
    for b in p['bios']:
        if not b['p']:
            err(name, f'bio "{b["t"]}" is empty')
        if not re.match(KNOWN_SOURCES, b['t']):
            warn(name, f'bio heading "{b["t"]}" does not start with a known source label')
    for l in p['web_links']:
        if not l['u'].startswith(('http://', 'https://')):
            err(name, f'link "{l["t"]}" is not a web address')
    ph = p.get('photos') or {}
    for ref in ([ph['portrait']] if ph.get('portrait') else []) + list(ph.get('gallery') or []):
        if not (ROOT / ref.get('file', '')).is_file():
            err(name, f'photo file not found: {ref.get("file")}')

# names of organizations, events, awards and positions are in title case (Sean 11/24)
SMALL = {'of', 'and', 'the', 'a', 'an', 'at', 'in', 'for', 'to', 'on', 'by'}
for kind, ents in (('organizations', g.organizations), ('events', g.events), ('awards', g.awards), ('positions', g.positions)):
    for ent in ents.values():
        words = re.findall(r"[A-Za-z][\w’'-]*", ent['name'])
        bad = [w for i, w in enumerate(words) if w[0].islower() and (i == 0 or w not in SMALL)]
        if ent.get('native_name'):  # a name in its own language keeps its own small words (Museu de la Música)
            bad = []
        if bad:
            err(f'{kind}/{ent["id"]}.md', f'name should be in title case (lowercase: {", ".join(bad)})')

for w in warnings:
    print('warning:', w)
for e in errors:
    print('ERROR:', e)
counts = ', '.join(f'{len(getattr(g, k))} {k}' for k in ('people', 'awards', 'positions', 'organizations', 'events'))
print(f'Checked {counts}: {len(errors)} errors, {len(warnings)} warnings')
sys.exit(1 if errors else 0)
