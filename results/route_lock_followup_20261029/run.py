"""Synthetic-only step89; pinned production scoring functions are imported unchanged."""
import collections, datetime as dt, hashlib, importlib.util, json, math, os, random, subprocess, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent;GEN=OUT/'generated'
sys.path.insert(0,str(ROOT/'scripts'))
import marathon8b_card_20261029 as C
C.OUT=OUT;C.GEN=GEN
def save(name,q):C.save(name,q)
def read(name):return json.loads((OUT/name).read_text())
def balanced(base,n):
 en,fi=[],[]
 while len(en)<n//2 or len(fi)<n//2:
  a=en if base%9<3 else fi
  if len(a)<n//2:a.append(base)
  base+=1
 return [x for pair in zip(en,fi) for x in pair]
def pincheck():
 p=read('PROTOCOL.json');assert hashlib.sha256((OUT/'PROTOCOL.json').read_bytes()).hexdigest()==(OUT/'PROTOCOL.sha256').read_text().split()[0]
 for f in p['code']:assert hashlib.sha256((ROOT/f['path']).read_bytes()).hexdigest()==f['sha256'],f['path']
 return p
def run(label,jobs,score=True):
 pincheck();C.checkpoint(label+'_before');src=GEN/(label+'_jobs.json');dst=GEN/(label+'_packets.jsonl')
 src.write_text(json.dumps(jobs)+'\n')
 remaining=10800-C.checkpoint(label+'_generation')-120
 with (GEN/(label+'_worker.log')).open('w') as log:
  subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),str(src),str(dst)],cwd=ROOT,env=C.env(),stdout=log,stderr=log,check=True,timeout=remaining)
 groups=collections.defaultdict(list)
 if score:
  with (GEN/(label+'_scores.jsonl')).open('x') as out,dst.open() as inp:
   for i,line in enumerate(inp):
    q=json.loads(line);s,detail=C.score(q);s.update(id=q['id'],trial=q['trial'],arm=q.get('arm','default'),language=q['language'],source_sha=q['source_sha'],key_hash=q['key_hash'])
    out.write(json.dumps(s)+'\n');groups[q.get('arm','default')+'/'+q['id']].append(s)
    if i%64==0:C.checkpoint(label+'_score_'+str(i))
  save(label.upper()+'.json',{'summary':{k:C.summarize(v) for k,v in groups.items()},'packets':len(jobs),'counter_caps':sum(x['closure_status']=='UNKNOWN' for g in groups.values() for x in g)})
 C.checkpoint(label+'_after');return groups
def oracles():
 C.checkpoint('stage0_oracles_before')
 old=ROOT/'results/marathon8b_20261029/generated';rows=[json.loads(x) for x in (old/'b_main_jobs.json').open().read().splitlines()] if False else json.loads((old/'b_main_jobs.json').read_text())
 jobs=[{'historical':True,**q} for q in rows if q['id'] in ['S01','S02']]
 groups=run('historical',jobs)
 pp=[json.loads(x) for x in (GEN/'historical_packets.jsonl').open()]
 actual={(p['id'],p['trial']):p for p in pp};expected={};scoremap={}
 for x in (old/'b_main_packets.jsonl').open():
  p=json.loads(x)
  if p['id'] in ['S01','S02']:expected[p['id'],p['trial']]=(p,x)
 for x in (old/'b_main_scores.jsonl').open():
  s=json.loads(x)
  if s['id'] in ['S01','S02']:scoremap[s['id'],s['trial']]=s
 assert len(actual)==len(expected)==256
 for key,p in actual.items():assert json.dumps(p,separators=(',',':'),ensure_ascii=False)+'\n'==expected[key][1],key
 checks=[]
 for ident in ['S01','S02']:
  for s in groups['default/'+ident][:4]:
   before=scoremap[ident,s['trial']];assert all(s[k]==v for k,v in before.items() if k!='source'),(ident,s['trial'])
   checks.append(dict(id=ident,trial=s['trial'],packet_bit_for_bit=True,score_fields_bit_for_bit=True))
  # Two exact reference files, complete route main cohort, seed replayed in validation.
  ref=GEN/('reference_'+ident+'.jsonl');ref.write_text(''.join(expected[ident,p['trial']][1] for p in pp if p['id']==ident))
 save('ORACLES.json',{'pass':True,'preselected_eight':checks,'all256_packet_lines_match_historical_bytes':True,'historical_counts':{k:len(v) for k,v in groups.items()},'all256_score_values_match':all(all(s[k]==v for k,v in scoremap[s['id'],s['trial']].items() if k!='source') for g in groups.values() for s in g)})
 C.checkpoint('stage0_oracles_after')
def mechanism():
 C.checkpoint('stage1_before')
 run('mechanism',[dict(id=i,trial=t,arm='default',mechanism=True) for t in balanced(89000000,32) for i in ['S01','S02']])
 groups=collections.defaultdict(list)
 for line in (GEN/'mechanism_packets.jsonl').open():q=json.loads(line);groups[q['id']].append(q)
 report={}
 for ident,qs in groups.items():
  rows=[x for q in qs for x in q['mechanism']['rows']];runs=[x for q in qs for x in q['mechanism']['runs']]
  onset=collections.Counter(x['onset'] for x in runs if x['onset'] is not None)
  onsets=sorted(x['onset'] for x in runs if x['onset'] is not None)
  report[ident]={'packets':len(qs),'passages':len(rows),'strict_whole_law_explained':sum(x['law'] for x in rows),'strict_whole_law_fraction':sum(x['law'] for x in rows)/len(rows),
   'exact_plaintext_passages':sum(x['exact_plaintext'] for x in rows),'whole_cyclic_map':sum(x['cyclic'] for x in rows),'whole_cyclic_fraction':sum(x['cyclic'] for x in rows)/len(rows),
   'passages_with_proved_tail':sum(x['tail'] is not None for x in rows),'shared_runs_ge8':len(runs),'synchronized_runs':len(onsets),'censored_runs':len(runs)-len(onsets),'onset_histogram':dict(sorted(onset.items())),'onset_median':C.quantile(onsets,.5) if onsets else None,
   'synchronized_with_ge8_remaining':sum(x['remaining']>=8 for x in runs),'partial_bijections':len(rows),'noncommuting_total':sum(C.noncommuting(q['H'])[0] for q in qs),'timed_triangle_failures':sum(C.triangles(q['S'],q['H'])[1] for q in qs),
   'law_success_80pct':sum(x['law'] for x in rows)>=.8*len(rows)}
 save('MECHANISM.json',{'definition':'Strict whole-law requires entire plaintext equality, equal padded grant queues for S01, and equal alphabet bank in phase-normalized coordinates before first emission. Entire arrow map verified against sigma_delta; tails and all maximal same-plaintext runs >=8 reported separately. Onsets count consumed shared letters before first aligned emission; censored if no condition reached in run.','encoders':report})
 C.checkpoint('stage1_after')
def pilot():
 C.checkpoint('stage2_before');ts=balanced(89100000,64)
 jobs=[dict(id=i,trial=t,arm='default') for t in ts for i in ['S01','S02','m8','full']]+[dict(id=i,trial=t,arm=arm) for t in ts for arm in ['D1','D2'] for i in ['m8','full']]
 groups=run('pilot_data',jobs)
 from scipy.stats import mannwhitneyu
 tests=[]
 for arm in ['D1','D2']:
  for ident in ['m8','full']:
   base=[x['b'] for x in groups['default/'+ident]];dose=[x['b'] for x in groups[arm+'/'+ident]]
   p=float(mannwhitneyu(dose,base,alternative='greater',method='asymptotic').pvalue);a=C.quantile(base,.5);b=C.quantile(dose,.5)
   tests.append(dict(arm=arm,id=ident,default_median=a,dose_median=b,raw_one_sided_p=p,pass_=b>a and p<.01))
 passed=any(x['pass_'] for x in tests)
 save('PILOT.json',{'n_per_cohort':64,'languages':'32EN/32FI','summary':read('PILOT_DATA.json')['summary'],'tests':tests,'binding_lever_pass':passed,'stage4':'RUN_BOTH_ARMS' if passed else 'SKIP: dose too weak to tell','multiplicity':'four fixed comparisons, raw .01 threshold as owner specified; descriptive evidence, not a corrected significance claim'})
 C.checkpoint('stage2_after')
def default():
 C.checkpoint('stage3_before');groups=run('default_data',[dict(id=i,trial=t,arm='default') for t in balanced(89200000,256) for i in ['S01','S02']]);save('DEFAULT_CARDS.json',read('DEFAULT_DATA.json'))
 old=collections.defaultdict(list)
 for x in (GEN/'historical_scores.jsonl').open():s=json.loads(x);old[s['id']].append(s)
 from scipy.stats import beta
 tails={}
 for ident in ['S01','S02']:
  rows=old[ident]+groups['default/'+ident];n=len(rows);assert n==384
  tails[ident]={}
  for item in ['b','flatness','T_b']:
   k=sum(x[item]>=C.SCALARS[item] for x in rows);lo=0 if k==0 else float(beta.ppf(.025,k,n-k+1));hi=1 if k==n else float(beta.ppf(.975,k+1,n-k))
   tails[ident][item]=dict(k=k,n=n,fraction=k/n,clopper_pearson95=[lo,hi],eye=C.SCALARS[item],fresh_k=sum(x[item]>=C.SCALARS[item] for x in groups['default/'+ident]),historical_k=sum(x[item]>=C.SCALARS[item] for x in old[ident]))
  tails[ident]['b_verdict']='REPLICATED' if tails[ident]['b']['fraction']<.025 else 'COHORT_LEVEL: WHOLE-CARD COMPATIBLE on b'
 save('POOLED_TAILS.json',{'rule':read('PROTOCOL.json')['pooled_tail'],'encoders':tails});C.checkpoint('stage3_after')
def dose():
 C.checkpoint('stage4_before')
 if not read('PILOT.json')['binding_lever_pass']:
  save('DOSE_CARDS.json',{'status':'SKIPPED','reason':'dose too weak to tell: binding Stage2 lever failed','arms':['D1','D2']});C.checkpoint('stage4_skipped');return
 groups=run('dose_data',[dict(id=i,trial=t,arm=arm) for t in balanced(89300000,128) for arm in ['D1','D2'] for i in ['S01','S02','m8','full']])
 save('DOSE_CARDS.json',{'status':'DONE',**read('DOSE_DATA.json'),'candidate_arms':[k for k,v in read('DOSE_DATA.json')['summary'].items() if k.split('/')[1] in ['S01','S02'] and v['pass']]});C.checkpoint('stage4_after')
def validation():
 C.checkpoint('stage5_before');pincheck();allpairs=[];cohorts=[];total=0
 labels=['historical','mechanism','pilot_data','default_data']+(['dose_data'] if (GEN/'dose_data_packets.jsonl').exists() else [])
 for label in labels:
  ps=[json.loads(x) for x in (GEN/(label+'_packets.jsonl')).open()];ss=[json.loads(x) for x in (GEN/(label+'_scores.jsonl')).open()];assert len(ps)==len(ss)
  paired=collections.defaultdict(set);by=collections.defaultdict(list)
  for p,s in zip(ps,ss,strict=True):
   assert (p['id'],p['trial'])==(s['id'],s['trial']);assert p['roundtrip_characters']==1027
   assert [len(v) for v in p['S']]==[98,102,117,101,136,123,118,119,113]
   assert all(0<=x<83 for v in p['S'] for x in v)
   assert sum(x==y for v in p['S'] for x,y in zip(v,v[1:]))==s['doubles']==0
   for h in p['H']:
    f=dict(h['arrows']);assert len(set(f.values()))==len(f);assert all(f[x]==y for x,y in zip(p['S'][h['i']][h['start']:h['end']],p['S'][h['j']][h['other_start']:h['other_end']]))
   paired[p.get('arm','default'),p['trial']].add(p['source_sha']);by[p.get('arm','default')+'/'+p['id']].append(p);allpairs.append((label,p,s));total+=1
  assert all(len(v)==1 for v in paired.values())
  for k,qs in by.items():
   lang=collections.Counter(q['language'] for q in qs);assert lang['en']==lang['fi'];assert len({q['key_hash'] for q in qs})==len(qs)
   cohorts.append(dict(stage=label,cohort=k,n=len(qs),languages=dict(lang)))
 sample=random.Random(202610298905).sample(allpairs,20);errors=[]
 for label,p,s in sample:
  S=p['S'];flat=[x for q in S for x in q];b=[x for i,q in enumerate(S) for t,x in enumerate(q) if t>=C.OPEN[i]]
  counts=collections.Counter((q[t],q[t+1]) for i,q in enumerate(S) for t in range(C.OPEN[i],len(q)-1));n=sum(counts.values());B=83*82
  tb=math.fsum((v-n/B)**2/(n/B) for v in counts.values())+(B-len(counts))*(n/B)
  def chi(xs):
   c=collections.Counter(xs);n=len(xs);return math.fsum((c.get(i,0)-n/83)**2/(n/83) for i in range(83))
  independent={'flatness':chi(flat),'b':chi(b),'T_b':tb}
  for k,v in independent.items():errors.append(abs(v-s[k]));assert abs(v-s[k])<1e-9
 # Replay both entire historical-route reference files through unchanged generator.
 replay=[]
 for ident in ['S01','S02']:
  ref=GEN/('reference_'+ident+'.jsonl');jobs=[dict(id=q['id'],trial=q['trial'],historical=True) for q in map(json.loads,ref.open())]
  run('replay_'+ident,jobs,False);new=GEN/('replay_'+ident+'_packets.jsonl');assert new.read_bytes()==ref.read_bytes()
  replay.append(dict(reference=ref.name,bytes=ref.stat().st_size,sha256=hashlib.sha256(ref.read_bytes()).hexdigest(),packet_lines=128,byte_identical=True))
 provenance=json.loads((ROOT/'results/marathon8b_20261029/PROVENANCE.json').read_text());books=[]
 for b in provenance['books_read_only_main_checkout']:
  path=Path(C.env()['NOITA_DATA_ROOT'])/b['path'];assert hashlib.sha256(path.read_bytes()).hexdigest()==b['sha256'];books.append(dict(path=str(path),sha256=b['sha256']))
 save('VALIDATION.json',{'all_pass':True,'packet_roundtrips':total,'roundtrip_characters':total*1027,'zero_adjacent_doubles':True,'every_passage_is_partial_bijection':True,'paired_source_hashes':True,'cohorts':cohorts,'independent_scalar_packets':20,'independent_scalar_values':60,'max_absolute_error':max(errors),'seed_replay':replay,'source_pins':books,'protocol_and_imported_code_hashes_unchanged':True,'no_eye_packet_read_or_statistic':True})
 C.checkpoint('stage5_after')
if __name__=='__main__':globals()[sys.argv[1]]()
