import re, sys, pathlib, urllib.parse
from PIL import Image
import numpy as np

def trim_border(im, tol=14, step=28, max_cut=0.25):
    """Cut a frame only: a band of one flat color at the very edge that is clearly a different color from the
    picture just inside it (a sharp edge), found on BOTH sides of a pair (left+right or top+bottom), as a
    frame or letterbox is. Plain backgrounds that run from the edge into the photo are never cut (Sean 11/25)."""
    a = np.asarray(im.convert('RGB')).astype(int)
    h, w, _ = a.shape
    def line(side, k):
        return {'t': a[k], 'b': a[h - 1 - k], 'l': a[:, k], 'r': a[:, w - 1 - k]}[side]
    def band(side, step=step):
        n = h if side in 'tb' else w
        edge = np.median(line(side, 0), axis=0)
        k = 0
        while k < n * max_cut:
            ln = line(side, k)
            med = np.median(ln, axis=0)
            if np.abs(med - edge).max() > tol or (np.abs(ln - med).max(axis=1) <= tol).mean() < 0.96:
                break
            k += 1
        if k == 0 or k >= n * max_cut:
            return 0, edge
        # the picture just inside must clearly differ (look a few lines in, past any blended edge line)
        diff = max(np.abs(np.median(line(side, min(k + j, n - 1)), axis=0) - edge).max() for j in range(1, 6))
        return (k if diff > step else 0), edge
    bands = {s_: band(s_) for s_ in 'tblr'}
    def pair(x, y):
        (kx, ex), (ky, ey) = bands[x], bands[y]
        return kx > 0 and ky > 0 and np.abs(ex - ey).max() <= 30
    keep = set()
    if pair('l', 'r'): keep |= {'l', 'r'}
    if pair('t', 'b'): keep |= {'t', 'b'}
    if keep and ({'l', 'r'} <= keep or {'t', 'b'} <= keep):
        # a frame that also shows on a third side (same color) is trimmed there too
        # (the edge test is gentler here, because a frame already found on two sides makes it a frame)
        ref = bands[next(iter(keep))][1]
        for s_ in 'tblr':
            if s_ in keep:
                continue
            k2, e2 = band(s_, step=10)
            if k2 > 0 and np.abs(e2 - ref).max() <= 30:
                bands[s_] = (k2, e2); keep.add(s_)
    if not keep:
        return im
    t = bands['t'][0] if 't' in keep else 0; b = bands['b'][0] if 'b' in keep else 0
    l = bands['l'][0] if 'l' in keep else 0; r = bands['r'][0] if 'r' in keep else 0
    return im.crop((l, t, w - r, h - b))
def trim_hairline(im, tol=22, most=7):
    """Remove a thin frame rule (up to ~6 px, one color, often with a 1 px blended edge) that runs along ALL
    FOUR edges, e.g. the black line left inside a mat. A flat band wider than that is a background: kept."""
    a = np.asarray(im.convert('RGB')).astype(int)
    h, w, _ = a.shape
    def flat(ln):
        med = np.median(ln, axis=0)
        return (np.abs(ln - med).max(axis=1) <= tol).mean() >= 0.95, med
    def run(get, n):
        ok, prev = flat(get(0))
        if not ok:
            return 0
        k, start = 1, 1
        ok1, c1 = flat(get(1))
        if ok1 and np.abs(c1 - prev).max() > tol:   # line 0 was a blended edge; the rule's color is line 1
            prev, k = c1, 2
        while k < most:
            ok, med = flat(get(k))
            if not ok or np.abs(med - prev).max() > tol:
                break
            k += 1
        return k if k < most else 0
    ks = [run(lambda k: a[k], h), run(lambda k: a[h - 1 - k], h), run(lambda k: a[:, k], w), run(lambda k: a[:, w - 1 - k], w)]
    if min(ks) == 0:
        return im
    t, b, l, r = ks
    return im.crop((l, t, w - r, h - b))

EXP = pathlib.Path('/mnt/user-data/uploads/80f041a3-e553-4402-9891-a7a70cc683f0-ExportBlock-a3597b6f-1387-4f53-a103-353f1db6eeef/People (test)')
REG = pathlib.Path('/home/claude/reg/piano-industry-register')
MAP = dict(x.split('=') for x in sys.argv[1:])  # "Abel, Alexander=abel-alexander"
def save(src, dst):
    im = Image.open(src)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[-1]); im = bg
    else: im = im.convert('RGB')
    im = trim_border(im)        # one pass only: a second pass would eat plain background inside the frame
    im = trim_hairline(im)
    if max(im.size) > 1600: im.thumbnail((1600, 1600))
    dst.parent.mkdir(parents=True, exist_ok=True); im.save(dst, 'JPEG', quality=86)
for name, pid in MAP.items():
    md = next(EXP.glob(name.rstrip('.') + ' *.md'))
    lines = md.read_text(encoding='utf-8').split('\n')
    section, portrait, gallery = 'top', None, []
    for i, l in enumerate(lines):
        if l.startswith('## '): section = l[3:].strip(); continue
        m = re.match(r'!\[(.*?)\]\((.*?)\)', l.strip())
        if not m: continue
        f = EXP / urllib.parse.unquote(m.group(2))
        cap = None
        for nxt in lines[i+1:]:
            if not nxt.strip(): continue
            if not nxt.startswith(('!', '#')): cap = nxt.strip()
            break
        if section == 'top' and portrait is None: portrait = f
        elif section == 'Photos': gallery.append((f, cap))
    ph = []
    if portrait:
        save(portrait, REG / f'media/{pid}/portrait.jpg'); ph.append(f'  portrait: {{file: media/{pid}/portrait.jpg, focus: [50, 35]}}')
    if gallery:
        ph.append('  gallery:')
        for n, (f, cap) in enumerate(gallery, 1):
            save(f, REG / f'media/{pid}/gallery-{n:02d}.jpg')
            c = f', caption: {cap!r}'.replace("'", '"') if cap else ''
            ph.append(f'  - {{file: media/{pid}/gallery-{n:02d}.jpg{c}, focus: [50, 50]}}')
    if ph:
        p = REG / f'people/{pid}.md'; s = p.read_text(encoding='utf-8')
        head, body = s.split('\n---\n', 1)
        head = head.split('\nphotos:\n')[0] if '\nphotos:\n' in head and head.split('\nphotos:\n')[1].startswith('  ') and all(l.startswith('  ') for l in head.split('\nphotos:\n')[1].split('\n')) else head
        p.write_text(head + '\nphotos:\n' + '\n'.join(ph) + '\n---\n' + body, encoding='utf-8')
    print(pid, 'portrait' if portrait else '-', len(gallery), [c for _, c in gallery])
