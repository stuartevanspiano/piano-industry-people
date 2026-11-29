#!/usr/bin/env python3
"""Reads people/*.md and writes one JSON file in the shape the old site code used
(PEOPLE, BIOS, LINKS, EDGES, EXTERNAL, POS, PH, FOC). Used to prove nothing is lost and as the
first step of building the site.
Usage: python3 scripts/build_data.py out.json
"""
import json, sys, base64, yaml
from pirlib import ROOT, read_person, type_to_code


def data_uri(rel):
    return 'data:image/jpeg;base64,' + base64.b64encode((ROOT / rel).read_bytes()).decode('ascii')


def build(img=data_uri):
    net = yaml.safe_load((ROOT / 'data' / 'network.yml').read_text(encoding='utf-8'))
    out = {'PEOPLE': [], 'BIOS': {}, 'LINKS': {}, 'EDGES': [], 'PH': {}, 'FOC': {},
           'EXTERNAL': [{'id': e['id'], 'name': e['name'], 'init': e['initials'], 'x': e['x'], 'y': e['y'], 'kind': 'x'} for e in net['external']],
           'POS': net['layout']}
    for f in sorted((ROOT / 'people').glob('*.md')):
        pid = f.stem
        fm, bios, links = read_person(f)
        dated = [(r['year'], 0, r) for r in fm.get('honors', []) if 'year' in r] + \
                [(r['year'], 1, r) for r in fm.get('service', []) if 'year' in r]
        dated.sort(key=lambda x: (x[0], x[1]))
        undated = [r['title'] for r in fm.get('honors', []) if 'year' not in r] + \
                  [r['title'] for r in fm.get('service', []) if 'year' not in r]
        out['PEOPLE'].append({
            'id': pid, 'sort': fm['sort'], 'name': fm['name'], 'init': fm['initials'],
            'born': fm.get('born'), 'died': fm.get('died'),
            'roles': fm['roles'], 'affil': fm['affiliation'], 'active': fm['active'],
            'honors': [{'y': y, 't': type_to_code(r['type']), 'l': r['title']} for y, _, r in dated],
            'undated': undated, 'facts': fm['facts'],
            'quote': {'text': fm['quote']['text'], 'src': fm['quote']['source'], 'by': fm['quote']['by']},
            'notes': fm.get('editor_notes', [])})
        out['BIOS'][pid] = bios
        out['LINKS'][pid] = links
        for c in fm.get('connections', []):
            out['EDGES'].append({'a': pid, 'b': c['with'], 'text': c['text']})
        ph = fm.get('photos')
        if ph:
            port = ph['portrait']
            out['PH'][pid] = {'portrait': img(port['file']), 'pcap': port.get('caption', ''),
                              'gallery': [{'src': img(g['file']), 'cap': g.get('caption', '')} for g in ph.get('gallery', [])]}
            out['FOC'][pid] = {'p': port.get('focus'), 'g': [g.get('focus') for g in ph.get('gallery', [])]}
    return out


if __name__ == '__main__':
    json.dump(build(), open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False)
