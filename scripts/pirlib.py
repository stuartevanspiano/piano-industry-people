"""Shared helpers: type vocabulary, reading and writing person files."""
import re, yaml, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
HONOR_CODE = {'Golden Hammer': 'gh', 'Hall of Fame': 'hof', 'Member of Note': 'mon', 'Examiner of the Year': 'exam'}


def load_vocab():
    return yaml.safe_load((ROOT / 'schema' / 'award-types.yml').read_text(encoding='utf-8'))


def type_to_code(t):
    """Old site code for an award type (used only to rebuild the legacy data file)."""
    if t in HONOR_CODE: return HONOR_CODE[t]
    if t in ('PTG President', 'PTG Board'): return 'office'
    if t == 'Institute Director': return 'inst'
    return 'other'


def split_front_matter(text):
    m = re.match(r'^---\n(.*?)\n---\n?(.*)$', text, re.S)
    if not m: raise ValueError('missing front matter')
    return yaml.safe_load(m.group(1)) or {}, m.group(2)


def parse_body(body):
    """Returns (bios, links). bios = [{'t': heading, 'p': [paragraphs]}]."""
    bios, links = [], []
    section = None
    cur = None
    buf = []
    def flush():
        nonlocal buf
        if cur is not None:
            text = '\n'.join(buf).strip('\n')
            cur['p'] = [p for p in re.split(r'\n\s*\n', text)] if text.strip() else []
        buf = []
    for line in body.split('\n'):
        if line.startswith('## '):
            flush(); cur = None; section = line[3:].strip(); continue
        if section == 'Bios' and line.startswith('### '):
            flush(); cur = {'t': line[4:].strip(), 'p': []}; bios.append(cur); continue
        if section == 'Bios':
            buf.append(line)
        elif section == 'Links':
            m = re.match(r'^- \[(.*)\]\((.*)\)\s*$', line)
            if m: links.append({'t': m.group(1), 'u': m.group(2)})
    flush()
    return bios, links


def read_person(path):
    fm, body = split_front_matter(pathlib.Path(path).read_text(encoding='utf-8'))
    bios, links = parse_body(body)
    return fm, bios, links
