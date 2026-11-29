"""Draft register files from Sean's Notion export (People (test) Markdown export).

    python3 tools/from_export.py EXPORT_DIR "Last, First=file-id" ...

For each person: writes people/<id>.md with name, sort, initials, born, died, roles, country,
honors/service rows parsed from the "Awards:" line, the bios copied word for word, and the web links.
Photos are done separately by tools/export_photos.py. Everything else (connections, committees,
notes, sources for honors) is added by hand after reading the bios. Prints a digest to read.
Existing files are only replaced when they are stubs, unless --force is given.
"""
import re, sys, pathlib, json

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORK = ['Technician', 'Educator', 'Author', 'Manufacturer', 'Sales / Executive', 'Concert Technician', 'Player Piano / Historic']
REGIONS = {'NE': ('northeast-region', 'Northeast'), 'SE': ('southeast-region', 'Southeast'), 'SC': ('south-central-region', 'South Central'),
           'CE': ('central-east-region', 'Central East'), 'CW': ('central-west-region', 'Central West'), 'W': ('western-region', 'Western'),
           'PNW': ('pacific-northwest-region', 'Pacific Northwest'), 'SW': ('southwest-region', 'Southwest')}


def parse_export(text):
    lines = text.split('\n')
    name = lines[0][2:].strip() if lines[0].startswith('# ') else ''
    props, section, bios, links, cur = {}, 'top', [], [], None
    for l in lines[1:]:
        if l.startswith('## '):
            section = l[3:].strip(); cur = None; continue
        if section == 'top':
            m = re.match(r'^([A-Z][A-Za-z ]+): (.*)$', l)
            if m: props[m.group(1)] = m.group(2)
        elif section == 'Bios':
            if l.startswith('- ') and not l.startswith('    '):
                cur = {'t': l[2:].strip(), 'lines': []}; bios.append(cur)
            elif cur is not None:
                cur['lines'].append(l[4:] if l.startswith('    ') else l)
        elif section == 'Links':
            if l.strip():
                links.append(l.strip())
    for b in bios:
        paras, buf = [], []
        for l in b['lines'] + ['']:
            s = l.rstrip()
            if not s.strip():
                if buf: paras.append(' '.join(x.strip() for x in buf)); buf = []
                continue
            buf.append(s)
        out = []
        for p in paras:
            p = re.sub(r'^- ', '', p)                                   # a byline written as a bullet
            p = re.sub(r'\[(\*\*)?([^\]]+?)(\*\*)?\]\((https?://[^)]+)\)', r'\2', p)  # links keep their visible text
            out.append(p)
        b['p'] = out
    return name, props, bios, links


def display_name(heading):
    last, _, first = heading.partition(', ')
    if not first:
        return heading, heading
    suffix = ''
    m = re.match(r'^(.*?)\s+(Jr\.?|Sr\.?|II|III)(\s+“.*”)?$', first)
    if m:
        first, suffix = (m.group(1) + (m.group(3) or '')).strip(), ' ' + m.group(2)
    return f'{first} {last}{suffix}', heading


def initials(name, sort=None):
    """First letter of the called name (a nickname in quotes, else the first word that is not an initial) + the surname's first letter."""
    m = re.search(r'[“"](.+?)[”"]', name)
    words = [w for w in name.split() if w.rstrip('.') not in ('Dr', 'Rev', 'Mr', 'Mrs')]
    non = [w for w in words[:-1] if not re.fullmatch(r'[A-Z]\.?', w)]
    first = m.group(1) if m else (non[0] if non else words[0])
    last = sort.split(',')[0].strip() if sort else [w for w in words if w.rstrip('.') not in ('Jr', 'Sr', 'II', 'III')][-1]
    return (first[0] + last[0]).upper()


def award_rows(s):
    rows, odd = [], []
    for title in re.findall(r'(.+?) \(https://app\.notion\.com/[^)]*\)(?:, |$)', s or ''):
        title = title.strip().lstrip(', ')
        m = re.match(r'^(\d{4})(?:\s*[-–]\s*(\d{4}))?\s+(.*)$', title)
        y1, y2, t = (int(m.group(1)), m.group(2), m.group(3)) if m else (None, None, title)
        when = f'{y1} to {y2}' if y2 else None
        r = None
        if t == 'Member of Note': r = ('honors', {'type': 'Member of Note', 'title': 'Member of Note', 'award': 'member-of-note'})
        elif t == 'Hall of Fame': r = ('honors', {'type': 'Hall of Fame', 'title': 'Hall of Fame', 'award': 'hall-of-fame'})
        elif t.startswith('Golden Hammer'): r = ('honors', {'type': 'Golden Hammer', 'title': 'Golden Hammer Award', 'award': 'golden-hammer'})
        elif t == 'Examiner of the Year': r = ('honors', {'type': 'Examiner of the Year', 'title': 'Examiner of the Year', 'award': 'examiner-of-the-year'})
        elif t.startswith('Jack Greenfield'): r = ('honors', {'type': 'Jack Greenfield', 'title': 'Jack Greenfield Award', 'award': 'jack-greenfield-award'})
        elif t == 'Presidential Citation': r = ('honors', {'type': 'Presidential Citation', 'title': 'Presidential Citation', 'award': 'presidential-citation'})
        elif t in ('PTG President', 'President'): r = ('service', {'type': 'PTG President', 'title': 'PTG President' + (f', {y1} to {y2}' if y2 else ''), 'position': 'ptg-president'})
        elif t in ('Vice President', 'PTG Vice President'): r = ('service', {'type': 'PTG Board', 'title': 'PTG Vice President', 'position': 'ptg-vice-president'})
        elif t in ('Secretary-Treasurer', 'PTG Secretary-Treasurer'): r = ('service', {'type': 'PTG Board', 'title': 'PTG Secretary-Treasurer', 'position': 'ptg-secretary-treasurer'})
        elif t in ('Institute Director', 'PTG Institute Director'): r = ('service', {'type': 'Institute Director', 'title': 'Institute Director', 'position': 'national-institute-director'})
        else:
            m2 = re.match(r'^([A-Z]{1,3})RVP$', t)
            if m2 and m2.group(1) in REGIONS:
                org, reg = REGIONS[m2.group(1)]
                r = ('service', {'type': 'PTG Board', 'title': f'{reg} Regional Vice President', 'position': 'ptg-regional-vice-president', 'org': org})
            elif t == 'RVP':
                r = ('service', {'type': 'PTG Board', 'title': 'Regional Vice President', 'position': 'ptg-regional-vice-president'})
        if r is None:
            odd.append(title); continue
        row = dict(r[1])
        if y1: row = {'year': y1, **row}
        if when: row['when'] = when
        row['source'] = 'award-lines'
        rows.append((r[0], row))
    return rows, odd


def yaml_row(d):
    def v(x):
        if isinstance(x, int): return str(x)
        x = str(x)
        return "'" + x.replace("'", "''") + "'" if re.search(r'[:#,\[\]{}&*!|>%@`"]', x) or x != x.strip() else x
    return '- {' + ', '.join(f'{k}: {v(x)}' for k, x in d.items()) + '}'


def main():
    exp = pathlib.Path(sys.argv[1]); force = '--force' in sys.argv
    digest = []
    for arg in [a for a in sys.argv[2:] if '=' in a]:
        heading, pid = arg.split('=')
        md = next(exp.glob(heading.rstrip('.') + ' [0-9a-f]*.md'))
        name, props, bios, links = parse_export(md.read_text(encoding='utf-8'))
        disp, sort = display_name(name)
        f = ROOT / 'people' / f'{pid}.md'
        if f.exists() and not force and 'stub: true' not in f.read_text():
            print('SKIP (exists):', pid); continue
        roles = [r.strip() for r in props.get('Roles', '').split(',') if r.strip() in WORK]
        fm = [f'name: {disp}', f'sort: {sort}', f'initials: {initials(disp, sort)}']
        for k in ('Born', 'Died'):
            if props.get(k): fm.append(f'{k.lower()}: {int(float(props[k]))}')
        fm.append('roles: [' + ', '.join(roles) + ']')
        if props.get('Region') in ('USA', 'Canada', 'Germany', 'Spain'): fm.append(f'country: {props["Region"]}')
        rows, odd = award_rows(props.get('Awards'))
        for key in ('honors', 'service'):
            rs = [r for k, r in rows if k == key]
            if rs: fm.append(f'{key}:'); fm += [yaml_row(r) for r in rs]
        body = ['## Bios', '']
        for b in bios:
            body += [f'### {b["t"]}', ''] + sum([[p, ''] for p in b['p']], [])
        body += ['## Links', '']
        for l in links:
            m = re.match(r'^\[(.+?)\]\((https?://[^)]+)\)\s*(.*)$', l)
            if m:
                extra = (' ' + m.group(3).strip(' -–')) if m.group(3).strip(' -–') else ''
                body.append(f'- [{m.group(1)}{(", " + extra.strip()) if extra else ""}]({m.group(2)})')
            elif l.startswith('- ['):
                body.append(l)
            else:
                body.append(f'<!-- link-section text: {l} -->')
        f.write_text('---\n' + '\n'.join(fm) + '\n---\n\n' + '\n'.join(body).rstrip() + '\n', encoding='utf-8')
        digest.append({'id': pid, 'name': disp, 'props': props, 'odd_awards': odd,
                       'bios': [(b['t'], b['p']) for b in bios], 'links': links})
    (ROOT.parent / 'digest.json').write_text(json.dumps(digest, ensure_ascii=False, indent=1))
    print('wrote', len(digest))


if __name__ == '__main__':
    main()
