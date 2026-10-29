from common import *
from physical import verify
from collections import Counter
import random,re

def runs(S):
 lengths=[]
 for i in range(9):
  for j in range(i):
   n=min(len(S[i]),len(S[j]));d=next((t for t in range(n) if S[i][t]!=S[j][t]),n)
   if not 0<d<n:continue
   word=''.join('1' if S[i][t]==S[j][t] else '0' for t in range(d+1,min(n,d+65)))
   lengths += [len(m.group()) for m in re.finditer('1+',word)]
 return dict(run_histogram=dict(sorted(Counter(lengths).items())),run13=any(n>=13 for n in lengths),Lmax=max(lengths,default=0))
def score(q):
 v=C.packet_score(q,q['H']);v.update({k:q[k] for k in ['id','trial','stage','control','language','book']});v.update(runs(q['S']))
 for name,x in zip(C.MARGINAL_NAMES,v.pop('marginals')):v[name]=x
 v['mask']=([q['S'][0][t]==q['S'][1][t] for t in range(49)]==[True]*24+[False]*4+[True]*4+[False]*4+[True]*13)
 if not q['control']:v['delta_trace']=q['delta_trace'];v['four_unequal_support']=q['four_unequal_support']
 return v
def cell(a):
 n=len(a);items={k:dist([s[k] for s in a],v) for k,v in C.SCALARS.items()}
 items.update({k:dist([s[k] for s in a],v) for k,v in zip(C.MARGINAL_NAMES,C.PUBLISHED)})
 hist=Counter()
 for s in a:hist.update(s['run_histogram'])
 supports={}
 if 'delta_trace' in a[0]:
  for index in range(len(a[0]['delta_trace'])):
   t=a[0]['delta_trace'][index]['after_inputs'];d=[s['delta_trace'][index] for s in a]
   supports[t]=dict(support=dist([z['support'] for z in d]),histogram=dict(sorted(Counter(z['support'] for z in d).items())),history_aligned=sum(z['history_aligned'] for z in d),last_aligned=sum(z['last_aligned'] for z in d),input_disagreements=dist([z['input_disagreements'] for z in d]))
 four=[x for s in a for x in s.get('four_unequal_support',[])]
 return dict(n=n,six_floors={k:sum(s['hits'][k] for s in a) for k in C.FLOORS},floor_required=math.ceil(.1*n),doubles=sum(s['doubles'] for s in a),coverage_items=items,coverage_count=sum(z['inside'] for z in items.values()),E8=dist([s['E8'] for s in a],.227),S2=dist([s['S2'] for s in a],66),b=items['b'],C6=dist([s['C6'] for s in a],32.50913242009129),run_histogram=dict(sorted(hist.items())),run13=ci(sum(s['run13'] for s in a),n),mask=ci(sum(s['mask'] for s in a),n),onset_corner=ci(sum(s['onset'] for s in a),n),triple=ci(sum(s['triple'] for s in a),n),delta_support=supports,four_unequal_support=dist(four) if four else None,four_unequal_small_count=sum(s<=17 for s in four),per_language={l:dict(n=sum(s['language']==l for s in a),coverage_count=sum(dist([s[k] for s in a if s['language']==l],z['eye'])['inside'] for k,z in items.items())) for l in ['en','fi']})
def cells(ss):return {a:cell([s for s in ss if s['id']==a]) for a in dict.fromkeys(s['id'] for s in ss)}
def independent(q,s):
 z=C.independent_returns(q['S']);assert z['lag_counts']==s['lag_counts'] and z['opportunities']==s['opportunities']
 assert abs(z['D66']-s['D66'])<1e-9
 for name,v in zip(C.MARGINAL_NAMES,z['marginals']):assert v is None and s[name] is None or v==s[name] or abs(v-s[name])<1e-10
 # Explicit physical per-pair run scan, separate from regex runs().
 hist=Counter()
 for i in range(9):
  for j in range(i):
   d=0;end=min(len(q['S'][i]),len(q['S'][j]))
   while d<end and q['S'][i][d]==q['S'][j][d]:d+=1
   cur=0
   for t in range(d+1,min(end,d+65)):
    if q['S'][i][t]==q['S'][j][t]:cur+=1
    elif cur:hist[cur]+=1;cur=0
   if cur:hist[cur]+=1
 assert dict(hist)==s['run_histogram']
def verify_null(q,p):
 S=q['S'];T=p['S'];P=q['null_receipt']['P'];assert sorted(P)==list(range(83))
 for i in range(9):assert Counter(S[i])==Counter(T[i]) and S[i][:C.OPEN[i]+1]==T[i][:C.OPEN[i]+1] and all(a!=b for a,b in zip(S[i],S[i][1:]))
 for h in p['H']:
  for i,start in [(h['i'],h['start']),(h['j'],h['other_start'])]:assert S[i][start:start+h['length']]==[P[a] for a in T[i][start:start+h['length']]]
def checkpins():
 for z in read('STUDY_SEAL.json')['pins']:assert pin(z['path'])==z,z['path']
def stage(name,base,n,arms,nulls):
 checkpins();start=clock(name+' before draw');trials=balanced(base,n);ids=['K0','TB3',*arms]
 save(name.upper()+'_PROTOCOL.json',dict(trials=trials,arms=ids,nulls=nulls,n=n,study_seal=pin(OUT/'STUDY_SEAL.json')))
 qs=node([dict(id=a,trial=t,stage=name,control=False,make_null=nulls) for t in trials for a in ids],name)
 ss=[score(q) for q in qs];p=GEN/(name+'_scores.jsonl')
 with p.open('x') as f:
  for s in ss:f.write(json.dumps(clean(s),separators=(',',':'))+'\n')
 save(name.upper()+'_CLOSED_SEAL.json',dict(closed_before_aggregation=True,utc=dt.datetime.now(dt.timezone.utc).isoformat(),pins=[pin(GEN/(name+'_packets.jsonl')),pin(p)]))
 expected={(a,t) for a in ids for t in trials}
 if nulls:expected|={(a+'_NULL',t) for a in ids for t in trials}
 assert len(ss)==len(expected) and {(s['id'],s['trial']) for s in ss}==expected
 by={(q['id'],q['trial']):q for q in qs};chars=nc=0
 for q,s in zip(qs,ss):
  independent(q,s)
  if q['control']:verify_null(q,by[q['parent_id'],q['trial']]);nc+=1
  else:chars+=verify(q)
 for t in trials:
  group=[by[a,t] for a in ids];assert len({q['source_hash'] for q in group})==len({q['base_key_hash'] for q in group})==1
 for a in ids:assert sum(s['id']==a and s['language']=='en' for s in ss)==n//2
 orig=[s for s in ss if not s['control']];cs=cells(orig)
 save(name.upper()+'.json',dict(status='PASS',cells=cs))
 if nulls:save(name.upper()+'_NULLS.json',dict(cells=cells([s for s in ss if s['control']]),method='295 block-conditioned common-label permutation, histogram-preserving residual shuffle;2048 feasible proposals; no mixing/uniformity claim.'))
 save(name.upper()+'_VALIDATION.json',dict(status='PASS',groups=n,original_packets=len(orig),null_packets=nc,physical_characters=chars,all_packet_return_audits=len(ss),runtime_reads=json.loads((GEN/(name+'_packets.jsonl.IO.json')).read_text()),seconds=clock(name+' checkpoint')-start))
 return cs,ss
def freeze():
 clock('2 before study freeze')
 # The scalar and marginal target definitions are the canonical step172 values.
 protocol=dict(namespace=304000000,source='295 frozen 271 A+BE3; nine pinned public books, opening tree; source EDIT_NAMESPACE271000000, fresh source/key trial IDs304*',arms=ARMS,coefficients={'LFk':'history k-1 coefficients all+1; current-1; pad history with zeros','LF4A':[1,1,-1,-1],'LF4B':[1,-1,1,-1]},cores={'default':'295 TC8','LF4TC16':'frozen base TC16','LF4TC1':'first transposition of each sampled TC8 tape, same S; temporary no-double guard'},development=dict(n=16,start=304100000,eligible='each six floors>=ceil(.1*16)=2 and zero doubles',selection='at most2 eligible arms descending number of canonical six scalars plus four155 marginals containing Eye in nearest-rank central95; tie order LF4,LF3,LF2,LF5,LF6,LF4A,LF4B,LF4TC16,LF4TC1'),calibration=dict(n=32,start=304150000,sign_floor='ties are exact rational E8 ties; require Holm worst floor at actual32 nonzeros <.01',coverage_plant='fixed b offset: outside = calibration K0 b+10000, shifted = same b; compare published b target;2048 balanced whole-group bootstrap resamples; detect iff endpoint changes false->true; lower one-sided exact95 power>=.8 and actual calibration endpoint crosses',scope='strong measurement control, not realizable cipher or power for small/noisy mechanisms'),main=dict(n=128,en=64,fi=64,start=304200000,alpha=.01,primary='one-sided exact paired sign test K0 E8 minus arm E8, remove exact zero ties, Holm over advanced arms',coverage='number of six canonical scalars + four155 marginals containing published Eye in central empirical nearest-rank95',corner='canonical triple AND E8<=.227 AND S2<=66 AND b>=110.904; triple includes C6>=32.5091324',intervals='Clopper-Pearson two-sided95 for packet fractions; one-sided exact95 rare-event upper bounds',descriptive=['13-run across 36 pairs within postfork64','exact E1/W1 24=4!=4=4!=13= at positions1..49','E1/W1 Delta support after0,24,25,28,29,32,33,36,37,39,40,49 inputs']),null='295 block-preserving matched null per development/main original; common block label permutation, exact body histograms/openings/forks/no doubles,2048 feasible proposals, independently shuffled residual positions; no mixing claim',verdict='JOINT iff Holm E8 p<.01 AND all10 coverage items; E8-ONLY iff Holm passes without all10; NONE otherwise. Floors also reported in main; no new acceptance threshold.',no_eye_fit=True,no_gate_credit=True)
 save('PROTOCOL.json',protocol)
 protocol['development']['support_diagnostic']='64 iid uniform unequal four-tick pairs per key, matched across arms; bound check TC1<=16; descriptive only, never selection input'
 save('PROTOCOL.json',protocol)
 historical=read('ACCESS.json')['files'];pins=[]
 for f in historical:
  # Pin the explicit executable/source closure, not the unrelated inherited allowlist.
  if f in [z['path'] for z in json.loads((ROOT/'results/marathon19_covariant_forgetting_20261029/INPUTS.json').read_text())['pins']] or f.endswith('/scripts/repetition_structure_20261029.cjs'):pins.append(pin(f))
 for z in json.loads((ROOT/'results/marathon19_covariant_forgetting_20261029/INPUTS.json').read_text())['pins']:assert pin(z['path'])==z,'Historical pin differs: '+z['path']
 own=['common.py','encoders.cjs','worker.cjs','physical.py','study.py','block_null.cjs','ACCESS.json','THEORY.md','theory_check.py','THEORY_CHECKS.json','PROTOCOL.json']
 save('STUDY_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_first_development_draw=True,pins=[pin(OUT/f) for f in own]+pins))
 clock('2 study freeze checkpoint')
def power(arms,ss):
 clock('3 before tied-floor and coverage-shift power')
 actual={a:sign(diffs(ss,a)) for a in arms}
 for a in arms:actual[a]['Holm_worst_floor']=min(1,len(arms)*actual[a]['raw_floor'])
 b=[s for s in ss if s['id']=='K0'];by={l:[s['b'] for s in b if s['language']==l] for l in ['en','fi']};r=random.Random(304900000);hits=0
 outside=dist([s['b']+10000 for s in b],C.SCALARS['b'])['inside'];inside=dist([s['b'] for s in b],C.SCALARS['b'])['inside']
 for _ in range(2048):
  x=[r.choice(by[l]) for l in ['en','fi'] for _ in range(16)]
  hits+=not dist([v+10000 for v in x],C.SCALARS['b'])['inside'] and dist(x,C.SCALARS['b'])['inside']
 from scipy.stats import beta
 lower=float(beta.ppf(.05,hits,2048-hits+1)) if hits else 0
 ok=not outside and inside and lower>=.8 and all(z['Holm_worst_floor']<.01 for z in actual.values())
 save('POWER.json',dict(status='PASS' if ok else 'STOP',actual_tied_floors=actual,coverage_endpoint=dict(scalar='b',fixed_shift=-10000,outside_before=outside,inside_after=inside,detections=hits,resamples=2048,lower_one_sided95=lower,unshifted=dist([s['b'] for s in b],C.SCALARS['b'])),scope='Instrument response for the predeclared large offset shift; no80% power assertion for subtle physical mechanisms.'))
 clock('3 power checkpoint');return ok
def run():
 try:os.nice(10);priority='own process nice+10; serial child inherits'
 except OSError as e:priority='nice+10 denied; inherited priority: '+str(e)
 save('PRIORITY.json',dict(status=priority,numerical_threads=1,workers=1))
 assert read('THEORY_CHECKS.json')['status']=='PASS'
 if not (OUT/'STUDY_SEAL.json').exists():freeze()
 cs,ss=stage('development',304100000,16,ARMS,True)
 priority=['LF4','LF3','LF2','LF5','LF6','LF4A','LF4B','LF4TC16','LF4TC1'];eligible=[a for a in ARMS if cs[a]['doubles']==0 and all(v>=2 for v in cs[a]['six_floors'].values())]
 selected=sorted(eligible,key=lambda a:(-cs[a]['coverage_count'],priority.index(a)))[:2]
 save('SELECTION.json',dict(eligible=eligible,advanced=selected,coverage_counts={a:cs[a]['coverage_count'] for a in ARMS},priority=priority,closed_development=pin(OUT/'DEVELOPMENT_CLOSED_SEAL.json')))
 clock('2 family selection checkpoint')
 if not selected:save('VERDICT.json',dict(status='NONE',reason='No development arm passed floors and zero doubles.'));return
 _,cal=stage('calibration',304150000,32,selected,False)
 if not power(selected,cal):save('VERDICT.json',dict(status='NONE',reason='Binding pre-main power stop; main not drawn.'));return
 cs,ss=stage('main',304200000,128,selected,True)
 tests={a:sign(diffs([s for s in ss if not s['control']],a)) for a in selected}
 for a,p in zip(selected,holm([tests[a]['p'] for a in selected])):tests[a]['Holm_p']=p
 verdict={a:'JOINT' if tests[a]['Holm_p']<.01 and cs[a]['coverage_count']==10 else 'E8-ONLY' if tests[a]['Holm_p']<.01 else 'NONE' for a in selected}
 save('VERDICT.json',dict(status='COMPLETE',arms=verdict,tests=tests,coverage_counts={a:cs[a]['coverage_count'] for a in cs},corner={a:cs[a]['onset_corner'] for a in cs},run13={a:cs[a]['run13'] for a in cs},mask={a:cs[a]['mask'] for a in cs},theory='ESCAPE conditional; iid fixed-support full-mask reference has OBSTRUCTION. No generic support-only LF probability exists.'))
 clock('3 sealed main checkpoint')
if __name__=='__main__':run()
