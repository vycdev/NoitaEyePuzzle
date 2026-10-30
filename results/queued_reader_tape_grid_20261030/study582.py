"""Frozen full-card instrument, selection and finalizer; groups are units."""
from common582 import *
import collections,csv,itertools,math,statistics,sys
sys.path.insert(0,str(OLD))
import study548 as S
from second582 import verify
FLOORS=S.FLOORS
BINS=('1_4','5_8','9_16','17_32','33_64')
EYE=(4/144,11/144,17/288,34/576,17/1152)
CELLS=[f'QT_{t}_{d}' for t in ('K0','TC6','TC4') for d in (2,3,4,5)]+[f'RAIL_{d}' for d in (2,3,4,5)]
REFS=['K0','LF4_TC6']
def shape(r):return sum((r['occupancy_'+s]-e)**2/e for s,e in zip(BINS,EYE))
def score(q):
    r=S.score(q);r['shape_distance']=shape(r)
    r['guards']=q['guards'];r['selected_guards']=q['selected_guards'];r['guard_rate']=q['guards']/1027 if not q['control'] else None
    r['selected_guard_rate']=q['selected_guards']/1027 if not q['control'] else None
    r['rise_ratio']=r['occupancy_5_8']/r['occupancy_1_4'] if r['occupancy_1_4'] else None
    r['late_9_64']=sum(r['lag_counts'][8:])/sum(r['opportunities'][8:])
    return r
def rows(path):return [json.loads(x) for x in pathlib.Path(path).read_text().splitlines() if x]
def exact_binary(a,b):
    win=sum(bool(x) and not y for x,y in zip(a,b));loss=sum(bool(y) and not x for x,y in zip(a,b));n=win+loss
    return dict(wins=win,losses=loss,ties=len(a)-n,one_sided_p=sum(math.comb(n,k) for k in range(win,n+1))/2**n)
def exact_sign(a,b):
    ds=[x-y for x,y in zip(a,b) if x!=y];wins=sum(x<0 for x in ds);n=len(ds)
    return dict(lower=wins,higher=n-wins,ties=len(a)-n,one_sided_p=sum(math.comb(n,k) for k in range(wins,n+1))/2**n,method='exact paired sign test; lower is the improvement')
def exact_flip(a,b):
    ds=[x-y for x,y in zip(a,b)];nz=[x for x in ds if x];assert len(nz)<=16
    obs=abs(sum(nz));hits=sum(abs(sum(x*s for x,s in zip(nz,sgn)))>=obs-1e-12 for sgn in itertools.product((-1,1),repeat=len(nz)))
    mean=statistics.mean(ds);var=statistics.variance(ds)
    return dict(differences=ds,mean_difference=mean,exact_two_sided_p=hits/2**len(nz),needed_groups_observed_effect=max(6,math.ceil((1.96+.84)**2*var/mean**2)) if mean else None,planning_scope='Plug-in normal 80% power estimate, not guaranteed power; at least6 nonzero pairs for a two-sided exact test.')
def paired_estimate(ds,seed):
    import numpy as np
    x=np.asarray(ds,dtype=float);rng=np.random.default_rng(seed);means=x[rng.integers(0,len(x),(10000,len(x)))].mean(axis=1)
    return dict(n=len(ds),mean_difference=float(x.mean()),bootstrap95=[float(z) for z in np.quantile(means,[.025,.975])],method='10000 paired whole-group percentile bootstrap resamples',seed=seed)
def interval(k,n):
    from scipy.stats import beta
    return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def aggregate(rs,n):
    groups=collections.defaultdict(list)
    for r in rs:S.validate(r);assert abs(shape(r)-r['shape_distance'])<1e-12;groups[r['id']].append(r)
    out={}
    for name,vs in groups.items():
        assert len(vs)==n and len({v['trial'] for v in vs})==n
        assert collections.Counter(v['language'] for v in vs)==dict(en=n//2,fi=n//2)
        j=sum(v['joint'] for v in vs);c=sum(v['group_corner'] for v in vs)
        hits={f:sum(v['hits'][f] for v in vs) for f in FLOORS}
        z=dict(n=n,joint_count=j,joint_rate=j/n,corner_count=c,corner_rate=c/n,corner_exact95=interval(c,n),doubles=sum(v['doubles'] for v in vs),floor_hits=hits,binding_floors=[f for f in FLOORS if hits[f]==min(hits.values())],floor_medians={f:S.median([v[f] for v in vs]) for f in FLOORS},closure_UNKNOWN=sum(v['closure_status']=='UNKNOWN' for v in vs),run13_count=sum(v['run13'] for v in vs),E1W1_run13_count=sum(v['E1W1_run13'] for v in vs),E1W1_distinct_masks=len({v['E1W1_mask'] for v in vs}),undefined_E8=sum(v['E8'] is None for v in vs),undefined_rise=sum(v['rise_ratio'] is None for v in vs),guards=sum(v['guards'] for v in vs),selected_guards=sum(v['selected_guards'] for v in vs),languages={lang:dict(n=n//2,joints=sum(v['joint'] for v in vs if v['language']==lang),corners=sum(v['group_corner'] for v in vs if v['language']==lang)) for lang in ('en','fi')},books=dict(collections.Counter(str(v['book']['id']) if isinstance(v['book'],dict) else str(v['book']) for v in vs)))
        for f in ('flatness','b','bc','T_b','T_bc','S2','E8','rise_ratio','shape_distance','late_9_64','guard_rate','selected_guard_rate',*[f'occupancy_{s}' for s in BINS]):z[f]=S.median([v[f] for v in vs])
        z['shape_distance_mean']=statistics.mean(v['shape_distance'] for v in vs)
        lag=[sum(v['lag_counts'][i] for v in vs) for i in range(64)];opp=[sum(v['opportunities'][i] for v in vs) for i in range(64)]
        z['pooled_occupancies']={s:sum(lag[a:b])/sum(opp[a:b]) for s,(a,b) in zip(BINS,S.C.EDGES)}
        first=[sum(v['first_counts'][i] for v in vs) for i in range(64)];risk=[sum(v['risk_counts'][i] for v in vs) for i in range(64)]
        early=sum(first[:4])/sum(risk[:4]) if sum(risk[:4]) else 0;late=sum(first[4:8])/sum(risk[4:8]) if sum(risk[4:8]) else 0
        z['first_event_H']=late/early if early else None;z['first_event_counts']=first;z['first_event_risks']=risk
        z['E1W1_mask_equal_counts']=[sum(v['E1W1_mask'][i]=='1' for v in vs) for i in range(98)]
        z['run13_rate']=z['run13_count']/n;z['E1W1_run13_rate']=z['E1W1_run13_count']/n
        p1=z['pooled_occupancies']['1_4'];z['pooled_rise_ratio']=z['pooled_occupancies']['5_8']/p1 if p1 else None
        out[name]=z
    return out
def rank_distance(z):
    return (max(45-z['S2'],0,z['S2']-95)/50+max(z['occupancy_1_4']-6/144,0)+max(8/144-z['occupancy_5_8'],0)+z['shape_distance'])
def kill(o,k):
    return 'DOUBLES_KILL' if o['doubles'] else 'FLOOR_KILL' if o['joint_count']==0 and k['joint_count']>=o['n']/4 else None
def select(z):
    kills={c:kill(z[c],z['K0']) for c in CELLS};surv=[c for c in CELLS if not kills[c]]
    ranking=sorted(surv,key=lambda c:(rank_distance(z[c]),c));keep=ranking[:3];real=[c for c in ranking if c.startswith('QT_')]
    if real and real[0] not in keep:keep=keep[:2]+[real[0]]
    return dict(kills={c:k for c,k in kills.items() if k},ranking=[dict(cell=c,distance=rank_distance(z[c])) for c in ranking],kept=keep,real_survives=bool(real),status='SELECTED' if real else 'NONE_REAL_TAPE',binding_by_cell={c:z[c]['binding_floors'] for c in CELLS})
def classify(o,n,k,paired):
    q=kill(o,k)
    if q:return q
    if n['corner_rate']>=o['corner_rate']:return 'NULL_REACHES'
    if o['corner_count']>=7 and o['corner_rate']>k['corner_rate'] and paired['corner_vs_K0']['one_sided_p']<=.05 and paired['corner_vs_null']['one_sided_p']<=.05 and o['joint_rate']>=k['joint_rate']-.05:return 'CANDIDATE'
    if o['joint_rate']>=k['joint_rate']-.05 and o['shape_distance']<k['shape_distance'] and paired['shape_vs_K0']['one_sided_p']<=.01:return 'PARTIAL'
    if o['corner_rate']>k['corner_rate']:return 'PARTIAL'
    return 'NONE'
def finish(rs,z,cells,none_real=False):
    by={(r['id'],r['trial']):r for r in rs};ts=sorted(r['trial'] for r in rs if r['id']=='K0');out={}
    for c in cells:
        vals=lambda name,f:[by[name,t][f] for t in ts]
        tests=dict(corner_vs_K0=exact_binary(vals(c,'group_corner'),vals('K0','group_corner')),corner_vs_null=exact_binary(vals(c,'group_corner'),vals(c+'_NULL','group_corner')),shape_vs_K0=exact_sign(vals(c,'shape_distance'),vals('K0','shape_distance')))
        out[c]=dict(verdict=classify(z[c],z[c+'_NULL'],z['K0'],tests),tests=tests,passage_loss_vs_K0=paired_estimate([by['K0',t]['passages']-by[c,t]['passages'] for t in ts],582700001+cells.index(c)))
    alive=[c for c in cells if not kill(z[c],z['K0'])]
    best=sorted(alive,key=lambda c:(-z[c]['corner_count'],-z[c]['joint_count'],z[c]['shape_distance'],c))[0] if alive else None
    overall='NONE_REAL_TAPE' if none_real else out[best]['verdict'] if best else ('DOUBLES_KILL' if all(out[c]['verdict']=='DOUBLES_KILL' for c in cells) else 'FLOOR_KILL')
    weights={'CANDIDATE':{'Context':3,'Heavy':-2,'Letter-dependent':-1},'PARTIAL':{'Context':1,'Heavy':-1},'NONE':{'Context':-1,'Letter-dependent':1},'NONE_REAL_TAPE':{'Context':-1,'Letter-dependent':1}}.get(overall,{})
    return dict(verdict=overall,best_cell=best,cells=out,weights=weights)
def table(z):
    out=['|Cell|Floor hits P/X/O/C/NC/T|Joints|Corners|S2|E8|Occ1–4 /5–8 /9–16|Shape|','|---|---|---:|---:|---:|---:|---|---:|']
    for c,v in z.items():out.append(f"|{c}|{'/'.join(str(v['floor_hits'][f]) for f in FLOORS)}|{v['joint_count']}/{v['n']}|{v['corner_count']}/{v['n']}|{S.fmt(v['S2'])}|{S.fmt(v['E8'])}|{' / '.join(S.fmt(v['occupancy_'+s]) for s in BINS[:3])}|{S.fmt(v['shape_distance'])}|")
    return '\n'.join(out)+'\n'
def stage(name,base,n,cells,freeze):
    left=clock(name+'_before');checkseal(freeze);start=time.monotonic();g=G/name;g.mkdir(exist_ok=False)
    ts=balanced(base,n);jobs=[dict(id=c,trial=t,stage=name) for t in ts for c in REFS+cells];save('generated/'+name+'/jobs.json',jobs)
    node('worker582.cjs',g/'jobs.json',g/'packets.jsonl',START.timestamp()+CAP-RESERVE,timeout=left)
    qs=rows(g/'packets.jsonl');by={(q['trial'],q['id']):q for q in qs};ss=[];chars=0
    for i,q in enumerate(qs):
        if q['control']:S.null_verify(q,by[q['trial'],q['parent_id']])
        else:chars+=verify(q)
        ss.append(score(q))
        if (i+1)%32==0:clock(name+'_scored_'+str(i+1))
    with (g/'scores.jsonl').open('w') as f:
        for r in ss:f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
    z=aggregate(ss,n);save(name.upper()+'_SUMMARY.json',z);(D/(name.upper()+'_TABLE.md')).write_text(table(z))
    fields=['id','trial','language','book',*FLOORS,'joint','group_corner','doubles','S2','E8',*[f'occupancy_{s}' for s in BINS],'shape_distance','late_9_64','rise_ratio','guard_rate','selected_guard_rate','flatness','b','bc','run13','E1W1_run13','E1W1_mask']
    with (D/(name.upper()+'_FEATURES.csv')).open('w') as f:
        w=csv.DictWriter(f,fields,extrasaction='ignore');w.writeheader();w.writerows(ss)
    save(name.upper()+'_CHECKPOINT.json',dict(status='COMPLETE',n=n,cells=cells,packet_rows=len(qs),roundtrip_characters=chars,elapsed_seconds=time.monotonic()-start,files=[pin(g/x) for x in ('jobs.json','packets.jsonl','scores.jsonl','packets.jsonl.IO.json')]))
    clock(name+'_checkpoint');return ss,z
def tape_effect(rs,name):
    by={(r['id'],r['trial']):r for r in rs};ts=sorted(r['trial'] for r in rs if r['id']=='K0');out={}
    for d in (2,3,4,5):
        for a,b in (('RAIL','TC4'),('TC4','TC6'),('TC6','K0')):
            left=f'RAIL_{d}' if a=='RAIL' else f'QT_{a}_{d}';right=f'QT_{b}_{d}'
            if not all((left,t) in by and (right,t) in by for t in ts):continue
            ds=[by[right,t]['late_9_64']-by[left,t]['late_9_64'] for t in ts]
            out[f'{left} -> {right}']=paired_estimate(ds,582800000+100*d+('RAIL','TC4','TC6').index(a))
    save(name.upper()+'_TAPE_EFFECT.json',dict(direction='negative means stronger tape lowers occupancy9–64',scope='RAIL differs in reader modulus, guard and action construction; TC4/TC6/K0 are nested prefixes with shared S/read/deck',contrasts=out))
    return out
def pilot():
    ss,z=stage('pilot',582100000,16,CELLS,'FREEZE.json');ts=balanced(582100000,16);by={(r['id'],r['trial']):r for r in ss}
    vals=lambda c,f:[by[c,t][f] for t in ts]
    tests=dict(noncommutation=exact_flip(vals('K0','noncommuting'),vals('K0_NULL','noncommuting')),planted_effect=exact_flip(vals('RAIL_4','occupancy_1_4'),vals('K0','occupancy_1_4')))
    selection=select(z);per_packet=json.loads((D/'PILOT_CHECKPOINT.json').read_text())['elapsed_seconds']/len(ss)
    forecast=per_packet*64*2*(2+len(selection['kept']))*1.5;left=clock('pilot_runtime_forecast')
    passed=all(t['exact_two_sided_p']<=.05 for t in tests.values()) and forecast<left
    gate=dict(status='PASS' if passed else 'UNPOWERED',tests=tests,runtime_forecast_seconds=forecast,remaining_research_seconds=left,runtime_safety_factor=1.5,selection=selection if passed else None,diagnostic_selection=selection)
    save('PILOT_GATE.json',gate);tape_effect(ss,'pilot')
    if passed:seal('MAIN_FREEZE.json')
    else:save('VERDICT.json',dict(verdict='UNPOWERED',weights={},main='NOT_RUN_RULE_STOP',needed_group_counts={k:v['needed_groups_observed_effect'] for k,v in tests.items()}))
    clock('stage3_checkpoint');print(json.dumps(gate,indent=2))
def main():
    gate=json.loads((D/'PILOT_GATE.json').read_text());assert gate['status']=='PASS';sel=gate['selection'];cells=sel['kept']
    ss,z=stage('main',582200000,64,cells,'MAIN_FREEZE.json');verdict=finish(ss,z,cells,not sel['real_survives']);save('VERDICT.json',verdict);tape_effect(ss,'main');clock('stage4_checkpoint');print(json.dumps(verdict,indent=2))
if __name__=='__main__':{'pilot':pilot,'main':main}[sys.argv[1]]()
