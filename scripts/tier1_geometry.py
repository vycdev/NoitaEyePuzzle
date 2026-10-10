"""Three exploratory geometry screens. Exact input allowlist; Python stdlib only.

Regenerate: python scripts/tier1_geometry.py --nulls 199 --seed 20261010
The nine messages are historically public, not a holdout or blind packet.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import math
from pathlib import Path
import random
import statistics
import struct
import time
import zlib

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_geometry_20261010'
GEN = OUT / 'generated'
INPUT = ROOT / 'data/derived/messages.json'
MAP = ROOT / 'data/research-map.json'
LEDGER = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle\notes\IDEAS.md')
BASES = [(2, 1), (2, -1), (1, 2), (1, -2)]
DIGITS = [(0, 0), (0, 1), (1, 0), (0, -1), (-1, 0)]
PALETTE = ['#dddddd', '#2a73b6', '#f59d25', '#b53d40', '#5a9448']
TRIM = 16  # known shared headers must not provide novel evidence


def sha(path):
    raw = path.read_bytes()
    return {'path': str(path), 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}


def jd(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def mul(z, b):
    return (z[0]*b[0] - z[1]*b[1], z[0]*b[1] + z[1]*b[0])


def point(ds, beta, reverse=False):
    z = (0, 0)
    for d in (reversed(ds) if reverse else ds):
        a, b = mul(z, beta)
        z = (a + DIGITS[d][0], b + DIGITS[d][1])
    return z


def digits(v):
    return [v//25, (v//5)%5, v%5]


def reconstruct(original, mapping):
    """Common 83-label permutation, retaining all equality/header relationships."""
    out = []
    for m in original:
        rows = [list(r) for r in m['rows']]
        values = [mapping[v] for v in m['values']]
        for t, v in zip(m['trigrams'], values):
            for (r, c), d in zip(t['coordinates'], digits(v)):
                rows[r][c] = d
        out.append({**m, 'rows': rows, 'values': values})
    return out


def shuffled_rows(original, rng):
    out = []
    for m in original:
        rows = [list(r) for r in m['rows']]
        blocked = {tuple(p) for t in m['trigrams'][:TRIM] for p in t['coordinates']}
        for r, row in enumerate(rows):
            eligible = [c for c in range(len(row)) if (r,c) not in blocked]
            ds = [row[c] for c in eligible]
            rng.shuffle(ds)
            for c, d in zip(eligible, ds):
                row[c] = d
        values = []
        for t in m['trigrams']:
            ds = [rows[r][c] for r, c in t['coordinates']]
            values.append(ds[0]*25+ds[1]*5+ds[2])
        out.append({**m, 'rows': rows, 'values': values})
    return out


def masked_rows(m):
    masked = [list(r) for r in m['rows']]
    for t in m['trigrams'][:TRIM]:
        for r, c in t['coordinates']:
            masked[r][c] = None
    return masked


def variance(points):
    if not points:
        return 1
    mx = statistics.fmean(p[0] for p in points)
    my = statistics.fmean(p[1] for p in points)
    return statistics.fmean((x-mx)**2+(y-my)**2 for x, y in points) or 1


def roughness(seqs, cloud):
    total = count = 0
    for seq in seqs:
        for a, b in zip(seq, seq[1:]):
            total += (a[0]-b[0])**2+(a[1]-b[1])**2
            count += 1
    return total/max(1, count)/(2*variance(cloud))


def gaussian_stats(corpus):
    stats = {}
    basecloud = [(v, 0) for v in range(83)]
    base5_roughness = roughness([[(v, 0) for v in m['values'][TRIM:]] for m in corpus], basecloud)
    # Eight direction symmetries are norm/axis invariant rotations/reflections.
    # All four bases and both digit orders explicitly scored; rotations retained in gallery.
    for bi, beta in enumerate(BASES):
        for rev in [False, True]:
            tag = f'b{bi}.reverse{int(rev)}'
            cloud = [point(digits(v), beta, rev) for v in range(83)]
            seqs = [[point(digits(v), beta, rev) for v in m['values'][TRIM:]] for m in corpus]
            r = roughness(seqs, cloud)
            stats[tag+'.trigram_smoothness'] = -r
            stats[tag+'.base5_smoothness_gain'] = base5_roughness-r
            trig = [p for s in seqs for p in s]
            stats[tag+'.trigram_small_norm'] = -statistics.fmean(x*x+y*y for x, y in trig)
            for scale in ['physical_rows', 'whole_messages']:
                seq = []
                for m in corpus:
                    rows = [[d for d in row if d is not None] for row in masked_rows(m)]
                    rows = [r for r in rows if r]
                    seq.extend(rows if scale == 'physical_rows' else [[d for row in rows for d in row]])
                pts = [point(s, beta, rev) for s in seq]
                normalized = [(x*x+y*y)/5**(len(s)-1) for (x, y), s in zip(pts, seq)]
                stats[tag+'.'+scale+'_small_norm'] = -statistics.fmean(normalized)
                stats[tag+'.'+scale+'_axis'] = statistics.fmean(abs(x*x-y*y)/(x*x+y*y) if x*x+y*y else 1 for x, y in pts)
    return stats


def gaussian_descriptive(corpus):
    summary = {}
    for scale in ['trigrams', 'physical_rows', 'whole_messages']:
        seqs = []
        for m in corpus:
            rs = [[d for d in r if d is not None] for r in masked_rows(m)]
            rs = [r for r in rs if r]
            seqs.extend([digits(v) for v in m['values'][TRIM:]] if scale == 'trigrams' else
                        (rs if scale == 'physical_rows' else [[d for r in rs for d in r]]))
        integers = []
        for ds in seqs:
            n = 0
            for d in ds:
                n = 5*n+d
            integers.append(n)
        entry = {'count': len(seqs), 'base5_median_integer_bits': statistics.median(n.bit_length() for n in integers)}
        for bi,beta in enumerate(BASES):
            pts = [point(ds, beta) for ds in seqs]
            entry[f'b{bi}_median_component_bits'] = statistics.median(max(abs(x).bit_length(), abs(y).bit_length()) for x,y in pts)
            entry[f'b{bi}_median_norm_bits'] = statistics.median((x*x+y*y).bit_length() for x,y in pts)
        summary[scale] = entry
    # Verify all8 D4 readings over every possible canonical trigram. Reflection
    # sends beta to its conjugate; multiplying all digits by i rotates every z.
    count = 0
    for beta in BASES:
        for reverse in [False, True]:
            for v in range(83):
                ds = digits(v)
                for reflected in [False, True]:
                    for quarterturns in range(4):
                        z = (0,0)
                        for d in (reversed(ds) if reverse else ds):
                            delta = DIGITS[d]
                            delta = (delta[0], -delta[1]) if reflected else delta
                            for _ in range(quarterturns):
                                delta = (-delta[1],delta[0])
                            a,b = mul(z,beta)
                            z = (a+delta[0],b+delta[1])
                        predicted = point(ds,(beta[0],-beta[1]) if reflected else beta,reverse)
                        predicted = (predicted[0],-predicted[1]) if reflected else predicted
                        for _ in range(quarterturns):
                            predicted = (-predicted[1],predicted[0])
                        assert z == predicted
                        count += 1
    return {'bitlengths_descriptive_only': summary, 'verified_D4_trigram_equivalences': count,
            'D4_rule': 'Rotation multiplies z by a Gaussian unit. Direction reflection conjugates z with conjugate beta. All norm/axis/distance metrics reduce to the scored closed base bank.'}


def path_stats(seq, pen_up):
    x = y = steps = 0
    seen = {(0, 0)}
    repeats = 0
    drawn_edges = set()
    edge_repeats = 0
    minx = maxx = miny = maxy = 0
    for d in seq:
        if d == 0:
            if pen_up:
                seen = set()
            continue
        dx, dy = DIGITS[d]
        p, q = (x, y), (x+dx, y+dy)
        x, y = q
        repeats += q in seen
        seen.add(q)
        edge = tuple(sorted((p, q)))
        edge_repeats += edge in drawn_edges
        drawn_edges.add(edge)
        steps += 1
        minx, maxx = min(minx, x), max(maxx, x)
        miny, maxy = min(miny, y), max(maxy, y)
    return {'endpoint_small': -(x*x+y*y)/max(1, steps),
            'vertex_revisits': repeats/max(1, steps),
            'edge_repeats': edge_repeats/max(1, steps),
            'bbox_small': -(maxx-minx+1)*(maxy-miny+1)/max(1, steps)}


def turtle_stats(corpus):
    out = {}
    for scale in ['physical_rows', 'whole_messages']:
        seqs = []
        for m in corpus:
            rs = [[d for d in r if d is not None] for r in masked_rows(m)]
            rs = [r for r in rs if r]
            seqs.extend(rs if scale == 'physical_rows' else [[d for r in rs for d in r]])
        for pen in [False, True]:
            vals = [path_stats(s, pen) for s in seqs]
            for key in vals[0]:
                out[f'{scale}.pen_up{int(pen)}.{key}'] = statistics.fmean(v[key] for v in vals)
    return out


def packed(seq):
    planes = {}
    counts = {}
    for i, d in enumerate(seq):
        planes[d] = planes.get(d, 0) | 1 << i
        counts[d] = counts.get(d, 0)+1
    n = len(seq)
    exp = sum((c/n)**2 for c in counts.values()) if n else 0
    return planes, n, exp


def raster_reps(corpus):
    reps = {}
    values = [m['values'][TRIM:] for m in corpus]
    reps['value_labels'] = [packed(v) for v in values]
    reps['value_7bit_msb'] = [packed([(v >> b)&1 for v in vs for b in range(6, -1, -1)]) for vs in values]
    reps['value_7bit_lsb'] = [packed([(v >> b)&1 for v in vs for b in range(7)]) for vs in values]
    reps['value_threshold41'] = [packed([int(v>=41) for v in vs]) for vs in values]
    for b in range(7):
        reps[f'value_bitplane{b}'] = [packed([(v>>b)&1 for v in vs]) for vs in values]
    reps['trigram_base5_digits'] = [packed([d for v in vs for d in digits(v)]) for vs in values]
    physical = [[d for row in masked_rows(m) for d in row if d is not None] for m in corpus]
    reps['physical_orientation_stream'] = [packed(s) for s in physical]
    for d in range(5):
        reps[f'orientation_onehot{d}'] = [packed([int(x == d) for x in s]) for s in physical]
    return reps


def equality(planes, lag, mask):
    return sum((p & (p>>lag) & mask).bit_count() for p in planes.values())


def raster_stats(corpus):
    out = {}
    for name, items in raster_reps(corpus).items():
        for w in range(2, 138):
            vert = local = ev = el = vv = vl = 0
            pairs = 0
            for planes, n, expected in items:
                if n < 2*w:
                    continue
                maskv = (1 << (n-w))-1
                cv = n-w
                mv = equality(planes, w, maskv)
                maskh = (1 << (n-1))-1
                # O(n/w) row endpoints, exactly the wraparound pairs to exclude.
                boundary = sum(1 << j for j in range(w-1, n-1, w))
                maskh ^= boundary
                ch = maskh.bit_count()
                mh = equality(planes, 1, maskh)
                vert += mv
                local += mv+mh
                ev += cv*expected
                el += (cv+ch)*expected
                vv += cv*expected*(1-expected)
                vl += (cv+ch)*expected*(1-expected)
                pairs += cv
            if pairs:
                out[f'{name}.w{w}.vertical_agreement'] = (vert-ev)/math.sqrt(max(vv, 1))
                out[f'{name}.w{w}.local_agreement'] = (local-el)/math.sqrt(max(vl, 1))
    # Original ragged physical grid retains coordinates; masking removes the known prefix.
    match = expected = variance_sum = count = 0
    for m in corpus:
        rows = masked_rows(m)
        seq = [d for row in rows for d in row if d is not None]
        _, n, exp = packed(seq)
        for r, row in enumerate(rows):
            for c, d in enumerate(row):
                if d is None:
                    continue
                for nr, nc in [(r, c+1), (r+1, c)]:
                    if nr < len(rows) and nc < len(rows[nr]) and rows[nr][nc] is not None:
                        match += d == rows[nr][nc]
                        expected += exp
                        variance_sum += exp*(1-exp)
                        count += 1
    out['original_physical_grid.local_agreement'] = (match-expected)/math.sqrt(max(variance_sum, 1))
    return out


def assess(target, nulls):
    """Empirical full-menu maximum; same symmetric standardization for every member."""
    keys = list(target)
    all_rows = [target]+nulls
    maxima = [-math.inf]*len(all_rows)
    best = None
    for key in keys:
        vals = [r[key] for r in all_rows]
        mean = statistics.fmean(vals)
        sd = statistics.pstdev(vals)
        if sd < 1e-12:
            continue
        zs = [(v-mean)/sd for v in vals]
        for i, z in enumerate(zs):
            maxima[i] = max(maxima[i], z)
        if best is None or zs[0] > best['standardized_score']:
            best = {'metric': key, 'raw_value': vals[0], 'null_mean': statistics.fmean(vals[1:]),
                    'null_sd': statistics.pstdev(vals[1:]), 'standardized_score': zs[0],
                    'single_metric_ge_count': sum(v >= vals[0]-1e-12 for v in vals[1:])}
    ge = sum(v >= maxima[0]-1e-12 for v in maxima[1:])
    return {'menu_count': len(keys), 'null_count': len(nulls), 'menu_p': (ge+1)/(len(nulls)+1),
            'null_max_ge_count': ge, 'target_menu_max': maxima[0], 'best': best,
            'null_max_quantiles': {str(q): sorted(maxima[1:])[min(len(nulls)-1, int(q*(len(nulls)-1)))] for q in [.5, .95, .99]}}


class Canvas:
    def __init__(self, width, height):
        self.w, self.h = width, height
        self.raw = bytearray([250, 250, 250])*(width*height)

    def rect(self, x, y, w, h, color):
        col = bytes(color)
        for yy in range(max(0, y), min(self.h, y+h)):
            left, right = max(0, x), min(self.w, x+w)
            if left < right:
                self.raw[(yy*self.w+left)*3:(yy*self.w+right)*3] = col*(right-left)

    def line(self, x0, y0, x1, y1, color=(25, 75, 120)):
        dx, dy = abs(x1-x0), -abs(y1-y0)
        sx, sy = (1 if x0<x1 else -1), (1 if y0<y1 else -1)
        err = dx+dy
        while True:
            self.rect(x0, y0, 2, 2, color)
            if x0 == x1 and y0 == y1:
                break
            e = 2*err
            if e >= dy:
                err += dy
                x0 += sx
            if e <= dx:
                err += dx
                y0 += sy

    def save(self, path):
        scan = b''.join(b'\x00'+self.raw[y*self.w*3:(y+1)*self.w*3] for y in range(self.h))
        def chunk(tag, data):
            return struct.pack('!I', len(data))+tag+data+struct.pack('!I', zlib.crc32(tag+data)&0xffffffff)
        path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR', struct.pack('!2I5B', self.w, self.h, 8, 2, 0, 0, 0))+
                         chunk(b'IDAT', zlib.compress(scan, 9))+chunk(b'IEND', b''))


def svg_path(seq, pen=False, width=350, height=250):
    x = y = 0
    paths = [[(0, 0)]]
    for d in seq:
        if d == 0 and pen:
            paths.append([(x, y)])
        else:
            dx, dy = DIGITS[d]
            x, y = x+dx, y+dy
            paths[-1].append((x, y))
    pts = [p for path in paths for p in path]
    minx, maxx = min(p[0] for p in pts), max(p[0] for p in pts)
    miny, maxy = min(p[1] for p in pts), max(p[1] for p in pts)
    scale = min((width-30)/max(1, maxx-minx), (height-30)/max(1, maxy-miny))
    mapped = [[(15+(p[0]-minx)*scale, 15+(maxy-p[1])*scale) for p in path] for path in paths]
    content = ''.join('<polyline fill="none" stroke="#185986" stroke-width="1.2" points="'+
                      ' '.join(f'{x:.2f},{y:.2f}' for x, y in path)+'"/>' for path in mapped)
    return f'<svg viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg">{content}</svg>', mapped


def svg_scatter(points, width=350, height=250):
    minx, maxx = min(p[0] for p in points), max(p[0] for p in points)
    miny, maxy = min(p[1] for p in points), max(p[1] for p in points)
    scale = min((width-30)/max(1, maxx-minx), (height-30)/max(1, maxy-miny))
    mapped = [(15+(x-minx)*scale, 15+(maxy-y)*scale) for x, y in points]
    line = '<polyline fill="none" stroke="#b4c4d0" stroke-width=".7" points="'+' '.join(f'{x:.2f},{y:.2f}' for x, y in mapped)+'"/>'
    circles = ''.join(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2.1" fill="#175a88"/>' for x, y in mapped)
    return f'<svg viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg">{line}{circles}</svg>', [mapped]


def raster_seq(m, name):
    vs = m['values']
    if name == 'value_labels':
        return vs
    if name.startswith('value_7bit_'):
        bank = range(6, -1, -1) if name.endswith('msb') else range(7)
        return [(v>>b)&1 for v in vs for b in bank]
    if name.startswith('value_bitplane'):
        return [(v >> int(name[-1]))&1 for v in vs]
    if name == 'value_threshold41':
        return [int(v>=41) for v in vs]
    if name == 'trigram_base5_digits':
        return [d for v in vs for d in digits(v)]
    seq = [d for row in m['rows'] for d in row]
    if name.startswith('orientation_onehot'):
        return [int(d == int(name[-1])) for d in seq]
    return seq


def raster_svg(seq, width, actual_rows=False):
    rows = seq if actual_rows else [seq[i:i+width] for i in range(0, len(seq), width)]
    content = []
    isbinary = max(d for row in rows for d in row) <= 1 and not actual_rows
    for y, row in enumerate(rows):
        for x, d in enumerate(row):
            color = ('#ffffff' if d == 0 else '#183a5b') if isbinary else (PALETTE[d] if d < 5 else f'#{d*3:02x}{d*3:02x}{d*3:02x}')
            content.append(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{color}"/>')
    return f'<svg viewBox="0 0 {width} {len(rows)}" style="image-rendering:pixelated" xmlns="http://www.w3.org/2000/svg">'+''.join(content)+'</svg>', rows, isbinary


def galleries(corpus, sample_null, pixel_metric):
    names = [m['name'] for m in corpus]
    captions = {'panel_order': names, 'scores_exclude_first_trigrams': TRIM,
                'galleries_include_full_message': True, 'png_note': 'Panel order row-major; labels in HTML and this manifest.'}
    cards = []
    for kind in ['turtle', 'gaussian', 'raw_grid', 'pixel_selected', 'value_bits_w91', 'value_bitplane6_w13', 'trigram_digits_w39']:
        for nullflag, data in [(False, corpus), (True, sample_null)]:
            canvas = Canvas(1140, 840)
            for i, m in enumerate(data):
                ox, oy = (i%3)*380+15, (i//3)*280+15
                if kind == 'turtle':
                    svg, paths = svg_path([d for row in m['rows'] for d in row], False)
                elif kind == 'gaussian':
                    svg, paths = svg_scatter([point(digits(v), BASES[0]) for v in m['values']])
                else:
                    if kind == 'raw_grid':
                        svg, rows, binary = raster_svg(m['rows'], 39, True)
                    else:
                        fixed = {'value_bits_w91': ('value_7bit_msb',91),
                                 'value_bitplane6_w13': ('value_bitplane6',13),
                                 'trigram_digits_w39': ('trigram_base5_digits',39)}
                        if kind in fixed:
                            name, width = fixed[kind]
                        else:
                            name, width = pixel_metric.split('.w')[:2] if '.w' in pixel_metric else ('physical_orientation_stream', '39')
                            width = int(width.split('.')[0])
                        svg, rows, binary = raster_svg(raster_seq(m, name), width)
                    cell = max(1, min(350//max(map(len, rows)), 245//len(rows)))
                    for y, row in enumerate(rows):
                        for x, d in enumerate(row):
                            color = (255, 255, 255) if binary and d == 0 else ((24, 58, 91) if binary else (tuple(bytes.fromhex(PALETTE[d][1:])) if d<5 else (min(255,d*3),)*3))
                            canvas.rect(ox+x*cell, oy+y*cell, cell, cell, color)
                    paths = []
                for path in paths:
                    for a, b in zip(path, path[1:]):
                        canvas.line(ox+round(a[0]), oy+round(a[1]), ox+round(b[0]), oy+round(b[1]))
                    for x, y in path:
                        canvas.rect(ox+round(x), oy+round(y), 3, 3, (16, 60, 99))
                cards.append(f'<article><h3>{html.escape(kind)} / {m["name"]} / {"null" if nullflag else "Eye"}</h3>{svg}</article>')
            fn = kind+('_null' if nullflag else '_eye')+'.png'
            canvas.save(GEN/fn)
    extra = []
    for m in corpus:
        for pen in [False, True]:
            for i, row in enumerate(m['rows']):
                svg, _ = svg_path(row, pen)
                extra.append(f'<article><h3>turtle {m["name"]} row {i} pen_up={pen}</h3>{svg}</article>')
        for bi, beta in enumerate(BASES):
            for rev in [False, True]:
                svg, _ = svg_scatter([point(digits(v), beta, rev) for v in m['values']])
                extra.append(f'<article><h3>Gaussian {m["name"]} beta={beta} reverse={rev}</h3>{svg}</article>')
    style = '<style>body{font:14px sans-serif;background:#fafafa;color:#223} main{display:grid;grid-template-columns:repeat(3,1fr);gap:12px} article{background:white;padding:8px;border:1px solid #ddd} svg{width:100%;height:250px}</style>'
    (GEN/'gallery.html').write_text('<!doctype html><meta charset="utf-8"><title>Tier 1 geometry galleries</title>'+style+
        '<h1>Exploratory geometry gallery</h1><p>Shared headers appear in pictures but are trimmed from all scores. Pretty pictures alone are not SIGNAL. Null is one common random 83-label permutation.</p>'+f'<p>Selected pixel metric: {html.escape(pixel_metric)}</p><main>'+''.join(cards+extra)+'</main>', encoding='utf-8')
    return captions


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--nulls', type=int, default=199)
    parser.add_argument('--seed', type=int, default=20261010)
    args = parser.parse_args()
    start = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    GEN.mkdir(exist_ok=True)
    raw = json.loads(INPUT.read_text(encoding='utf-8'))
    corpus = [{'name': name, **m} for name, m in raw['messages'].items()]
    # Verify input representation before relying on reconstruction.
    for m in corpus:
        used = []
        for t, v in zip(m['trigrams'], m['values']):
            assert t['digits'] == digits(v)
            assert t['value'] == v
            assert [m['rows'][r][c] for r,c in t['coordinates']] == digits(v)
            used.extend(tuple(p) for p in t['coordinates'])
        assert len(used) == len(set(used)) == sum(map(len,m['rows']))
    research = json.loads(MAP.read_text(encoding='utf-8'))
    duplicate_nodes = [n['id'] for n in research['nodes'] if any(t in json.dumps(n).lower() for t in ['turtle', 'gaussian', 'pixel', 'bitmap', 'raster'])]
    jd(OUT/'INPUTS.json', {'date': '2026-10-10', 'tier': 1, 'ownership': ['scripts/tier1_geometry.py', 'results/tier1_geometry_20261010/RESULT.json', 'results/tier1_geometry_20261010/INPUTS.json', 'results/tier1_geometry_20261010/generated/**'],
        'input_allowlist': [sha(INPUT), sha(MAP), sha(LEDGER), sha(ROOT/'notes/LUNA_BREADTH_CHECKPOINT.md'), sha(ROOT/'AGENTS.md')],
        'instruction_note': 'Worktree AGENTS.md is historical October9 state; explicit October10 user instruction reopens Tier1 and supersedes its stopped restrictions.',
        'duplicate_map_nodes_reviewed': duplicate_nodes,
        'public_all_nine': True, 'reserved_input_access': False, 'blinding_claim': False,
        'known_prior': 'All nine messages and mod101/header statistics previously public; no fresh ninth-message test.',
        'scope': 'S02 Gaussian balanced-direction reinterpretation; S03 absolute direction steps; S05 raster structures. These are screens, not exclusions.',
        'nulls': args.nulls, 'seed': args.seed, 'prefix_trim': TRIM, 'width_menu': [2, 137],
        'null_policies': ['One common uniform permutation of labels0..82, reconstruct exact physical trigrams/coordinates.', 'Independently shuffle only scored orientations within each physical row, retaining scored per-row counts/length and fixed excluded prefix.'],
        'selection_rule': 'Same complete statistic menu in target and each null; center/scale each metric symmetrically across target+null, compare max z. No normal-approximation p values.',
        'signal_rule': 'Menu p<=0.01 under both label and row-shuffle nulls; Gaussian additionally needs positive base5 adjacency-smoothness gain and gain-bank p<=0.01 under the label null. Visual resemblance alone UNCLEAR.',
        'turtle_definition': 'Absolute unit steps up/right/down/left; centre stays. Pen-up variant starts a new stroke at every centre, resets within-stroke vertex history, and resumes drawing on next directional digit. Undirected edge repetitions measure global path reuse.',
        'symmetries': 'Eight direction rotations/reflections are represented by D4 transforms; all selected norms, axis concentration and path geometry metrics are invariant to these symmetries. Four bases and forward/reverse digit order are explicitly run.'})
    functions = {'S02': gaussian_stats, 'S03': turtle_stats, 'S05': raster_stats}
    target = {k: f(corpus) for k,f in functions.items()}
    nulls = {kind: {k: [] for k in functions} for kind in ['label_permutation', 'row_shuffle']}
    sample_null = None
    rng_label, rng_row = random.Random(args.seed), random.Random(args.seed+1)
    for i in range(args.nulls):
        perm = list(range(83))
        rng_label.shuffle(perm)
        banks = {'label_permutation': reconstruct(corpus, perm), 'row_shuffle': shuffled_rows(corpus, rng_row)}
        sample_null = sample_null or banks['label_permutation']
        for kind, data in banks.items():
            for key, f in functions.items():
                nulls[kind][key].append(f(data))
        if i%20 == 0:
            print(f'null {i+1}/{args.nulls}; elapsed {time.perf_counter()-start:.1f}s', flush=True)
    results = {key: {kind: assess(target[key], vals[key]) for kind, vals in nulls.items()} for key in functions}
    gain = max(v for k,v in target['S02'].items() if k.endswith('base5_smoothness_gain'))
    gain_target = {k:v for k,v in target['S02'].items() if k.endswith('base5_smoothness_gain')}
    gain_results = {kind: assess(gain_target, [{k:v for k,v in row.items() if k in gain_target} for row in vals['S02']]) for kind, vals in nulls.items()}
    for key, vals in results.items():
        significant = all(v['menu_p'] <= .01 for v in vals.values())
        if key == 'S02':
            significant &= gain > 0 and gain_results['label_permutation']['menu_p'] <= .01
        vals['status'] = 'SIGNAL' if significant else 'NOTHING'
    pixel_metric = results['S05']['label_permutation']['best']['metric']
    captions = galleries(corpus, sample_null, pixel_metric)
    manifest = [sha(p) for p in sorted(GEN.iterdir()) if p.is_file()]
    digit_sets = []
    for a,b in BASES:
        k = (-a*pow(b, -1, 5))%5
        residue = [(x+k*y)%5 for x,y in DIGITS]
        digit_sets.append({'base': [a,b], 'residue_y_multiplier': k, 'residues_in_orientation_order': residue, 'complete': len(set(residue)) == 5})
    bodylen = sum(len(m['values'][TRIM:]) for m in corpus)
    jd(OUT/'RESULT.json', {'date': '2026-10-10', 'tier': 1, 'seed': args.seed, 'nulls_per_policy': args.nulls,
        'elapsed_seconds': time.perf_counter()-start, 'scored_body_symbols': bodylen,
        'gaussian_digit_sets': digit_sets, 'gaussian_descriptive': gaussian_descriptive(corpus), 'gaussian_base5_max_smoothness_gain': gain,
        'gaussian_base5_gain_menu': gain_results,
        'gaussian_scale_note': 'Gaussian integer norm grows as5^n and ordinary base5 squared size as25^n; smaller raw Gaussian bitlength is generic base geometry, not evidence.',
        'results': results, 'target_metrics': target, 'gallery': captions,
        'limitations': ['No decoding or recognizable semantics established.', 'No family-level exclusion; finite bases/widths/absolute walks only.', 'Rasters and galleries include known shared headers; all objective scores trim16 canonical trigrams from every message.', 'Row shuffle does not preserve canonical0..82 range/no-adjacent-label constraint; label permutation does. Row-only significance can reflect these known constraints.', 'Correlated raster edges are handled by matched empirical nulls, not Gaussian z-tail assumptions.', 'Menu-standardized scores are an exploratory diagnostic; no independent holdout.', 'Extreme per-image resemblance without objective support remains UNCLEAR.'],
        'generated_manifest': manifest, 'generated_total_bytes': sum(p['bytes'] for p in manifest),
        'regenerate': f'python scripts/tier1_geometry.py --nulls {args.nulls} --seed {args.seed}',
        'dependencies': 'Python3.12 standard library only; no packages/downloads.', 'script': sha(Path(__file__))})
    for key, vals in results.items():
        print(key, vals['status'], 'label-menu-p', vals['label_permutation']['menu_p'], 'row-menu-p', vals['row_shuffle']['menu_p'])
    print('RESULT', OUT/'RESULT.json', 'generated bytes', sum(p['bytes'] for p in manifest), flush=True)


if __name__ == '__main__':
    main()
