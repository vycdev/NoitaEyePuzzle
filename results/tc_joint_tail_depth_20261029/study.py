"""Step200 task-owned controller. Never opens any raw Eye data."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
            'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[key] = '1'
import sys
sys.dont_write_bytecode = True
import collections
import datetime as dt
import hashlib
import itertools
import json
import math
from pathlib import Path
import time
import numpy as np
import depth as D

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
GEN = OUT/'generated'
BASE = Path('/Users/vycdev/code/NoitaEyePuzzle')
START = dt.datetime(2026, 10, 29, 16, 42, 6, tzinfo=dt.timezone.utc)
ANCHOR = time.monotonic()
CANON = BASE/'results/canonical_saved_card_census_20261029'
TB3 = 'tc_late_onset|confirm|TB3|none'
Q4 = 'marathon13|screen|Q4|original'
O3 = 'aux155|O3'


def clean(x):
    if isinstance(x, np.ndarray): return clean(x.tolist())
    if isinstance(x, np.generic): return clean(x.item())
    if isinstance(x, float) and not math.isfinite(x):
        return '+Infinity' if x > 0 else '-Infinity' if x < 0 else None
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)): return [clean(v) for v in x]
    return x


def save(name, x):
    (OUT/name).write_text(json.dumps(clean(x), indent=2, allow_nan=False)+'\n')


def clock(stage):
    now = dt.datetime.now(dt.timezone.utc)
    charged = max((now-START).total_seconds(), time.monotonic()-ANCHOR)
    z = dict(stage=stage, utc=now.isoformat(), charged_seconds=charged,
             remaining_seconds=10800-charged)
    with (OUT/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(z)+'\n')
    print(json.dumps(z), flush=True)
    assert charged < 10800, 'hard three-hour cap'


def authenticated(path, expected):
    p = Path(path)
    assert '/scratch/' not in str(p) and '/data/' not in str(p)
    b = p.read_bytes()
    actual = dict(path=str(p), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
    assert actual['sha256'] == expected['sha256'] and actual['bytes'] == expected['bytes'], str(p)
    return b, actual


def scalars(S):
    opening = (24,24,24,5,9,5,20,20,20)
    cs = [collections.Counter(s[o:]) for s,o in zip(S,opening)]
    ns = [len(s)-o for s,o in zip(S,opening)]; N = sum(ns)
    total = sum(cs, collections.Counter())
    b = (83*sum(v*v for v in total.values())-N*N)/N
    cross = math.fsum(2*(cs[i][a]-ns[i]/83)*(cs[j][a]-ns[j]/83)
                     for i,j in itertools.combinations(range(9),2) for a in range(83))
    c6 = 83*cross/N
    hits = [0]*64; opp = [0]*64
    for a,bod in itertools.combinations(S,2):
        limit = min(len(a),len(bod))
        d = next((j for j in range(limit) if a[j] != bod[j]),limit)
        if not 0 < d < limit: continue
        for k in range(1,65):
            j = d+k
            if j < limit: hits[k-1] += a[j] == bod[j]; opp[k-1] += 1
    edges = ((0,4),(4,8),(8,16),(16,32),(32,64))
    c = [sum(hits[a:b]) for a,b in edges]; o = [sum(opp[a:b]) for a,b in edges]
    n = sum(c[:4]); m = marginals(c,o)
    return dict(b=b,S2=n,C6=c6,E8=(c[0]+c[1])/n if n else None,
                marginals=m,counts=c,bin_opportunities=o)


def marginals(c,o):
    n = sum(c[:4])
    if not n or not all(o[:4]): return [None]*4
    x = np.array([2.5,6.5,12.5,24.5]); w = np.array(o[:4])
    y = np.log((np.array(c[:4])+.5)/w)
    xm = np.average(x,weights=w); ym = np.average(y,weights=w)
    slope = np.sum(w*(x-xm)*(y-ym))/np.sum(w*(x-xm)**2)
    plateau=sum(c[1:4])/sum(o[1:4]); near=sum(c[1:3])/sum(o[1:3])
    early=(c[0]/o[0])/plateau if plateau else None
    flat=(c[3]/o[3])/near if near else None
    ratio=early/flat if early is not None and flat else (math.inf if early and flat==0 else None)
    return [c[0]/n,c[3]/n,float(slope),ratio]


def vector(r):
    vals = [r.get(k) for k in D.NAMES[:4]]+r['marginals']
    return [math.inf if x == '+Infinity' else x for x in vals]


def prepare():
    clock('stage2 before saved input preparation')
    freeze = json.loads((OUT/'FREEZE.json').read_text())
    assert hashlib.sha256((OUT/'PROTOCOL.md').read_bytes()).hexdigest() == freeze['protocol_sha256']
    manifest = json.loads((ROOT/'results/canonical_saved_card_census_20261029/GENERATED_MANIFEST.json').read_text())
    pin = next(x for x in manifest['files'] if x['path'].endswith('/RESCORED.jsonl'))
    content, receipt = authenticated(CANON/'generated/RESCORED.jsonl',pin)
    rows = [json.loads(line) for line in content.splitlines() if line.strip()]
    assert len(rows) == 3200
    for r in rows:
        r['vector'] = vector(r)
    pins = [receipt]
    # Exact auxiliary paths from step155's authenticated saved-packet inventory.
    protocol = json.loads((ROOT/'results/lag_shape_redteam_20261029/PROTOCOL.json').read_text())
    sources = [('O','/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon12_20261029/generated/confirm_packets.jsonl'),
       ('Hb','/Users/vycdev/code/NoitaEyePuzzle-lane9/results/static_bias_redteam_completion_20261029/generated/confirm_packets.jsonl'),
       ('TC','/Users/vycdev/code/NoitaEyePuzzle-lane13/results/two_class_sequenced_redteam_20261029/generated/confirm_packets.jsonl'),
       ('UR','/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon10_20261029/generated/confirm_packets.jsonl')]
    for source,path in sources:
        expected = next(x for x in protocol['inputs'] if x['path'] == path)
        data,pin = authenticated(path,expected); pins.append(pin)
        for line in data.splitlines():
            q = json.loads(line)
            name = q['id'] if source == 'O' and q['id'] in ('O3','O1') else source if source == 'Hb' and q['w']==1.6 or source == 'TC' and q['level']==3 or source == 'UR' and q['id']=='UR' else None
            if name is None: continue
            r = scalars(q['S']); r.update(cohort='aux155|'+name,trial=q['trial'],language=q.get('language'),step=None)
            r['vector'] = vector(r); rows.append(r)
    with (GEN/'vectors.jsonl').open('w') as f:
        for r in rows: f.write(json.dumps(clean(r),separators=(',',':'))+'\n')
    groups = collections.Counter(r['cohort'] for r in rows)
    save('INPUTS.json',dict(pins=pins,cohorts=groups,canonical_rows=3200,total_rows=len(rows),
         note='Synthetic saved rows only. Auxiliary O3/O1/UR/Hb/TC are not among step172 nineteen. No Eye values evaluated.'))
    clock('stage2 saved preparation checkpoint')


def groups():
    out = collections.defaultdict(list)
    for line in (GEN/'vectors.jsonl').open():
        r = json.loads(line); vals = r['vector']
        r['vector'] = [math.inf if x == '+Infinity' else x for x in vals]
        out[r['cohort']].append(r)
    return out


def matrix(rows):
    good = [r for r in rows if all(v is not None for v in r['vector'])]
    return np.array([r['vector'] for r in good],dtype=float),good


def pilot():
    clock('stage2 before power pilot; no Eye evaluation')
    g=groups(); mats={k:matrix(g[k])[0] for k in (TB3,O3,Q4)}
    loo={k:D.leave_one_out(x)['mahalanobis'] for k,x in mats.items()}
    rng=np.random.default_rng(200); selected={k:rng.permutation(len(x))[:64] for k,x in mats.items()}
    results=[]
    for other in (O3,Q4):
        arms=[]
        for query,ref in ((TB3,other),(other,TB3)):
            x=mats[query]; ix=selected[query]
            ds=D.evaluate(mats[ref],x[ix])['mahalanobis']
            cross=D.pvalues(ds,loo[ref]); own=D.pvalues(loo[query][ix],loo[query])
            passes=bool(np.median(cross)<=.05 and np.mean(cross<=.05)>=.5 and np.mean(own<=.05)<=.15)
            arms.append(dict(query=query,reference=ref,n_reference=len(mats[ref]),
                n_query=len(ix),median_cross_p=float(np.median(cross)),cross_reject=int(sum(cross<=.05)),
                own_reject=int(sum(own<=.05)),pass_=passes,pvalues=cross.tolist(),query_indices=ix.tolist()))
        results.append(dict(contrast=other,pass_=any(a['pass_'] for a in arms),orientations=arms))
    x=mats[TB3]; u,_=D.ranks(x,x); v,w=np.linalg.eigh(D.covariance(u)); direction=w[:,0]
    if direction[np.flatnonzero(np.abs(direction)>1e-12)[0]]<0:direction=-direction
    shifted=np.clip(u[selected[TB3]]+6*math.sqrt(v[0])*direction,u.min(axis=0),u.max(axis=0))
    planted=np.empty_like(shifted)
    # Quantile probabilities corresponding to reference midranks. Nearest observed
    # values preserve infinities without interpolation through infinite endpoints.
    for j in range(x.shape[1]):
        order=np.argsort(x[:,j],kind='stable'); xp=u[order,j]; values=x[order,j]
        for k,t in enumerate(shifted[:,j]):planted[k,j]=values[np.argmin(np.abs(xp-t))]
    ds=D.evaluate(x,planted)['mahalanobis']; ps=D.pvalues(ds,loo[TB3])
    plant=dict(n=len(ps),shift_sd=6,smallest_eigenvalue=float(v[0]),direction=direction,
               median_p=float(np.median(ps)),reject=int(sum(ps<=.05)),pass_=bool(np.mean(ps<=.05)>=.5),pvalues=ps)
    passed=all(a['pass_'] for a in results) and plant['pass_']
    save('PILOT.json',dict(status='PASS' if passed else 'STOP_TOO_WEAK',family_contrasts=results,planted_joint_shift=plant,
          seed=200,pilot_queries_reused_in_main=True,Eye_evaluated=False))
    np.savez(GEN/'pilot_arrays.npz',**{str(j):x for j,x in enumerate(mats.values())},planted=planted)
    clock('stage2 power pilot checkpoint '+('PASS' if passed else 'STOP_TOO_WEAK'))
    summary=[dict(contrast=a['contrast'],pass_=a['pass_'],orientations=[
        {k:v for k,v in b.items() if k not in ('pvalues','query_indices')}
        for b in a['orientations']]) for a in results]
    print(json.dumps(clean(dict(passed=passed,contrasts=summary,
        plant={k:v for k,v in plant.items() if k not in ('pvalues','direction')}))),flush=True)


if __name__=='__main__':
    {'prepare':prepare,'pilot':pilot}[sys.argv[1]]()
