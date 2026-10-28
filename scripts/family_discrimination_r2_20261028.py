"""Frozen simulation-only training, independent checks and predictive ranks."""
import os
for _name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[_name] = '1'
import csv
import hashlib
import json
import math
from pathlib import Path
import sys
import time
from datetime import datetime, timezone
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/family_discrimination_r2_20261028'
GEN = OUT / 'generated'
START = datetime(2026, 10, 28, 17, 56, 35, tzinfo=timezone.utc).timestamp()
OPEN = [24, 24, 24, 5, 9, 5, 20, 20, 20]
MAPS = [(6, 67, 7, 70, 34), (7, 33, 8, 32, 33), (7, 67, 8, 65, 33), (1, 28, 2, 33, 28), (6, 67, 8, 68, 30)]
PREFIX = [24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]

def read(name):
    return json.loads((OUT / name).read_text())

def put(name, obj):
    with (OUT / name).open('x') as f:
        json.dump(obj, f, indent=2, allow_nan=False)
        f.write('\n')

def clock(stage):
    elapsed = time.time() - START
    assert elapsed < 14400, 'four-hour cap'
    row = dict(stage=stage, utc=datetime.now(timezone.utc).isoformat(), elapsed_awake_s=elapsed, remaining_s=14400-elapsed)
    with (OUT / 'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(row)+'\n')

def rotation(s):
    edges = [[] for _ in range(83)]
    maps, bad, den = [], 0, 0
    for g, (i, a, j, b, n) in enumerate(MAPS):
        pairs = list(zip(s[i][a:a+n], s[j][b:b+n]))
        direct, reverse = {}, {}
        for x, y in pairs:
            edges[x].append((y, g, 1)); edges[y].append((x, g, -1))
            direct.setdefault(x, set()).add(y); reverse.setdefault(y, set()).add(x)
        maps.append({x: next(iter(ys)) for x, ys in direct.items() if len(ys)==1 and len(reverse[next(iter(ys))])==1})
        for k, (x, y) in enumerate(pairs):
            for u, v in pairs[k+1:]:
                if x == u or y == v:
                    den += 1
                    bad += (x == u and y != v) or (y == v and x != u)
    potentials, components, cycles = {}, {}, []
    for root in range(83):
        if root in potentials or not edges[root]: continue
        potentials[root] = np.zeros(5, dtype=np.int64)
        components[root] = root
        queue = [root]
        for x in queue:
            for y, g, sign in edges[x]:
                v = potentials[x].copy(); v[g] += sign
                if y in potentials:
                    cycles.append((v-potentials[y]) % 83)
                else:
                    potentials[y] = v; components[y] = root; queue.append(y)
    matrix = np.array(cycles, dtype=np.int64).reshape(-1, 5)
    r, pivots = 0, []
    for c in range(5):
        indices = np.flatnonzero(matrix[r:, c] % 83)
        if not len(indices): continue
        p = r+int(indices[0]); matrix[[p,r]] = matrix[[r,p]]
        matrix[r] = matrix[r] * pow(int(matrix[r,c]), -1, 83) % 83
        for q in range(len(matrix)):
            if q != r: matrix[q] = (matrix[q]-matrix[q,c]*matrix[r]) % 83
        pivots.append(c); r += 1
    forced, pairden = 0, 0
    for x in potentials:
        for y in potentials:
            if y <= x or components[x] != components[y]: continue
            pairden += 1; v = (potentials[x]-potentials[y]) % 83
            for q, c in enumerate(pivots): v = (v-v[c]*matrix[q]) % 83
            forced += not np.any(v)
    fail, comparisons = 0, 0
    for g in range(5):
        for h in range(g+1,5):
            for x in range(83):
                if x in maps[g] and x in maps[h] and maps[h][x] in maps[g] and maps[g][x] in maps[h]:
                    comparisons += 1
                    fail += maps[g][maps[h][x]] != maps[h][maps[g][x]]
    return [forced/max(1,pairden), r/5, bad/max(1,den), fail/max(1,comparisons)]

def features(s, exclude=False):
    gaps, successive = [], []
    for j, row in enumerate(s):
        positions = {}
        for t in range(OPEN[j] if exclude else 0, len(row)):
            positions.setdefault(row[t], []).append(t)
        for pos in positions.values():
            g = np.diff(pos).tolist(); gaps.extend(g); successive.extend(zip(g, g[1:]))
    hist = np.bincount(gaps, minlength=136)
    f1 = (np.cumsum(hist)[1:136]/max(1,len(gaps))).tolist() + [len(gaps)/1027]
    delays, durations, missing, longest, spacings = [], [], [], [], []
    isolated, opportunities, pi = 0, 0, 0
    for i in range(9):
        for j in range(i+1,9):
            n = min(len(s[i]),len(s[j])); lo=max(PREFIX[pi]+1, max(OPEN[i],OPEN[j]) if exclude else 0); pi += 1
            same = [s[i][t]==s[j][t] for t in range(n)]
            equal = [t for t in range(lo,n) if same[t]]
            dur, run, best = 0, 0, 0
            if equal:
                first=equal[0]
                while first+dur<n and same[first+dur]: dur += 1
            for t in range(lo,n):
                run = run+1 if same[t] else 0; best=max(best,run)
            horizon=max(1,n-lo)
            delays.append((equal[0]-lo)/horizon if equal else 1)
            durations.append(dur/horizon); missing.append(not equal); longest.append(best/horizon)
            centers=[]
            for t in range(max(lo,1),n-1):
                opportunities += 1
                if same[t-1] and not same[t] and same[t+1]: centers.append(t)
            isolated += len(centers); spacings.extend(np.diff(centers).tolist())
    avg=lambda x: float(np.mean(x)) if len(x) else 0.
    if successive:
        x,y=np.array(successive).T; vx=float(np.sum((x-x.mean())**2));vy=float(np.sum((y-y.mean())**2))
        corr=float(np.sum((x-x.mean())*(y-y.mean()))/math.sqrt(vx*vy)) if vx*vy else 0.
    else: x,y=np.array([]),np.array([]);corr=0.
    f4=[corr,avg(np.abs(x-y)/135),avg(x==y),len(successive)/1027]
    sm=avg(spacings)
    f5=[isolated/max(1,opportunities),sm/135,float(np.std(spacings))/sm if sm else 0.,avg([v<=4 for v in spacings]),avg([v>=16 for v in spacings])]
    return [f1,[avg(delays),avg(durations),avg(missing),avg(longest)],rotation(s),f4,f5]

def upper(reference, values):
    reference = np.sort(reference)
    return (1+len(reference)-np.searchsorted(reference, values, side='left'))/(len(reference)+1)

class Metric:
    def __init__(self, rows, variant):
        self.raw=[np.array([r[variant][f] for r in rows[:2048]],dtype=np.float64) for f in range(5)]
        self.means=[x[:256].mean(axis=0) for x in self.raw]
        self.sds=[np.maximum(x[:256].std(axis=0),1/1027) for x in self.raw]
        self.d=self.distance([x for x in self.raw])
        self.ref=self.d[256:768]
        self.cal=self.d[768:1792]

    def distance(self, raw):
        out=[]
        for f,x in enumerate(raw):
            z=np.minimum(((np.asarray(x)-self.means[f])/self.sds[f])**2,100)
            out.append(.5*z[...,:135].mean(axis=-1)+.5*z[...,135] if f==0 else z.mean(axis=-1))
        return np.stack(out,axis=-1)

    def ranks(self,d):
        return np.stack([upper(self.ref[:,f],d[...,f]) for f in range(5)],axis=-1)

    def evaluate(self,d,keep=None):
        keep=list(range(5)) if keep is None else keep
        refp=self.ranks(d)
        nonconf=-np.log(np.min(refp[...,keep],axis=-1))
        calnon=-np.log(np.min(self.ranks(self.cal)[...,keep],axis=-1))
        return upper(calnon,nonconf)

    def feature_p(self,d):
        return np.stack([upper(self.cal[:,f],d[...,f]) for f in range(5)],axis=-1)

def load():
    p=read('PROTOCOL.json'); laws=p['laws']
    rows={law:json.loads((GEN/(law+'_features.json')).read_text()) for law in laws}
    metrics={v:{law:Metric(rows[law],v) for law in laws} for v in ('v','w')}
    return laws,rows,metrics

def audit(laws):
    maximum=0.; count=0
    for law in laws:
        checks=json.loads((GEN/(law+'_checks.json')).read_text())
        for packet in checks:
            for variant,exclude in [('v',False),('w',True)]:
                got=features(packet['S'],exclude)
                for a,b in zip(got,packet[variant]):
                    maximum=max(maximum,float(np.max(np.abs(np.array(a)-np.array(b)))))
                    count+=len(a)
            if 'n' in packet:
                for variant,exclude in [('v',False),('w',True)]:
                    got=features(packet['n'],exclude)
                    for a,b in zip(got,packet['null_'+variant]):
                        maximum=max(maximum,float(np.max(np.abs(np.array(a)-np.array(b)))))
                        count+=len(a)
                assert packet['v'][2]==packet['null_v'][2]
    assert maximum<1e-11,maximum
    put('INDEPENDENT_FEATURE_AUDIT.json',dict(packets=36,matched_nulls=18,variants=2,feature_cells=count,max_abs_error=maximum,method='Independent Python occurrence lists, literal equality runs, modular graph potentials/RREF; compare frozen JavaScript outputs on first2 main and2 power packets per law.'))

def power():
    clock('stage2 before independent audit and power checks')
    assert read('STAGE2_SEAL.json')['eye_reads']==0
    laws,rows,metrics=load();audit(laws)
    details=[]
    for law in laws:
        for i in range(2):
            packet=rows[law][2048+i]['v']; joint=[];per=[]
            for target in laws:
                m=metrics['v'][target]; d=m.distance([np.array(a) for a in packet])
                joint.append(float(m.evaluate(d)));per.append(m.feature_p(d).tolist())
            own=laws.index(law); joint_success=joint[own]>np.median([x for j,x in enumerate(joint) if j!=own])
            feature_success=[per[own][f]>np.median([x[f] for j,x in enumerate(per) if j!=own]) for f in range(5)]
            details.append(dict(law=law,case=i,language='EN' if i==0 else 'FI',joint_p=joint,feature_p=per,joint_success=bool(joint_success),feature_success=[bool(v) for v in feature_success]))
    totals=[sum(d['feature_success'][f] for d in details) for f in range(5)]
    successes=sum(d['joint_success'] for d in details)
    put('POWER.json',dict(utc=datetime.now(timezone.utc).isoformat(),tests=18,threshold=14,joint_successes=successes,joint_fraction=successes/18,joint_pass=successes>=14,features={f'F{f+1}':dict(successes=totals[f],fraction=totals[f]/18,pass75=totals[f]>=14) for f in range(5)},details=details,eye_reads=0,interpretation='Two plants per law is a small discrimination check, not a precision power estimate. Features retained regardless of power.'))
    audits={}
    for law in laws:
        m=metrics['v'][law];p=m.evaluate(m.d[1792:2048]);audits[law]=dict(n=256,reject05=int(sum(p<.05)),corrected_reject05=int(sum(9*p<.05)))
    put('SELF_AUDIT.json',audits)
    clock('stage2 independent/power checkpoint before Eye observation')
    print(json.dumps(dict(joint=successes,total=18,features=totals)))

def results():
    clock('stage3 before frozen rank application')
    laws,rows,metrics=load();obs=read('OBSERVED.json');old={r['family']:float(r['combined_p']) for r in csv.DictReader((ROOT/'results/family_discrimination_20261027/RANK_FAMILY_RANKING.csv').open())}
    output=[];null_summary={};robust={}
    for law in laws:
        m=metrics['v'][law];d=m.distance([np.array(a) for a in obs['v']]);p=float(m.evaluate(d));fp=m.feature_p(d)
        output.append(dict(law=law,round1_joint=old[law],round2_joint=p,round2_corrected=min(1,9*p),feature_p=fp.tolist(),feature_distance=d.tolist(),decision='disfavored in round2' if 9*p<.05 else 'leader'))
        nr=json.loads((GEN/(law+'_nulls.json')).read_text());nd=m.distance([np.array([r['v'][f] for r in nr]) for f in range(5)]);npv=m.evaluate(nd)
        null_summary[law]=dict(n=len(nr),raw_reject05=int(sum(npv<.05)),corrected_reject05=int(sum(9*npv<.05)),joint_p_quantiles=np.quantile(npv,[0,.25,.5,.75,1]).tolist(),feature_reject05=[int(x) for x in np.sum(m.feature_p(nd)<.05,axis=0)],F3_exactly_preserved=all(r['v'][2]==s['v'][2] for r,s in zip(nr,rows[law])))
        robust[law]={}
        for f in range(5):
            pv=float(m.evaluate(d,[g for g in range(5) if g!=f]));robust[law]['without_F'+str(f+1)]=dict(raw=pv,corrected=min(1,9*pv))
        w=metrics['w'][law];wd=w.distance([np.array(a) for a in obs['w']]);wp=float(w.evaluate(wd));robust[law]['opening_excluded']=dict(raw=wp,corrected=min(1,9*wp),feature_p=w.feature_p(wd).tolist())
    output.sort(key=lambda x:(-x['round2_joint'],np.mean(x['feature_distance'])))
    control=next(x for x in output if x['law']=='generic_swap1_50');control_pass=control['decision']=='disfavored in round2' or control['round2_joint']==min(x['round2_joint'] for x in output)
    put('RESULTS.json',dict(utc=datetime.now(timezone.utc).isoformat(),rows=output,leaders=[r['law'] for r in output if r['decision']=='leader'],control_behaved=control_pass,power_pass=read('POWER.json')['joint_pass'],scope='Frozen conditional predictive diagnostics on exposed target data; failed controls limit interpretation. No key fit, plaintext, cipher SIGNAL or recovery credit.'))
    put('NULLS.json',null_summary);put('ROBUSTNESS.json',robust)
    with (OUT/'RANKING.csv').open('x') as f:
        writer=csv.writer(f);writer.writerow(['law','round1_joint','round2_joint','round2_corrected','F1_p','F2_p','F3_p','F4_p','F5_p','decision'])
        for r in output:writer.writerow([r['law'],r['round1_joint'],r['round2_joint'],r['round2_corrected'],*r['feature_p'],r['decision']])
    clock('stage3 and stage4 ranks/robustness checkpoint')
    print(json.dumps(dict(rows=output,control_behaved=control_pass)))

if __name__=='__main__':
    {'power':power,'results':results}[sys.argv[1]]()
