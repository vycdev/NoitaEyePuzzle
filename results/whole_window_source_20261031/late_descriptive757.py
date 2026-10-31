import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common757 import *
import numpy as np
from scipy.stats import rankdata,spearmanr

def canonical_windows(classes):
 m=mapstats(classes);return [dict(i=NAMES.index(k.split('>')[0]),j=NAMES.index(k.split('>')[1]),**h) for k,spans in m['pair_offsets'].items() if k.split('>')[0]!=k.split('>')[1] for h in spans if h['length']>=24]

def map_recount():
 e=load(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json');classes=[tuple(sorted((x['body'],x['position']) for x in c)) for c in e['passage_only']['classes']];windows=canonical_windows(classes);site=load(ROOT/'results/eye_return_ties_20261030/SITES.json')['baseline_implied_windows'];keys=lambda H:sorted((h['i'],h['j'],h['start'],h['other_start'],h['length']) for h in H);assert keys(windows)==keys(site)
 eye=mapstats(classes,windows);rows=[]
 for p in stream(G/'redetected751.jsonl'):
  c=components_bfs(p['H']);m=mapstats(c,canonical_windows(c));rows.append(dict(trial=p['trial'],language=p['language'],**{f:m[f] for f in ['rigid_run_count','longest_run','passages_small_offset','passage_small_offset_share','within_subtree_share','bodies_no_class']}))
 fields=['rigid_run_count','longest_run','passages_small_offset','passage_small_offset_share','within_subtree_share','bodies_no_class'];table={}
 for lang in ('all','en','fi'):
  table[lang]={};v=[r for r in rows if lang=='all' or r['language']==lang]
  for f in fields:
   a=[r[f] for r in v];z=C.qs(a);table[lang][f]=dict(**z,Eye=eye[f],inside=z['q025']<=eye[f]<=z['q975'],mid_percentile=(sum(x<eye[f] for x in a)+.5*sum(x==eye[f] for x in a))/len(a))
 outside=[f for f,z in table['all'].items() if not z['inside']];save('MAP_ORDINARY_FINAL.json',dict(status='LATE_DESCRIPTIVE',label='MAP_ORDINARY' if not outside else 'OUTSIDE:'+','.join(outside),comparison=table,Eye=eye,implied_crossbody_windows=windows,baseline_implied_windows_match_SITES_receipt=True,correction='Initial report-only offset/subtree counters compared the Eye closure-implied windows (including two within-body copies) against raw detector windows. Final table applies maximal closure-implied CROSS-BODY windows>=24 to both Eye and all256 saved K0 packets. Rigid run count,longest,RJM unchanged. Original table preserved and no law, kill, rank, label or key was selected by either table.',Eye_original_detector_passages=18,Eye_canonical_implied_crossbody_windows=len(windows)))


def reliability():
 path=ROOT/'results/key_selected_return_20261031/generated/rectangle_rows.jsonl'
 if not path.exists():
  path=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/key_selected_return_20261031/generated/rectangle_rows.jsonl')
 if not path.exists():
  save('J_RANK_RELIABILITY.json',dict(status='LATE_DESCRIPTIVE',ceiling=None,reason='754 crossed rectangle bulk missing in both exact allowed paths;751 singleton keys cannot identify it.'));return
 rr=list(stream(path));result={};rng=np.random.default_rng(757091000)
 for lang in ('en','fi'):
  by={(r['source_index'],r['key_index']):r['J'] for r in rr if r['language']==lang};a=np.array([[by[i,j] for j in range(64)] for i in range(8)],float);ranks=rankdata(a.ravel()).reshape(a.shape);total=float(np.var(ranks));signal=float(np.var(ranks.mean(1)));covs=[];splits=[]
  for rep in range(256):
   order=rng.permutation(64);x=ranks[:,order[:32]].mean(1);y=ranks[:,order[32:]].mean(1);cov=float(np.mean((x-x.mean())*(y-y.mean())));covs.append(cov);splits.append(dict(keys_first=order[:32].tolist(),rank_covariance=cov,half_mean_Spearman=float(spearmanr(x,y).statistic)))
  signed=float(np.mean(covs));result[lang]=dict(sources=8,keys=64,global_rank_J_total_variance=total,raw_source_rank_variance=signal,exact_finite_panel_correlation_ceiling=math.sqrt(signal/total),signed_disjoint_half_source_rank_covariance=signed,split_half_ceiling_plugin=math.sqrt(max(0,signed)/total),split_half_covariance_central95=np.quantile(covs,[.025,.975]).tolist(),splits=splits)
 save('J_RANK_RELIABILITY.json',dict(status='LATE_DESCRIPTIVE',input=dict(path=str(path),sha256=sha(path)),result=result,meaning='The raw ceiling is exact Cauchy-Schwarz for correlation between rank(J) and any deterministic source statistic on this exposed empirical754 8-source x64-key panel. Split-half covariance removes independent key noise under exchangeability; its square-root ratio is a plug-in proxy, not a confidence bound. This is not a transferred751 Spearman population ceiling;751 itself has one key/source. All three deterministic plaintext covariates have reliability1 given text.',not_a_gate=True))

def distinct(S):
 hits=[set() for _ in BINS];opp=[set() for _ in BINS]
 def node(i,t):return min(j for j in range(9) if j==i or t<fork(i,j))
 for i,j in itertools.combinations(range(9),2):
  f=fork(i,j)
  for g in range(1,65):
   t=f+g
   if t>=min(L[i],L[j]):continue
   k=next(k for k,(a,b) in enumerate(BINS) if a<g<=b);pair=tuple(sorted((node(i,t),node(j,t))));key=(t,*pair);opp[k].add(key)
   if S[i][t]==S[j][t]:hits[k].add(key)
 return dict(hits=list(map(len,hits)),opportunities=list(map(len,opp)),rates=[len(a)/len(b) if b else None for a,b in zip(hits,opp)])

distinct_slow=distinct
_DISTINCT_PLAN=[]
_DISTINCT_OPP=[set() for _ in BINS]
_PUBLIC_NODES=[[min(j for j in range(9) if j==i or t<fork(i,j)) for t in range(max(L))] for i in range(9)]
for _i,_j in itertools.combinations(range(9),2):
 for _g in range(1,65):
  _t=fork(_i,_j)+_g
  if _t>=min(L[_i],L[_j]):continue
  _k=next(k for k,(a,b) in enumerate(BINS) if a<_g<=b);_key=(_t,*sorted((_PUBLIC_NODES[_i][_t],_PUBLIC_NODES[_j][_t])));_DISTINCT_PLAN.append((_i,_j,_t,_k,_key));_DISTINCT_OPP[_k].add(_key)
_DISTINCT_OPP_COUNTS=list(map(len,_DISTINCT_OPP))
def distinct(S):
 hits=[set() for _ in BINS]
 for i,j,t,k,key in _DISTINCT_PLAN:
  if S[i][t]==S[j][t]:hits[k].add(key)
 counts=list(map(len,hits));return dict(hits=counts,opportunities=_DISTINCT_OPP_COUNTS[:],rates=[a/b if b else None for a,b in zip(counts,_DISTINCT_OPP_COUNTS)])

def extras():
 for stage in ('frontier','pilot','main'):
  path=G/stage/'packets.jsonl'
  if not path.exists():continue
  by=collections.defaultdict(list)
  for p in stream(path):by[p['id']].append(dict(language=p['language'],**distinct(p['S'])))
  table={}
  for a,v in by.items():
   for lang in ('all','en','fi'):
    w=[x for x in v if lang=='all' or x['language']==lang]
    if w:table[a+'/'+lang]=dict(n=len(w),hit_bins=[C.qs([x['hits'][k] for x in w]) for k in range(5)],opportunity_bins=[C.qs([x['opportunities'][k] for x in w]) for k in range(5)],rates=[C.qs([x['rates'][k] for x in w]) for k in range(5)])
  save(stage.upper()+'_DISTINCT_EVENTS.json',dict(status='LATE_DESCRIPTIVE',definition='At absoluteclock c, leaves sharing a public-tree prefix beyondc are one node. Each tied node pair at c counted once; same deduplication applied to opportunity positions.',table=table))
  rows=list(stream(G/stage/'rows.jsonl'));arms=set(r['id'] for r in rows);contrasts={}
  for a in sorted(arms):
   if a.endswith('__K0') and not a.startswith('BASELINE__'):
    b=a.removesuffix('K0')+'IRREG_R6_3'
    if b in arms:contrasts[a.split('__')[0]]=dict(K0_above_IRREG=C.paired([r for r in rows if r['id']==a],[r for r in rows if r['id']==b],'CM'),IRREG_above_K0=C.paired([r for r in rows if r['id']==b],[r for r in rows if r['id']==a],'CM'))
  save(stage.upper()+'_PAIRED_MACHINE_CONTRAST.json',dict(status='LATE_DESCRIPTIVE',contrasts=contrasts,map_text_752_reference_counts=dict(K0=1,R_6_3=31,IRREG_R6_3=22),reference_n=2048))

def cohort_extras():
 from reduce757 import describe
 out={}
 for stage in ('frontier','pilot','main'):
  path=G/stage/'rows.jsonl'
  if not path.exists():continue
  rows=list(stream(path));arms=list(dict.fromkeys(r['id'] for r in rows));groups={};cross={}
  for a in arms:
   for lang in ('all','en','fi'):
    v=[r for r in rows if r['id']==a and (lang=='all' or r['language']==lang)];n=len(v)
    if not n:continue
    sizes=sorted(set(s for r in v for s in r['component_sizes']));cm=[r for r in v if r['CM']];nc=len(cm);event=lambda k,n:dict(count=k,n=n,exact95=C.cp(k,n))
    groups[a+'/'+lang]=dict(class_histogram_by_independent_block={str(s):dict(total_classes=sum(r['component_sizes'].count(s) for r in v),count_per_block=describe([r['component_sizes'].count(s) for r in v]),blocks_any=event(sum(s in r['component_sizes'] for r in v),n)) for s in sizes},runs13_blocks=event(sum(r['runs13']>0 for r in v),n),within_CM_overshoot={f:event(sum(r[f]>t for r in cm),nc) for f,t in [('R',363),('J',111),('M',252)]},within_CM_any_overshoot=event(sum(r['R']>363 or r['J']>111 or r['M']>252 for r in cm),nc))
  for a in arms:
   if a.startswith('BASELINE__') or a.endswith('_NULL'):continue
   baseline='BASELINE__'+a.split('__')[1];bb={r['trial']:r for r in rows if r['id']==baseline};cross[a]={}
   for label,arm in [('original',a),('own_null',a+'_NULL')]:
    aa={r['trial']:r for r in rows if r['id']==arm};cells={}
    for x,y in itertools.product((False,True),repeat=2):
     ts=sorted(t for t in aa.keys()&bb.keys() if (45<=bb[t]['S2']<=95)==x and (45<=aa[t]['S2']<=95)==y);cells[str(int(x))+str(int(y))]=dict(n=len(ts),CM_discordance_cell_above_baseline=C.paired([aa[t] for t in ts],[bb[t] for t in ts],'CM'))
    cross[a][label]=cells
  out[stage]=dict(block_level_class_intervals=groups,common_block_S2_band_2x2=cross)
 save('COHORT_EXTRAS.json',dict(status='LATE_DESCRIPTIVE',meaning='Class totals are not independent trials; exact intervals concern independent blocks with a class, with median intervals for class counts per block. Conditional overshoot intervals use only CM blocks and are undefined when none.2x2 axes are baseline-in-band and cell-in-band, separately original and own null.',stages=out))

if __name__=='__main__':
 clock('late_descriptive_before',delivery=True);map_recount();reliability();extras();cohort_extras();clock('late_descriptive_checkpoint',delivery=True)
