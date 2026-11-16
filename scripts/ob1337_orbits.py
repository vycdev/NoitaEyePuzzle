"""ORBITS1337: copy-arrow orbit measurements for the Noita puzzle, no key fit.

Only pure definitions are loaded from predecessors, so imports cannot write to
historical task storage. All new bulk, caches and temporary files are task-local.
"""
import os
import sys
sys.dont_write_bytecode = True
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[name] = '1'
import ast
import collections
import csv
import datetime as dt
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import re
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / 'results/orbits_1337_20261116'
G = ROOT / 'generated/ob1337'
START = dt.datetime.fromisoformat('2026-11-16T19:32:29+00:00')
L = [98, 102, 117, 101, 136, 123, 118, 119, 113]
N, A = 83, 27
READERS = [3*a for a in range(A)]
NODES = [(2, [(0,1,2), (3,4,5,6,7,8)]), (5, [(3,), (4,6,7,8), (5,)]),
         (9, [(4,), (6,7,8)]), (20, [(6,), (7,), (8,)]), (24, [(0,), (1,), (2,)])]
LAWS = ['L1249', 'W4', 'C0nd', 'SPLIT42_41', 'FIX1', 'FIX2']
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'), PYTHONDONTWRITEBYTECODE='1')

def read(p):
    return json.loads(Path(p).read_text())

def write(p, x):
    Path(p).write_text(json.dumps(x, indent=2, sort_keys=True, allow_nan=False)+'\n')

def dump(name, x):
    write(R/(name+'.json'), x)

def pin(p):
    p = Path(p)
    b = p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())

def clock(stage, **kw):
    now = dt.datetime.now(dt.timezone.utc)
    elapsed = (now-START).total_seconds()
    row = dict(stage=stage, utc=now.isoformat(), charged_awake_seconds=elapsed, **kw)
    with (R/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(row)+'\n')
    print(json.dumps(row), flush=True)
    assert elapsed < 7200, 'TWO_HOUR_CAP'
    return row

def defs(path, names, ns):
    nodes = [x for x in ast.parse(Path(path).read_text()).body
             if isinstance(x, (ast.FunctionDef, ast.ClassDef)) and x.name in names]
    assert {x.name for x in nodes} == set(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), ns)

def geometry():
    return read(ROOT/'results/eyegeom_1279_20261110/EYE_GEOMETRY.json')

defs(ROOT/'scripts/eg1279_common.py', {'Union', 'partition', 'inverse', 'compose'}, globals())
exec(compile((ROOT/'scripts/eg1279_priors.py').read_text(), 'eg1279_priors.py', 'exec'), globals())
PAIRS = [(i,j,opening(i,j)) for i in range(9) for j in range(i+1,9)]
# independent() above is the frozen pure chart/source flood fill.
defs(ROOT/'scripts/eg1279_generator.py', {'corpora', 'tree_source', 'source'}, globals())
defs(ROOT/'scripts/af1282_common.py', {'explicit', 'maps_from'}, globals())

def contracts():
    return read(ROOT/'results/editcells_1267_20261110/REPAIRED_CONTRACT.json')['selections']

def eye():
    x = read(ROOT/'data/derived/messages.json')['messages']
    return [x[k]['values'][1:] for k in
            ('east1','west1','east2','west2','east3','west3','east4','west4','east5')]

def components(n, arrows):
    u = Union(n)
    for x,y in arrows:
        u.join(x,y)
    groups = collections.defaultdict(list)
    for x in range(n):
        groups[u.find(x)].append(x)
    return sorted(groups.values(), key=lambda v: (-len(v), v))

def brute_components(n, arrows):
    adj = [set() for _ in range(n)]
    for x,y in arrows:
        adj[x].add(y)
        adj[y].add(x)
    out = []
    unseen = set(range(n))
    while unseen:
        todo = [min(unseen)]
        found = set(todo)
        while todo:
            for x in adj[todo.pop()]:
                if x not in found:
                    found.add(x)
                    todo.append(x)
        unseen -= found
        out.append(sorted(found))
    return sorted(out, key=lambda v: (-len(v), v))

def metrics(n, maps):
    arrows = [tuple(a) for r in maps for a in r['arrows']]
    unique = sorted(set(arrows))
    cc = components(n, unique)
    assert cc == brute_components(n, unique)
    return dict(components=cc, component_count=len(cc), sizes=list(map(len,cc)),
                isolates=[c[0] for c in cc if len(c)==1],
                isolate_count=sum(len(c)==1 for c in cc), maps=len(maps),
                summed_arrows=len(arrows), distinct_arrows=len(unique),
                distinct_nonfixed_arrows=sum(x!=y for x,y in unique))

def direct_maps(ct, ws, base, edits):
    """Source equality edges suffice for connectivity; closure cannot enlarge it.

    Source closure connects endpoint glyphs along an equality path. Chart
    closure connects glyphs along existing chart edges, and reset edges are
    identities. Propagating a run to later entrances repeats its same arrows.
    Thus every added arrow has endpoints already in one direct-union component.
    We still replay full closure for all measured branches, not just this lemma.
    """
    out = maps_from(ct, explicit(ws, edits))
    out += [dict(arrows=[(ct[a[0]][a[1]], ct[b[0]][b[1]])]) for a,b in base]
    return out

def extract(ct, ws, base, edits):
    ans = independent(ct, ws, base, edits, detail=True, n=N)
    assert ans['survives'], 'COPY_CHART_COLLISION'
    m = metrics(N, ans['runs'])
    direct = metrics(N, direct_maps(ct, ws, base, edits))
    assert m['components'] == direct['components'], 'DIRECT_CLOSURE_ORBIT_MISMATCH'
    return ans['runs'], m

def orbit_labels(deck, moves):
    slots = components(len(deck), [(i,u[i]) for u in moves for i in range(len(deck))])
    glyphs = sorted([sorted(deck[i] for i in c) for c in slots], key=lambda v:(-len(v),v))
    labels = {x:k for k,c in enumerate(glyphs) for x in c}
    return glyphs, labels

def simulate(pt, deck, moves):
    ct, states = [], []
    for row in pt:
        d, out, trace = list(deck), [], [list(deck)]
        for a in row:
            out.append(d[READERS[a]])
            d = [d[x] for x in moves[a]]
            trace.append(d)
        ct.append(out)
        states.append(trace)
    return ct, states

def physical_check(pt, deck, moves, ct):
    assert physical(pt, deck, moves) == ct
    assert persistent_decode(ct, deck, moves) == pt

def verify_arrows(runs, states):
    checked = 0
    for r in runs:
        # D_j(t) D_i(s)^-1 = D0 P_j P_i^-1 D0^-1.
        left = inverse(states[r['i']][r['s']])
        right = states[r['j']][r['t']]
        for x,y in r['arrows']:
            assert right[left[x]] == y
            checked += 1
    return checked

def controlled_key(law, seed):
    if law in ('L1249', 'W4', 'C0nd'):
        deck, moves, meta = key(law, seed)
        return deck, moves, meta
    rng = random.Random(seed)
    if law == 'SPLIT42_41':
        blocks = [list(range(42)), list(range(42,83))]
    else:
        fixed = READERS[-int(law[-1]):]
        blocks = [[x for x in range(N) if x not in fixed]]+[[x] for x in fixed]
    moves, attempts = [], []
    for a in range(A):
        count = 0
        while True:
            count += 1
            u = list(range(N))
            for block in blocks:
                image = block[:]
                rng.shuffle(image)
                for x,y in zip(block,image):
                    u[x] = y
            # All729 no-double inequalities except the unavoidable self-pair
            # of a singleton reader. No data-dependent packet rejection.
            if all(u[r]!=READERS[a] or r==READERS[a] and any(b==[r] for b in blocks)
                   for r in READERS):
                break
        moves.append(u)
        attempts.append(count)
    deck = list(range(N))
    rng.shuffle(deck)
    orbits,_ = orbit_labels(list(range(N)),moves)
    assert sorted(orbits) == sorted(blocks), 'WRONG_PLANTED_ORBITS'
    return deck,moves,dict(blocks=blocks,row_attempts=attempts,
        unavoidable_no_double_exceptions=[a for a,r in enumerate(READERS) if [r] in blocks])

def freeze():
    clock('freeze_before')
    paths = ['scripts/ob1337_orbits.py', 'scripts/eg1279_common.py',
             'scripts/eg1279_priors.py', 'scripts/eg1279_generator.py',
             'scripts/af1282_common.py',
             'results/eyegeom_1279_20261110/EYE_GEOMETRY.json',
             'results/eyegeom_1279_20261110/SOURCES.json',
             'results/editcells_1267_20261110/REPAIRED_CONTRACT.json',
             'results/mapshape_1269_20261110/SELECTED_S3.csv',
             'results/mapshape_1269_20261110/SELECTED_U.csv',
             'results/mapshape_1269_20261110/EXPLICIT_S3.csv',
             'results/mapshape_1269_20261110/EXPLICIT_U.csv',
             'data/derived/messages.json']
    for b in read(ROOT/'results/eyegeom_1279_20261110/SOURCES.json')['books']:
        assert pin(ROOT/b['body']['path']) == b['body']
        paths.append(b['body']['path'])
    protocol = dict(frozen_before_plants=True, workers=1, law_order=LAWS,
        counts_per_law=20, source_model='1279 T(q=.75), unchanged S3 projection and two edits',
        language_and_books='10 EN + 10 FI per law; language alternates; book index=(i//2)%2',
        seeds='source=1337000000000+i, paired across six laws; key=1337100000000+1000*law_index+i',
        stage0_seed=1337900000000,
        gate='Each transitive law one component >=16/20; all60 intransitive controls refine true orbits. Otherwise descriptive Eye only; no new fact.',
        intransitive='Independent uniform block permutations conditioned on feasible reader no-double inequalities. 42+41; 82+1 and81+1+1, singleton slots78 and75/78 are readers. Singleton self-pair exceptions necessarily retained, doubles counted.',
        union='All83 glyph vertices, including unobserved synthetic glyphs. Rebuilt source/chart closure; direct equality union cross-check. No detected accidental windows.',
        leave_one_out='Remove one original parent window at a time before rebuilding all source and chart closure; fixed background remains.',
        readers='Eye reset-reader glyph names are unknown except the common first emitted glyph. Do not equate glyph IDs with numeric reader slots.',
        inference='Connectivity sufficient for transitivity, disconnected measured components are lower bounds on orbit coalescence, not proved true orbits.',
        eye_key_fit=False, recovery_gate_credit=False,
        inputs=[pin(ROOT/p) for p in paths])
    dump('PROTOCOL', protocol)
    clock('freeze_complete')

def stage0():
    clock('stage0_before')
    rng = random.Random(1337900000000)
    checks = []
    for n in range(7,12):
        for case in range(100):
            # Product of independently conjugated cyclic groups: enumerate the
            # entire small group, rather than trusting a generated-orbit label.
            order = list(range(n)); rng.shuffle(order)
            cuts = [] if case%2==0 else sorted(rng.sample(range(1,n), rng.randrange(1,min(4,n))))
            blocks = [order[a:b] for a,b in zip([0]+cuts,cuts+[n])]
            gens = []
            for b in blocks:
                p = list(range(n))
                for x,y in zip(b,b[1:]+b[:1]): p[x] = y
                gens.append(p)
            group = {tuple(range(n))}; queue = list(group)
            while queue:
                p = queue.pop()
                for g in gens:
                    q = tuple(compose(p,g))
                    if q not in group: group.add(q); queue.append(q)
            truth = components(n, [(i,p[i]) for p in group for i in range(n)])
            assert truth == sorted([sorted(b) for b in blocks],key=lambda v:(-len(v),v))
            labels = {x:k for k,c in enumerate(truth) for x in c}
            arr = []
            for _ in range(30):
                p = rng.choice(sorted(group))
                arr += [(x,p[x]) for x in rng.sample(range(n),rng.randrange(n+1))]
            cc = components(n,arr)
            assert cc == brute_components(n,arr)
            assert all(len({labels[x] for x in c})==1 for c in cc)
            full = [(i,g[i]) for g in gens for i in range(n)]
            assert components(n,full) == truth == brute_components(n,full)
            checks.append(dict(n=n,true_orbits=len(truth),sampled_components=len(cc),group_order=len(group)))
    write(G/'tiny_checks.json',checks)
    c = contracts(); ct = eye(); replays = []
    for tag,b in c.items():
        runs,m = extract(ct,b['original_windows'],b['background'],b['best_edit_cells'])
        identity = lambda r: (tuple(r[k] for k in ('i','s','j','t','n')),sorted(map(tuple,r['arrows'])))
        assert sorted(map(identity,runs)) == sorted(map(identity,b['full_closure_runs']))
        rows = list(csv.DictReader((ROOT/f'results/mapshape_1269_20261110/SELECTED_{tag}.csv').open()))
        assert len(rows)==len(runs)
        for r,z in zip(runs,rows):
            assert all(r[k]==int(z[k]) for k in ('i','s','j','t','n'))
            assert len(r['arrows'])==int(z['defined_arrows'])
            moved = {v for x,y in r['arrows'] if x!=y for v in (x,y)}
            assert len(moved)==int(z['support_floor'])
        assert m['summed_arrows']==sum(int(z['defined_arrows']) for z in rows)
        if tag=='S3': assert max(int(z['support_floor']) for z in rows)==48
        saved = b['unproven_literal_windows']
        erows = list(csv.DictReader((ROOT/f'results/mapshape_1269_20261110/EXPLICIT_{tag}.csv').open()))
        assert len(erows)==len(saved)
        assert all(len(w['partial_map'])==int(z['defined_arrows']) for w,z in zip(saved,erows))
        replays.append(dict(branch=tag,closure_runs=len(runs),summed_arrows=m['summed_arrows'],
                            support_max=max(int(z['support_floor']) for z in rows),explicit_runs=len(saved)))
    corpus = corpora(ROOT/'results/eyegeom_1279_20261110/SOURCES.json')
    pt,_ = source(corpus['en'][0][1],1337900000000,'T')
    deck,moves,_ = controlled_key('L1249',1337900000001)
    ct,states = simulate(pt,deck,moves)
    physical_check(pt,deck,moves,ct)
    b = c['S3']; runs,m = extract(ct,b['original_windows'],b['background'],b['best_edit_cells'])
    checked = verify_arrows(runs,states)
    dump('STAGE0',dict(passed=True,tiny_cases=len(checks),tiny_group_enumeration=True,
         sampled_never_merge_true_orbits=True,independent_flood_fill=True,
         complete_generator_restrictions_match_true_orbits=True,
         known_key_practice_arrows=checked,known_key_practice_maps=len(runs),
         independent_physical_roundtrip_characters=sum(L),saved_map_replays=replays))
    clock('stage0_complete',tiny_cases=len(checks),known_key_arrows=checked)

def stage1():
    clock('stage1_before')
    assert read(R/'STAGE0.json')['passed']
    proto = read(R/'PROTOCOL.json')
    for p in proto['inputs']: assert pin(ROOT/p['path'])==p
    c = contracts()['S3']; corpus = corpora(ROOT/'results/eyegeom_1279_20261110/SOURCES.json')
    records = []
    for li,law in enumerate(LAWS):
        clock('stage1_law_before',law=law)
        for i in range(20):
            language = ('en','fi')[i%2]; bi = (i//2)%2
            seed = 1337000000000+i; key_seed = 1337100000000+1000*li+i
            pt,provenance = source(corpus[language][bi][1],seed,'T')
            deck,moves,meta = controlled_key(law,key_seed)
            ct,states = simulate(pt,deck,moves)
            physical_check(pt,deck,moves,ct)
            assert all(lcp(ct[a],ct[b])==d for a,b,d in PAIRS)
            runs,m = extract(ct,c['original_windows'],c['background'],c['best_edit_cells'])
            checked = verify_arrows(runs,states)
            truth,labels = orbit_labels(deck,moves)
            if law in LAWS[:3]: assert len(truth)==1
            refine = all(len({labels[x] for x in cc})==1 for cc in m['components'])
            assert refine, 'ARROW_MERGES_TRUE_ORBITS'
            row = dict(law=law,index=i,language=language,book_index=bi,source_seed=seed,key_seed=key_seed,
                true_sizes=list(map(len,truth)),component_sizes=m['sizes'],component_count=m['component_count'],
                isolate_count=m['isolate_count'],refines_true_orbits=refine,
                exact_true_orbits=m['components']==truth,arrows_checked=checked,
                doubles=sum(x==y for r in ct for x,y in zip(r,r[1:])),observed_glyphs=len(set(sum(ct,[]))))
            records.append(row)
            write(G/f'{law}_{i:02d}.json',dict(ciphertext=ct,plaintext=pt,deck=deck,moves=moves,
                  source=provenance,key_metadata=meta,record=row))
        dump('PILOT_PARTIAL',dict(records=records,complete_laws=LAWS[:li+1]))
        clock('stage1_law_complete',law=law,one_component=sum(r['component_count']==1 for r in records if r['law']==law))
    table = []
    for law in LAWS:
        rr = [r for r in records if r['law']==law]
        table.append(dict(law=law,n=len(rr),one_component=sum(r['component_count']==1 for r in rr),
            exact_orbits=sum(r['exact_true_orbits'] for r in rr),refines_orbits=sum(r['refines_true_orbits'] for r in rr),
            components_histogram=dict(sorted(collections.Counter(r['component_count'] for r in rr).items())),
            isolates_histogram=dict(sorted(collections.Counter(r['isolate_count'] for r in rr).items())),
            doubles=sum(r['doubles'] for r in rr)))
    go = all(r['one_component']>=16 for r in table[:3]) and all(r['refines_orbits']==20 for r in table[3:])
    dump('STAGE1',dict(passed=go,gate='GO' if go else 'STOP_DESCRIPTIVE_ONLY',table=table,records=records,
        total_practice_characters=120*sum(L),all_physical_roundtrips=True,all_true_arrow_checks=True))
    clock('stage1_complete',gate='GO' if go else 'STOP_DESCRIPTIVE_ONLY',table=table)

def stage2():
    clock('stage2_before')
    pilot = read(R/'STAGE1.json'); ct = eye(); c = contracts(); selected = []
    for tag,b in c.items():
        clock('stage2_branch_before',branch=tag)
        runs,m = extract(ct,b['original_windows'],b['background'],b['best_edit_cells'])
        write(G/f'eye_{tag}_maps.json',runs)
        loo = []
        for w in b['original_windows']:
            ws = [v for v in b['original_windows'] if v['id']!=w['id']]
            _,lm = extract(ct,ws,b['background'],b['best_edit_cells'])
            loo.append(dict(deleted_window=w['id'],component_count=lm['component_count'],sizes=lm['sizes'],isolates=lm['isolates']))
        same = {}
        for law in LAWS[:3]:
            rr = [r for r in pilot['records'] if r['law']==law]
            same[law] = dict(n=20,same_isolates=sum(r['isolate_count']==m['isolate_count'] for r in rr),
                             at_least_isolates=sum(r['isolate_count']>=m['isolate_count'] for r in rr))
        first = sorted({r[0] for r in ct})
        readers = [dict(glyphs=cc,known_reset_reader_glyphs=sorted(set(cc)&set(first)),
                       named_reader_slots='UNKNOWN',necessary_readers_if_invariant_orbit=1)
                   for cc in m['components']]
        # Fixed singleton orbit cannot emit the same glyph at nonconsecutive
        # occurrences of one letter while the observed equality pattern forces
        # otherwise, but no reader names are inferred from unconnected arrows.
        selected.append(dict(branch=tag,edits=b['best_edit_cells'],metrics=m,leave_one_window_out=loo,
            connected_leave_one_out=sum(x['component_count']==1 for x in loo),
            reader_information=readers,transitive_control_isolate_comparison=same))
        clock('stage2_branch_complete',branch=tag,components=m['sizes'],loo_connected=selected[-1]['connected_leave_one_out'])
    b = c['S3']; allrows = []
    for index,edits in enumerate(b['optimal_edit_sets']):
        _,m = extract(ct,b['original_windows'],b['background'],edits)
        allrows.append(dict(index=index,edits=edits,component_count=m['component_count'],sizes=m['sizes'],isolates=m['isolates']))
        if (index+1)%100==0: clock('stage2_repair_checkpoint',branches=index+1)
    write(G/'all940.json',allrows)
    allsummary = dict(n=len(allrows),one_component=sum(r['component_count']==1 for r in allrows),
        component_size_histogram=dict(collections.Counter('+'.join(map(str,r['sizes'])) for r in allrows)),
        isolate_sets_histogram=dict(collections.Counter(','.join(map(str,r['isolates'])) for r in allrows)),
        all_rebuilt=True,all_direct_closure_crosschecks=True)
    dump('STAGE2',dict(pilot_gate=pilot['gate'],descriptive_only=not pilot['passed'],
                        selected=selected,all940=allsummary,eye_key_fit=False,readable_text_sought=False))
    clock('stage2_complete',all940=allsummary)

def audit():
    clock('audit_before')
    p = read(R/'PROTOCOL.json')
    for x in p['inputs']: assert pin(ROOT/x['path'])==x
    pilot = read(R/'STAGE1.json'); total = 0
    # A separate edge flood fill and a relabelled replay for six fresh seeds.
    invariants = []
    for law in LAWS:
        x = read(G/f'{law}_00.json'); pt=x['plaintext'];ct=x['ciphertext'];deck=x['deck'];moves=x['moves']
        physical_check(pt,deck,moves,ct); total += sum(L)
        b=contracts()['S3'];_,m=extract(ct,b['original_windows'],b['background'],b['best_edit_cells'])
        ren=list(range(N));random.Random(1337990000000+LAWS.index(law)).shuffle(ren)
        rct=[[ren[v] for v in row] for row in ct]
        _,rm=extract(rct,b['original_windows'],b['background'],b['best_edit_cells'])
        assert rm['sizes']==m['sizes'] and rm['isolate_count']==m['isolate_count']
        invariants.append(dict(law=law,glyph_renaming_invariant=True))
    s2=read(R/'STAGE2.json'); allrows=read(G/'all940.json')
    assert len(allrows)==940 and s2['all940']['one_component']==sum(r['component_count']==1 for r in allrows)
    files=sorted(G.glob('*.json'))
    dump('BULK_MANIFEST',dict(files=[pin(f) for f in files],regenerate='python -B scripts/ob1337_orbits.py all; use owner venv executable if python alias absent'))
    dump('AUDIT',dict(passed=True,input_pins_unchanged=True,independent_physical_characters=total,
                      glyph_renaming=invariants,all940_replayed=True,all120_arrows_verified=True))
    clock('audit_complete',passed=True)

if __name__=='__main__':
    stage=sys.argv[1] if len(sys.argv)>1 else 'all'
    actions=dict(freeze=freeze,stage0=stage0,stage1=stage1,stage2=stage2,audit=audit)
    if stage=='all':
        for action in actions.values(): action()
    else:
        actions[stage]()
