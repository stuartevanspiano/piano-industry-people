"""One-off migration: turns the JSON dumped from the old site into people/*.md and media/*.
Usage: python3 tools/convert_to_markdown.py extracted.json
"""
import json, re, sys, base64, yaml, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
d = json.load(open(sys.argv[1], encoding='utf-8'))

class Flow(dict): pass
class FlowList(list): pass
yaml.SafeDumper.add_representer(FlowList, lambda dumper, data: dumper.represent_sequence('tag:yaml.org,2002:seq', data, flow_style=True))
yaml.SafeDumper.add_representer(Flow, lambda dumper, data: dumper.represent_mapping('tag:yaml.org,2002:map', data, flow_style=True))
yaml.SafeDumper.ignore_aliases = lambda *a: True

def is_service(t, l):
    if t in ('office', 'inst'): return True
    if t and t != 'other': return False
    if re.search(r'award|citation|medal|honou?r|recognition|lifetime|outstanding|prize|member of note|hall of fame|golden hammer|man of the year', l, re.I): return False
    return bool(re.search(r'president|secretary|treasurer|board|director|chair|trustee|officer|founder|editor|committee|vice', l, re.I))

def type_of(t, l):
    if t == 'gh' or re.search(r'golden hammer', l, re.I): return 'Golden Hammer'
    if t == 'hof' or re.search(r'hall of fame', l, re.I): return 'Hall of Fame'
    if t == 'mon' or re.search(r'member of note', l, re.I): return 'Member of Note'
    if t == 'exam' or re.search(r'examiner of the year', l, re.I): return 'Examiner of the Year'
    if re.search(r'presidential citation', l, re.I): return 'Presidential Citation'
    if re.search(r'greenfield', l, re.I): return 'Jack Greenfield'
    if t == 'inst' or re.search(r'institute director', l, re.I): return 'Institute Director'
    if re.search(r'foundation', l, re.I): return 'PTG Foundation'
    if re.search(r'auxiliary', l, re.I): return 'PTG Auxiliary'
    if re.search(r'vice president', l, re.I): return 'PTG Board'
    if t == 'office' or (re.search(r'\bpresident\b', l, re.I) and re.search(r'ptg', l, re.I)):
        return 'PTG President' if re.search(r'\bpresident\b', l, re.I) else 'PTG Board'
    return 'Other'

def save_image(data_uri, dest):
    head, b64 = data_uri.split(',', 1)
    assert head == 'data:image/jpeg;base64', head
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(base64.b64decode(b64))

ext_ids = {e['id'] for e in d['EXTERNAL']}
sample_ids = [p['id'] for p in d['PEOPLE']]

# network data (people who have no file yet, and the map layout)
net = {'external': [{'id': e['id'], 'name': e['name'], 'initials': e['init'], 'x': e['x'], 'y': e['y']} for e in d['EXTERNAL']],
       'layout': {k: v for k, v in d['POS'].items()}}
(ROOT / 'data' / 'network.yml').write_text(
    '# People named in bios who do not have their own file yet, plus map positions for the Connections tab.\n' +
    yaml.dump(net, Dumper=yaml.SafeDumper, allow_unicode=True, sort_keys=False, width=1000), encoding='utf-8')

# connections are stored in the file of a sample person (the first endpoint that has a file)
conn = {pid: [] for pid in sample_ids}
for e in d['EDGES']:
    owner, other = (e['a'], e['b']) if e['a'] in sample_ids else (e['b'], e['a'])
    conn[owner].append({'with': other, 'text': e['text']})

for p in d['PEOPLE']:
    pid = p['id']
    honors, service, un_h, un_s = [], [], [], []
    for h in p['honors']:
        entry = Flow(year=h['y'], type=type_of(h['t'], h['l']), title=h['l'])
        (service if is_service(h['t'], h['l']) else honors).append(entry)
    for u in p['undated']:
        entry = Flow(type=type_of(None, u), title=u)
        (un_s if is_service(None, u) else un_h).append(entry)
    honors += un_h; service += un_s
    fm = {'name': p['name'], 'sort': p['sort'], 'initials': p['init']}
    if p['born'] is not None: fm['born'] = p['born']
    if p['died'] is not None: fm['died'] = p['died']
    fm['roles'] = FlowList(p['roles']); fm['affiliation'] = p['affil']; fm['active'] = FlowList(p['active'])
    fm['honors'] = honors; fm['service'] = service
    fm['facts'] = p['facts']
    fm['quote'] = {'text': p['quote']['text'], 'source': p['quote']['src'], 'by': p['quote']['by']}
    if p['notes']: fm['editor_notes'] = p['notes']
    ph = d['PH'].get(pid)
    if ph:
        foc = d['FOC'].get(pid, {'p': None, 'g': []})
        port = Flow(file=f'media/{pid}/portrait.jpg')
        if ph.get('pcap'): port['caption'] = ph['pcap']
        if foc.get('p'): port['focus'] = FlowList(foc['p'])
        save_image(ph['portrait'], ROOT / 'media' / pid / 'portrait.jpg')
        gal = []
        for i, g in enumerate(ph['gallery'], 1):
            f = Flow(file=f'media/{pid}/gallery-{i:02d}.jpg')
            if g.get('cap'): f['caption'] = g['cap']
            if i - 1 < len(foc['g']) and foc['g'][i - 1]: f['focus'] = FlowList(foc['g'][i - 1])
            save_image(g['src'], ROOT / 'media' / pid / f'gallery-{i:02d}.jpg')
            gal.append(f)
        fm['photos'] = {'portrait': port, 'gallery': gal}
    if conn[pid]: fm['connections'] = conn[pid]
    out = '---\n' + yaml.dump(fm, Dumper=yaml.SafeDumper, allow_unicode=True, sort_keys=False, width=1000, default_flow_style=False) + '---\n\n'
    bios = d['BIOS'].get(pid, [])
    out += '## Bios\n\n'
    for b in bios:
        out += f"### {b['t']}\n\n" + '\n\n'.join(b['p']) + '\n\n'
    links = d['LINKS'].get(pid, [])
    if links:
        out += '## Links\n\n' + ''.join(f"- [{l['t']}]({l['u']})\n" for l in links)
    (ROOT / 'people' / f'{pid}.md').write_text(out.rstrip('\n') + '\n', encoding='utf-8')
print('wrote', len(d['PEOPLE']), 'people')
