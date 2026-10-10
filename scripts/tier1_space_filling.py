"""A27 fixed Hilbert/Morton physical readings versus row-major and relabels.

Phase0 triples, canonical digits, ASCII offsets0/32 only. All nine inputs exposed.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import statistics
import time

CONTEXT_ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
SEED = 2026101027
TRAVERSALS = ('hilbert','morton','row_major')
PRIMARY_SOURCES = [
    {'title':'Haverkort, Sixteen space-filling curves and traversals for d-dimensional cubes and simplices',
     'url':'https://arxiv.org/abs/1711.04473v2','date':'2018-09-12','accessed':'2026-10-10',
     'supports':'Recursive Hilbert traversals and discontinuous Z/Morton traversal; geometric '
                'variants require an explicit convention.'},
    {'title':'Hanan Samet, Foundations of Multidimensional and Metric Data Structures, chapter2 section2.1.1.2',
     'url':'https://www.cs.umd.edu/~hjs/mkbook/chapter2.pdf','accessed':'2026-10-10',
     'supports':'Morton index interleaves binary coordinate representations; Hilbert construction '
                'requires recursive rotations/reflections. Figure2.5 contrasts row/Morton/Hilbert orders.'},
]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def metadata(path,raw):
    normalized = raw.decode('utf8').replace('\r\n','\n').replace('\r','\n').encode('utf8')
    return {'path':str(path),'bytes':len(raw),'sha256':sha(raw),
            'normalized_utf8_lf_sha256':sha(normalized)}


def module(name,path):
    spec = importlib.util.spec_from_file_location(name,path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def hilbert(side):
    if side == 1:return [(0,0)]
    if side < 1 or side & (side-1):raise ValueError('power-of-two side required')
    half = side//2
    previous = hilbert(half)
    # Fixed quadrant order and orientation; coordinates are (x,y), y downward.
    return ([(y,x) for x,y in previous] +
            [(x,y+half) for x,y in previous] +
            [(x+half,y+half) for x,y in previous] +
            [(side-1-y,half-1-x) for x,y in previous])


def morton_index(x,y,bits):
    return sum(((x>>k)&1) << (2*k) | ((y>>k)&1) << (2*k+1) for k in range(bits))


def morton_xy(index,bits):
    return (sum(((index>>(2*k))&1) << k for k in range(bits)),
            sum(((index>>(2*k+1))&1) << k for k in range(bits)))


def morton(side):
    bits = side.bit_length()-1
    return [morton_xy(index,bits) for index in range(side*side)]


def row_major(side):
    return [(x,y) for y in range(side) for x in range(side)]


def transform(grid,mirror,turns):
    result = [list(reversed(row)) if mirror else row.copy() for row in grid]
    for _ in range(turns):result = [list(row) for row in zip(*result[::-1])]
    return result


def plan(corpus,geometry):
    plans = {}
    descriptions = []
    path_cache = {}
    for message in corpus:
        rows = geometry.masked_rows(message)
        height,width = len(rows),max(map(len,rows))
        original = [[(r,c) if c < len(rows[r]) and rows[r][c] is not None else None
                     for c in range(width)] for r in range(height)]
        expected = {value for row in original for value in row if value is not None}
        for mirror in [False,True]:
            for turns in range(4):
                grid = transform(original,mirror,turns)
                h,w = len(grid),len(grid[0])
                side = 1 << (max(h,w)-1).bit_length()
                for traversal in TRAVERSALS:
                    key = (traversal,side)
                    if key not in path_cache:
                        path_cache[key] = {'hilbert':hilbert,'morton':morton,'row_major':row_major}[traversal](side)
                    square_path = path_cache[key]
                    coordinates = [grid[y][x] for x,y in square_path
                                   if y<h and x<w and grid[y][x] is not None]
                    assert len(coordinates) == len(expected) and set(coordinates) == expected
                    assert len(coordinates) % 3 == 0
                    plans[(message['name'],traversal,mirror,turns)] = coordinates
                    jumps = sum(abs(a[0]-b[0])+abs(a[1]-b[1]) != 1
                                for a,b in zip(coordinates,coordinates[1:]))
                    descriptions.append({'message':message['name'],'traversal':traversal,
                                         'mirror_columns':mirror,'clockwise_quarter_turns':turns,
                                         'original_height':height,'original_width':width,
                                         'transformed_height':h,'transformed_width':w,'padding_square_side':side,
                                         'retained_cells':len(coordinates),'dropped_tail_cells':len(coordinates)%3,
                                         'nonneighbor_joins_after_skip':jumps,
                                         'ordered_original_coordinates_sha256':sha(json.dumps(coordinates,separators=(',',':')).encode())})
    return plans,descriptions


def packed(stream):
    return [25*stream[i]+5*stream[i+1]+stream[i+2] for i in range(0,len(stream)-2,3)]


def evaluate(corpus,plans,models,keep=False):
    best = {name:(-float('inf'),None) for name in ('space_filling','row_major','all')}
    records = []
    for traversal in TRAVERSALS:
        for mirror in [False,True]:
            for turns in range(4):
                values = []
                for message in corpus:
                    coords = plans[(message['name'],traversal,mirror,turns)]
                    stream = [message['rows'][r][c] for r,c in coords]
                    values.append(packed(stream))
                for offset in (0,32):
                    raw_text = [''.join(chr(v+offset) for v in body) for body in values]
                    text = [body.upper() for body in raw_text]
                    edges = Counter((a,b) for body in text for a,b in zip(body,body[1:]))
                    denominator = sum(edges.values())
                    for language,(scores,floor) in models.items():
                        value = sum(count*scores.get(pair,floor) for pair,count in edges.items()) / denominator
                        detail = {'traversal':traversal,'mirror_columns':mirror,
                                  'clockwise_quarter_turns':turns,'ascii_offset':offset,
                                  'corpus':language,'score':value,'bigram_occurrences':denominator,
                                  'encoded_groups':sum(map(len,values)),
                                  'ascii_printable_raw_characters':sum(32<=ord(c)<=126 for body in raw_text for c in body),
                                  'letters_or_spaces_scored_characters':sum(c in ' ABCDEFGHIJKLMNOPQRSTUVWXYZ'
                                                                           for body in text for c in body)}
                        family = 'row_major' if traversal=='row_major' else 'space_filling'
                        for key in (family,'all'):
                            if value > best[key][0]:
                                previews = [{'name':m['name'],'raw_ascii_preview':s[:96],
                                             'groups':len(s),
                                             'raw_printable_fraction':sum(32<=ord(c)<=126 for c in s)/len(s),
                                             'scored_letters_or_spaces_fraction':sum(c in ' ABCDEFGHIJKLMNOPQRSTUVWXYZ'
                                                                                   for c in s.upper())/len(s)}
                                            for m,s in zip(corpus,raw_text)]
                                best[key] = (value,detail | {'body_previews':previews})
                        if keep:records.append(detail)
    return best,records


def sanity(corpus,geometry):
    checks = []
    for side in (1,2,4,8,16,32,64):
        want = {(x,y) for y in range(side) for x in range(side)}
        h,m,r = hilbert(side),morton(side),row_major(side)
        for path in (h,m,r):assert len(path)==side*side and set(path)==want
        assert h[0] == (0,0) and h[-1] == (side-1,0)
        assert all(abs(a[0]-b[0])+abs(a[1]-b[1]) == 1 for a,b in zip(h,h[1:]))
        inverse = {xy:index for index,xy in enumerate(h)}
        assert all(inverse[h[index]]==index and h[inverse[xy]]==xy for index,xy in enumerate(h))
        bits = side.bit_length()-1
        for index,xy in enumerate(m):
            assert morton_index(*xy,bits)==index
            assert morton_xy(morton_index(*xy,bits),bits)==xy
        checks.append({'side':side,'coordinates':side*side,'full_coverage_unique':True,
                       'Hilbert_continuity_endpoints_inverse':True,'Morton_both_index_roundtrips':True})
    assert hilbert(2) == [(0,0),(0,1),(1,1),(1,0)]
    assert morton(2) == [(0,0),(1,0),(0,1),(1,1)]
    for value in range(125):
        digits = geometry.digits(value)
        assert packed(digits) == [value]
        for offset in (0,32):assert ord(chr(value+offset))-offset == value
    rebuilt = geometry.reconstruct(corpus,list(range(83)))
    assert [m['rows'] for m in rebuilt] == [m['rows'] for m in corpus]
    plans,_ = plan(corpus,geometry)
    reversed_labels = geometry.reconstruct(corpus,list(reversed(range(83))))
    assert plan(reversed_labels,geometry)[0] == plans
    return {'square_paths':checks,'order1_Hilbert_Morton_expected_sequences':True,
            'all125_base5_triples_and_offsets_roundtrip_before_casefold':True,
            'identity_physical_reconstruction':True,
            'all216_message_transform_traversal_plans_exact_knowncell_coverage':True,
            'masked_coordinate_plans_invariant_under_common_relabel':True,
            'scope':'deterministic path/representation controls; no planted recovery or independent review'}


def tail(observed,nulls):
    exceed = sum(value >= observed-1e-12 for value in nulls)
    return {'actual':observed,'null_exceedances':exceed,'p_add_one':(1+exceed)/(1+len(nulls)),
            'null_mean':statistics.fmean(nulls),'null_maximum':max(nulls),'null_statistics':nulls}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--run',action='store_true')
    ap.add_argument('--nulls',type=int,default=199)
    ap.add_argument('--seed',type=int,default=SEED)
    ap.add_argument('--context-root',type=Path,default=CONTEXT_ROOT)
    args = ap.parse_args()
    if not args.run:ap.error('actual screen requires --run')
    if args.nulls != 199:ap.error('bounded screen uses exactly199 common-label nulls')
    started = time.monotonic()
    work = Path(__file__).resolve().parents[1]
    root = args.context_root
    paths = {'messages':work/'data/derived/messages.json','research_map':root/'data/research-map.json',
             'ideas':root/'notes/IDEAS.md','geometry_definitions':work/'scripts/tier1_geometry.py',
             'scorer_definitions':root/'scripts/tier1_themes.py',
             'english_corpus':work/'data/reference_texts/kalevala_english_pg5186.txt',
             'finnish_corpus':work/'data/reference_texts/kalevala_finnish_pg7000.txt'}
    raw = {name:path.read_bytes() for name,path in paths.items()}
    packet = json.loads(raw['messages'])
    corpus = [dict(message,name=name) for name,message in packet['messages'].items()]
    assert len(corpus) == 9 and set(v for m in corpus for v in m['values']) == set(range(83))
    geometry = module('space_geometry_definitions',paths['geometry_definitions'])
    scorer = module('space_theme_scorer_definitions',paths['scorer_definitions'])
    assert geometry.TRIM == 16
    for message in corpus:
        occupied = set()
        for trigram in message['trigrams']:
            assert trigram['value'] == message['values'][trigram['index']]
            assert [message['rows'][r][c] for r,c in trigram['coordinates']] == geometry.digits(trigram['value'])
            for coordinate in trigram['coordinates']:
                assert tuple(coordinate) not in occupied
                occupied.add(tuple(coordinate))
        assert len(occupied) == sum(map(len,message['rows']))
    models = {language:scorer.model(paths[language+'_corpus']) for language in ('english','finnish')}
    checks = sanity(corpus,geometry)
    plans,descriptions = plan(corpus,geometry)
    actual,setting_scores = evaluate(corpus,plans,models,True)
    nulls = {name:[] for name in ('space_filling','row_major','all','gain')}
    rng = random.Random(args.seed)
    permutation_hash = hashlib.sha256()
    for no in range(args.nulls):
        permutation = list(range(83))
        rng.shuffle(permutation)
        permutation_hash.update(bytes(permutation))
        control,_ = evaluate(geometry.reconstruct(corpus,permutation),plans,models)
        for name in ('space_filling','row_major','all'):nulls[name].append(control[name][0])
        nulls['gain'].append(control['space_filling'][0]-control['row_major'][0])
        if (no+1) % 50 == 0:print(f'null {no+1}/{args.nulls}',flush=True)
    gains = actual['space_filling'][0]-actual['row_major'][0]
    inference = {name:tail(actual[name][0],nulls[name]) for name in ('space_filling','row_major','all')}
    for name in inference:inference[name]['winner'] = actual[name][1]
    gain = tail(gains,nulls['gain'])
    status = 'SIGNAL' if inference['all']['p_add_one'] <= .01 and gains>0 and gain['p_add_one']<=.01 else 'NOTHING'
    menu = {'space_traversals':['hilbert','morton'],'baseline_traversal':'row_major',
            'grid_transforms':[{'mirror_columns':mirror,'clockwise_quarter_turns':turn}
                               for mirror in [False,True] for turn in range(4)],
            'ascii_offsets':[0,32],'corpora':['english','finnish'],
            'space_settings':64,'baseline_settings':32,'combined_score_settings':96,
            'padding':'mirror columns then rotate the original rectangle, including unknown ragged/header cells; '
                      'embed transformed rectangle at top-left of smallest power-of-two square containing it',
            'Hilbert':'H(1)=[(0,0)]. For side2N, concatenate H(N) transformed by (y,x), '
                      '(x,y+N), (x+N,y+N), (2N-1-y,N-1-x), preserving previous order; coordinates x,y with y downward',
            'Morton':'index=sum_k x_bit(k)*2^(2k)+y_bit(k)*2^(2k+1); visit increasing index',
            'row_major':'increasing y then x on the same padded square, same transforms/masks/skips',
            'mask':'exclude physical cells belonging to first16 canonical trigrams before transformation; '
                   'ragged/header/padding cells unknown and skipped, never substituted zero',
            'joins':'remaining cells concatenate into one stream per message; skipped holes can join spatially '
                    'separated cells. This is explicit and identical for each null and baseline.',
            'grouping':'phase0 nonoverlapping triples, first digit most significant base5:25a+5b+c; '
                       'drop only incomplete final triple (all current body cell counts divisible by3, so none dropped)',
            'mapping':'chr(value+offset), offset0 or32 only; uppercase solely for unchanged S07 corpus scorer. '
                      'Values0..124 can create controls/non-ASCII with offset32; retained and assigned scorer floor.',
            'score':'unchanged S07 model: NFC uppercase corpus with spaces and Latin/Finnish letters, '
                    'nonallowed source characters become space, whitespace collapse, global joint bigram add1 '
                    'logprobability; decoded unsupported bigrams receive same fixed floor. '
                    'Pool within-message decoded bigram occurrences across all nine bodies, no intermessage edges.',
            'extra_menus':'none: no arbitrary digit substitution, phases, ASCII offsets, fitted path, '
                          'placement, independent message settings or optional binary-byte classifier',
            'decision':'SIGNAL only if combined96-setting max-null p<=.01 and space-best exceeds '
                       'row-major-best with gain tail p<=.01; otherwise NOTHING for this finite menu'}
    map_data = json.loads(raw['research_map'])
    nodes = map_data['nodes'];nodes = list(nodes.values()) if isinstance(nodes,dict) else nodes
    hits = [node['id'] for node in nodes if any(term in json.dumps(node).lower()
            for term in ('hilbert','morton','space-filling','space filling','z-order'))]
    inputs = {name:metadata(paths[name],b) for name,b in raw.items()}
    inputs.update({'script':metadata(Path(__file__),Path(__file__).read_bytes()),'menu':menu,
                   'primary_mathematical_references':PRIMARY_SOURCES,
                   'seed':args.seed,'nulls':args.nulls,
                   'null_permutations_concatenated_bytes_sha256':permutation_hash.hexdigest(),
                   'allowlist':[str(path) for path in paths.values()]+[str(Path(__file__))],
                   'owned_paths':['scripts/tier1_space_filling.py','results/tier1_space_filling_20261010/INPUTS.json',
                                  'results/tier1_space_filling_20261010/RESULT.json'],
                   'null_rule':'one common uniform permutation of labels0..82 shared across all nine messages; '
                               'reconstruct original physical trigrams, same masked plans and triple phase; '
                               'maximize the same64/32/96 menus and subtract respective paired maxima',
                   'model_floors':{language:floor for language,(_,floor) in models.items()},
                   'dependency':'Python standard library only; helper definition imports do not execute their main screens',
                   'generated_manifest':[],
                   'regenerate':f'python scripts/tier1_space_filling.py --run --nulls 199 --seed {args.seed}'})
    result = {'tier':1,'date':'2026-10-10','idea':'A27','status':status,
              'combined_menu':inference['all'],'space_only_menu':inference['space_filling'],
              'row_major_baseline_menu':inference['row_major'],'space_minus_row_major_gain':gain,
              'actual_setting_scores':setting_scores,'plan_manifest':descriptions,
              'sanity_checks':checks,'menu':menu,
              'body_cells':sum(3*(len(m['values'])-16) for m in corpus),
              'encoded_groups':sum(len(m['values'])-16 for m in corpus),
              'duplicate_check':{'root_map_space_filling_nodes':hits,
                                  'distinct_scope':'fixed spatial traversal plus literal regrouped base5 ASCII; '
                                                   'no raw-pixel S05 or authored song A02 menu repeated'},
              'elapsed_seconds':time.monotonic()-started,
              'limitations':['All-nine exposed input; exploratory, no holdout or blind claim.',
                  'S07 joint-bigram likelihood is a crude fixed ranking, not a plaintext probability or word decoder.',
                  'Skipped padding/header/ragged cells can create nonlocal joins and regroup trigrams. '
                  'Complete-square Hilbert adjacency does not imply continuity of retained symbol stream.',
                  'Only original-rectangle D4 transforms and top-left minimal-square placement tested. '
                  'No arbitrary shifts, phases, path variants or individual-body parameter fitting.',
                  'Canonical0..82 range and leading-digit constraints persist in the reconstructed label null. '
                  'Physical regrouping can yield full0..124 values; apparent letter density must be null-calibrated.',
                  'Row-major baseline receives identical transforms, masks, skip joins, grouping, offsets and scorer. '
                  'Raw score gain alone is not SIGNAL; gain and combined-menu null rules both required.',
                  'Roundtrip/coverage checks are deterministic representation controls, not recovery validation.',
                  'NOTHING applies to the declared finite traversal/readout menu, not all space-filling encodings.']}
    out = work/'results/tier1_space_filling_20261010'
    out.mkdir(parents=True,exist_ok=True)
    for name,data in [('INPUTS.json',inputs),('RESULT.json',result)]:
        (out/name).write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(json.dumps({'idea':'A27','status':status,'space_score':actual['space_filling'][0],
                      'row_major_score':actual['row_major'][0],'gain':gains,
                      'combined_p':inference['all']['p_add_one'],
                      'space_p':inference['space_filling']['p_add_one'],'gain_p':gain['p_add_one'],
                      'exceedances':inference['all']['null_exceedances'],
                      'elapsed_seconds':result['elapsed_seconds']}),flush=True)


if __name__ == '__main__':
    main()
