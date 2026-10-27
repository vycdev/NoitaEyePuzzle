"""Owner-directed lag83 audit; exact named inputs and repository-local writes only."""
import ast
from collections import Counter, defaultdict
import ctypes
from datetime import datetime, timezone
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import random
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/lag83_and_progressive_form_20261027'
GEN = OUT / 'generated'
OLD = ROOT / 'results/near_class_cycle_view_20261026'
START = '2026-10-27T15:25:50+00:00'
SEED = 20261027152550
OLDSEED = 20261026210234
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS = [98,102,117,101,136,123,118,119,113]
CRIBS = [24,24,24,5,9,5,20,20,20]
PREFIX = [24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
sys.dont_write_bytecode = True
for d in ['tmp','pip-cache','native']:
    (GEN/d).mkdir(parents=True, exist_ok=True)
os.environ.update(TEMP=str(GEN/'tmp'), TMP=str(GEN/'tmp'),
                  PIP_CACHE_DIR=str(GEN/'pip-cache'), PYTHONDONTWRITEBYTECODE='1')


def read(p):
    return json.loads(Path(p).read_bytes())


def put(p, obj):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('x', encoding='utf8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',',':'))
        f.write('\n')


def pin(p):
    p = Path(p)
    b = p.read_bytes()
    return dict(path=p.relative_to(ROOT).as_posix(), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())


def awake():
    x = ctypes.c_ulonglong()
    assert ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(x))
    return x.value / 1e7


def clock(stage):
    now, a = time.time(), awake()
    first = json.loads((OUT/'CLOCK.jsonl').read_text().splitlines()[0])
    active = first['initial'] + a - first['awake']
    v = dict(stage=stage, utc=datetime.now(timezone.utc).isoformat(), epoch=now,
             awake=a, active_seconds=active, remaining_seconds=14400-active,
             wall_minus_awake_seconds=max(0,now-first['epoch']-a+first['awake']))
    with (OUT/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(v)+'\n')
    assert active < 14400, 'four-hour measured awake cap'
    return v


def borrow(path, names):
    tree = ast.parse((ROOT/path).read_text(encoding='utf8'))
    nodes = [x for x in tree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name in names]
    assert {x.name for x in nodes} == set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'), globals())


def functions():
    borrow('scripts/anomaly_scan_20261025.py', ['lcp','natural_tree','source_packet'])
    borrow('scripts/near_class_recovery_gate_20261025.py', ['legal','key','physical','source','pairs','null'])
    borrow('scripts/near_class_cycle_view_20261026.py', ['cycle_lengths','single83'])


def load_packet(p):
    v = list(map(int, Path(p).read_text().split()))
    n,m = v[:2]
    i = 2
    ct,cut = [],[]
    for _ in range(m):
        size,k = v[i:i+2]
        i += 2
        ct.append(v[i:i+size])
        cut.append(k-1)
        i += size
    assert i == len(v) and n == 83
    return ct,cut


def write_packet(p, ct, cut=CRIBS):
    with Path(p).open('x') as f:
        f.write(f'83 {len(ct)}\n')
        for x,k in zip(ct,cut):
            f.write(f'{len(x)} {k+1}\n'+ ' '.join(map(str,x))+'\n')


def setup():
    clock('Before scope/protocol stage')
    paths = ['AGENTS.md','notes/IDEAS.md','data/research-map.json',
             'scripts/near_class_cycle_screen_20261026.cpp','scripts/near_class_cycle_view_20261026.py',
             'scripts/anomaly_scan_20261025.py','scripts/near_class_recovery_gate_20261025.py',
             'results/near_class_cycle_view_20261026/EYE_SCREEN.json',
             'results/near_class_cycle_view_20261026/PART_A_PROTOCOL.json',
             'results/near_class_cycle_view_20261026/PART_A_FREEZE.json',
             'results/near_class_cycle_view_20261026/generated/screen/eye.txt',
             'results/near_class_cycle_view_20261026/POWER.json',
             'results/near_class_replication_20261025/generated/CORPUS_en.json',
             'results/near_class_replication_20261025/generated/CORPUS_fi.json']
    put(OUT/'SCOPE.json',dict(start=START,cap_seconds=14400,
        baseline=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        input_allowlist=paths, historical_pins=[pin(ROOT/p) for p in paths],
        additional_inputs='Exact old generated/screen/power_{generic,cycle83}_{en,fi}_{0..31}.txt and null_{0..31}.txt; no old evaluator keys/answers. New synthetic witnesses generated here may be inspected only as disclosed controls.',
        owned=['scripts/lag83_and_progressive_form_20261027.py','scripts/lag83_diagnostics_20261027.cpp',
               'results/lag83_and_progressive_form_20261027/','notes/LAG83_AND_PROGRESSIVE_FORM_20261027.md',
               'notes/IDEAS.md','README.md','AGENTS.md','research-map.html'],
        prior_exposure='All nine messages, opening lengths, past spectrum and all 26 carriers known. Reused-data secondary diagnostic; no independent discovery or withheld-message claim.',
        restrictions='Repository-local writes/temp/cache only; no private fixture/historical answers/game/saves/login/download/install/contact/external research post/other-process intervention/settings/power or event logs. Requested commit/push only.',
        agents=1,gate_credit=0,clock=clock('Scope checkpoint')))
    put(OUT/'PROTOCOL.json',dict(
        single_lag='L83 only; all unordered within+cross same-label pairs at |dt|83, both endpoints >=CRIBS. Upper add-one tail against identical 8191 Euler draws, seed20261026240234. Secondary test of a-priori-special lag, original max82 p=.175537109375 preserved.',
        openings='Same exact frozen null draws; second score includes all positions. Prefixes remain fixed, so opening-inclusive sensitivity is conditional on them.',
        correlated='Retrospective structural sensitivity, not an estimated number of statistically independent trials. Near-duplicate bodies: >=50% same-label agreement over >=40 common post-opening same-time positions. Transitive body clusters recomputed for every surrogate. Merge repeated edges with identical (cluster,time) endpoints. Also global (time,label) quotient, event-sharing connected components, and exact contiguous identity blocks. All merge rules also applied to nulls; no p-value chosen by outcome.',
        d1='Cross-body unordered pairs only, d=0..40, both endpoints >=CRIBS; d>0 includes both orientations. Normalize each by exact eligible opportunity count. D=rate(1)/pooled rate(2..40); small D means adjacent deficit. d0 separately, never pooled. Primary eyes vs frozen generic/cycle83 plants and Euler nulls; usual random no-double/opening-tree null packets also reported. Descriptive frozen cohorts, no universal family exclusion.',
        plants='Reuse 64 generic and64 cycle83 frozen packets, without reading old truth; regenerate a new64/cell=256 physical plants for disturbance proof and independent cohort, from same two public development corpora and prior. New seed20261027152550+1000. No tuning on outcomes.',
        continuation='Part3 synthetic ciphertext-only progressive search only if secondary single-lag p<=.01 and it retains excess after near-duplicate merging (merged p<=.05), AND d1 does not challenge BOTH frozen shuffle cohorts (Eye D above their97.5% empirical quantile, plus Euler lower-tail deficit p>.05, is the predeclared operational refutation). The thresholds are new operational Tier1 rules, not historical pre-registration; do not claim model exclusion. Otherwise skip Part3.',
        clock=clock('Diagnostic protocol checkpoint before new measurements')))


def build():
    clock('Before native compile')
    src = ROOT/'scripts/lag83_diagnostics_20261027.cpp'
    dest = GEN/'native/diagnostics.exe'
    cmd = ['clang++','-O3','-std=c++17','-Wall','-Wextra',str(src),'-o',str(dest)]
    v = subprocess.run(cmd,cwd=GEN/'tmp',capture_output=True,text=True)
    (GEN/'native/build.log').write_text(v.stdout+v.stderr)
    assert v.returncode == 0, v.stderr
    put(OUT/'BUILD.json',dict(command=cmd,source=pin(src),binary=pin(dest),clock=clock('Native build checkpoint')))


def native(stem, ip, B, seed):
    op = GEN/f'{stem}.csv'
    assert not op.exists()
    v = subprocess.run([str(GEN/'native/diagnostics.exe'),str(ip),str(op),str(B),str(seed)],
                       cwd=GEN/'tmp',capture_output=True,text=True)
    assert v.returncode == 0, v.stderr
    import csv
    with op.open() as f:
        rows = [{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)]
    assert len(rows) == B+1
    return rows


def counts(ct, cut=CRIBS):
    raw,opp = [0]*41,[0]*41
    for m,j in itertools.combinations(range(len(ct)),2):
        for t in range(cut[m],len(ct[m])):
            for u in range(cut[j],len(ct[j])):
                d = abs(t-u)
                if d <= 40:
                    opp[d] += 1
                    raw[d] += ct[m][t] == ct[j][u]
    return raw,opp


def ratio(raw,opp):
    return (raw[1]/opp[1])/(sum(raw[2:])/sum(opp[2:]))


def summarize(values):
    values = sorted(values)
    def q(x):
        t = (len(values)-1)*x
        lo = int(t)
        return values[lo] + (values[min(lo+1,len(values)-1)]-values[lo])*(t-lo)
    mu = sum(values)/len(values)
    return dict(n=len(values), mean=mu, sd=math.sqrt(sum((x-mu)**2 for x in values)/len(values)),
                min=values[0],q025=q(.025),q25=q(.25),median=q(.5),q75=q(.75),q975=q(.975),max=values[-1])


def eye():
    clock('Before Part1 and Eye d0..40 stage')
    ct,cut = load_packet(OLD/'generated/screen/eye.txt')
    assert cut == CRIBS and list(map(len,ct)) == LENGTHS
    old = read(OLD/'EYE_SCREEN.json')
    rows = native('eye_frozen_nulls',OLD/'generated/screen/eye.txt',8191,OLDSEED+30000)
    v = rows[0]
    assert v['lag83'] == old['counts'][81] == 26 and v['within83'] == 3
    # Match all old source/binary moment statistics without selecting a new draw.
    moments = summarize([r['lag83'] for r in rows])
    assert abs(moments['mean']-old['pooled_mean'][81]) < 1e-9
    assert abs(moments['sd']-old['pooled_sd'][81]) < 1e-9
    nulls = rows[1:]
    pvals = {}
    for field in ['lag83','full83','merged83','global83','blocks83']:
        ge = sum(x[field] >= v[field] for x in nulls)
        pvals[field] = dict(observed=v[field],null_summary=summarize([r[field] for r in nulls]),
                            null_ge=ge,p_upper=(ge+1)/len(rows))
    carriers = []
    for label in range(83):
        ev = [(m,t) for m,x in enumerate(ct) for t in range(CRIBS[m],len(x)) if x[t] == label]
        for (m,t),(j,u) in itertools.combinations(ev,2):
            if abs(t-u) == 83:
                carriers.append(dict(label=label,a=NAMES[m],a_time=t,a_c1=t+1,
                                     b=NAMES[j],b_time=u,b_c1=u+1,within=m==j))
    assert len(carriers) == 26
    oldpairs = sorted((x['label'],p['a'],p['a_c1'],p['b'],p['b_c1'])
                      for x in old['carriers'][0]['labels'] for p in x['pairs'])
    assert sorted((x['label'],x['a'],x['a_c1'],x['b'],x['b_c1']) for x in carriers) == oldpairs
    match = []
    uf = list(range(9))
    def root(a):
        while uf[a] != a:
            a = uf[a]
        return a
    for m,j in itertools.combinations(range(9),2):
        ts = range(max(CRIBS[m],CRIBS[j]),min(len(ct[m]),len(ct[j])))
        n = len(ts)
        k = sum(ct[m][t] == ct[j][t] for t in ts)
        merge = n >= 40 and k*2 >= n
        match.append(dict(a=NAMES[m],b=NAMES[j],agreements=k,opportunities=n,fraction=k/n,merged=merge))
        if merge:
            a,b = root(m),root(j)
            uf[max(a,b)] = min(a,b)
    clusters = [[NAMES[i] for i in range(9) if root(i) == g] for g in range(9) if root(g)==g]
    # At each t, aliases require the same observed label, not just body-cluster membership.
    edges = defaultdict(list)
    global_edges = defaultdict(list)
    for i,x in enumerate(carriers):
        m,j = NAMES.index(x['a']),NAMES.index(x['b'])
        t,u = x['a_time'],x['b_time']
        if t>u:
            m,j,t,u = j,m,u,t
        edges[(root(m),t,root(j),u,x['label'])].append(i+1)
        global_edges[(t,u,x['label'])].append(i+1)
    blocks = defaultdict(list)
    for edge,indices in edges.items():
        g,t,h,u,label = edge
        blocks[(g,h,t)].extend(indices)
    block_rows = []
    for g,h,t in sorted(blocks):
        if (g,h,t-1) in blocks:
            continue
        end = t
        indices = blocks[(g,h,t)][:]
        while (g,h,end+1) in blocks:
            end += 1
            indices.extend(blocks[(g,h,end)])
        block_rows.append(dict(low_group=clusters[[root(i) for i in range(9) if root(i)==i].index(g)],
                               high_group=clusters[[root(i) for i in range(9) if root(i)==i].index(h)],
                               low_time_start=t,low_time_end=end,carrier_ids=sorted(indices)))
    assert len(edges) == v['merged83'] and len(global_edges) == v['global83'] and len(block_rows) == v['blocks83']
    put(OUT/'CARRIERS.json',dict(indexing='carrier ids1..26, zero-based t from c1; c1 column is t+1; label values unchanged',
        carriers=carriers,body_identity=match,body_clusters=clusters,
        merged_edges=[dict(low_group=g,low_time=t,high_group=h,high_time=u,label=label,carrier_ids=ix)
                      for (g,t,h,u,label),ix in sorted(edges.items())],
        global_endpoint_edges=[dict(low_time=t,high_time=u,label=l,carrier_ids=ix)
                               for (t,u,l),ix in sorted(global_edges.items())],
        contiguous_blocks=block_rows,effective_count=v['blocks83'],
        caveat='This is a deterministic carrier-block count, not a statistically estimated independent sample size. Common source/reset, shared endpoints, noncontiguous isomorphs and other dependencies can remain. Null statistics apply the identical algorithm.',
        clock=clock('Part1 carrier checkpoint')))
    put(OUT/'PART1.json',dict(status='secondary reused-data audit',seed=OLDSEED+30000,draws=8191,
        original_corrected_p=old['p_corrected'],exact_null_regeneration_moments='PASS: combined observed+8191null mean and SD match frozen values',
        summaries=pvals,effective_carrier_blocks=v['blocks83'],clock=clock('Part1 checkpoint')))
    raw,opp = counts(ct)
    assert raw == [v[f'd{d}'] for d in range(41)]
    ds = [ratio([r[f'd{d}'] for d in range(41)],opp) for r in nulls]
    dr = ratio(raw,opp)
    upper = sum(x>=dr for x in ds)
    lower = sum(x<=dr for x in ds)
    put(OUT/'EYE_ADJACENCY.json',dict(counts=raw,opportunities=opp,rates=[x/y for x,y in zip(raw,opp)],
        ratio_d1_to_d2_40=dr,null_ratio_summary=summarize(ds),null_count_summaries=[summarize([r[f'd{d}'] for r in nulls]) for d in range(41)],
        null_ratio_upper_ge=upper,null_ratio_p_upper=(upper+1)/8192,
        null_ratio_lower_le=lower,null_ratio_p_lower=(lower+1)/8192,
        counts_all_positions=counts(ct,[0]*9)[0],clock=clock('Eye d0..40 checkpoint')))
    print(json.dumps(dict(part1=pvals,body_clusters=clusters,eye_d1=raw[1],eye_D=dr)),flush=True)


def plant_clean(k, pt, ct):
    q = [0]*83
    for x,y in enumerate(k['S']):
        q[y] = x
    flags = []
    updates = 0
    for p,c in zip(pt,ct):
        pos = list(range(83))
        dirty = [False]*83
        fs = []
        for b,card in zip(p,c):
            assert pos[card] == k['read'][b]
            fs.append(not dirty[card])
            pos = [q[x] for x in pos]
            u,v = k['transpositions'][b]
            if u >= 0:
                updates += 1
                for card,x in enumerate(pos):
                    if x == u or x == v:
                        dirty[card] = True
                        pos[card] = v if x == u else u
        flags.append(fs)
    raw = [0]*41
    clean = [0]*41
    clean_opp = [0]*41
    for m,j in itertools.combinations(range(9),2):
        for t in range(CRIBS[m],len(ct[m])):
            for u in range(max(CRIBS[j],t-40),min(len(ct[j]),t+41)):
                d = abs(t-u)
                both = flags[m][t] and flags[j][u]
                same = ct[m][t] == ct[j][u]
                raw[d] += same
                clean_opp[d] += both
                clean[d] += both and same
    assert clean[1] == 0
    early = [(m,t) for m in range(9) for t in range(CRIBS[m],min(len(ct[m]),CRIBS[m]+40))]
    post = [(m,t) for m in range(9) for t in range(CRIBS[m],len(ct[m]))]
    return dict(counts=raw,clean_counts=clean,clean_opportunities=clean_opp,
                clean_outputs_post=sum(flags[m][t] for m,t in post),outputs_post=len(post),
                clean_outputs_early40=sum(flags[m][t] for m,t in early),outputs_early40=len(early),
                active_updates=updates)


def cohorts():
    clock('Before Part2 cohort stage')
    functions()
    frozen = []
    for mode in ['generic','cycle83']:
        for lang in ['en','fi']:
            for i in range(32):
                stem = f'power_{mode}_{lang}_{i}'
                ct,cut = load_packet(OLD/'generated/screen'/f'{stem}.txt')
                assert cut == CRIBS
                row = native('frozen_'+stem,OLD/'generated/screen'/f'{stem}.txt',0,0)[0]
                if not frozen:
                    _,opp = counts(ct)
                raw = [row[f'd{d}'] for d in range(41)]
                frozen.append(dict(id=stem,mode=mode,language=lang,counts=raw,ratio=ratio(raw,opp)))
    ordinary = []
    for i in range(32):
        p = OLD/'generated/screen'/f'null_{i}.txt'
        row = native(f'ordinary_{i}',p,0,0)[0]
        raw = [row[f'd{d}'] for d in range(41)]
        ordinary.append(dict(id=i,counts=raw,ratio=ratio(raw,opp)))
    put(OUT/'FROZEN_COHORTS.json',dict(plants=frozen,ordinary_nulls=ordinary,opportunities=opp,
        clock=clock('Part2 frozen cohorts checkpoint')))
    rng = random.Random(SEED+1000)
    fresh = []
    for mode in ['generic','cycle83']:
        for lang in ['en','fi']:
            c = read(ROOT/f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json')
            for i in range(64):
                if i % 16 == 0:
                    clock(f'Before fresh {mode}/{lang}/{i}')
                pt = source(c,rng)
                k = key(rng,len(c['alphabet'])) if mode=='generic' else single83(rng,len(c['alphabet']))
                ct = physical(k,pt)
                assert pairs(ct) == PREFIX
                proof = plant_clean(k,pt,ct)
                stem = f'fresh_{mode}_{lang}_{i}'
                put(GEN/f'{stem}.json',dict(plaintext=pt,key=k,ciphertext=ct))
                fresh.append(dict(id=stem,mode=mode,language=lang,ratio=ratio(proof['counts'],opp),**proof))
    put(OUT/'FRESH_COHORTS.json',dict(rows=fresh,seed=SEED+1000,
        source='Same2publicbooks/all-template char.12 frozen prior; fresh draws, not new-book validation',
        exact_clean_d1_contradictions=sum(x['clean_counts'][1] for x in fresh),
        clock=clock('Part2 fresh cohorts checkpoint')))
    summary_part2()


def summary_part2():
    clock('Before Part2 summary stage')
    eye = read(OUT/'EYE_ADJACENCY.json')
    f = read(OUT/'FROZEN_COHORTS.json')
    new = read(OUT/'FRESH_COHORTS.json')
    opp = f['opportunities']
    groups = {}
    for group,allrows in [('frozen',f['plants']),('fresh',new['rows'])]:
        for mode in ['generic','cycle83']:
            for lang in ['en','fi','pooled']:
                rows = [x for x in allrows if x['mode']==mode and (lang=='pooled' or x['language']==lang)]
                keyname = f'{group}_{mode}_{lang}'
                groups[keyname] = dict(ratio_summary=summarize([x['ratio'] for x in rows]),
                    d1_count_summary=summarize([x['counts'][1] for x in rows]),
                    count_means=[sum(x['counts'][d] for x in rows)/len(rows) for d in range(41)],
                    count_q025=[summarize([x['counts'][d] for x in rows])['q025'] for d in range(41)],
                    count_q975=[summarize([x['counts'][d] for x in rows])['q975'] for d in range(41)],
                    eye_ratio_upper_ge=sum(x['ratio'] >= eye['ratio_d1_to_d2_40'] for x in rows),
                    eye_ratio_upper_addone=(1+sum(x['ratio'] >= eye['ratio_d1_to_d2_40'] for x in rows))/(len(rows)+1))
    groups['ordinary_nulls'] = dict(ratio_summary=summarize([x['ratio'] for x in f['ordinary_nulls']]),
        d1_count_summary=summarize([x['counts'][1] for x in f['ordinary_nulls']]),
        count_means=[sum(x['counts'][d] for x in f['ordinary_nulls'])/32 for d in range(41)])
    refutes = (all(eye['ratio_d1_to_d2_40'] > groups[f'frozen_{m}_pooled']['ratio_summary']['q975']
                   for m in ['generic','cycle83']) and eye['null_ratio_p_lower'] > .05)
    p1 = read(OUT/'PART1.json')
    alive = p1['summaries']['lag83']['p_upper'] <= .01 and p1['summaries']['merged83']['p_upper'] <= .05
    decision = dict(part1_operational_alive=alive,part2_operational_refutes=refutes,
                    run_part3=alive and not refutes,
                    caveat='Operational Tier1 thresholds newly declared before diagnostic computation; not a universal near-class exclusion or a plaintext gate.')
    put(OUT/'PART2.json',dict(eye=eye,groups=groups,decision=decision,
        clean_d1_proof='Both clean paths give Q^delta(read_a)=read_b. At |delta|=1 this contradicts Q(R) intersect R empty, equivalent to S(R) intersect R empty. Thus every cross-reset adjacent repeat needs at least one dirty path, for any legal near-class key. This exact necessity does not fix how often dirty cards are emitted.',
        clean_d1_violations=sum(x['clean_counts'][1] for x in new['rows']),
        clock=clock('Part2 summary/conditional decision checkpoint')))
    print(json.dumps(dict(eye_D=eye['ratio_d1_to_d2_40'],eye_d1=eye['counts'][1],
        euler_p_low=eye['null_ratio_p_lower'],groups={k:dict(D=x['ratio_summary'],d1=x['d1_count_summary']) for k,x in groups.items()},decision=decision)),flush=True)


def structural_audit():
    clock('Before carrier dependence audit')
    ct,_ = load_packet(OLD/'generated/screen/eye.txt')
    runs = []
    for a,b in itertools.combinations(range(9),2):
        run = []
        for t in range(max(CRIBS[a],CRIBS[b]),min(len(ct[a]),len(ct[b]))):
            if ct[a][t] == ct[b][t]:
                run.append(t)
            else:
                if len(run) >= 3:
                    runs.append(dict(a=NAMES[a],b=NAMES[b],start=run[0],end=run[-1]))
                run = []
        if len(run) >= 3:
            runs.append(dict(a=NAMES[a],b=NAMES[b],start=run[0],end=run[-1]))
    windows = []
    for a in range(9):
        for b in range(9):
            lo,hi = max(CRIBS[a],CRIBS[b]-83),min(len(ct[a]),len(ct[b])-83)
            for start in range(lo,hi):
                fw,bw = {},{}
                end = start
                while end < hi:
                    x,y = ct[a][end],ct[b][end+83]
                    if (x in fw and fw[x]!=y) or (y in bw and bw[y]!=x):
                        break
                    fw[x],bw[y] = y,x
                    end += 1
                matches = [t for t in range(start,end) if ct[a][t]==ct[b][t+83]]
                if end-start>=12 and end-start-len(fw)>=2 and len(matches)>=2:
                    windows.append(dict(a=NAMES[a],b=NAMES[b],start=start,end=end-1,matches=matches,
                                        repeated_constraints=end-start-len(fw)))
    p1 = read(OUT/'PART1.json')
    ev = read(OUT/'EYE_ADJACENCY.json')
    carriers = read(OUT/'CARRIERS.json')
    put(OUT/'CARRIER_STRUCTURAL_AUDIT.json',dict(
        scope='Retrospective descriptive dependence audit, no new discovery test; thresholds not tuned or asserted universal.',
        same_time_exact_runs_ge3=runs,
        lag83_repeat_rich_isomorph_rule='Contiguous bijective label mapping with length>=12 and >=2 repeated-label constraints and >=2 equality carriers. Enumerate all start sites and maximal compatible ends at signed lag+83 over all81ordered body pairs, including within-body.',
        lag83_repeat_rich_isomorphs=windows,
        raw_pairs=26,labels=len(set(x['label'] for x in carriers['carriers'])),
        effective_carriers=len(carriers['global_endpoint_edges']),
        effective_rule='Merge every pair with identical (lower reset time,upper reset time,label), regardless of bodies; this absorbs local copied-body carriers and all shared endpoint stars. Upper bound on independent information, NOT an estimated statistical Neff.',
        merged_secondary_p=p1['summaries']['global83']['p_upper'],
        verdict='Alive as a weak secondary single-lag lead: raw p=.00415039, conservative alias-merged p=.0299072. Original max82 screen still fails; including openings p=.371338. Not a robust discovery or a recovered cycle.',
        part3_decision=read(OUT/'PART2.json')['decision'],
        all_position_d1_pairs=ev['counts_all_positions'][1],
        all_position_unique_adjacent_cells=len({(min(t,u),ct[a][t]) for a,b in itertools.combinations(range(9),2)
            for t in range(len(ct[a])) for u in range(len(ct[b])) if abs(t-u)==1 and ct[a][t]==ct[b][u]}),
        clock=clock('Carrier dependence audit checkpoint')))


def coordinates(k):
    q = [0]*83
    for x,y in enumerate(k['S']):
        q[y] = x
    phi = [-1]*83
    c = 0
    for t in range(83):
        assert phi[c] == -1
        phi[c] = t
        c = q[c]
    assert c == 0
    lam = [-1]*83
    for b,p in enumerate(k['read']):
        lam[phi[p]] = b
    assert all(lam[z]<0 or lam[(z+1)%83]<0 for z in range(83))
    return phi,lam


def train_progressive(lang):
    import numpy as np
    c = read(ROOT/f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json')
    a = len(c['alphabet'])
    ids = np.array([c['alphabet'].index(ch) for ch in c['text']],dtype=np.int32)
    counts = []
    for order in range(1,5):
        x = ids[:len(ids)-order+1].copy()
        for j in range(1,order):
            x = x*a+ids[j:len(ids)-order+j+1]
        counts.append(np.bincount(x,minlength=a**order).reshape((-1,a)).astype(np.float64))
    uni = (counts[0][0]+.5)/(counts[0].sum()+.5*a)
    bi = (counts[1]+4*uni)/(counts[1].sum(axis=1,keepdims=True)+4)
    tri = (counts[2]+12*np.tile(bi,(a,1)))/(counts[2].sum(axis=1,keepdims=True)+12)
    quad = (counts[3]+20*np.tile(tri,(a,1)))/(counts[3].sum(axis=1,keepdims=True)+20)
    table = np.log(.88*quad+.12/a).astype('<f4')
    p = GEN/f'native/lm_{lang}.f32'
    assert not p.exists()
    table.tofile(p)
    return dict(language=lang,alphabet=c['alphabet'],training=pin(ROOT/f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json'),
                table=pin(p),method='Same historical smoothed4gram development estimator; trained on the same public book as synthetic source, not book-independent validation. Explicit .12 uniform edit mixture.')


def run_progressive(stem, ip, lang, seconds, seed, supplied=None):
    clock('Before progressive run '+stem)
    op = GEN/'solver'/f'{stem}.json'
    op.parent.mkdir(parents=True,exist_ok=True)
    assert not op.exists()
    a = 27 if lang=='en' else 30
    cmd = [str(GEN/'native/progressive.exe'),str(ip),str(GEN/f'native/lm_{lang}.f32'),str(a),str(seconds),str(seed),str(op),str(GEN/'solver'/f'{stem}.checkpoint.json')]
    if supplied:
        cmd.append(str(supplied))
    with (GEN/'solver'/f'{stem}.log').open('x') as log:
        r = subprocess.run(cmd,cwd=GEN/'solver',stdout=log,stderr=subprocess.STDOUT)
    assert r.returncode == 0, (GEN/'solver'/f'{stem}.log').read_text()
    seal = dict(id=stem,output=pin(op),command=cmd,clock=clock('Progressive seal checkpoint '+stem))
    put(OUT/'seals'/f'{stem}.json',seal)
    print(json.dumps(dict(event='sealed',id=stem,clock=seal['clock'])),flush=True)
    return op


def progressive_prepare():
    clock('Before progressive build and controls')
    assert read(OUT/'PART2.json')['decision']['run_part3']
    sys.path.insert(0,str(ROOT/'results/anomaly_scan_20261025/generated/python'))
    for d in ['solver','evaluator','controls']:
        (GEN/d).mkdir(exist_ok=True)
    functions()
    src = ROOT/'scripts/progressive_search_20261027.cpp'
    dest = GEN/'native/progressive.exe'
    cmd = ['clang++','-O3','-std=c++17','-Wall','-Wextra',str(src),'-o',str(dest)]
    v = subprocess.run(cmd,cwd=GEN/'tmp',capture_output=True,text=True)
    (GEN/'native/progressive_build.log').write_text(v.stdout+v.stderr)
    assert v.returncode==0,v.stderr
    put(OUT/'PROGRESSIVE_BUILD.json',dict(command=cmd,source=pin(src),binary=pin(dest)))
    euler_src = ROOT/'scripts/progressive_euler_draw_20261027.cpp'
    euler_dest = GEN/'native/euler_draw.exe'
    cmd = ['clang++','-O3','-std=c++17','-Wall','-Wextra',str(euler_src),'-o',str(euler_dest)]
    v = subprocess.run(cmd,cwd=GEN/'tmp',capture_output=True,text=True)
    assert v.returncode==0,v.stderr
    put(OUT/'EULER_BUILD.json',dict(command=cmd,source=pin(euler_src),binary=pin(euler_dest)))
    put(OUT/'PROGRESSIVE_LANGUAGE.json',dict(rows=[train_progressive(l) for l in ['en','fi']]))
    rng = random.Random(SEED+2000)
    rows = []
    for lang in ['en','fi']:
        c = read(ROOT/f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json')
        for active in [False,True]:
            stem = f'control_{lang}_{int(active)}'
            pt = source(c,rng)
            k = single83(rng,len(c['alphabet']))
            if not active:
                k['transpositions'] = [[-1,-1] for _ in k['read']]
            ct = physical(k,pt)
            phi,lam = coordinates(k)
            ip = GEN/'controls'/f'{stem}.txt'
            write_packet(ip,ct)
            kp = GEN/'controls'/f'{stem}.coords'
            kp.write_text(' '.join(map(str,phi))+'\n'+' '.join(map(str,lam))+'\n')
            op = run_progressive(stem,ip,lang,0,SEED+2001,kp)
            out = read(op)
            expected = [[lam[(phi[v]+t)%83] for t,v in enumerate(x)] for x in ct]
            assert out['raw']==expected
            if not active:
                assert out['raw']==pt and out['projected']==pt
            score = independent_score(ct,out,lang)
            assert abs(score-out['score'])<1e-6
            rows.append(dict(id=stem,characters=sum(LENGTHS),pure_progressive=not active,
                oracle_coordinate_raw_correct=sum(a==b for p,q in zip(pt,out['raw']) for a,b in zip(p,q)),
                projected_correct=sum(a==b for p,q in zip(pt,out['projected']) for a,b in zip(p,q)),
                score_error=abs(score-out['score'])))
            if not active:
                # Development only: same60s law for both languages; no tuning after results.
                devout = read(run_progressive('development_'+lang,ip,lang,60,SEED+2010+len(rows)))
                rows.append(dict(id='development_'+lang,pure_progressive=True,budget_seconds=60,
                    raw_correct=sum(a==b for p,q in zip(pt,devout['raw']) for a,b in zip(p,q)),
                    projected_correct=sum(a==b for p,q in zip(pt,devout['projected']) for a,b in zip(p,q)),
                    cache_error=devout['incremental_max_error'],score=devout['score']))
    put(OUT/'PROGRESSIVE_CONTROLS.json',dict(rows=rows,gate_credit=0,clock=clock('Progressive controls checkpoint')))


def independent_score(ct, out, lang):
    import struct
    a = 27 if lang=='en' else 30
    raw = (GEN/f'native/lm_{lang}.f32').read_bytes()
    table = struct.unpack('<'+'f'*(len(raw)//4),raw)
    phi,lam = out['phi'],out['lambda']
    assert sorted(phi)==list(range(83)) and phi[0]==0
    assert sorted(x for x in lam if x>=0)==list(range(a))
    assert all(lam[z]<0 or lam[(z+1)%83]<0 for z in range(83))
    total = 0.
    for c in ct:
        ys = [lam[(phi[v]+t)%83] for t,v in enumerate(c)]
        for t,y in enumerate(ys):
            if y<0:
                score = -4.5
            else:
                h = [ys[i] if i>=0 and ys[i]>=0 else a-1 for i in range(t-3,t)]
                score = max(-5.,table[((h[0]*a+h[1])*a+h[2])*a+y])
            total += score*(1+2*math.exp(-t/30))
    return total


def progressive_freeze():
    clock('Before progressive benchmark freeze')
    assert read(OUT/'PROGRESSIVE_CONTROLS.json')
    paths = ['scripts/lag83_and_progressive_form_20261027.py','scripts/progressive_search_20261027.cpp',
             'scripts/progressive_euler_draw_20261027.cpp',
             'scripts/near_class_cycle_screen_20261026.cpp',
             'results/lag83_and_progressive_form_20261027/generated/native/progressive.exe',
             'results/lag83_and_progressive_form_20261027/generated/native/euler_draw.exe',
             'results/lag83_and_progressive_form_20261027/generated/native/lm_en.f32',
             'results/lag83_and_progressive_form_20261027/generated/native/lm_fi.f32']
    put(OUT/'PROGRESSIVE_PROTOCOL.json',dict(
        task='Ciphertext-only synthetic feasibility, not an exact-plaintext gate; no actual Eye fit under any result of this task.',
        framing='Exact9resetbodygeometry, c0excluded; output-before-update, phi(label)+t mod83; phi bijective and phi(0)=0; lambda contains27/30 distinct letters at nonadjacent coordinates and -1 elsewhere.',
        solver='16replica tempering, T=.4*80^(i/15),4proposals/replica/sweep; exchanges alternate neighbours every8sweeps. Proposals65% nonzero-label phi transpositions,17% lambda letter swaps,18% legal occupied-to-empty read move; hottest replica randomized every4096sweeps. No supplied phi/lambda/source/crib. Seed declared per packet.',
        score='sum (1+2exp(-t/30))*max(-5,4gram logP) on mapped letters; unmapped position=-4.5. Missing contexts masked toSPACE. Cap limits low-likelihood mapped outputs; all updates incremental with full score/legality audits. Maximum score selected. Final extra greedy projection fills only unmapped positions with conditional mode; projection is NOT a physical cipher decode.',
        budget_seconds_per_case=240,measure='QueryUnbiasedInterruptTime awake elapsed, including native initialization; controller/compile/evaluation charged to overall4hcap',
        workers='Four task-owned native processes per batch, four sequential batches of the opaque randomized input order. Every plant and null gets240awake elapsed seconds under shared machine load; this is not240CPU seconds. No other process is inspected or changed.',
        plants='8fresh single83 plants,4EN4FI, historical half-active one-swap legal law and same public development books/source. Independent new draws after this freeze. Same-book language training limits external validity.',
        matched_nulls='One independently drawn exact-uniform Euler suffix surrogate per plant, identical frozen openings/endpoints/directed-bigrams/per-body frequencies/no-doubles; draw B=1 with diagnostics native sampler. Fresh seed base+6000+index. No plaintext corresponding to a null is assumed.',
        seeds=dict(generator=SEED+5000,solver_base=SEED+7000,null_base=SEED+6000),
        sealing='16opaque IDs randomly interleaved. Native receives explicit ciphertext/table paths only. Controller hashes each output before evaluation; all16outputs sealed before any benchmark truth evaluation or agent answer read. Evaluator/controller share OS user; input isolation, not OS-enforced blindness.',
        accuracy='Raw lambda coordinate outputs, -1 counted wrong, and greedy missing-only projected characters. Overall1027, first40positions from each CRIBS divergence360; also post-divergence876. Report all8plants and each4case language exact rate; no fitted recovery credit. Compare plant-v-null robust scores and missing counts.',
        gate_distance='Owner requires>=3/4 exact full plaintexts, legal complete near-class key and independent re-encryption plus nonreadable matched nulls. Approximate score or character accuracy earns0gate credit. No automatic actual-input stage.',
        pins=[pin(ROOT/p) for p in paths],clock=clock('Progressive benchmark frozen before fresh draws')))


def progressive_fresh():
    clock('Before fresh progressive packets')
    protocol = read(OUT/'PROGRESSIVE_PROTOCOL.json')
    assert all(pin(ROOT/x['path'])==x for x in protocol['pins'])
    functions()
    rng = random.Random(SEED+5000)
    packet_rows = []
    # Draw truth, but neither score nor inspect it until every blind output is sealed.
    records = []
    for lang in ['en','fi']:
        c = read(ROOT/f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json')
        for i in range(4):
            pt = source(c,rng)
            k = single83(rng,len(c['alphabet']))
            ct = physical(k,pt)
            records.append(dict(language=lang,index=i,plaintext=pt,key=k,ciphertext=ct))
    ids = rng.sample(range(100000,999999),16)
    truth = []
    for j,rec in enumerate(records):
        for kind in ['plant','null']:
            stem = 'blind_'+str(ids[len(truth)])
            if kind=='plant':
                ct = rec['ciphertext']
            else:
                ct = draw_euler_null(rec['ciphertext'],SEED+6000+j)
            ip = GEN/'solver'/f'{stem}.txt'
            write_packet(ip,ct)
            row = dict(id=stem,language=rec['language'],packet=pin(ip),solver_seed=SEED+7000+len(truth)*1031)
            packet_rows.append(row)
            truth.append(dict(id=stem,type=kind,pair=j,**rec))
    rng.shuffle(packet_rows)
    put(GEN/'evaluator/BENCHMARK_TRUTH.json',dict(rows=truth))
    put(OUT/'PROGRESSIVE_INPUTS.json',dict(rows=packet_rows,truth=pin(GEN/'evaluator/BENCHMARK_TRUTH.json'),
        clock=clock('Fresh progressive inputs checkpoint')))


def draw_euler_null(ct, seed):
    # A tiny separate executable exports the same frozen sampler's one exact draw.
    ip = GEN/'tmp'/f'null_source_{seed}.txt'
    op = GEN/'tmp'/f'null_draw_{seed}.txt'
    write_packet(ip,ct)
    r = subprocess.run([str(GEN/'native/euler_draw.exe'),str(ip),str(op),str(seed)],capture_output=True,text=True,cwd=GEN/'tmp')
    assert r.returncode==0,r.stderr
    nullct,cut = load_packet(op)
    assert cut==CRIBS
    for p,q,k in zip(ct,nullct,CRIBS):
        assert p[:k+1]==q[:k+1] and p[-1]==q[-1]
        assert Counter(zip(p,p[1:]))==Counter(zip(q,q[1:]))
    return nullct


def progressive_benchmark():
    clock('Before sealed progressive benchmark')
    inputs = read(OUT/'PROGRESSIVE_INPUTS.json')
    from concurrent.futures import ThreadPoolExecutor
    for batch in range(4):
        clock(f'Before progressive batch{batch}')
        with ThreadPoolExecutor(max_workers=4) as pool:
            futures = []
            for row in inputs['rows'][batch*4:batch*4+4]:
                assert pin(ROOT/row['packet']['path'])==row['packet']
                futures.append(pool.submit(run_progressive,row['id'],ROOT/row['packet']['path'],row['language'],240,row['solver_seed']))
            for future in futures:
                future.result()
        clock(f'Progressive batch{batch} checkpoint')
    put(OUT/'ALL_OUTPUTS_SEALED.json',dict(rows=[read(OUT/'seals'/f"{r['id']}.json") for r in inputs['rows']],
        clock=clock('All16progressive outputs sealed before truth reveal')))


def progressive_evaluate():
    clock('Before progressive truth reveal, all16seals required')
    allsealed = read(OUT/'ALL_OUTPUTS_SEALED.json')
    assert len(allsealed['rows'])==16
    for seal in allsealed['rows']:
        assert pin(ROOT/seal['output']['path'])==seal['output']
    functions()
    inputs = read(OUT/'PROGRESSIVE_INPUTS.json')
    assert pin(GEN/'evaluator/BENCHMARK_TRUTH.json')==inputs['truth']
    truth = read(GEN/'evaluator/BENCHMARK_TRUTH.json')
    rows = []
    for tr in truth['rows']:
        out = read(GEN/'solver'/f"{tr['id']}.json")
        ct,_ = load_packet(GEN/'solver'/f"{tr['id']}.txt")
        error = abs(independent_score(ct,out,tr['language'])-out['score'])
        assert error<1e-6
        phi,lam = out['phi'],out['lambda']
        inv = [phi.index(z) for z in range(83)]
        q = [inv[(phi[x]+1)%83] for x in range(83)]
        s = [q.index(x) for x in range(83)]
        a = 27 if tr['language']=='en' else 30
        reads = [inv[lam.index(b)] for b in range(a)]
        candidate_key = dict(S=s,read=reads,transpositions=[[-1,-1] for _ in reads])
        assert legal(candidate_key)
        reencrypt = physical(candidate_key,out['projected'])==ct
        row = dict(id=tr['id'],type=tr['type'],language=tr['language'],pair=tr['pair'],
            score=out['score'],missing=out['missing_positions'],capped=out['capped_positions'],
            awake_seconds=out['awake_seconds'],proposals=out['proposals'],cache_error=out['incremental_max_error'],
            independent_score_error=error,pure_progressive_reencrypt=reencrypt,
            projected_log_probability=out['projected_language_score'])
        if tr['type']=='plant':
            pt = tr['plaintext']
            actual_phi,actual_lam = coordinates(tr['key'])
            oracle = [[actual_lam[(actual_phi[v]+t)%83] for t,v in enumerate(c)] for c in ct]
            for name,ys in [('raw',out['raw']),('projected',out['projected']),('oracle',oracle)]:
                row[name+'_correct'] = sum(a==b for p,x in zip(pt,ys) for a,b in zip(p,x))
                row[name+'_early40_correct'] = sum(pt[m][t]==ys[m][t] for m in range(9)
                    for t in range(CRIBS[m],min(LENGTHS[m],CRIBS[m]+40)))
                row[name+'_post_correct'] = sum(pt[m][t]==ys[m][t] for m in range(9) for t in range(CRIBS[m],LENGTHS[m]))
            row.update(exact_plaintext=out['projected']==pt,raw_exact=out['raw']==pt,
                required_character_replacements=1027-row['projected_correct'],
                phi_agreement=sum(a==b for a,b in zip(phi,actual_phi)),
                lambda_agreement=sum(x==y and x>=0 for x,y in zip(lam,actual_lam)))
        rows.append(row)
    groups = {}
    for lang in ['en','fi','pooled']:
        plants = [r for r in rows if r['type']=='plant' and (lang=='pooled' or r['language']==lang)]
        nulls = [r for r in rows if r['type']=='null' and (lang=='pooled' or r['language']==lang)]
        groups[lang] = dict(plant_scores=summarize([r['score'] for r in plants]),null_scores=summarize([r['score'] for r in nulls]),
            plant_missing=summarize([r['missing'] for r in plants]),null_missing=summarize([r['missing'] for r in nulls]),
            exact_texts=sum(r['exact_plaintext'] for r in plants),n_plants=len(plants),
            raw_accuracy=sum(r['raw_correct'] for r in plants)/(1027*len(plants)),
            projected_accuracy=sum(r['projected_correct'] for r in plants)/(1027*len(plants)),
            raw_early40_accuracy=sum(r['raw_early40_correct'] for r in plants)/(360*len(plants)),
            projected_early40_accuracy=sum(r['projected_early40_correct'] for r in plants)/(360*len(plants)),
            oracle_accuracy=sum(r['oracle_correct'] for r in plants)/(1027*len(plants)),
            oracle_early40_accuracy=sum(r['oracle_early40_correct'] for r in plants)/(360*len(plants)),
            matched_score_wins=sum(p['score']>next(n['score'] for n in nulls if n['pair']==p['pair']) for p in plants))
    put(OUT/'PART3.json',dict(rows=rows,groups=groups,
        total_proposals=sum(r['proposals'] for r in rows),native_awake_seconds=sum(r['awake_seconds'] for r in rows),
        gate_credit=0,eye_fits=0,exact_gate_attempt=False,
        clock=clock('Progressive evaluation checkpoint')))
    print(json.dumps(groups),flush=True)


if __name__ == '__main__':
    globals()[sys.argv[1]]()
