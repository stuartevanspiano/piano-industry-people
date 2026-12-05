"""Loads every entry in the register and works out the links in both directions.

    from graph import load
    g = load()
    g.people['cunningham'], g.awards['golden-hammer'], g.recipients('golden-hammer') ...
"""
import re
import yaml
from pirlib import ROOT, split_front_matter, parse_body

KINDS = {'people': 'people', 'awards': 'awards', 'positions': 'positions',
         'organizations': 'organizations', 'events': 'events'}
LINK_TARGET = {  # link type -> folders its `to` may point into
    'member of': ('organizations',), 'worked for': ('organizations',), 'studied at': ('organizations',),
    'taught at': ('organizations', 'events'), 'trained under': ('people',), 'trained alongside': ('people',),
    'worked with': ('people',), 'held': ('positions',),
}
SYMMETRIC = {'trained alongside', 'worked with'}
INVERSE = {'trained under': 'trained', 'member of': 'members', 'worked for': 'staff',
           'studied at': 'students', 'taught at': 'teachers'}
WORK_ROLES = ['Technician', 'Educator', 'Author', 'Manufacturer', 'Sales / Executive', 'Concert Technician', 'Player Piano / Historic']
HONOR_GROUPS = ['Golden Hammer', 'Hall of Fame', 'Member of Note', 'Examiner of the Year', 'Presidential Citation',
                'Jack Greenfield', 'PTG Foundation award', 'Other honors']
SERVICE_GROUPS = ['PTG President', 'PTG Vice President', 'PTG Regional Vice President', 'National Institute Director',
                  'PTG Secretary-Treasurer', 'PTG Staff', 'PTJ Editorial', 'Chapter office', 'PTG Foundation', 'PTG Auxiliary', 'Pre-PTG', 'Other service']


class Entry(dict):
    """Front matter plus `id`, `_type` and, for people, `bios` and `links_out` (body links)."""


class Graph:
    def __init__(self):
        self.people, self.awards, self.positions, self.organizations, self.events = {}, {}, {}, {}, {}
        self.sources = {}

    def get(self, kind, id):
        return getattr(self, kind).get(id)

    def find(self, id):
        for k in KINDS:
            e = getattr(self, k).get(id)
            if e is not None:
                return e
        return None

    def full_people(self):
        return {k: v for k, v in self.people.items() if not v.get('stub')}

    # --- reverse lookups -------------------------------------------------------
    def recipients(self, award_id):
        out = []
        for p in self.full_people().values():
            for r in p.get('honors', []):
                if r.get('award') == award_id:
                    out.append((p, r))
        return sorted(out, key=lambda x: (x[1].get('year') is None, -(x[1].get('year') or 0), x[0]['sort']))

    def holders(self, position_id):
        out = []
        for p in self.full_people().values():
            for r in p.get('service', []):
                if r.get('position') == position_id:
                    out.append((p, r, r.get('org')))
            for l in p.get('links', []):
                if l['link'] == 'held' and l['to'] == position_id:
                    out.append((p, l, l.get('at')))
        return sorted(out, key=lambda x: (x[1].get('year') is None, -(x[1].get('year') or 0), x[0]['sort']))

    def org_people(self, org_id):
        """{group name: [(person, record)]} for everyone linked to this organization."""
        groups = {}
        def add(name, p, r):
            groups.setdefault(name, []).append((p, r))
        for p in self.full_people().values():
            for l in p.get('links', []):
                if l['to'] == org_id and l['link'] in INVERSE:
                    add({'members': 'Members', 'staff': 'Worked here', 'students': 'Studied here',
                         'teachers': 'Taught here'}[INVERSE[l['link']]], p, l)
                if l['link'] == 'held' and l.get('at') == org_id:
                    add('Offices held here', p, l)
                if l['link'] in ('trained under', 'trained alongside') and l.get('at') == org_id:
                    add('Trained here', p, l)
            for r in p.get('service', []):
                if r.get('org') == org_id:
                    add('Offices held here', p, r)
        return groups

    def event_people(self, event_id):
        out = []
        for p in self.full_people().values():
            for r in p.get('honors', []) + p.get('service', []):
                if r.get('at') == event_id:
                    out.append((p, r))
            for l in p.get('links', []):
                if l['to'] == event_id or l.get('at') == event_id:
                    out.append((p, l))
        return out

    def person_links(self, pid):
        """Every person-to-person link touching pid: [(link type, other id, record, direction)]."""
        out = []
        for p in self.people.values():
            for l in p.get('links', []):
                if l['link'] not in ('trained under', 'trained alongside', 'worked with'):
                    continue
                if p['id'] == pid:
                    out.append((l['link'], l['to'], l, 'out'))
                elif l['to'] == pid:
                    out.append((l['link'], p['id'], l, 'in'))
        # a pair linked from both pages is shown once, using this page's own row
        own = {(t, o) for t, o, _, d in out if d == 'out'}
        return [x for x in out if x[3] == 'out' or (x[0], x[1]) not in own]

    def awards_named_after(self, pid):
        return [a for a in self.awards.values() if (a.get('named_after') or {}).get('person') == pid]

    def child_orgs(self, org_id):
        return [o for o in self.organizations.values() if o.get('part_of') == org_id]

    # --- roles inside a grouped position (PTJ Editorial, Stuart 12/5) ------------
    def row_role(self, row):
        """The specific role a service row holds when its position lists `roles`; else None."""
        pos = self.positions.get(row.get('position') or '', {})
        if not pos.get('roles'):
            return None
        return row.get('role') or re.sub(r', (\d{4}|from \d{4}).*$', '', str(row.get('title', '')))

    def row_label(self, row):
        """What a service row is called: its role in a grouped position, else the position's name."""
        return self.row_role(row) or self.positions[row['position']]['name']

    # --- grouping for the "What they did" filter -------------------------------
    def honor_group(self, row):
        t = row.get('type')
        if t in HONOR_GROUPS:
            return t
        if t == 'PTG Foundation':
            return 'PTG Foundation award'
        return 'Other honors'

    def service_group(self, row):
        pos = self.positions.get(row.get('position') or row.get('to'), {})
        name = pos.get('name', '')
        if name in SERVICE_GROUPS:
            return name
        if pos.get('group') == 'Chapter office':
            return 'Chapter office'
        if pos.get('group') in ('Committee', 'Service role'):
            return None          # shown in the Service box, but no filter choice (Sean 11/21, 11/25)
        t = row.get('type')
        if t in ('PTG Foundation', 'PTG Auxiliary', 'Pre-PTG'):
            return t
        return 'Other service'

    def what_they_did(self, p):
        work = [r for r in p.get('roles', []) if r in WORK_ROLES]
        honors, service = [], []
        for r in p.get('honors', []):
            g = self.honor_group(r)
            if g not in honors:
                honors.append(g)
        for r in p.get('service', []) + [l for l in p.get('links', []) if l['link'] == 'held']:
            g = self.service_group(r)
            if g and g not in service:
                service.append(g)
        return {'Work': work, 'Honors': honors, 'Service': service}

    def ptg_regions(self, p):
        regs = []
        for r in p.get('service', []):
            o = self.organizations.get(r.get('org') or '')
            if o and o.get('kind') == 'PTG region' and o['name'] not in regs:
                regs.append(o['name'])
        for l in p.get('links', []):
            o = self.organizations.get(l.get('at') or l.get('to') or '')
            if o and o.get('kind') == 'PTG chapter':
                parent = self.organizations.get(o.get('part_of') or '')
                if parent and parent.get('kind') == 'PTG region' and parent['name'] not in regs:
                    regs.append(parent['name'])
        return regs

    def person_orgs(self, p):
        ids = []
        for l in p.get('links', []):
            for k in ('to', 'at'):
                if l.get(k) in self.organizations and l[k] not in ids:
                    ids.append(l[k])
        for r in p.get('service', []):
            if r.get('org') in self.organizations and r['org'] not in ids:
                ids.append(r['org'])
        return ids


def _read(path):
    fm, body = split_front_matter(path.read_text(encoding='utf-8'))
    return fm, body


def load():
    g = Graph()
    for kind in KINDS:
        for f in sorted((ROOT / kind).glob('*.md')):
            fm, body = _read(f)
            e = Entry(fm)
            e['id'], e['_type'] = f.stem, kind
            if kind == 'people':
                bios, links = parse_body(body)
                e['bios'], e['web_links'] = bios, links
                e.setdefault('honors', []); e.setdefault('service', []); e.setdefault('links', [])
                e.setdefault('roles', []); e.setdefault('active', [None, None])  # active is optional (11/25)
            else:
                e['body'] = body.strip()
            getattr(g, kind)[f.stem] = e
    for s in yaml.safe_load((ROOT / 'data' / 'sources.yml').read_text(encoding='utf-8')):
        g.sources[s['id']] = s
    return g
