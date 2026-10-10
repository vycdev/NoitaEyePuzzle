"""A62 bounded local stereogram disparity-path screen, stdlib only.

Exact allowlisted input files; no helper module imports, raw source execution,
fitted glyph codebook, zero padding, or image recognition.
"""
from collections import Counter
from itertools import product
from pathlib import Path
import argparse
import bisect
import hashlib
import json
import random
import struct
import time
import zlib

ROOT_INPUTS = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
SEED = 202610100062
DISPARITIES = tuple(range(4, 17))
SETTINGS = tuple({'id': i, 'trim': trim, 'horizontal_radius': h,
                  'vertical_radius': 1}
                 for i, (trim, h) in enumerate(product((0, 16), (1, 2))))


def receipt(path):
    data = path.read_bytes()
    return {'path': str(path), 'bytes': len(data),
            'sha256': hashlib.sha256(data).hexdigest()}


def rebuild(message, labels, trim):
    """Each null label receives its own base5 trigram at ORIGINAL coordinates."""
    rows = [[None] * len(row) for row in message['rows']]
    seen = set()
    for j, trigram in enumerate(message['trigrams']):
        value = labels[trigram['value']]
        digits = (value // 25, value // 5 % 5, value % 5)
        for (r, c), d in zip(trigram['coordinates'], digits):
            assert (r, c) not in seen and 0 <= c < len(rows[r])
            seen.add((r, c))
            if j >= trim:
                rows[r][c] = d
    assert len(seen) == 3 * len(message['trigrams'])
    assert len(seen) == sum(map(len, message['rows']))
    return rows


def present(rows, r, c):
    return 0 <= r < len(rows) and 0 <= c < len(rows[r]) and rows[r][c] is not None


def plans(rows, radius):
    """Every tested disparity has the SAME complete actual patch support."""
    out = []
    for r, row in enumerate(rows):
        eligible = []
        for c in range(len(row)):
            if all(present(rows, r + dr, c + dc) and
                   present(rows, r + dr, c + dc - d)
                   for d in DISPARITIES for dr in (-1, 0, 1)
                   for dc in range(-radius, radius + 1)):
                eligible.append(c)
        runs = []
        for c in eligible:
            if not runs or c != runs[-1][-1] + 1:
                runs.append([])
            runs[-1].append(c)
        out.extend((r, tuple(run)) for run in runs)
    return tuple(out)


def path_optimum(counts, area, disparities=DISPARITIES, retain=False):
    """Exact integer DP:10*matches - patch_area*sum|disparity steps|.

    Steps must be <=1. Constant paths are available and the constant optimum is
    subtracted. Ties select the first ascending disparity/predecessor.
    """
    if not counts:
        return {'gain_units': 0, 'constant_units': 0, 'path_units': 0,
                'centres': 0, 'path': [], 'matches': 0, 'steps': 0}
    assert all(len(row) == len(disparities) for row in counts)
    previous = [10 * n for n in counts[0]]
    backs = []
    for row in counts[1:]:
        current, back = [], []
        for j, d in enumerate(disparities):
            choices = [(previous[k] - area * abs(d - old), k)
                       for k, old in enumerate(disparities) if abs(d - old) <= 1]
            best, k = max(choices, key=lambda pair: (pair[0], -pair[1]))
            current.append(best + 10 * row[j]); back.append(k)
        previous = current; backs.append(back)
    best, j = max((value, j) for j, value in enumerate(previous))
    # Final equal scores use the smallest disparity as well.
    j = next(k for k, value in enumerate(previous) if value == best)
    path_indices = [j]
    for back in reversed(backs):
        j = back[j]; path_indices.append(j)
    path_indices.reverse()
    path = [disparities[j] for j in path_indices]
    constant = 10 * max(sum(row[j] for row in counts)
                        for j in range(len(disparities)))
    matches = sum(row[j] for row, j in zip(counts, path_indices))
    steps = sum(abs(a-b) for a, b in zip(path, path[1:]))
    assert best == 10 * matches - area * steps and best >= constant
    return {'gain_units': best-constant, 'constant_units': constant,
            'path_units': best, 'centres': len(counts), 'matches': matches,
            'steps': steps, 'path': path if retain else []}


def field(rows, radius, plan=None, retain=False):
    plan = plans(rows, radius) if plan is None else plan
    area = 3 * (2 * radius + 1)
    # Prefix sums are an optimization of real pair comparisons. The separate
    # valid-pair counts enforce that NONE of the scored patches uses a mask.
    matches, valid = {}, {}
    for r, row in enumerate(rows):
        for d in DISPARITIES:
            mp, vp = [0], [0]
            for c, value in enumerate(row):
                ok = present(rows, r, c) and present(rows, r, c-d)
                mp.append(mp[-1] + int(ok and value == row[c-d]))
                vp.append(vp[-1] + int(ok))
            matches[r, d], valid[r, d] = mp, vp
    total_gain = total_centres = total_matches = total_steps = 0
    total_const = total_path = 0
    depth = [[None] * len(row) for row in rows]
    segments = []
    for r, columns in plan:
        counts = []
        for c in columns:
            left, right = c-radius, c+radius+1
            row_counts = []
            for d in DISPARITIES:
                assert sum(valid[rr, d][right]-valid[rr, d][left]
                           for rr in (r-1, r, r+1)) == area
                row_counts.append(sum(matches[rr, d][right]-matches[rr, d][left]
                                      for rr in (r-1, r, r+1)))
            counts.append(row_counts)
        best = path_optimum(counts, area, retain=retain)
        total_gain += best['gain_units']; total_centres += best['centres']
        total_matches += best['matches']; total_steps += best['steps']
        total_const += best['constant_units']; total_path += best['path_units']
        if retain:
            for c, d in zip(columns, best['path']): depth[r][c] = d
            segments.append({'row': r, 'columns': list(columns), **best})
    return {'score': total_gain / (10 * area * total_centres) if total_centres else 0,
            'eligible_centres': total_centres, 'segments': len(plan),
            'gain_units': total_gain, 'constant_units': total_const,
            'path_units': total_path, 'patch_area': area,
            'selected_matches': total_matches, 'selected_disparity_step_sum': total_steps,
            'matched_fraction_diagnostic': total_matches / (area * total_centres)
                if total_centres else None,
            **({'depth': depth, 'segment_paths': segments} if retain else {})}


def evaluate(messages, labels, cached, retain=False):
    grids = {(name, trim): rebuild(message, labels, trim)
             for name, message in messages.items() for trim in (0, 16)}
    metrics, details = {}, {}
    for setting in SETTINGS:
        per_message = {}
        for name in messages:
            key = (name, setting['trim'], setting['horizontal_radius'])
            per_message[name] = field(grids[name, setting['trim']],
                                      setting['horizontal_radius'], cached[key], retain)
        metric = 'setting_' + str(setting['id'])
        metrics[metric] = sum(x['score'] for x in per_message.values()) / len(messages)
        details[metric] = {'setting': setting, 'mean_gain': metrics[metric],
                           'per_message': per_message}
    return metrics, details, grids


def ranks_and_menu(rows):
    ranks = {}
    for key in rows[0]:
        ordered = sorted(row[key] for row in rows)
        ranks[key] = [len(rows)-bisect.bisect_left(ordered, row[key]-1e-12)
                      for row in rows]
    minima = [min(column[i] for column in ranks.values()) for i in range(len(rows))]
    exceed = sum(v <= minima[0] for v in minima[1:])
    winner = min(ranks, key=lambda key: (ranks[key][0], key))
    return ranks, minima, exceed, (exceed+1)/len(rows), winner


def fixtures():
    # Brute-force oracle for all short constrained paths, not Eye fixtures.
    toy = ((3, 1, 0), (2, 3, 0), (0, 3, 1), (0, 1, 3))
    ds, area = (4, 5, 6), 3
    paths = [p for p in product(ds, repeat=4)
             if all(abs(a-b) <= 1 for a, b in zip(p, p[1:]))]
    brute = max(10*sum(row[ds.index(d)] for row, d in zip(toy, p)) -
                area*sum(abs(a-b) for a, b in zip(p, p[1:])) for p in paths)
    optimum = path_optimum(toy, area, ds, True)
    assert optimum['path_units'] == brute
    constant = path_optimum(((3, 0, 0),)*8, 3, ds, True)
    assert constant['gain_units'] == 0 and constant['path'] == [4]*8
    random_source = random.Random(620001)
    # Periodic texture with source-fixed, gradual period changes: positive.
    pos = []
    for _ in range(9):
        row = [random_source.randrange(5) for _ in range(16)]
        for x in range(16, 112):
            d = max(8, 16-max(0, x-40)//8)
            row.append(row[x-d])
        pos.append(row)
    neg_rng = random.Random(620002)
    neg = [[neg_rng.randrange(5) for _ in range(112)] for _ in range(9)]
    positive = {str(h): field(pos, h)['score'] for h in (1, 2)}
    negative = {str(h): field(neg, h)['score'] for h in (1, 2)}
    assert all(positive[str(h)] > negative[str(h)] + .15 for h in (1, 2))
    # Physical masks split runs. No patch bridges a masked coordinate.
    masked = [row[:] for row in pos]; masked[4][60] = None
    for r, columns in plans(masked, 2):
        for c in columns:
            assert all(present(masked, r+dr, c+dc) and present(masked, r+dr, c+dc-d)
                       for d in DISPARITIES for dr in (-1, 0, 1) for dc in range(-2, 3))
    # Generic five-glyph renaming is invariant, and thus not another menu.
    glyph_map = (4, 2, 0, 3, 1)
    renamed = [[glyph_map[v] for v in row] for row in pos]
    assert all(field(pos, h)['score'] == field(renamed, h)['score'] for h in (1, 2))
    # A common83-label codebook is not a global5-glyph renaming. Prove capacity
    # without the Eye packet using synthetic owned trigram-coordinate data.
    synth_rng = random.Random(620003)
    synth = {'rows': ['0'*39 for _ in range(8)], 'trigrams': []}
    for j in range(104):
        value = synth_rng.randrange(83)
        coords = [[(3*j+k)//39, (3*j+k)%39] for k in range(3)]
        synth['trigrams'].append({'value': value, 'coordinates': coords})
    relabel = list(range(83)); synth_rng.shuffle(relabel)
    original = rebuild(synth, list(range(83)), 0); control = rebuild(synth, relabel, 0)
    old, new = field(original, 1)['score'], field(control, 1)['score']
    assert old != new
    return {'tiny_DP_bruteforce': {'feasible_paths': len(paths), 'utility': brute,
                                   'exact': True},
            'constant_disparity': 'zero gain and constant path, exact',
            'synthetic_gradual_stereogram_gains': positive,
            'synthetic_independent_noise_gains': negative,
            'mask_gap': 'All scored comparisons use real cells at every disparity; checked',
            'glyph_renaming': 'Global5-symbol renaming invariant, no glyph-assignment menu',
            'common83_reconstruction': {'synthetic_original_gain': old,
                                        'synthetic_permuted_gain': new, 'invariant': False},
            'scope': 'Deterministic implementation/positive-negative fixtures before Eye evaluation; no heldout Eye evidence'}, pos, neg


class Canvas:
    def __init__(self, width, height):
        self.w, self.h = width, height
        self.data = bytearray((250, 250, 250)) * (width*height)

    def rect(self, x, y, w, h, color):
        for yy in range(max(0, y), min(self.h, y+h)):
            a, b = max(0, x), min(self.w, x+w)
            if b > a:
                self.data[(yy*self.w+a)*3:(yy*self.w+b)*3] = bytes(color)*(b-a)

    def png(self, path):
        def chunk(kind, payload):
            return struct.pack('>I', len(payload))+kind+payload+struct.pack('>I', zlib.crc32(kind+payload)&0xffffffff)
        scan = b''.join(b'\0'+self.data[r*self.w*3:(r+1)*self.w*3] for r in range(self.h))
        data = b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR', struct.pack('>IIBBBBB',self.w,self.h,8,2,0,0,0))
        path.write_bytes(data+chunk(b'IDAT', zlib.compress(scan, 9))+chunk(b'IEND', b''))


# Tiny fixed bitmap digits for panel IDs; detailed captions live in JSON.
FONT = {'0': ('111','101','101','101','111'), '1': ('010','110','010','010','111'),
        '2': ('111','001','111','100','111'), '3': ('111','001','111','001','111'),
        '4': ('101','101','111','001','001'), '5': ('111','100','111','001','111'),
        '6': ('111','100','111','101','111'), '7': ('111','001','001','001','001'),
        '8': ('111','101','111','101','111'), '9': ('111','101','111','001','111')}


def number(canvas, value, x, y):
    for char in str(value):
        for r, row in enumerate(FONT[char]):
            for c, bit in enumerate(row):
                if bit == '1': canvas.rect(x+3*c, y+3*r, 3, 3, (30,30,30))
        x += 12


def depth_color(d):
    t = (d-4)/12
    return (int(25+220*t), int(110+100*(1-abs(2*t-1))), int(245-220*t))


def panel(canvas, rows, depth, x, y, panel_id, scale=8):
    number(canvas, panel_id, x, y)
    palette = ((70,70,70),(210,80,50),(40,100,200),(70,165,90),(175,75,180))
    top = y+23
    for r, row in enumerate(rows):
        for c, v in enumerate(row):
            canvas.rect(x+c*scale, top+r*scale, scale-1, scale-1,
                        (225,225,225) if v is None else palette[v])
    top += max(12, len(rows))*scale+8
    for r, row in enumerate(rows):
        for c, v in enumerate(row):
            d = depth[r][c]
            col = (225,225,225) if v is None else (55,55,55) if d is None else depth_color(d)
            canvas.rect(x+c*scale, top+r*scale, scale-1, scale-1, col)


def contacts(path, messages, grids, details, setting_id):
    canvas = Canvas(1030, 770)
    for j, name in enumerate(messages):
        x, y = 15+(j%3)*340, 15+(j//3)*250
        info = details['setting_'+str(setting_id)]
        panel(canvas, grids[name, info['setting']['trim']],
              info['per_message'][name]['depth'], x, y, j+1)
    # Fixed legend4..16. Empty/ragged backgrounds are white.
    for d in DISPARITIES:
        x = 15+(d-4)*76
        canvas.rect(x, 745, 30, 15, depth_color(d)); number(canvas, d, x+34, 746)
    canvas.png(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root-inputs', type=Path, default=ROOT_INPUTS)
    parser.add_argument('--nulls', type=int, default=199)
    parser.add_argument('--seed', type=int, default=SEED)
    args = parser.parse_args()
    assert args.nulls >= 199
    start = time.monotonic()
    work = Path(__file__).resolve().parents[1]
    root = args.root_inputs.resolve()
    # Read only exact attested duplicate/provenance paths. No helper imports.
    source_paths = [root/'notes/IDEAS.md', root/'data/research-map.json',
                    root/'scripts/tier1_geometry.py',
                    root/'results/tier1_geometry_20261010/RESULT.json',
                    root/'results/tier1_geometry_20261010/INPUTS.json',
                    root/'scripts/tier1_spectrum.py',
                    root/'results/tier1_spectrum_20261010/RESULT.json']
    source_meta = [receipt(path) for path in source_paths]
    ledger = source_paths[0].read_text(encoding='utf8')
    assert 'A62' in ledger and 'tier1_geometry_20261010/RESULT.json' in ledger
    assert 'tier1_spectrum_20261010/RESULT.json' in ledger
    checks, positive, negative = fixtures()
    print('A62 deterministic DP/mask/stereo/noise/non-invariance fixtures passed BEFORE Eye evaluation', flush=True)
    packet = work/'data/derived/messages.json'
    source_meta.append(receipt(packet))
    messages = json.loads(packet.read_text(encoding='utf8'))['messages']
    identity = list(range(83))
    cached = {}
    for name, message in messages.items():
        for trim in (0, 16):
            rows = rebuild(message, identity, trim)
            if trim == 0:
                assert [[int(d) for d in row] for row in message['rows']] == rows
            assert sum(v is not None for row in rows for v in row) == 3*(len(message['trigrams'])-trim)
            for h in (1, 2): cached[name, trim, h] = plans(rows, h)
    observed, actual, actual_grids = evaluate(messages, identity, cached, True)
    rows, label_controls = [observed], []
    rng = random.Random(args.seed)
    for j in range(args.nulls):
        labels = list(range(83)); rng.shuffle(labels)
        metrics, details, grids = evaluate(messages, labels, cached)
        assert all(details[k]['per_message'][name]['eligible_centres'] ==
                   actual[k]['per_message'][name]['eligible_centres']
                   for k in actual for name in messages)
        rows.append(metrics); label_controls.append(labels)
        if (j+1)%25 == 0: print(f'null {j+1}/{args.nulls}', flush=True)
    ranks, minima, exceed, p, winning = ranks_and_menu(rows)
    representative_indices = sorted(range(1, len(rows)), key=lambda i: (minima[i], i), reverse=True)
    median_index = representative_indices[(len(representative_indices)-1)//2]
    high_index = representative_indices[int(.9*(len(representative_indices)-1))]
    # Sort ascending strength: reverse rank minima makes larger index stronger.
    representatives = [('actual', 0, identity), ('null_median', median_index, label_controls[median_index-1]),
                       ('null_90pct', high_index, label_controls[high_index-1])]
    output = work/'results/tier1_stereogram_20261010'; gen = output/'generated'
    gen.mkdir(parents=True, exist_ok=True)
    depth_bulk, captions = {}, {'message_panel_order': list(messages), 'settings': list(SETTINGS),
        'panel_layout': 'Each message panel: reconstructed raw glyph grid above, selected depth below. Fixed colors4..16; gray=header-owned excluded cell, dark=real cell with no eligible depth, white=outside ragged row. Same scale/palette for all actual/null panels.',
        'representatives': [], 'plot_selection': 'All4 settings for actual and two nulls selected by joint-menu strength quantiles, not image resemblance.'}
    for name, index, labels in representatives:
        metrics, details, grids = evaluate(messages, labels, cached, True)
        assert metrics == rows[index]
        depth_bulk[name] = {'index': index, 'labels': labels, 'details': details}
        captions['representatives'].append({'name': name, 'row_index': index, 'metrics': metrics,
                                           'joint_minimum_rank': minima[index]})
        for setting in SETTINGS:
            contacts(gen/f'{name}_setting_{setting["id"]}.png', messages, grids, details, setting['id'])
    # Source-fixed fixture gallery, no Eye fitting.
    fixture_canvas = Canvas(1000, 500)
    for j, fixture in enumerate((positive, negative)):
        f = field(fixture, 2, retain=True)
        panel(fixture_canvas, fixture, f['depth'], 15, 15+j*240, j+1, scale=8)
    fixture_canvas.png(gen/'fixtures.png')
    (gen/'DEPTH_FIELDS.json').write_text(json.dumps(depth_bulk, separators=(',',':'))+'\n', encoding='utf8')
    (gen/'NULL.json').write_text(json.dumps({'rows': rows, 'ranks': ranks, 'joint_minimum_ranks': minima,
                                            'common_labels': label_controls}, separators=(',',':'))+'\n',encoding='utf8')
    (gen/'CAPTIONS.json').write_text(json.dumps(captions, indent=2)+'\n',encoding='utf8')
    manifest = {path.name: receipt(path) for path in sorted(gen.iterdir()) if path.is_file()}
    # This iteration covers owned generated outputs only; no input search.
    compact_actual = {}
    for k, info in actual.items():
        compact_actual[k] = {'setting': info['setting'], 'mean_gain': info['mean_gain'],
                            'per_message': {name: {key: value for key, value in data.items()
                                                  if key not in ('depth','segment_paths')}
                                            for name, data in info['per_message'].items()}}
    line = f'A62 {"SIGNAL" if p <= .01 else "NOTHING"}:4 local smooth disparity-gain settings; best rank{ranks[winning][0]}/{len(rows)}; joint null{exceed}/{args.nulls}, p={p:.3f}; no padding or image-selected metric.'
    result = {'idea': 'A62', 'tier': 1, 'date': '2026-10-10',
        'status': 'SIGNAL' if p <= .01 else 'NOTHING', 'hypothesis': 'Raw Eye grids carry a smoothly varying local single-image stereogram disparity field.',
        'duplicate_check': {'S05': 'tier1_geometry raster widths2..137/global vertical-local equality plus original-grid adjacent equality; no variable disparity paths.',
                            'A34': 'tier1_spectrum mean-subtracted complex FFT and global flattened lag1..32; no local patches/continuity.',
                            'ledger': 'A62 RUNNING attested before evaluation; root stereo/disparity/parallax/Magic Eye preflight found no earlier test.',
                            'new_twist': 'Local path gain over each segment best CONSTANT disparity. Pure global periodicity/flat depth is not counted as new evidence.'},
        'method_declared_to_parent_before_Eye': True,
        'menu': {'settings': list(SETTINGS), 'count': 4, 'disparities': list(DISPARITIES),
                 'patch': 'horizontal radius1/2, vertical radius1; compare categorical glyph equality at horizontal shifts4..16.',
                 'mask_rule': 'Complete source/target patch required at EVERY disparity. Ragged/header holes break eligible path segments. No masks treated as digit0, row joins or zero padding.',
                 'path': 'Per contiguous eligible row segment DP, adjacent disparity changes<=1. Utility=sum patch-match fractions -0.10*sum absolute disparity changes. Ascending-disparity tie breaks.',
                 'primary': 'Gain over segment best constant disparity divided by eligible centres; aggregate segments per message, equal9-message mean; same symmetric menu ranks for all200 rows.',
                 'not_metrics': 'Selected matching fraction/path roughness/recognized objects are descriptive only; no selected-message maximum or semantic shape test.'},
        'observed': compact_actual, 'winning_setting_by_rank': winning,
        'individual_tails': {k: ranks[k][0]/len(rows) for k in ranks},
        'null': {'trials': args.nulls, 'seed': args.seed,
                 'policy': 'One common uniform permutation0..82 of ORIGINAL trigram labels, then reconstruct each original physical coordinate; masks/headers/equality/no-adjacent label repeats/lengths retained.',
                 'whole_menu': 'Upper-tail ranks computed symmetrically across observed+nulls per setting; compare each row minimum rank (equiv maximum tail strength) against observed. Conservative ties within1e-12.',
                 'exceedances': exceed, 'p_add_one_menu': p,
                 'signal_rule': 'One primary menu p<=.01; no visual promotion alone.',
                 'null_means': {k: sum(row[k] for row in rows[1:])/args.nulls for k in ranks},
                 'null_ranges': {k: [min(row[k] for row in rows[1:]),max(row[k] for row in rows[1:])] for k in ranks}},
        'implementation_checks': checks,
        'actual_identity_grid_check': 'Canonical-coordinate reconstructed digits equal every original physical row, with full ownership and exactly48 removed header cells per message in body settings.',
        'plots': captions, 'numerical_line': line,
        'limitations': ['Tier1 creative local stereogram screen only. No source establishes an author stereogram instruction or physical viewing distance.',
                        'Flat disparity/global lag structure is deliberately subtracted; this does not exclude flat stereograms, other shifts/scales/patches, hidden masks or codebooks.',
                        'Raw grid has only a few rows; complete-patch masks restrict coverage. Untested cells remain UNKNOWN in plots, not inferred depth.',
                        'Synthetic fixtures check local algorithm capacity only; no heldout Eye prediction or decipherment. All nine exposed grids reused.',
                        '199 controls give1/200 resolution. Whole4-setting menu is corrected; accumulated idea-search selection is not.',
                        'Parent visual inspection pending. Depth plots always optimize a path, including matched-null grids; perceived shape alone is not evidence.'],
        'elapsed_seconds': time.monotonic()-start}
    (output/'RESULT.json').write_text(json.dumps(result, indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    inputs = {'idea': 'A62', 'inputs': source_meta,
              'owned_paths': ['scripts/tier1_stereogram.py','results/tier1_stereogram_20261010/**'],
              'script': receipt(Path(__file__).resolve()), 'generated': manifest,
              'dependencies': {'Python': 'stdlib only', 'zlib_runtime': zlib.ZLIB_RUNTIME_VERSION,
                               'source/helper_execution': 'none; prior named scripts read only'},
              'seed': args.seed, 'regeneration_command_powershell':
              f"python '{Path(__file__).resolve()}' --root-inputs '{root}' --nulls {args.nulls} --seed {args.seed}"}
    (output/'INPUTS.json').write_text(json.dumps(inputs,indent=2)+'\n',encoding='utf8')
    print(line, flush=True); print(f'elapsed_seconds={result["elapsed_seconds"]:.3f}',flush=True)


if __name__ == '__main__':
    main()
