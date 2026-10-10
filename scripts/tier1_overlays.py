"""A28 cheap fixed east/west overlay screen; stdlib, no shift/image fitting.

Quantitative decision uses matched full-bank maxima. Generated pictures retain
masked gaps and are inspected separately; resemblance alone is UNCLEAR.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import html
import importlib.util
import json
from pathlib import Path
import random
import statistics
import time

CONTEXT_ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
SEED = 2026101028
PAIR_NAMES = [('east1','west1'),('east2','west2'),('east3','west3'),('east4','west4')]
RASTERS = ['equal','unequal']+[f'onehot_xor_{k}' for k in range(5)]
METRICS = ['density_adjusted_agreement','largest_foreground_fraction']
FONT = {
    ' ':['00000']*7,
    'A':['01110','10001','10001','11111','10001','10001','10001'],
    'C':['01111','10000','10000','10000','10000','10000','01111'],
    'E':['11111','10000','10000','11110','10000','10000','11111'],
    'I':['11111','00100','00100','00100','00100','00100','11111'],
    'L':['10000','10000','10000','10000','10000','10000','11111'],
    'N':['10001','11001','10101','10011','10001','10001','10001'],
    'O':['01110','10001','10001','10001','10001','10001','01110'],
    'Q':['01110','10001','10001','10001','10101','10010','01101'],
    'R':['11110','10001','10001','11110','10100','10010','10001'],
    'T':['11111','00100','00100','00100','00100','00100','00100'],
    'U':['10001','10001','10001','10001','10001','10001','01110'],
    'W':['10001','10001','10001','10101','10101','10101','01010'],
    'X':['10001','10001','01010','00100','01010','10001','10001'],
    '0':['01110','10001','10011','10101','11001','10001','01110'],
    '1':['00100','01100','00100','00100','00100','00100','01110'],
    '2':['01110','10001','00001','00010','00100','01000','11111'],
    '3':['11110','00001','00001','01110','00001','00001','11110'],
    '4':['00010','00110','01010','10010','11111','00010','00010'],
    '8':['01110','10001','10001','01110','10001','10001','01110'],
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def metadata(path, raw):
    normalized = raw.decode('utf8').replace('\r\n','\n').replace('\r','\n').encode('utf8')
    return {'path':str(path),'bytes':len(raw),'sha256':sha(raw),
            'normalized_utf8_lf_sha256':sha(normalized)}


def graphs(corpus, geometry):
    by_name = {message['name']:message for message in corpus}
    out = []
    for east,west in PAIR_NAMES:
        left,right = geometry.masked_rows(by_name[east]),geometry.masked_rows(by_name[west])
        height = min(len(left),len(right))
        width = max(min(len(left[r]),len(right[r])) for r in range(height))
        coordinates = [(r,c) for r in range(height) for c in range(min(len(left[r]),len(right[r])))
                       if left[r][c] is not None and right[r][c] is not None]
        lookup = {coordinate:i for i,coordinate in enumerate(coordinates)}
        edges = []
        neighbors = [[] for _ in coordinates]
        for i,(r,c) in enumerate(coordinates):
            for point in ((r+1,c),(r,c+1)):
                j = lookup.get(point)
                if j is not None:
                    edges.append((i,j));neighbors[i].append(j);neighbors[j].append(i)
        if not coordinates or not edges:
            raise ValueError('empty common masked graph')
        out.append({'pair':[east,west], 'height':height,'width':width,
                    'coordinates':coordinates,'edges':edges,'neighbors':neighbors,
                    'common_coordinates':len(coordinates),'valid_edges':len(edges)})
    return out


def rasters(corpus, graph_list):
    by_name = {message['name']:message for message in corpus}
    result = []
    for graph in graph_list:
        east,west = graph['pair']
        left,right = by_name[east]['rows'],by_name[west]['rows']
        pairs = [(left[r][c],right[r][c]) for r,c in graph['coordinates']]
        layers = {'equal':[int(a==b) for a,b in pairs],
                  'unequal':[int(a!=b) for a,b in pairs]}
        layers.update({f'onehot_xor_{k}':[int((a==k)!=(b==k)) for a,b in pairs] for k in range(5)})
        for i,(a,b) in enumerate(pairs):
            assert sum(layers[f'onehot_xor_{k}'][i] for k in range(5)) == 2*int(a!=b)
        result.append(layers)
    return result


def layer_stats(values, graph):
    n = len(values)
    foreground = sum(values)
    p = foreground/n
    agrees = sum(values[a]==values[b] for a,b in graph['edges'])
    raw_agreement = agrees/len(graph['edges'])
    baseline = p*p+(1-p)*(1-p)
    # This subtracts the fixed density baseline; significance is empirical, not iid.
    adjusted = raw_agreement-baseline
    unseen = {i for i,value in enumerate(values) if value}
    component_sizes = []
    while unseen:
        start = unseen.pop()
        stack = [start]
        size = 1
        while stack:
            current = stack.pop()
            for neighbor in graph['neighbors'][current]:
                if neighbor in unseen:
                    unseen.remove(neighbor);stack.append(neighbor);size += 1
        component_sizes.append(size)
    largest = max(component_sizes,default=0)
    return {'density_adjusted_agreement':adjusted,
            'largest_foreground_fraction':largest/foreground if foreground else 0.0,
            'known_cells':n,'foreground_cells':foreground,'foreground_fraction':p,
            'raw_neighbor_agreement':raw_agreement,'density_agreement_baseline':baseline,
            'largest_component_cells':largest,'foreground_components':len(component_sizes)}


def evaluate(corpus, graph_list):
    layers = rasters(corpus,graph_list)
    by_pair = [{name:layer_stats(layer,graph) for name,layer in pair.items()}
               for pair,graph in zip(layers,graph_list)]
    scores = {f'{name}.{metric}':statistics.fmean(pair[name][metric] for pair in by_pair)
              for name in RASTERS for metric in METRICS}
    return scores,by_pair,layers


def label(canvas, x, y, message, scale=2):
    for letter in message:
        glyph = FONT[letter]
        for row,bits in enumerate(glyph):
            for column,bit in enumerate(bits):
                if bit == '1':canvas.rect(x+column*scale,y+row*scale,scale,scale,(25,35,50))
        x += 6*scale


def contact_sheet(geometry, output, graph_list, layers, name):
    width,height = 1410,875
    canvas = geometry.Canvas(width,height)
    label(canvas,14,10,'A28 '+name,3)
    for column,pair in enumerate(PAIR_NAMES):
        label(canvas,105+column*325,47,f'E{column+1} W{column+1}',2)
    for row,raster in enumerate(RASTERS):
        short = {'equal':'EQ','unequal':'NEQ'}.get(raster,'XOR '+raster[-1])
        label(canvas,10,100+row*110,short,2)
        for column,graph in enumerate(graph_list):
            x,y = 95+column*325,75+row*110
            cell = 8
            # Gray means outside the common scored domain, including header holes.
            canvas.rect(x,y,graph['width']*cell,graph['height']*cell,(195,200,208))
            for (r,c),value in zip(graph['coordinates'],layers[column][raster]):
                canvas.rect(x+c*cell,y+r*cell,cell,cell,(22,55,83) if value else (255,255,255))
    canvas.save(output)


def gallery(generated, graph_list):
    titles = [('contact_actual.png','Actual fixed overlays'),
              ('contact_null_001.png','First unselected matched-label control')]
    text = '<!doctype html><meta charset="utf-8"><title>A28 paired overlays</title>'
    text += '<style>body{font:16px sans-serif;background:#fafafa;color:#223}img{max-width:100%}</style>'
    text += '<h1>A28 fixed east/west overlays</h1><p>Columns: E1/W1 through E4/W4. '
    text += 'Rows: equality, inequality, and one-hot XOR for orientations0..4. '
    text += 'Dark cells are1; white cells are0; gray cells are masked or outside common coordinates. '
    text += 'First16 canonical trigrams are suppressed before overlay. Pictures alone are UNCLEAR.</p>'
    text += '<p>No fitted shifts, pair swaps, independent pair permutations or header evidence. E5 is unpaired.</p>'
    for path,title in titles:
        text += f'<h2>{html.escape(title)}</h2><img src="{path}" alt="{html.escape(title)}">'
    (generated/'gallery.html').write_text(text+'\n',encoding='utf8')


def sanity(corpus, graph_list, geometry):
    identity = list(range(83))
    rebuilt = geometry.reconstruct(corpus,identity)
    assert [m['rows'] for m in rebuilt] == [m['rows'] for m in corpus]
    # Swap partners: every equality/XOR statistic must remain identical.
    swapped = []
    partners = {a:b for a,b in PAIR_NAMES} | {b:a for a,b in PAIR_NAMES}
    names = {m['name']:m for m in corpus}
    for message in corpus:
        partner = names.get(partners.get(message['name']))
        swapped.append(message if partner is None else {**message,'rows':partner['rows']})
    original = evaluate(corpus,graph_list)[0]
    swapped_score = evaluate(swapped,graph_list)[0]
    assert original == swapped_score
    # Known masked graphs fixed under all label permutations; density complement.
    reversed_labels = geometry.reconstruct(corpus,list(reversed(identity)))
    reversed_graphs = graphs(reversed_labels,geometry)
    assert [g['coordinates'] for g in graph_list] == [g['coordinates'] for g in reversed_graphs]
    for raster in ('equal','unequal'):
        assert raster in RASTERS
    assert abs(original['equal.density_adjusted_agreement']-
               original['unequal.density_adjusted_agreement']) < 1e-12
    # A compact connected graph with a gap: two components, no jump across the hole.
    graph = {'edges':[(0,1),(2,3)],'neighbors':[[1],[0],[3],[2]]}
    stat = layer_stats([1,1,1,1],graph)
    assert stat['foreground_components'] == 2 and stat['largest_component_cells'] == 2
    assert stat['largest_foreground_fraction'] == .5
    assert layer_stats([0,0,0,0],graph)['largest_foreground_fraction'] == 0
    assert layer_stats([1,0,0,0],graph)['largest_foreground_fraction'] == 1
    return {'identity_physical_reconstruction':True,'pair_swap_invariance':True,
            'fixed_header_and_common_coordinate_masks_under_relabel':True,
            'sum_onehot_XOR_equals_twice_inequality_at_every_known_cell':True,
            'equality_inequality_agreement_duplicate':True,
            'gap_components_empty_and_singleton_controls':True,
            'D4': 'Graph rotation/reflection preserves binary agreement and connected components exactly; '
                   'omitted algebraic duplicate menu, no fitted per-message transformation',
            'scope':'definition/parser controls only; no independent review or recovery claim'}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--run',action='store_true')
    ap.add_argument('--nulls',type=int,default=199)
    ap.add_argument('--seed',type=int,default=SEED)
    ap.add_argument('--context-root',type=Path,default=CONTEXT_ROOT)
    args = ap.parse_args()
    if not args.run:ap.error('actual screen requires --run')
    if args.nulls != 199:ap.error('bounded screen uses exactly199 matched nulls')
    start = time.monotonic()
    work = Path(__file__).resolve().parents[1]
    root = args.context_root
    paths = {'messages':work/'data/derived/messages.json',
             'research_map':root/'data/research-map.json','ideas':root/'notes/IDEAS.md',
             'geometry_definitions':work/'scripts/tier1_geometry.py'}
    raw = {name:path.read_bytes() for name,path in paths.items()}
    packet = json.loads(raw['messages'])
    corpus = [dict(message,name=name) for name,message in packet['messages'].items()]
    assert set(v for m in corpus for v in m['values']) == set(range(83)) and len(corpus) == 9
    spec = importlib.util.spec_from_file_location('overlay_geometry_definitions',paths['geometry_definitions'])
    geometry = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(geometry)
    assert geometry.TRIM == 16
    for message in corpus:
        occupied = set()
        for t in message['trigrams']:
            assert t['value'] == message['values'][t['index']]
            assert [message['rows'][r][c] for r,c in t['coordinates']] == geometry.digits(t['value'])
            for coordinate in t['coordinates']:
                assert tuple(coordinate) not in occupied
                occupied.add(tuple(coordinate))
        assert len(occupied) == sum(map(len,message['rows']))
    graph_list = graphs(corpus,geometry)
    checks = sanity(corpus,graph_list,geometry)
    actual,actual_details,actual_layers = evaluate(corpus,graph_list)
    rng = random.Random(args.seed)
    nulls = []
    first = None
    permutation_hash = hashlib.sha256()
    for no in range(args.nulls):
        permutation = list(range(83))
        rng.shuffle(permutation)
        permutation_hash.update(bytes(permutation))
        control = geometry.reconstruct(corpus,permutation)
        stats,details,layers = evaluate(control,graph_list)
        nulls.append(stats)
        if no == 0:first = (permutation,details,layers)
        if (no+1) % 50 == 0:print(f'null {no+1}/{args.nulls}',flush=True)
    inference = geometry.assess(actual,nulls)
    status = 'SIGNAL' if inference['menu_p'] <= .01 else 'NOTHING'
    out = work/'results/tier1_overlays_20261010'
    generated = out/'generated'
    generated.mkdir(parents=True,exist_ok=True)
    contact_sheet(geometry,generated/'contact_actual.png',graph_list,actual_layers,'ACTUAL')
    contact_sheet(geometry,generated/'contact_null_001.png',graph_list,first[2],'NULL 1')
    gallery(generated,graph_list)
    manifest = []
    for name in ('contact_actual.png','contact_null_001.png','gallery.html'):
        path = generated/name
        b = path.read_bytes()
        manifest.append({'path':'generated/'+name,'bytes':len(b),'sha256':sha(b)})
    bank = {'pairs':PAIR_NAMES,'unpaired_message':'east5', 'rasters':RASTERS,'metrics':METRICS,
            'score_columns':len(actual),
            'alignment':'same physical row/column starts, common known coordinates only; no fitted shifts',
            'header':'suppress cells of first16 canonical physical trigrams in each message before overlay',
            'raster_definitions':{'equal':'1 iff orientations agree;0 otherwise',
                                  'unequal':'1 iff orientations differ;0 otherwise',
                                  'onehot_xor_k':'1 iff exactly one partner orientation equals k, for k0..4'},
            'neighbor_graph':'common known coordinates, horizontal/vertical edges counted once; '
                             'no wrapping or edge across a masked/ragged gap',
            'density_adjusted_agreement':'agreeing edge fraction minus p^2+(1-p)^2, p=foreground cell fraction; '
                                         'fixed density correction, empirical null rather than iid claim',
            'largest_foreground_fraction':'largest4-neighbor foreground component / foreground cell count; '
                                          'empty foreground gives0; isolated cells count as components',
            'aggregation':'equal arithmetic mean across four pairs for each raster/metric',
            'maximum':'existing geometry.assess: per-column actual+199null mean/populationSD standardization; '
                      'maximum every row; empirical add-one tail includes ties with fixed1e-12 tolerance',
            'redundancies':'agreement of equality and inequality identical; included finite14-column bank '
                           'contains13 unique metric choices. GlobalD4 and pair swaps invariant, not new settings.',
            'no_extra_menu':'no width/shift fitting, alternative pairing, per-message orientation fit or globalD4 duplicate',
            'visual_control':'first generated null only, not selected for appearance or statistic'}
    map_data = json.loads(raw['research_map'])
    nodes = map_data['nodes'];nodes = list(nodes.values()) if isinstance(nodes,dict) else nodes
    overlay_hits = [node['id'] for node in nodes if any(s in json.dumps(node).lower()
                    for s in ('overlay','difference image','east-west','east/west','east west'))]
    inputs = {name:metadata(paths[name],b) for name,b in raw.items()}
    inputs.update({'script':metadata(Path(__file__),Path(__file__).read_bytes()),
                   'allowlist':[str(path) for path in paths.values()]+[str(Path(__file__))],
                   'owned_paths':['scripts/tier1_overlays.py','results/tier1_overlays_20261010/INPUTS.json',
                                  'results/tier1_overlays_20261010/RESULT.json',
                                  'results/tier1_overlays_20261010/generated/**'],
                   'seed':args.seed,'nulls':args.nulls,
                   'null_permutations_concatenated_bytes_sha256':permutation_hash.hexdigest(),
                   'first_gallery_null_permutation':first[0], 'menu':bank,
                   'null_rule':'one common uniform permutation of labels0..82 across all nine messages; '
                               'the same permutation applied to both partners preserves equality/shared-label '
                               'runs; reconstruct original physical trigrams then identical masks, overlays and full bank',
                   'decision':'Tier1 SIGNAL only if full-bank empirical p<=.01; otherwise numericalNOTHING. '
                              'Picture resemblance alone remains visualUNCLEAR, no header rediscovery SIGNAL.',
                   'generated_manifest':manifest,'dependency':'Python standard library only; PNG encoder from owned geometry helper',
                   'regenerate':f'python scripts/tier1_overlays.py --run --nulls 199 --seed {args.seed}'})
    result = {'tier':1,'date':'2026-10-10','idea':'A28','status':status,
              'full_metric_bank':inference,'actual_statistics':actual,'null_statistics':nulls,
              'actual_per_pair_raster_details':[{**{'pair':g['pair']},'rasters':d} for g,d in zip(graph_list,actual_details)],
              'first_gallery_null_per_pair_raster_details':[{**{'pair':g['pair']},'rasters':d} for g,d in zip(graph_list,first[1])],
              'common_geometry':[{'pair':g['pair'],'height':g['height'],'width':g['width'],
                                  'common_known_cells':g['common_coordinates'],'valid_edges':g['valid_edges']} for g in graph_list],
              'sanity_checks':checks,
              'duplicate_check':{'root_map_overlay_nodes':overlay_hits,
                                 'S05_distinction':'S05 raw and encoded individual-message rasters; '
                                                  'A28 exact paired physical-cell differences/equality, no S05 rerun'},
              'visual_inspection':{'status':'UNCLEAR','reason':'actual and first unselected null PNG contact sheets '
                                                           'generated; direct visual inspection can be appended; '
                                                           'visual resemblance cannot promote a numerical failure',
                                   'contact_sheets':['generated/contact_actual.png','generated/contact_null_001.png']},
              'menu':bank,'elapsed_seconds':time.monotonic()-start,
              'limits':['All-nine exposed input, four fixed pairs; no blind/held-out or new-message test.',
                        'Canonical shared headers removed before overlay; known shared-label relationship '
                        'and range0..82 retained in every common-permutation null.',
                        'Pixel backgrounds and foreground density affect continuity/component size. '
                        'Density-adjusted agreement and matched controls reduce simple density confounding; '
                        'componentfraction1 can arise from a singleton, so counts are reported.',
                        'Onehot XOR planes are correlated; sum_XOR=2*inequality. Full-bank same-null selection '
                        'handles this dependence and the equality/inequality agreement duplicate.',
                        'No independently specified image grammar; any perceived letters/shapes are subjective '
                        'and remain UNCLEAR without numerical evidence.',
                        'NOTHING only for this14-column metric bank and fixed pairing/alignment, no image-family exclusion.']}
    for name,data in [('INPUTS.json',inputs),('RESULT.json',result)]:
        (out/name).write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(json.dumps({'idea':'A28','status':status,'menu':inference['menu_count'],
                      'score':inference['target_menu_max'],'exceedances':inference['null_max_ge_count'],
                      'p':inference['menu_p'],'elapsed_seconds':result['elapsed_seconds']}),flush=True)


if __name__ == '__main__':
    main()
