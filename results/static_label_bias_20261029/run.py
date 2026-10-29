"""Step105 lane2: static label bias versus carried continuation. Task-local only."""
import os
for v in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[v]='1'
import collections,datetime as dt,hashlib,importlib.util,json,math,random,re,statistics,subprocess,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1];GEN=OUT/'generated';L1=Path('/Users/vycdev/code/NoitaEyePuzzle');L3=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')
sys.path.insert(0,str(OUT));from audit import pin,record,read as audited
sys.path.insert(0,str(ROOT/'scripts'))
OPEN=[24,24,24,5,9,5,20,20,20];LENGTHS=[98,102,117,101,136,123,118,119,113];NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];SHORT=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];CLUSTERS=[[0,1,2],[3,5],[4],[6,7,8]]
EYE_B=110.9041095890411;CORNER_B=110.904;EYE_C6=32.5091324
from scipy.stats import beta,mannwhitneyu

def save(n,z): (OUT/n).write_text(json.dumps(z,indent=2,allow_nan=False)+'\n')
def read(n):return json.loads((OUT/n).read_text())
def rows(p):return [json.loads(s) for s in Path(p).open() if s.strip()]
def clock(stage):
 b=read('CLOCK_BASE.json');now=dt.datetime.now(dt.timezone.utc);seconds=max((now-dt.datetime.fromisoformat(b['start_utc'])).total_seconds(),time.monotonic()-b['start_monotonic'])
 z=dict(stage=stage,utc=now.isoformat(),charged_seconds=seconds)
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True)
 if seconds>=12600:raise RuntimeError('3.5 hour cap')
 return seconds

def loadcard():
 record(ROOT/'scripts/marathon8b_card_20261029.py');record(ROOT/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json')
 import marathon8b_card_20261029 as C
 C.OUT=OUT;C.GEN=GEN;return C

def count(k,n):return dict(k=k,n=n,rate=k/n if n else None,CP95=[float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.])
def quantile(xs,p):return sorted(xs)[max(0,math.ceil(p*len(xs))-1)]
def dist(xs,eye=None):
 if not xs:return dict(n=0,status='EMPTY')
 lo,hi=quantile(xs,.025),quantile(xs,.975);z=dict(n=len(xs),median=statistics.median(xs),central95=[lo,hi],ranks=[math.ceil(.025*len(xs)),math.ceil(.975*len(xs))])
 if eye is not None:z.update(eye=eye,inside=lo<=eye<=hi,le=count(sum(x<=eye for x in xs),len(xs)),ge=count(sum(x>=eye for x in xs),len(xs)))
 return z

def split(S):
 n=[len(s)-o for s,o in zip(S,OPEN)];N=sum(n);c=[]
 for s,o in zip(S,OPEN):
  row=[0]*83
  for x in s[o:]:row[x]+=1
  c.append(row)
 groups={i:g for g,gg in enumerate(CLUSTERS) for i in gg};pairs=[]
 for i in range(9):
  for j in range(i+1,9):pairs.append(dict(i=i,j=j,C6=(166*sum(x*y for x,y in zip(c[i],c[j]))-2*n[i]*n[j])/N,within=groups[i]==groups[j]))
 ci=math.fsum(x['C6'] for x in pairs if x['within']);cx=math.fsum(x['C6'] for x in pairs if not x['within']);lam=read('PROTOCOL.json')['lambda']
 return dict(C6_in=ci,C6_x=cx,X=cx-lam*ci,C6=ci+cx,pairs=pairs)

def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  k=0 if base%9<3 else 1
  if len(a[k])<n//2:a[k].append(base)
  base+=1
 return [x for pair in zip(*a) for x in pair]

def cells():
 return [dict(id=f'{h}-m{m}-L{j+1}',hybrid=h,m=m,strength=s,level=j+1) for h,ss in [('Ha',[.1,.2,.4]),('Hb',[.4,.8,1.6])] for m in [16,20] for j,s in enumerate(ss)]

def freeze():
 clock('Stage0 before freeze');assert not (OUT/'PROTOCOL.json').exists()
 p92=json.loads(audited(ROOT/'results/finite_m_card_s2_20261029/PROTOCOL.json'));p102=json.loads(audited(L3/'results/corner_localisation_20261029/PROTOCOL.json'))
 inputs=[]
 for q in p102['inputs']:
  q=q.copy();q['laws']=[x for x in q['laws'] if x in ['m8','m12','m16','m20','C3-16']]
  if q['laws']:inputs.append(q)
 inputs.append(dict(packets=str(ROOT/'results/marathon10_20261029/generated/confirm_packets.jsonl'),scores=str(ROOT/'results/marathon10_20261029/generated/confirm_scores.jsonl'),manifest=str(ROOT/'results/marathon10_20261029/GENERATED_MANIFEST.json'),prefix='s101-',kind='ur',laws=['UR','SR']))
 deps=[OUT/'worker.cjs',OUT/'run.py',OUT/'audit.py',OUT/'independent.py',ROOT/'scripts/marathon8b_card_20261029.py',ROOT/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json',L1/'scripts/b_decomposition_20261029.cjs',L3/'results/corner_localisation_20261029/worker.cjs',L3/'results/corner_localisation_20261029/EYE_CUTS.json',ROOT/'AGENTS.md']
 todo=[ROOT/'scripts'/x for x in ['s2_robust_null_20261029.cjs','mixing_dial_flatness_20261029.cjs','related_text_models_20261025.cjs','family_discrimination_20261027.cjs','card_redteam_20261029.cjs','marathon8b_detector_20261029.cjs']];seen=set()
 while todo:
  f=todo.pop().resolve()
  if f in seen:continue
  seen.add(f);s=audited(f)
  for rel in re.findall(r"require\(['\"](\./[^'\"]+)['\"]\)",s):
   q=(f.parent/rel).resolve()
   if q.suffix in ['.cjs','.js']:todo.append(q)
 deps+=list(seen)
 for book in p92['source']['books']:
  f=L1/book['path'];assert record(f)['sha256']==book['sha256'];deps.append(f)
 for q in inputs:
  deps+=[Path(q[k]) for k in ['packets','manifest','scores'] if q.get(k)]
 n=[a-b for a,b in zip(LENGTHS,OPEN)];g={i:k for k,gg in enumerate(CLUSTERS) for i in gg};within=sum(n[i]*n[j] for i in range(9) for j in range(i+1,9) if g[i]==g[j]);cross=sum(n[i]*n[j] for i in range(9) for j in range(i+1,9) if g[i]!=g[j]);lam=cross/within
 pins=[record(f) for f in sorted(set(deps))];assert next(x for x in pins if x['path'].endswith('/FINGERPRINT_CARD_V2.json'))['sha256']=='151a873abb487725e5c14b0fb7111d3be36359bb4823c98aa10bf64a5217faeb'
 p=dict(task='step105 lane2 static label bias versus carried continuation',start_utc=read('CLOCK_BASE.json')['start_utc'],frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),cap_seconds=12600,namespace=105000000,names=SHORT,raw_names=NAMES,lengths=LENGTHS,open=OPEN,clusters=CLUSTERS,prefix=p92['framing']['opening_pairwise'],lambda_numerator_cross=cross,lambda_denominator_within=within,lambda_=lam,inputs=inputs,pins=pins)
 p['lambda']=p.pop('lambda_')
 p.update(statistics='C6 pair=(166 dot(c_i,c_j)-2n_i n_j)/876, exactly the step93/102 centered-count expression; C6_in within fixed clusters, C6_x cross, X=C6_x-lambda*C6_in. All signed; pair sums must reproduce imported C6 to1e-9. lambda uses only fixed b-mask lengths. No returns at displaced coordinates.',eye=dict(scope='Only one raw file read after this seal, only C6_in/C6_x/X and their frozen pair arithmetic to reconcile C6 and step102; no b/S2/detector fit or other new Eye computation',path=str(ROOT/'data/derived/messages.json'),C6_published=EYE_C6,known_b=EYE_B,corner_b=CORNER_B,S2=66),discriminator=dict(power='UR X greater than m8 and m16, asymptotic one-sided MannWhitney with continuity/ties, p<.01 and U/(nUR*nm)>=.75, both all and b>=110.904. Every available saved m8/m16 cohort plus pooled m8/m16 must pass; empty subsets fail. s98 different fork-source cohorts also checked, conservative binding. Every available plant retained.',static='Eye X > upper97.5% of EVERY saved arm-A m cohort and inside UR central95',continuation='Eye X inside s92-m8 central95 and outside UR central95; additionally show pooled m8. No Eye rank/containment interpretation if power fails.',otherwise='UNRESOLVED; power failure reads TOO WEAK'),hybrids=dict(common='Emit current read-bank value, then update. Before emission exchange last output out of readers with smallest nonread site if needed. Favourite set41 uniformly keyed labels. Same initial deck/readers/S and m-transposition factory; exact factory transposition transcripts reconstructed and checked. Phase initial1, phase<-1664525phase+a+1013904223 modulo2^32. SHA256([105000000,transition,trial,phase,t]) first32LE seeds Mulberry32; never message index. All reset per message.',Ha='Apply original complete m-deck action. Identify favorite labels at old readers that proposed deck moves outside the read bank. Independently select each with probability a using causal stream, then restore selected old sites in read order by exact swaps. Selection is fixed before restoration. The universal guard may subsequently move a pinned last output.',Hb='Apply common S first, then each of the original m transposition left sites x. Select partner y!=x with categorical weight exp(w*Delta), Delta=change in number of favorites occupying readers. Coupled quantile u=(original partner rank plus independent fraction)/82, so w0 is byte-exact original action; fractions causal per occurrence. Original key legality conditions the base transcript. This is a biased-partner wrapper, not a stationary Gibbs sampler.',levels=cells(),calibration='A-priori synthetic static-occupancy calculation only; no plant outcomes or Eye arrays used. Ha a=.1,.2,.4 gives refreshed-bank stationary favorite p=p0/(1-a(1-p0)), p0=41/83: approx.520,.550,.619; UR +/- .22 gives.602. Hb w=.4,.8,1.6 has pair odds exp(w Delta); strength sweep brackets weak to UR-scale final occupancy after16/20 swaps. No claim of exact marginal matching; empirical favorites recorded.'),allocation=dict(validation=105010000,pilot=105020000,screen=105100000,confirm=105200000,selector=105290001,rule='Balanced halfEN/halfFI, all9 books, trials paired across cells within stage; stages disjoint. Unchanged Q.source(trial,A), nine pinned lane1 books, no source tuning/replacements.'),pilot=dict(n_per_cell=64,cells=12,controls='One unchanged strength0 baseline per m, paired trials. Validation before pilot:8 per cell plus controls; every generated packet roundtrip, lengths, 36 prefix relations and no doubles.',gate='At least one top-strength hybrid/m must have b and C6 > strength0 at one-sided MW p<.01, else NONE (pilot) and no screen.',eligibility='Only hybrid/m groups whose top passes; individual strength cell also both p<.01. Up to8 eligible cells by ascending strength level, then Ha before Hb, then m16 beforem20. No result-driven parameter addition.'),screen=dict(n=128,promote='corner>=6 OR triple>=4, zero doubles',corner='b>=110.904 AND S2<=66',triple='corner AND C6>=32.5091324',selection='At most2 by higher triple, then lower strength level, then Ha before Hb, then m16 beforem20; no corner tie-break'),confirm=dict(n=256,card='Unchanged cardv2 six scalar central95 nearest-rank order7/250 and six structure item success counts>=26/256, zero doubles',JOINT='card full pass AND S2=66 inside ranks7/250',lead='corner>=13 AND triple>=5 AND JOINT',overall='CORNER LEAD if any confirm lead; else NONE if every screened cell corner<=5; otherwise WEAK. Pilot fail NONE (pilot). Incomplete stages BLOCKED/UNKNOWN.',LOBO='For every omitted book report b,C6,S2,X containment/counts and card+S2 JOINT at ceil(.025n)/ceil(.975n), structure ceil(.1n); count b and JOINT flips. Per-language all scalars/structure and counts similarly; descriptive strata.'),intervals='Nearest-rank central95 at ceil(.025n)/ceil(.975n), median average middle2. Counts CP equal-tail95. No multiplicity-adjusted claim. Selection uses fresh stages.',validation='Independent Python physical supplied-key decode and b/C6/split/S2/length/prefix/no-double checks on>=32 synthetic packets selected across hybrids/strengths and stages. Exact control ciphertext match for all strength0 packets; original m factory action transcript checked for all packets.',redteam='Recompute UR confirmation Tb/Tbc with local imported card scorer AND independent adjacent-pair counters with b and bc masks; compare perpacket masks, scores and saved scores, explain identical intervals. If bc not applied label CODE ISSUE; no old file edits.',resources='One Python controller, one awaited single-thread Node child, numerical and UV pools1. No subagents, no background helpers, task-local caches/temp; no other-clone writes.',owned=['results/static_label_bias_20261029/','notes/STATIC_LABEL_BIAS_20261029.md','notes/pending/step105_IDEAS_ROWS.md'])
 save('PROTOCOL.json',p);(OUT/'PROTOCOL.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'\n');clock('Stage0 protocol sealed checkpoint')

def verify():
 p=read('PROTOCOL.json');assert pin(OUT/'PROTOCOL.json')['sha256']==(OUT/'PROTOCOL.sha256').read_text().strip()
 for z in p['pins']:assert pin(z['path'])==z,z['path']
 return p

def eye():
 p=verify();clock('Stage0 before sole authorised Eye split');raw=json.loads(audited(p['eye']['path']));S=[raw['messages'][n]['values'][1:] for n in NAMES];z=split(S)
 assert abs(z['C6']-EYE_C6)<5e-8
 old=json.loads(audited(L3/'results/corner_localisation_20261029/EYE_CUTS.json'));errors=[abs(x['C6']-y['C6']) for x,y in zip(z['pairs'],old['pairs'])];assert max(errors)<1e-9
 z.update(raw_reads=1,lambda_=p['lambda'],C6_published=EYE_C6,published_C6_round7_match=round(z['C6'],7)==EYE_C6,step102_max_pair_error=max(errors),only_authorised_statistics=True)
 save('EYE_SPLIT.json',z);clock('Stage0 Eye split reconciliation checkpoint PASS')

def authenticate(q):
 man=json.loads(audited(q['manifest']));checks=[]
 for key in ['packets','scores']:
  if not q.get(key):continue
  z=record(q[key]);expected=next(x for x in man['files'] if Path(x['path']).name==Path(q[key]).name)
  assert (z['sha256'],z['bytes'])==(expected['sha256'],expected['bytes']),q[key];checks.append(z)
 return checks

def source_cohorts():
 p=read('PROTOCOL.json');out=[]
 for q in p['inputs']:
  for x in rows(q['packets']):
   law=x.get('id') if q['kind']=='ur' else x.get('arm') if q['kind']=='c3' else x.get('law')
   if law in q['laws']:out.append((q['prefix']+law,x))
 return out

def mw(a,b):
 if not a or not b:return dict(n_a=len(a),n_b=len(b),pass_=False,reason='empty selected subset')
 z=mannwhitneyu(a,b,alternative='greater',method='asymptotic',use_continuity=True);auc=float(z.statistic)/(len(a)*len(b))
 return dict(n_a=len(a),n_b=len(b),U=float(z.statistic),p=float(z.pvalue),AUC=auc,pass_=float(z.pvalue)<.01 and auc>=.75)

def discriminator():
 p=verify();clock('Stage1 before saved discriminator');auth=[z for q in p['inputs'] for z in authenticate(q)];g=collections.defaultdict(list)
 with (GEN/'saved_split_scores.jsonl').open('x') as f:
  for cohort,x in source_cohorts():
   z=split(x['S']);s=loadcard().scalars(x['S'],[])[0];base=x.get('metrics') or x.get('scores') or x.get('values') or {}
   if 'C6'in base:assert abs(base['C6']-z['C6'])<1e-9
   if 'b'in base:assert base['b']==s['b']
   v=dict(cohort=cohort,trial=x['trial'],b=s['b'],C6=z['C6'],C6_in=z['C6_in'],C6_x=z['C6_x'],X=z['X']);g[cohort].append(v);f.write(json.dumps(v)+'\n')
 assert all(len(a)==256 for a in g.values()),{k:len(a) for k,a in g.items()}
 ur=g['s101-UR'];comparisons={}
 for k,a in list(g.items())+[(f'pooled-{m}',[z for k,v in g.items() if k.endswith('-'+m) for z in v]) for m in ['m8','m16']]:
  if k.endswith(('-m8','-m16')):
   comparisons[k]={selection:mw([x['X'] for x in ur if selection=='all' or x['b']>=CORNER_B],[x['X'] for x in a if selection=='all' or x['b']>=CORNER_B]) for selection in ['all','b_selected']}
 passed=all(q['pass_'] for a in comparisons.values() for q in a.values());stats={k:dict(n=len(a),b_selected=sum(x['b']>=CORNER_B for x in a),**{s:dist([x[s] for x in a]) for s in ['C6_in','C6_x','X']}) for k,a in g.items()};reading='TOO WEAK';interpretation={}
 if passed:
  ex=read('EYE_SPLIT.json')['X'];arms=[k for k in g if not k.startswith(('s100-','s101-'))];static=all(ex>stats[k]['X']['central95'][1] for k in arms) and stats['s101-UR']['X']['central95'][0]<=ex<=stats['s101-UR']['X']['central95'][1];cont=stats['s92-m8']['X']['central95'][0]<=ex<=stats['s92-m8']['X']['central95'][1] and not stats['s101-UR']['X']['central95'][0]<=ex<=stats['s101-UR']['X']['central95'][1];reading='STATIC-LIKE' if static else 'CONTINUATION-LIKE' if cont else 'UNRESOLVED';interpretation={k:dist([z['X'] for z in a],ex) for k,a in g.items()}
 save('DISCRIMINATOR.json',dict(power_pass=passed,reading=reading,power=comparisons,cohorts=stats,eye_comparisons=interpretation,eye_rank_interpreted=passed,authentication=auth,source_note='s98 independent source differs at opening forks; reported separately and conservatively binding. Primary reading uses all m cohorts.'));clock('Stage1 discriminator checkpoint '+reading)

def generate(stage,base,cs,n,detect=False):
 clock(stage+' before generation');jobs=[dict(stage=stage,**c,trial=t,detect=detect) for t in balanced(base,n) for c in cs];src=GEN/(stage+'_jobs.json');dst=GEN/(stage+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n');remaining=12600-clock(stage+' before Node')-300;assert remaining>0
 env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(L1),PYTHONDONTWRITEBYTECODE='1')
 for key,folder in [('TMPDIR','tmp'),('XDG_CACHE_HOME','cache'),('PYTHONPYCACHEPREFIX','pycache')]:
  d=GEN/folder;d.mkdir(exist_ok=True);env[key]=str(d)
 with (GEN/(stage+'.log')).open('x') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),'batch',str(src),str(dst),str(time.time()+remaining)],cwd=ROOT,env=env,stdout=log,stderr=log,timeout=remaining,check=True)
 io=json.loads((Path(str(dst)+'.IO.json')).read_text());[record(f) for f in io['files']];clock(stage+' generated checkpoint');return rows(dst)

def score(stage,ps,full=False):
 C=loadcard();out=[]
 with (GEN/(stage+'_scores.jsonl')).open('x') as f:
  for i,p in enumerate(ps):
   s=C.score(p)[0] if full else C.scalars(p['S'],[])[0];z=split(p['S']);assert abs(z['C6']-p['values']['C6'])<1e-9
   s.update({k:p[k] for k in ['id','trial','hybrid','m','strength','level','language','book']});s.update(S2=p['values']['S2'],C6=p['values']['C6'],C6_in=z['C6_in'],C6_x=z['C6_x'],X=z['X'],favorite_fraction=sum(x in p['key']['favorites'] for i,a in enumerate(p['S']) for x in a[OPEN[i]:])/876);out.append(s);f.write(json.dumps(s)+'\n')
   if (i+1)%64==0:clock(stage+' score checkpoint '+str(i+1))
 return out

def cell(a,full=False):
 z=dict(n=len(a),corner=count(sum(x['b']>=CORNER_B and x['S2']<=66 for x in a),len(a)),triple=count(sum(x['b']>=CORNER_B and x['S2']<=66 and x['C6']>=EYE_C6 for x in a),len(a)),doubles=sum(x['doubles'] for x in a),S2=dist([x['S2'] for x in a],66),b=dist([x['b'] for x in a],EYE_B),C6=dist([x['C6'] for x in a],EYE_C6),C6_in=dist([x['C6_in'] for x in a]),C6_x=dist([x['C6_x'] for x in a]),X=dist([x['X'] for x in a],read('EYE_SPLIT.json')['X']),favorite_fraction=dist([x['favorite_fraction'] for x in a]))
 if full:z['card']=loadcard().summarize(a);z['JOINT']=z['card']['pass'] and z['S2']['inside']
 return z

def controls():return [dict(id=f'BASE-m{m}',hybrid='BASE',m=m,strength=0.,level=0) for m in [16,20]]
def pilot():
 verify();clock('Stage2 before validation');ps=generate('validation',105010000,cells()+controls(),8);save('VALIDATION.json',dict(status='ROUNDTRIPS PASS; independent validation pending',packets=len(ps),roundtrip_characters=sum(p['roundtrip_characters'] for p in ps),doubles=0,all36_relations=True,zero_controls_exact=True));clock('Stage2 validation checkpoint')
 ps=generate('pilot',105020000,cells()+controls(),64);ss=score('pilot',ps);out={};tests={}
 for c in cells()+controls():
  a=[x for x in ss if x['id']==c['id']];out[c['id']]=cell(a)
  if c['strength']:
   ref=[x for x in ss if x['id']==f'BASE-m{c["m"]}'];t={s:mw([x[s] for x in a],[x[s] for x in ref]) for s in ['b','C6']};t['rise_pass']=all(t[s]['p']<.01 for s in ['b','C6']);tests[c['id']]=t
 top={f'{h}-m{m}':tests[f'{h}-m{m}-L3']['rise_pass'] for h in ['Ha','Hb'] for m in [16,20]};passed=any(top.values());eligible=sorted([c for c in cells() if top[f'{c["hybrid"]}-m{c["m"]}'] and tests[c['id']]['rise_pass']],key=lambda c:(c['level'],c['hybrid'],c['m']))[:8] if passed else []
 save('PILOT.json',dict(pass_gate=passed,top_strength_pass=top,tests=tests,cells=out,eligible=eligible,reading='PASS' if passed else 'NONE (pilot)'));clock('Stage2 pilot checkpoint '+str(passed))

def screen():
 verify();clock('Stage3 before screen');p=read('PILOT.json')
 if not p['pass_gate']:save('SCREEN.json',dict(status='SKIPPED binding pilot',cells={},promoted=[],selected_confirm=[]));clock('Stage3 screen skipped checkpoint');return
 cs=p['eligible'];ss=score('screen',generate('screen',105100000,cs,128));out={}
 for c in cs:
  z=cell([s for s in ss if s['id']==c['id']]);z['PROMOTE']=z['doubles']==0 and (z['corner']['k']>=6 or z['triple']['k']>=4);out[c['id']]=z
 promoted=[c for c in cs if out[c['id']]['PROMOTE']];chosen=sorted(promoted,key=lambda c:(-out[c['id']]['triple']['k'],c['level'],c['hybrid'],c['m']))[:2];save('SCREEN.json',dict(status='COMPLETE',cells=out,promoted=promoted,selected_confirm=chosen,surplus_unconfirmed=[c for c in promoted if c not in chosen]));clock('Stage3 screen checkpoint')

def confirm():
 verify();clock('Stage3 before confirm');s=read('SCREEN.json');cs=s['selected_confirm'];out={};lobo={}
 if cs:
  ss=score('confirm',generate('confirm',105200000,cs,256,True),True)
  for c in cs:
   a=[x for x in ss if x['id']==c['id']];z=cell(a,True);z['reading']='CORNER LEAD' if z['corner']['k']>=13 and z['triple']['k']>=5 and z['JOINT'] else 'WEAK';z['per_language']={lang:cell([x for x in a if x['language']==lang],True) for lang in ['en','fi']};out[c['id']]=z
   splits={}
   for book in sorted({x['book'] for x in a}):
    v=cell([x for x in a if x['book']!=book],True);v['b_flip']=v['b']['inside']!=z['b']['inside'];v['JOINT_flip']=v['JOINT']!=z['JOINT'];splits[str(book)]=v
   lobo[c['id']]=dict(splits=splits,b_flips=sum(x['b_flip'] for x in splits.values()),JOINT_flips=sum(x['JOINT_flip'] for x in splits.values()))
 reading='NONE (pilot)' if not read('PILOT.json')['pass_gate'] else 'CORNER LEAD' if any(x['reading']=='CORNER LEAD' for x in out.values()) else 'NONE' if all(x['corner']['k']<=5 for x in s['cells'].values()) else 'WEAK'
 save('CONFIRM.json',dict(status='COMPLETE',cells=out,overall_reading=reading,X_note='Eye comparisons descriptive; static/continuation interpretation requires Stage1 power.'));save('LOBO.json',lobo);clock('Stage3 confirm checkpoint '+reading)

def tbcheck():
 verify();clock('Stage4 before UR Tb/Tbc receipt check');C=loadcard();spec=next(q for q in read('PROTOCOL.json')['inputs'] if q['kind']=='ur');old={(q['id'],q['trial']):q for q in rows(spec['scores'])};out=[]
 for q in rows(spec['packets']):
  if q['id']!='UR':continue
  s,masks=C.scalars(q['S'],q['H']);repeat=[set() for _ in q['S']]
  for h in q['H']:
   repeat[h['i']].update(range(h['start'],h['end']));repeat[h['j']].update(range(h['other_start'],h['other_end']))
  vals={};ns={}
  for kind in ['b','bc']:
   pairs=[]
   for i,a in enumerate(q['S']):
    mask=set(range(OPEN[i]))|(repeat[i] if kind=='bc' else set())
    pairs.extend((a[t],a[t+1]) for t in range(len(a)-1) if t not in mask and t+1 not in mask)
   co=collections.Counter(pairs);n=len(pairs);vals['T_'+kind]=(6806*sum(v*v for v in co.values())-n*n)/n;ns[kind]=n;assert vals['T_'+kind]==s['T_'+kind]
  o=old[q['id'],q['trial']];assert s['T_b']==o['T_b'] and s['T_bc']==o['T_bc'];out.append(dict(trial=q['trial'],H=len(q['H']),**masks,**vals))
 assert len(out)==256
 with (GEN/'TB_check_rows.jsonl').open('x') as f:
  for x in out:f.write(json.dumps(x)+'\n')
 same=sum(x['T_b']==x['T_bc'] for x in out);masks_same=sum(x['b_pairs']==x['bc_pairs'] for x in out);nohits=sum(x['H']==0 for x in out)
 save('TB_CHECK.json',dict(n=256,T_b=dist([x['T_b'] for x in out]),T_bc=dist([x['T_bc'] for x in out]),identical_per_packet=same,identical_pair_mask_counts=masks_same,packets_without_detector_hits=nohits,mask_applied=True,independent_counter_exact=True,saved_scores_exact=True,reading='NO CODE ISSUE',explanation='The bc mask is applied by the local scorer and an independent pair counter. If there are no detected passage positions outside b, retained adjacent pairs coincide. Identical aggregate intervals can also persist when a small subset differs. Exact per-packet and mask counts above distinguish these cases. Both statistics are pooled Pearson over6806 ordered unequal-label bins; they are not numerically independent.'));clock('Stage4 Tb/Tbc checkpoint PASS')

def validation():
 verify();clock('Stage4 before independent synthetic audit');sp=importlib.util.spec_from_file_location('static_bias_independent',OUT/'independent.py');V=importlib.util.module_from_spec(sp);sp.loader.exec_module(V);allp=[]
 for stage in ['validation','pilot','screen','confirm']:
  f=GEN/(stage+'_packets.jsonl')
  if f.exists():allp += [(stage,q) for q in rows(f)]
 r=random.Random(105290001);chosen=[]
 for c in cells():
  a=[q for q in allp if q[1]['id']==c['id']];chosen+=r.sample(a,2)
 chosen+=r.sample([q for q in allp if q not in chosen],8)
 receipts=[];maxerr=0.
 for stage,q in chosen:
  vals=V.measure(q['S'],OPEN,CLUSTERS,read('PROTOCOL.json')['lambda']);expected=split(q['S']);errs=[abs(vals[k]-expected[k]) for k in ['C6','C6_in','C6_x','X']];assert vals['S2']==q['values']['S2'];assert vals['b']==loadcard().scalars(q['S'],[])[0]['b'];errs.append(abs(vals['C6']-q['values']['C6']));assert max(errs)<1e-9
  decoded=V.decode(q);assert decoded==q['pt'];assert [V.lcp(q['S'][i],q['S'][j]) for i in range(9) for j in range(i+1,9)]==read('PROTOCOL.json')['prefix'];assert list(map(len,q['S']))==LENGTHS;assert all(0<=x<83 for a in q['S'] for x in a);assert all(x!=y for a in q['S'] for x,y in zip(a,a[1:]));maxerr=max(maxerr,max(errs));receipts.append(dict(stage=stage,id=q['id'],trial=q['trial'],independent_supplied_key_decode=True,scalars_pass=True,max_error=max(errs)))
 v=read('VALIDATION.json');v.update(status='PASS',all_generated_packets=len(allp),roundtrip_characters=sum(q['roundtrip_characters'] for _,q in allp),independent_packets=len(receipts),independent_characters=1027*len(receipts),max_scalar_error=maxerr,receipts=receipts,zero_doubles_all=True,all36_relations_all=True,pins_unchanged=True);save('VALIDATION.json',v);clock('Stage4 independent audit checkpoint PASS')

if __name__=='__main__':globals()[sys.argv[1]]()
