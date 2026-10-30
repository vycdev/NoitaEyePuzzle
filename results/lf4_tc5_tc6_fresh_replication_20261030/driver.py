from study import *
import copy, random
from scipy.stats import beta
from report399 import render

ALL=['LF4','K0','TC4',*CANDIDATES]
BASES={'development':399000000,'pilot':399010000,'main':399100000}

def seal():
 files=['common.py','encoders.cjs','physical.py','source.cjs','tc109.cjs','block_null.cjs','worker.cjs','study.py','driver.py','campaign.py','toy381.cjs','toy_physical.py','TOY_PHYSICAL.json','REFERENCES.json','BOOK_PINS.json','INPUT_CLOSURE.json','PROTOCOL.json','report399.py','prep399.py','rebuild.py','rebuild_later.py']
 save('STUDY_SEAL.json',dict(pins=[pin(OUT/f) for f in files]+read('INPUT_CLOSURE.json')['files'],utc=dt.datetime.now(dt.timezone.utc).isoformat()))

def bootstrap(ss, reps=2000):
 by={(s['trial'],s['id']):s for s in ss};trials=sorted({s['trial'] for s in ss});pool={lang:[t for t in trials if by[t,'LF4']['language']==lang] for lang in ['en','fi']};rng=random.Random(399200000);draws=[];out={a:{k:[] for k in ['S2','E8','joint',*FLOORS]} for a in [x for a in ALL for x in (a,a+'_NULL')]};pairs=[(a,'LF4') for a in CANDIDATES]+[('TC5','TC6'),('TC5','TC7'),('TC6','TC7')];diff={a+'-'+b:{k:[] for k in ['S2','E8','joint',*FLOORS]} for a,b in pairs}
 for _ in range(reps):
  ts=[rng.choice(pool[lang]) for lang in ['en','fi'] for _ in pool[lang]];draws.append(ts);vals={}
  for a in out:
   q=[by[t,a] for t in ts]; v={'S2':statistics.median(s['S2'] for s in q),'E8':statistics.median(s['E8'] for s in q) if all(s['E8'] is not None for s in q) else None,'joint':sum(s['joint'] for s in q)/len(q)};v.update({k:sum(s['hits'][k] for s in q)/len(q) for k in FLOORS});vals[a]=v
   for k in v:out[a][k].append(v[k])
  for a,b in pairs:
   for k in diff[a+'-'+b]:diff[a+'-'+b][k].append(vals[a][k]-vals[b][k] if vals[a][k] is not None and vals[b][k] is not None else None)
 def interval(d):
  return {a:{k:[sorted(v)[49],sorted(v)[1949]] if all(x is not None for x in v) else None for k,v in ds.items()} for a,ds in d.items()}
 return {'resamples':reps,'seed':399200000,'draws':draws,'intervals':interval(out),'differences':interval(diff)}

def export(ss,name,directory):
 z=finalizer(ss,CANDIDATES,True);z['language']={lang:{a:cell([s for s in ss if s['id']==a and s['language']==lang]) for a in [x for a in ALL for x in (a,a+'_NULL')]} for lang in ['en','fi']};b=bootstrap(ss)
 by={(s['trial'],s['id']):s for s in ss};ts=sorted({s['trial'] for s in ss});z['dose_contrasts']={}
 for a,ref in [('TC5','TC6'),('TC5','TC7'),('TC6','TC7')]:
  z['dose_contrasts'][a+'-'+ref]={'S2':sign([by[t,a]['S2']-by[t,ref]['S2'] for t in ts]),'E8_median_difference':z['cells'][a]['E8']['median']-z['cells'][ref]['E8']['median'] if all(z['cells'][v]['E8']['median'] is not None for v in (a,ref)) else None,'floor_count_differences':{k:z['cells'][a]['six_floors'][k]-z['cells'][ref]['six_floors'][k] for k in FLOORS},'joint_count_difference':z['cells'][a]['joint']-z['cells'][ref]['joint']}
 def write(n,x): (directory/(name+'_'+n+'.json')).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
 write('final',z);write('bootstrap',b)
 if name=='main':
  n=sum(all(z['gates'][a].values()) for a in ('TC5','TC6'));status=['NEITHER_REPLICATES','ONE_REPLICATES','BOTH_REPLICATE'][n]
  historical=json.loads((ROOT/'results/lf4_core_strength_dose_curve_20261030/MAIN_FINAL.json').read_text())
  (directory/(name+'_replication_report.md')).write_text(render(status,json.loads(json.dumps(z)),historical))
 text='# LF4 dose curve: '+name+'\n\n| Arm | n | S2 median [empirical central 95%] | E8 median [empirical central 95%] | six floors | joint |\n|---|---:|---|---|---|---|\n'
 for a,c in z['cells'].items():text+=f"|{a}|{c['n']}|{c['S2']['median']} {c['S2']['central95']}|{c['E8']['median']} {c['E8']['central95']}|{[c['six_floors'][k] for k in FLOORS]}|{c['joint']}/{c['n']}|\n"
 text+='\nThe empirical central ranges describe observed groups, not confidence intervals. E8 requires every group finite; closure AT_LEAST is a sufficient certificate, not an exact count. Floors in order: passages, extras, offsets, closures, noncommuting, triangle agreements with zero global conflicts.\n'
 text+='\nGate flags: '+json.dumps(z['gates'],sort_keys=True)+'\n\nPaired sign tests, discordances and Holm adjustments: '+json.dumps(z['comparisons'],sort_keys=True)+'\n'
 for lang,table in z['language'].items():
  text+='\n## '+lang+' groups\n\n|Arm|n|S2 median [range]|E8 median [range]|Six floors|Joint|\n|---|---:|---|---|---|---|\n'
  for a,c in table.items():text+=f"|{a}|{c['n']}|{c['S2']['median']} {c['S2']['central95']}|{c['E8']['median']} {c['E8']['central95']}|{[c['six_floors'][k] for k in FLOORS]}|{c['joint']}/{c['n']}|\n"
 text+='\nDescriptive pairwise dose contrasts: '+json.dumps(z['dose_contrasts'],sort_keys=True)+'\n'
 text+='\n## Whole-group bootstrap uncertainty\n\n2000 language-stratified resamples, same sampled multiplicities across arms and nulls. Intervals are percentile 95%; candidate differences are candidate minus LF4-TC8.\n\n'+json.dumps({'intervals':b['intervals'],'differences':b['differences']},sort_keys=True)+'\n'
 text+='\nNulls preserve detected block kernels under a common feasible relabelling, fixed openings/forks, body histograms and no doubles. Their 2048 conditional proposals do not certify uniformity or mixing. No-detected-worsening is not noninferiority; four joint hits are weak structural survival, not a full card pass. Groups are the inference units. No interpolation or monotonicity is assumed. Complete-state equivariance requires aligned input histories and previous faces related by the same label permutation; copied plaintext alone does not suffice. This is synthetic only: no Eye text was sought, no recovery gate tested, and no family excluded.\n'
 (directory/(name+'_report.md')).write_text(text);return z

def rehearsal():
 clock('development before');z,ss=stage('development',BASES['development'],2,CANDIDATES);qs=rows(GEN/'development_packets.jsonl');export(ss,'development',GEN)
 faults=[];trials=balanced(BASES['development'],2)
 for name in ['missing','duplicate','S2','null_histogram','key','action','null_block']:
  a=copy.deepcopy(qs);b=copy.deepcopy(ss)
  if name=='missing':a.pop();b.pop()
  elif name=='duplicate':a[-1]=copy.deepcopy(a[0]);b[-1]=copy.deepcopy(b[0])
  elif name=='S2':b[0]['S2']+=1
  elif name=='null_histogram':a[1]['S'][0][0]=(a[1]['S'][0][0]+1)%83
  elif name=='key':a[0]['key']['deck'][0],a[0]['key']['deck'][1]=a[0]['key']['deck'][1],a[0]['key']['deck'][0]
  elif name=='action':a[0]['key']['actions'][0][0],a[0]['key']['actions'][0][1]=a[0]['key']['actions'][0][1],a[0]['key']['actions'][0][0]
  else:a[1]['null_receipt']['P'][0],a[1]['null_receipt']['P'][1]=a[1]['null_receipt']['P'][1],a[1]['null_receipt']['P'][0]
  try:validate(a,b,CANDIDATES,trials)
  except (AssertionError,ValueError,IndexError):faults.append(name)
  else:raise AssertionError(name)
 # Score-level branch fixtures, serialized and all six arms represented.
 fake=[]
 for i in range(32):
  for a in ALL:
   for null in (False,True):
    s=copy.deepcopy(ss[0]);s.update(id=a+('_NULL' if null else ''),trial=399020000+i,control=null,language='en' if i<16 else 'fi',S2=40 if a=='LF4' else 66,E8=.20,hits={k:True for k in FLOORS},joint=True);fake.append(s)
 def verdict():return finalizer(json.loads(json.dumps(fake)),CANDIDATES,True)
 for a in CANDIDATES:
  for s in fake:
   if s['id']==a:s['S2']=81
 assert verdict()['verdict']=='NONE'
 for s in fake:
  if s['id'] in CANDIDATES:s['S2']=54
 assert verdict()['verdict']=='NONE'
 for value in [55,80]:
  for s in fake:
   if s['id'] in CANDIDATES:s['S2']=value;s['E8']=.227
  assert verdict()['verdict']=='CANDIDATE'
 for s in fake:
  if s['id'] in CANDIDATES:s['E8']=.22700001
 assert verdict()['verdict']=='PARTIAL'
 for s in fake:
  if s['id'] in CANDIDATES:s['E8']=None
 assert all(not verdict()['gates'][a]['E8'] for a in CANDIDATES)
 # Serialized joint threshold and global triangle-conflict fixtures.
 for count in (3,4):
  for a in CANDIDATES:
   for s in fake:
    if s['id']==a:
     s['E8']=.2;s['joint']=s['trial']-399020000<count
  assert all(verdict()['gates'][a]['joint_floors']==(count==4) for a in CANDIDATES)
 H=[]; S=[list(range(30)) for _ in range(9)]
 for u,v in [(0,1),(1,2),(0,2),(3,4),(4,5),(3,5)]:
  mp=list(range(30))
  if (u,v)==(3,5):mp[0],mp[1]=mp[1],mp[0]
  H.append(dict(i=u,j=v,start=0,end=30,other_start=0,other_end=30,offset=0,length=30,arrows=list(enumerate(mp))))
 tri=C.structure_count(S,H)
 assert tri['triangle_agreements']>=25 and tri['triangle_failures']>0 and not tri['hits']['triangle_agreements'] and not tri['joint']
 for s in fake:
  if s['id'] in CANDIDATES and s['trial']==399020000:
   s['triangle_agreements']=tri['triangle_agreements'];s['triangle_failures']=tri['triangle_failures'];s['hits']['triangle_agreements']=tri['hits']['triangle_agreements'];s['joint']=False
 assert not verdict()['cells']['TC5']['six_floors']['triangle_agreements']==32
 # Real replay uses the identical stage name, preserving stage-dependent source and null seeds.
 d=GEN/'development_rebuild';d.mkdir();stage('development',BASES['development'],2,CANDIDATES,d,False);export(rows(d/'development_scores.jsonl'),'development',d)
 names=['packets.jsonl','scores.jsonl','tables.json','final.json','bootstrap.json','report.md']
 for name in names:assert (GEN/('development_'+name)).read_bytes()==(d/('development_'+name)).read_bytes(),name
 save('REHEARSAL.json',dict(status='PASS',rejected_faults=faults,byte_identical=names,score_boundaries=['54','55','80','81','.227','.22700001','joint3/32','joint4/32','global triangle conflict despite qualifying triangle'],triangle_fixture=tri))
 clock('development checkpoint')

if __name__=='__main__':
 save('PROTOCOL.json',dict(step=399,synthetic_only=True,arms=ALL,candidates=CANDIDATES,seed_bases=BASES,artificial=399030000,bootstrap=399200000,selection='balanced inherited trial%9<3',E8='all 32 finite required',success='S2 [55,80], E8 <= .227, joint >=4/32, no doubles, no Holm18 floor rejection',verdict='CANDIDATE all gates; PARTIAL band and lift but E8/floor failure; otherwise NONE',null='one own null, 2048 conditional proposals',alpha=.05/3))
 # Provisional seal enables development; final seal after the complete rehearsal.
 seal();rehearsal()
