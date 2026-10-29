"""Step 342 synthetic study, serial worker and deterministic tables."""
import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[v]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import sys;sys.dont_write_bytecode=True
import json,hashlib,math,random,subprocess,time,datetime,copy,bisect
from pathlib import Path
from fractions import Fraction
from scalars342 import measure
from inference342 import sign_test,holm,containment
from validator342 import ARMS,Invalid,validate,verify_scores,compare_regeneration
ROOT=Path(__file__).resolve().parents[1].parent; OUT=Path(__file__).resolve().parent; GEN=OUT/'generated';GEN.mkdir(exist_ok=True)
ITEMS=('flatness','b','bc','T_b','T_bc','EW_b','F_early','F_late','log_rate_slope','R_early_over_R_flat')
TARGET=(155.4469328140214,110.9041095890411,92.26900584795321,7116.508650519031,6863.093117408906,.08782557042401293,.06060606060606061,.5151515151515151,.010473108393564188,.4958886780518659)
START=datetime.datetime.fromisoformat('2026-10-29T22:22:33+00:00')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds(); q={'stage':stage,'utc':now.isoformat(),'elapsed_seconds':elapsed,'limit_seconds':10800}
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
 print(json.dumps(q),flush=True)
 if elapsed>=9600:raise RuntimeError('delivery reserve reached')
def balanced(start,n):
 langs=[[],[]]; x=start
 while min(map(len,langs))<n//2:
  j=0 if x%9<3 else 1
  if len(langs[j])<n//2:langs[j].append(x)
  x+=1
 return [x for pair in zip(*langs) for x in pair]
def write(path,x):path.write_text(json.dumps(x,indent=2,allow_nan=False,default=convert)+'\n')
def convert(x):
 if isinstance(x,Fraction):return float(x)
 raise TypeError(str(type(x)))
def safe(x):
 if isinstance(x,float) and not math.isfinite(x):return 'inf' if x>0 else '-inf'
 if isinstance(x,Fraction):return {'numerator':x.numerator,'denominator':x.denominator}
 if isinstance(x,dict):return {str(k):safe(v) for k,v in x.items()}
 if isinstance(x,(list,tuple)):return [safe(v) for v in x]
 return x
def rows(path):return [json.loads(x) for x in path.read_text().splitlines() if x]
def generate(ids,name):
 jobs=[dict(id=a,trial=t,stage='step342',make_null=True) for t in ids for a in ARMS]; src=GEN/(name+'_jobs.json');dst=GEN/(name+'_packets.jsonl')
 src.write_text(json.dumps(jobs)+'\n');
 if dst.exists():raise FileExistsError(dst)
 env=os.environ.copy();env.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',EDIT_NAMESPACE='271000000',TMPDIR=str(GEN),XDG_CACHE_HOME=str(GEN))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),str(src),str(dst),str(START.timestamp()+9600)],env=env,check=True)
 return dst
def detector(path):
 r=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'detect342.cjs'),str(path)],capture_output=True,text=True,check=True);return json.loads(r.stdout)
def output_scores(got,path):
 scores={k:measure(q['S'],q['H']) for k,q in got.items()};encoded=[{'trial':k[0],'arm':k[1],'control':k[2],'score':safe(v)} for k,v in sorted(scores.items())];write(path,encoded); return scores
def uns(v):
 if isinstance(v,dict):
  if set(v)=={'numerator','denominator'}:return Fraction(v['numerator'],v['denominator'])
  return {k:uns(x) for k,x in v.items()}
 if isinstance(v,str) and v in ('inf','-inf'):return math.inf if v=='inf' else -math.inf
 return v
def reload_scores(path):return {(x['trial'],x['arm'],x['control']):uns(x['score']) for x in json.loads(path.read_text())}
def auc(a,b):
 a=[float(x) for x in a if x is not None];b=sorted(float(x) for x in b if x is not None)
 if not a or not b:return None
 return sum((bisect.bisect_left(b,x)+bisect.bisect_right(b,x))/2 for x in a)/(len(a)*len(b))
def value(scores,t,a,c,item):return scores[t,a,c][item]
def group_resample(ids,r):
 en=[t for t in ids if t%9<3];fi=[t for t in ids if t%9>=3]; n=len(ids)//2
 return [r.choice(en) for _ in range(n)]+[r.choice(fi) for _ in range(n)]
def tables(ids,scores,got,bootstrap=1000):
 result=[];rng=random.Random(342921); boots=[group_resample(ids,rng) for _ in range(bootstrap)]
 for a in ARMS:
  for item,target in zip(ITEMS,TARGET):
   original=[value(scores,t,a,False,item) for t in ids];null=[value(scores,t,a,True,item) for t in ids]
   z=sign_test(zip(original,null));z.update(arm=a,item=item,target=target,auc=auc(original,null))
   bs=[auc([value(scores,t,a,False,item) for t in b],[value(scores,t,a,True,item) for t in b]) for b in boots]
   bs=sorted(v for v in bs if v is not None);z['auc_bootstrap95']=[bs[max(0,math.ceil(.025*len(bs))-1)],bs[math.ceil(.975*len(bs))-1]] if bs else None
   z['original']=containment(original,target);z['null']=containment(null,target)
   z['partitions']=[{'original':containment([value(scores,t,a,False,item) for t in ids[j:j+32]],target),'null':containment([value(scores,t,a,True,item) for t in ids[j:j+32]],target)} for j in range(0,len(ids),32)]
   strata={}
   for t in ids:
    q=got[t,a,False]; key=q['language']+'/'+str(q['book']['id']);strata.setdefault(key,[]).append(t)
   z['strata']={k:{'n':len(v),'original':containment([value(scores,t,a,False,item) for t in v],target),'null':containment([value(scores,t,a,True,item) for t in v],target)} for k,v in sorted(strata.items())}
   result.append(z)
 adjusted=holm([x['p'] for x in result])
 for z,p in zip(result,adjusted):z['holm']=p
 return result
def power(ids,scores,nboot=1000):
 r=random.Random(342810); hits=[0]*40
 en=[t for t in ids if t%9<3];fi=[t for t in ids if t%9>=3]
 for _ in range(nboot):
  sample=[r.choice(en) for _ in range(64)]+[r.choice(fi) for _ in range(64)];ps=[]
  for a in ARMS:
   for item in ITEMS:ps.append(sign_test((value(scores,t,a,False,item),value(scores,t,a,True,item)) for t in sample)['p'])
  for j,p in enumerate(holm(ps)):hits[j]+=p<=.01
 return [{'arm':a,'item':i,'hits':h,'draws':nboot,'power':h/nboot} for (a,i),h in zip(((a,i) for a in ARMS for i in ITEMS),hits)]
def digest(path):
 b=path.read_bytes();return {'path':str(path.relative_to(OUT)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def exports(ids,name):
 path=generate(ids,name); data=rows(path);got=validate(data,ids);det=detector(path);scorepath=GEN/(name+'_scores.json');scores=output_scores(got,scorepath);verify_scores(got,reload_scores(scorepath));return path,got,scores,det
def barrier(suffix):
 clock('barrier_start');ids=balanced(342000000,2);p,got,scores,det=exports(ids,'barrier'+suffix);re=generate(ids,'barrier_rebuild'+suffix);fresh=rows(re);compare_regeneration(rows(p),fresh)
 tests=[];base=rows(p); base_scores=scores
 def expect(name,fn,origin):
  try:fn()
  except Invalid as e:
   if str(e)!=origin:raise AssertionError((name,'wrong origin',str(e),origin))
   tests.append({'fixture':name,'validator':str(e),'passed':True});return
  raise AssertionError((name,'not rejected'))
 def check(records):
  fixture=GEN/('fault_'+str(len(tests))+'_'+suffix+'.jsonl');fixture.write_text(''.join(json.dumps(x)+'\n' for x in records));return finalizer(fixture,ids,'fault_'+str(len(tests))+'_'+suffix,bootstrap=1)
 expect('missing_packet',lambda:check(base[:-1]),'missing_packet')
 expect('duplicate_packet',lambda:check(base+[base[0]]),'duplicate_packet')
 bad=copy.deepcopy(scores);first=next(iter(bad));bad[first]['b']+=1
 # The faulty scalar is saved and reloaded to model a rehashed incorrect score export.
 fake=GEN/'barrier_wrong_scores.json';write(fake,[{'trial':k[0],'arm':k[1],'control':k[2],'score':safe(v)} for k,v in sorted(bad.items())]);digest(fake)
 expect('rehash_wrong_scalar',lambda:finalizer(p,ids,'badscore_'+suffix,bootstrap=1,supplied_scores=fake),'scalar_counts')
 x=copy.deepcopy(base);par=x[0];nu=x[1];protected=set()
 for h in par['H']:
  for i,t in ((h['i'],h['start']),(h['j'],h['other_start'])):
   protected.update((i,t+j) for j in range(h['length']))
 from collections import Counter
 found=False
 for i,t in sorted(protected):
  for j in range(len(nu['S'][i])):
   if nu['S'][i][t]!=nu['S'][i][j]:
    nu['S'][i][t],nu['S'][i][j]=nu['S'][i][j],nu['S'][i][t];found=True;break
  if found:break
 assert found and all(Counter(a)==Counter(b) for a,b in zip(par['S'],nu['S']))
 expect('protected_block_histogram_preserved',lambda:check(x),'protected_block')
 x=copy.deepcopy(base);nu=x[1];choice=None
 for i,row in enumerate(nu['S']):
  for t in range(26,len(row)-1):
   if (i,t) in protected:continue
   for v in range(83):
    if v not in (row[t-1],row[t],row[t+1]):choice=(i,t,v);break
   if choice:break
  if choice:break
 assert choice;i,t,v=choice;nu['S'][i][t]=v
 from validator342 import shape
 shape(nu['S'])
 for h in par['H']:
  for bi,st in ((h['i'],h['start']),(h['j'],h['other_start'])):
   assert all(nu['S'][bi][st+j]==nu['null_receipt']['P'][par['S'][bi][st+j]] for j in range(h['length']))
 expect('histogram_only',lambda:check(x),'histogram')
 x=copy.deepcopy(base);x[0]['pt'][0][0]=(x[0]['pt'][0][0]+1)%len(x[0]['key']['read'])
 expect('physical_reencryption',lambda:check(x),'physical_reencrypt')
 # Preserve histogram and blocks while swapping an unprotected opening site.
 x=copy.deepcopy(base);nu=x[1];chosen=None
 for i,s in enumerate(nu['S']):
  for t in range(min(24,len(s))):
   if (i,t) in protected:continue
   for j in range(30,len(s)):
    if (i,j) not in protected and s[t]!=s[j]:chosen=(i,t,j);break
   if chosen:break
  if chosen:break
 assert chosen;i,t,j=chosen;nu['S'][i][t],nu['S'][i][j]=nu['S'][i][j],nu['S'][i][t]
 expect('opening_mutation',lambda:check(x),'protected_opening')
 x=copy.deepcopy(base);nu=x[1];chosen=None
 for i,row in enumerate(nu['S']):
  for t in range(26,len(row)-1):
   if (i,t) in protected:continue
   for j in range(26,len(row)):
    if j!=t and (i,j) not in protected and row[j]==row[t-1] and row[j]!=row[t]:chosen=(i,t,j);break
   if chosen:break
  if chosen:break
 assert chosen;i,t,j=chosen;nu['S'][i][t],nu['S'][i][j]=nu['S'][i][j],nu['S'][i][t]
 expect('adjacent_double',lambda:check(x),'doubles')
 # A separately regenerated valid full physical packet is substituted, retaining identity.
 other=generate(balanced(342000100,2),'barrier_alternate'+suffix);alternate=rows(other);x=copy.deepcopy(base)
 for j in range(8):x[j]=copy.deepcopy(alternate[j]);x[j]['trial']=base[j]['trial']
 fault=GEN/('fault_seed_'+suffix+'.jsonl');fault.write_text(''.join(json.dumps(q)+'\n' for q in x))
 expect('complete_physical_seed_substitution',lambda:finalizer(fault,ids,'fault_seed_'+suffix,bootstrap=1,replay=re),'seed_regeneration')
 # Shared score function must preserve rational ties, missing and infinite states.
 from inference342 import sign_test,containment
 assert sign_test([(1,1)]*128)['ties']==128
 assert containment([None,math.inf,0],0)['infinite']==1
 assert containment(list(range(1,41)),1)['contains'] and containment(list(range(1,41)),39)['contains'] and not containment(list(range(1,41)),40)['contains']
 assert sign_test([(math.inf,math.inf),(None,0)])['ties']==1
 tests.append({'fixture':'all_ties_missing_infinity','validator':'inference helpers','passed':True})
 write(OUT/'BARRIER.json',{'status':'ISOLATED_FAULTS_PASS','tests':tests,'detector':det,'packet_count':len(base),'limitations':['edge-state carriers and full reconstruction are checked separately by edge and route stages'], 'seed_replay':'complete regenerated physical packet fields compared semantically'})
 clock('barrier_end');return tests

def render(table):
 lines=['# Step 342 inference table','', '|Arm|Item|+/−/tie/missing|Holm p|AUC|Original coverage|Null coverage|','|---|---|---:|---:|---:|---:|---:|']
 for z in table:
  lines.append('|%s|%s|%d/%d/%d/%d|%.8g|%s|%s|%s|'%(z['arm'],z['item'],z['positive'],z['negative'],z['ties'],z['missing'],z['holm'],str(z['auc']),str(z['original']['contains']),str(z['null']['contains'])))
 return '\n'.join(lines)+'\n'
def finalizer(path,ids,prefix,bootstrap=1000,supplied_scores=None,replay=None):
 records=rows(path);got=validate(records,ids)
 if replay is not None:compare_regeneration(records,rows(replay))
 det=detector(path);scorepath=GEN/(prefix+'_scores.json') if supplied_scores is None else supplied_scores
 if supplied_scores is None:output_scores(got,scorepath)
 scores=reload_scores(scorepath);verify_scores(got,scores)
 table=tables(ids,scores,got,bootstrap);encoded=safe(table);tp=GEN/(prefix+'_table.json');rp=GEN/(prefix+'_report.md');write(tp,encoded);rp.write_text(render(table));return got,scores,table,det,tp,rp

def route_rehearsal():
 clock('full_route_rehearsal_start');ids=balanced(342000000,2);p=GEN/'barrier2_packets.jsonl';got,s,t,d,tp,rp=finalizer(p,ids,'barrier_route'); got2,s2,t2,d2,tp2,rp2=finalizer(GEN/'barrier_rebuild2_packets.jsonl',ids,'barrier_route_rebuild')
 assert tp.read_bytes()==tp2.read_bytes() and rp.read_bytes()==rp2.read_bytes() and len(t)==40
 assert all(sign_test((value(s,x,a,False,i),value(s,x,a,False,i)) for x in ids)['p']==1 for a in ARMS for i in ITEMS)
 write(OUT/'ROUTE_REHEARSAL.json',{'table_rows':len(t),'records':len(got),'score_reload':True,'table_and_report_byte_identical':True,'detector':d,'self_pairs_no_difference':True,'files':[digest(tp),digest(rp)]})
 clock('full_route_rehearsal_end')

def edge_rehearsal():
 from edge_fixture342 import make
 clock('edge_fixtures_start');base=rows(GEN/'barrier2_packets.jsonl')[0];ids=balanced(342000000,2);allrows=[];facts=[]
 for trial,mode in zip(ids,('none','infinite')):
  S,pt,attempts=make(base['key'],mode);q=copy.deepcopy(base);q['S']=S;q['pt']=pt;q['trial']=trial;q['language']='en' if trial%9<3 else 'fi';raw=GEN/('edge_'+mode+'_raw.json');out=GEN/('edge_'+mode+'_detected.json');write(raw,q)
  subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'edge_detector342.cjs'),str(raw),str(out)],check=True);q=json.loads(out.read_text());m=measure(q['S'],q['H'])
  assert (m['counts']==[0,0,0,0] and m['R_early_over_R_flat'] is None) if mode=='none' else (m['counts']==[1,1,0,0] and m['R_early_over_R_flat']==math.inf)
  # Labels 2, 13 and 17 appear as ordinary integer histogram keys; protected spans retain exact endpoint semantics.
  for a in ARMS:
   original=copy.deepcopy(q);original['id']=a;original.pop('parent_id',None);original.pop('control',None);allrows.append(original)
   null=copy.deepcopy(original);null.update(id=a+'_NULL',parent_id=a,control=True,null_receipt={'P':list(range(83))});null.pop('pt',None);null.pop('key',None);allrows.append(null)
  facts.append({'mode':mode,'attempts':attempts,'counts':m['counts'],'ratio':safe(m['R_early_over_R_flat']),'physical_shape':True})
 path=GEN/'edge_packets.jsonl';path.write_text(''.join(json.dumps(q)+'\n' for q in allrows));got,scores,table,det,tp,rp=finalizer(path,ids,'edge_route',bootstrap=1000)
 assert all(x['ties']+x['missing']==2 for x in table)
 write(OUT/'EDGE_FIXTURES.json',{'fixtures':facts,'records':len(got),'table_rows':len(table),'detector':det,'production_finalizer':True,'identical_self_nulls':True})
 clock('edge_fixtures_end')
def freeze_protocol():
 clock('prepilot_freeze');pilot=balanced(342010000,16);main=balanced(342100000,128)
 protocol={'status':'predeclared','arms':ARMS,'items':dict(zip(ITEMS,TARGET)),'pilot_ids':pilot,'main_ids':main,'language':'trial modulo 9: 0,1,2 EN; others FI','source':'271 A+BE3, EDIT_NAMESPACE 271000000; 304 key factories','null':'2048 proposals, step342-block-null-v1, finite conditional control','tests':'40 two-sided paired exact signs; exact ties removed, missing removed, infinities ordered, Holm across all 40 at .01; independent fair nonzero signs assumed','coverage':'central 95 nearest rank, full cohort and consecutive balanced 32-group partitions; not per-packet','power':'1000 whole-group language-stratified bootstrap projections to 128; at least one of 40 Holm power >= .80','forecast':'twice end-to-end pilot generation, scoring, validation, full regeneration and reconstruction, scaled 128/16, within delivery reserve','invariants':['original physical decode/re-encryption','null block mapping, histogram, openings/forks, no doubles','flatness, b and EW_b tie','self-pairs have no nonzero signs'],'no_eye_input':True,'recovery_gate_credit':False}
 write(OUT/'PROTOCOL.json',protocol)
 files=['study342.py','scalars342.py','inference342.py','validator342.py','detect342.cjs','edge_detector342.cjs','edge_fixture342.py','worker.cjs','source.cjs','tc109.cjs','encoders.cjs','block_null.cjs','ACCESS.json','PROTOCOL.json','DEPENDENCY_PINS.json']
 pins=[digest(OUT/x) for x in files];write(OUT/'CODE_SEAL.json',{'files':pins,'created':datetime.datetime.now(datetime.timezone.utc).isoformat()})
def check_seal():
 seal=json.loads((OUT/'CODE_SEAL.json').read_text())
 for x in seal['files']:assert digest(OUT/x['path'])==x,'code pin mismatch '+x['path']
def run_pilot():
 clock('pilot_start');check_seal();ids=json.loads((OUT/'PROTOCOL.json').read_text())['pilot_ids'];start=time.monotonic();p=generate(ids,'pilot');got,scores,table,det,tp,rp=finalizer(p,ids,'pilot')
 re=generate(ids,'pilot_rebuild');got2,scores2,table2,det2,tp2,rp2=finalizer(re,ids,'pilot_rebuild');compare_regeneration(rows(p),rows(re));assert rows(p)==rows(re) and tp.read_bytes()==tp2.read_bytes() and rp.read_bytes()==rp2.read_bytes()
 self_ok=all(sign_test((value(scores,t,a,False,i),value(scores,t,a,False,i)) for t in ids)['positive']==0 and sign_test((value(scores,t,a,False,i),value(scores,t,a,False,i)) for t in ids)['negative']==0 for a in ARMS for i in ITEMS)
 ties_ok=all(value(scores,t,a,False,i)==value(scores,t,a,True,i) for t in ids for a in ARMS for i in ('flatness','b','EW_b'))
 proj=power(ids,scores,1000);elapsed=time.monotonic()-start;forecast=2*elapsed*8;remaining=9600-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds();eligible=sum(x['power']>=.8 for x in proj);passed=bool(eligible and self_ok and ties_ok and forecast<remaining)
 data={'status':'PASS' if passed else 'PILOT_STOP','groups':len(ids),'languages':{'en':8,'fi':8},'records':len(got),'projection_draws':1000,'power_ge_80':eligible,'self_pair_clean':self_ok,'invariant_ties':ties_ok,'physical_null_detector_pass':True,'replay_full_records_and_tables_identical':True,'elapsed_end_to_end_seconds':elapsed,'conservative_2x_scaled_forecast_seconds':forecast,'remaining_before_delivery_reserve_seconds':remaining,'forecast_includes':'generation, validation, scoring, whole-group AUC bootstrap, replay and reconstruction; pilot power calculation excluded','attainable_floors':[{'arm':x['arm'],'item':x['item'],'pilot':x['attainable_floor'],'at_128_nonzero':2**-127,'holm_first_at_128':40*2**-127} for x in table],'projection':proj,'plugin_caveat':'16-group plug-in estimate, not assurance or exchangeability proof'}
 write(OUT/'PILOT_GATE.json',safe(data));write(OUT/'PILOT_ROWS.json',safe(table));write(OUT/'PILOT_SEAL.json',{'files':[digest(p),digest(tp),digest(rp),digest(GEN/'pilot_scores.json')]});clock('pilot_end')
def run_main():
 clock('main_start');check_seal();assert json.loads((OUT/'PILOT_GATE.json').read_text())['status']=='PASS';ids=json.loads((OUT/'PROTOCOL.json').read_text())['main_ids'];p=generate(ids,'main');got,scores,table,det,tp,rp=finalizer(p,ids,'main');
 assert all(value(scores,t,a,False,i)==value(scores,t,a,True,i) for t in ids for a in ARMS for i in ('flatness','b','EW_b'))
 (OUT/'MAIN_ROWS.json').write_bytes(tp.read_bytes());(OUT/'MAIN_REPORT.md').write_bytes(rp.read_bytes());write(OUT/'MAIN_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'groups':len(ids),'records':len(got),'detector':det,'files':[digest(p),digest(GEN/'main_scores.json'),digest(OUT/'MAIN_ROWS.json'),digest(OUT/'MAIN_REPORT.md')]});clock('main_sealed')
def replay():
 clock('replay_start');check_seal();protocol=json.loads((OUT/'PROTOCOL.json').read_text());receipts={}
 for stage,key in (('pilot','pilot_ids'),('main','main_ids')):
  ids=protocol[key];p=generate(ids,stage+'_clean');got,s,t,det,tp,rp=finalizer(p,ids,stage+'_clean');old=GEN/(stage+'_packets.jsonl');compare_regeneration(rows(old),rows(p));assert rows(old)==rows(p)
  for suffix in ('scores.json','table.json','report.md'):
   assert (GEN/(stage+'_'+suffix)).read_bytes()==(GEN/(stage+'_clean_'+suffix)).read_bytes(),stage+' '+suffix
  receipts[stage]={'groups':len(ids),'records':len(got),'full_semantic_records_equal':True,'scores_tables_reports_byte_equal':True,'detector':det,'clean_packet':digest(p)}
 write(OUT/'CLEAN_REPLAY.json',receipts);clock('replay_end')
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='barrier':barrier(sys.argv[2])
 elif cmd=='route':route_rehearsal()
 elif cmd=='edges':edge_rehearsal()
 elif cmd=='freeze':freeze_protocol()
 elif cmd=='pilot':run_pilot()
 elif cmd=='main':run_main()
 elif cmd=='replay':replay()
