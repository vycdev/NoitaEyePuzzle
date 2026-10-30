"""Frozen full-card instrument, selection and finalizer; groups are units."""
from common599 import *
import collections,csv,itertools,math,statistics,sys
sys.path.insert(0,str(OLD))
import study548 as S
from second599 import verify
SIX_FLOORS=S.FLOORS
FLOORS={f:v for f,v in SIX_FLOORS.items() if f!='max_offsets'}
BINS=('1_4','5_8','9_16','17_32','33_64')
EYE=(4/144,11/144,17/288,34/576,17/1152)
CELLS=['SND_0','WEAVE_2','BRIDGE_2','LIFT_2']
REFS=['K0','LF4_TC6','QT_TC6_3']
NG='QT_TC6_3_NG'
ROW_ORDER=json.loads((D/'PROTOCOL.json').read_text())['row_order']
def shape(r):return sum((r['occupancy_'+s]-e)**2/e for s,e in zip(BINS,EYE))
def corner(r):return r['joint'] and 45<=r['S2']<=95 and r['occupancy_1_4']<=6/144 and r['occupancy_5_8']>=8/144
def validate(r):
    assert r['S2']==sum(r['lag_counts'][:32])
    assert r['E8']==(sum(r['lag_counts'][:8])/r['S2'] if r['S2'] else None)
    assert r['joint']==all(r['hits'].values()) and r['group_corner']==corner(r)
    for f,t in FLOORS.items():assert r['hits'][f]==(r[f]>=t and not(f=='closures' and r['closure_status']=='UNKNOWN') and not(f=='triangle_agreements' and r['triangle_failures']))
    assert r['six_joint']==(r['joint'] and r['max_offsets']>=4)
    for name,(a,b) in zip(BINS,S.C.EDGES):assert r['occupancy_'+name]==sum(r['lag_counts'][a:b])/sum(r['opportunities'][a:b])
def classes(q):
    F=set(q['output_class_F']);assert len(F)==41
    masks=[set(range(n)) for n in S.C.OPEN];bc=[v.copy() for v in masks]
    for h in q['H']:
        bc[h['i']].update(range(h['start'],h['end']));bc[h['j']].update(range(h['other_start'],h['other_end']))
    out={}
    for name,mask in [('all',[set() for _ in range(9)]),('b',masks),('bc',bc)]:
        vals=[x for i,seq in enumerate(q['S']) for t,x in enumerate(seq) if t not in mask[i]];n=len(vals);nf=sum(x in F for x in vals);p=41/83
        out['class_n_'+name]=n;out['class_F_fraction_'+name]=nf/n if n else None
        out['class_chisq_'+name]=(nf-n*p)**2/(n*p)+((n-nf)-n*(1-p))**2/(n*(1-p)) if n else None
    return out

def score(q):
    r=S.score(q);r['six_joint']=r['joint'];r['six_hits']=r['hits'].copy();r['hits']={f:r['six_hits'][f] for f in FLOORS};r['joint']=all(r['hits'].values());r['group_corner']=corner(r)
    r['shape_distance']=shape(r);r.update(classes(q))
    r['guards']=q['guards'];r['selected_guards']=q['selected_guards'];r['guard_rate']=q['guards']/1027 if not q['control'] else None
    r['selected_guard_rate']=q['selected_guards']/1027 if not q['control'] else None
    r['rise_ratio']=r['occupancy_5_8']/r['occupancy_1_4'] if r['occupancy_1_4'] else None
    r['late_9_64']=sum(r['lag_counts'][8:])/sum(r['opportunities'][8:]);validate(r)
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
def aggregate(rs,n,language=None):
    groups=collections.defaultdict(list)
    for r in rs:validate(r);assert abs(shape(r)-r['shape_distance'])<1e-12;groups[r['id']].append(r)
    out={}
    for name,vs in groups.items():
        assert len(vs)==n and len({v['trial'] for v in vs})==n
        assert collections.Counter(v['language'] for v in vs)==(dict(en=n//2,fi=n//2) if language is None else {language:n})
        j=sum(v['joint'] for v in vs);c=sum(v['group_corner'] for v in vs)
        hits={f:sum(v['hits'][f] for v in vs) for f in FLOORS}
        z=dict(n=n,joint_count=j,joint_rate=j/n,corner_count=c,corner_rate=c/n,corner_exact95=interval(c,n),doubles=sum(v['doubles'] for v in vs),floor_hits=hits,binding_floors=[f for f in FLOORS if hits[f]==min(hits.values())],floor_medians={f:S.median([v[f] for v in vs]) for f in FLOORS},closure_UNKNOWN=sum(v['closure_status']=='UNKNOWN' for v in vs),run13_count=sum(v['run13'] for v in vs),E1W1_run13_count=sum(v['E1W1_run13'] for v in vs),E1W1_distinct_masks=len({v['E1W1_mask'] for v in vs}),undefined_E8=sum(v['E8'] is None for v in vs),undefined_rise=sum(v['rise_ratio'] is None for v in vs),guards=sum(v['guards'] for v in vs),selected_guards=sum(v['selected_guards'] for v in vs),languages={lang:dict(n=sum(v['language']==lang for v in vs),joints=sum(v['joint'] for v in vs if v['language']==lang),corners=sum(v['group_corner'] for v in vs if v['language']==lang)) for lang in ('en','fi')},books=dict(collections.Counter(str(v['book']['id']) if isinstance(v['book'],dict) else str(v['book']) for v in vs)))
        z['six_joint_count']=sum(v['six_joint'] for v in vs);z['six_joint_rate']=z['six_joint_count']/n;z['offset_distribution']=dict(collections.Counter(str(v['max_offsets']) for v in vs))
        for f in ('flatness','b','bc','T_b','T_bc','S2','E8','rise_ratio','shape_distance','late_9_64','guard_rate','selected_guard_rate',*[f'occupancy_{s}' for s in BINS],*[f'class_{stat}_{mask}' for stat in ('F_fraction','chisq') for mask in ('all','b','bc')]):z[f]=S.median([v[f] for v in vs])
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
    kills={c:kill(z[c],z['K0']) for c in CELLS};ranking=sorted([c for c in CELLS if not kills[c]],key=lambda c:(rank_distance(z[c]),c));keep=ranking[:3]
    snd=[c for c in ranking if c.startswith('SND_')]
    if snd and snd[0] not in keep:keep=keep[:2]+[snd[0]]
    return dict(kills={c:k for c,k in kills.items() if k},ranking=[dict(cell=c,distance=rank_distance(z[c])) for c in ranking],kept=keep,status='SELECTED' if keep else 'ALL_KILLED')
def classify(o,n,k,paired):
    q=kill(o,k)
    if q:return q
    if n['corner_rate']>=o['corner_rate']:return 'NULL_REACHES'
    joint=o['joint_rate']>=k['joint_rate']-.05
    corner=o['corner_rate']>k['corner_rate'] and paired['corner_vs_K0']['one_sided_p']<=.05
    shape=o['shape_distance']<k['shape_distance'] and paired['shape_vs_K0']['one_sided_p']<=.01
    if o['corner_count']>=7*o['n']/64 and corner and paired['corner_vs_null']['one_sided_p']<=.05 and joint:return 'CANDIDATE'
    if joint and (corner or shape):return 'PARTIAL'
    if shape and not joint:return 'FLOOR_TRADEOFF'
    return 'NONE'
def weights(verdict,c):
    host='Letter-dependent' if c and c.endswith('_0') else 'Context'
    other='Context' if host=='Letter-dependent' else 'Letter-dependent'
    return {'CANDIDATE':{host:3,'Heavy':-2,other:-1},'PARTIAL':{host:1,'Heavy':-1},'NONE':{'Heavy':1,'Unknown':-1}}.get(verdict,{})
def finish(rs,z,cells):
    by={(r['id'],r['trial']):r for r in rs};ts=sorted(r['trial'] for r in rs if r['id']=='K0');out={}
    for c in cells:
        vals=lambda name,f:[by[name,t][f] for t in ts]
        tests=dict(corner_vs_K0=exact_binary(vals(c,'group_corner'),vals('K0','group_corner')),corner_vs_null=exact_binary(vals(c,'group_corner'),vals(c+'_NULL','group_corner')),shape_vs_K0=exact_sign(vals(c,'shape_distance'),vals('K0','shape_distance')))
        out[c]=dict(verdict=classify(z[c],z[c+'_NULL'],z['K0'],tests),tests=tests,passage_loss_vs_K0=paired_estimate([by['K0',t]['passages']-by[c,t]['passages'] for t in ts],611700001+cells.index(c)))
    alive=[c for c in cells if not kill(z[c],z['K0'])]
    best=sorted(alive,key=lambda c:(-z[c]['corner_count'],-z[c]['joint_count'],z[c]['shape_distance'],c))[0] if alive else None
    overall=out[best]['verdict'] if best else ('DOUBLES_KILL' if cells and all(out[c]['verdict']=='DOUBLES_KILL' for c in cells) else 'FLOOR_KILL')
    return dict(verdict=overall,best_cell=best,cells=out,weights=weights(overall,best))
def table(z):
    out=['|Cell|Five floor hits P/X/C/NC/T|Joints|Corners|S2|E8|Occ1–4 /5–8 /9–16|Shape|','|---|---|---:|---:|---:|---:|---|---:|']
    assert not(set(z)-set(ROW_ORDER))
    for c in ROW_ORDER:
      if c not in z:continue
      v=z[c];out.append(f"|{c}|{'/'.join(str(v['floor_hits'][f]) for f in FLOORS)}|{v['joint_count']}/{v['n']}|{v['corner_count']}/{v['n']}|{S.fmt(v['S2'])}|{S.fmt(v['E8'])}|{' / '.join(S.fmt(v['occupancy_'+s]) for s in BINS[:3])}|{S.fmt(v['shape_distance'])}|")
    return '\n'.join(out)+'\n'

def guard_branch(gap,effect,ci):
    if gap<=0:return 'GUARD_QUESTION_VOID'
    if ci[0]>0 and effect>=gap/2:return 'GUARD_MAIN_CAUSE'
    if ci[0]>0 and effect<gap/2:return 'GUARD_CONTRIBUTES'
    if ci[1]<gap/2:return 'GUARD_NOT_MAIN_CAUSE'
    return 'UNRESOLVED'
def guard_report(rs):
    by={(r['id'],r['trial']):r for r in rs};ts=sorted(r['trial'] for r in rs if r['id']=='K0')
    if not any(r['id']==NG for r in rs):return dict(verdict='GUARD_CONTRAST_NOT_MEASURABLE',weights={})
    out={}
    for j,field in enumerate(('triangle_hit','joint','triangle_agreements')):
        def val(c,t):return int(by[c,t]['hits']['triangle_agreements']) if field=='triangle_hit' else int(by[c,t][field])
        gap=statistics.mean(val('K0',t)-val('QT_TC6_3',t) for t in ts)
        effect=paired_estimate([val(NG,t)-val('QT_TC6_3',t) for t in ts],611810000+j)
        out[field]=dict(gap_K0_minus_QT=gap,effect_NG_minus_QT=effect,verdict=guard_branch(gap,effect['mean_difference'],effect['bootstrap95']))
    ng=[by[NG,t]['doubles'] for t in ts]
    return dict(verdict=out['triangle_hit']['verdict'],readings=out,doubles=dict(total=sum(ng),groups_with_doubles=sum(x>0 for x in ng),n=len(ng),mean=statistics.mean(ng),median=statistics.median(ng),range=[min(ng),max(ng)],per_group=ng),weights={},interpretation='Only NG isolates the guard. Structural arms change action, reader and delay together. Doubles do not enter the floor predicates directly; repeated labels may change isomorph quality, detected blocks, diversity and triangle support in either direction.')
def structural_contrasts(rs,cells):
    by={(r['id'],r['trial']):r for r in rs};ts=sorted(r['trial'] for r in rs if r['id']=='K0');out={}
    for i,c in enumerate(cells):
      out[c]={}
      for j,f in enumerate(('triangle_hit','triangle_agreements','joint','six_joint','S2','occupancy_1_4','occupancy_5_8')):
        def v(c,t):return int(by[c,t]['hits']['triangle_agreements']) if f=='triangle_hit' else float(by[c,t][f])
        out[c][f]=paired_estimate([v(c,t)-v('QT_TC6_3',t) for t in ts],611820000+100*i+j)
    return dict(contrasts=out,interpretation='Arms change action, reader and delay together; only QT_TC6_3_NG isolates the guard.')
