#!/usr/bin/env python3
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import census as C, physical_new as P
import collections,copy,datetime,hashlib,json,math,pathlib,subprocess,sys,time
O=C.O;GEN=O/'generated';GEN.mkdir(exist_ok=True);ST=C.STAGES
START=datetime.datetime.fromisoformat('2026-10-29T20:57:50+00:00')
def clock(stage):
 t=datetime.datetime.now(datetime.timezone.utc);used=(t-START).total_seconds();assert used<10800,(stage,used);row={'stage':stage,'utc':t.isoformat(),'charged_seconds':used,'remaining_seconds':10800-used}
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 print(json.dumps(row),flush=True)
def write(p,obj):p.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
def hashfile(p):
 b=p.read_bytes();return {'path':str(p.relative_to(O)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def expected():
 inv=json.loads((O/'INVENTORY.json').read_text());return [(s,a,t) for s,seq in inv['identities'].items() for a,t,control in seq if not control]
def all_originals():
 rows=[]
 for stage in ST:
  groups={}
  for q in C.load(stage):
   if q['control']:continue
   C.verify(q);groups.setdefault(q['trial'],(q['source_hash'],q['base_key_hash']));assert groups[q['trial']]==(q['source_hash'],q['base_key_hash']);rows.append(q)
 actual=[(q['stage'],q['id'],q['trial']) for q in rows];assert len(actual)==len(set(actual)) and set(actual)==set(expected());return rows
def detect_many(rows):
 # Exactly one computational child; parent blocks while child computes.
 data=''.join(json.dumps(q['S'],separators=(',',':'))+'\n' for q in rows)
 p=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'detect.cjs')],input=data,text=True,capture_output=True,check=True)
 lines=p.stdout.splitlines();assert len(lines)==len(rows);return [json.loads(x) for x in lines]
def records(qs,physical=True):
 hs=detect_many(qs);out=[]
 for q,h in zip(qs,hs):
  z=C.score(q,h)
  if physical:z['physical_characters']=P.verify(q)
  out.append(z)
 return out
def dump(path,rows):
 with path.open('w') as f:
  for r in rows:f.write(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n')
def read(path):return [json.loads(l) for l in path.open()]
def norm(z):
 for a in [z,z['dropped'],z['d24']]:a['run_hist']={int(k):v for k,v in a['run_hist'].items()}
 return z
def loadclosed(path):return [norm(z) for z in read(path)]
def compare_adapter(z):
 b={k:z[k] for k in ('S2','E8','lag_counts','opportunities','bins','bin_opportunities','D66','Lmax','N4','N8','RF','run13','returns64')};b.update(zip(('F_early','F_late','log_rate_slope','R_early_over_R_flat'),z['marginals']));return b
def adapt(z):
 d={k:z[k] for k in ('flatness','b','bc','T_b','T_bc','EW_b','doubles','C6','mask_template')};d.update(compare_adapter(z));d['dropped']=compare_adapter(z['dropped']);d.update(z['floor']['values']);d.update({k:z['floor'][k] for k in ('closure_status','triangle_failures','hits','joint')});d.update({k:z['identity'][k] for k in ('id','trial','stage','language','book')});d['control']=False
 d['corner']=z['b']>=110.904 and z['S2']<=66;d['triple']=d['corner'] and z['C6']>=32.5091324;d['onset_corner']=d['triple'] and z['E8'] is not None and z['E8']<=.227;d['onset_exact']=d['triple'] and z['E8'] is not None and z['E8']<=15/66
 return d
def compare(old,new,path='',differences=None):
 if differences is None:differences=[]
 if isinstance(old,dict) and isinstance(new,dict):
  for k in sorted(old.keys()|new.keys()):
   if k not in old or k not in new:differences.append((path+'/'+k,'absent'));continue
   compare(old[k],new[k],path+'/'+k,differences)
 elif isinstance(old,list) and isinstance(new,list):
  if len(old)!=len(new):differences.append((path,'length'))
  else:
   for i,(a,b) in enumerate(zip(old,new)):compare(a,b,path+'/'+str(i),differences)
 elif isinstance(old,(int,float)) and not isinstance(old,bool) and isinstance(new,(int,float)) and not isinstance(new,bool):
  if not math.isclose(old,new,rel_tol=1e-11,abs_tol=1e-10):differences.append((path,old,new))
 elif old!=new:differences.append((path,old,new))
 return differences
def historical(rows):
 by={(x['identity']['stage'],x['identity']['id'],x['identity']['trial']):x for x in rows};out=[];schemas=set();checked=0
 for s in ST:
  for line in (C.OLD/(s+'_scores.jsonl')).open():
   old=json.loads(line)
   if old['control']:continue
   key=(s,old['id'],old['trial']);assert key in by;new=adapt(by[key]);delta=compare(old,new);schemas.update(old.keys());checked+=1
   if delta:out.append({'identity':key,'differences':delta})
 assert checked==len(by)==544
 return {'originals':checked,'different_packets':len(out),'mismatches':out,'historical_fields':sorted(schemas),'scope':'All historical score fields, including dropped-E1/W1 nested fields; numeric tolerance 1e-10 absolute or 1e-11 relative.'}
def report(table):
 lines=['# Saved-packet shape tables','', 'Each row is a stage/arm/language stratum. Ranges are empirical order-statistic central ranges; event intervals are conditional binomial intervals for groups, with no cross-stage pooling.','', '| stage / arm / language | n | E8 median | pooled E8 | S2 median | b median | C6 median | six floor hits | joint | max run | exact-13 groups | at-least-13 groups | mask groups |','|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|']
 for name,z in table.items():
  if name.split('/')[1] not in ('K0','TB3','LF4','DS8'):continue
  def med(k):return z['packet_distributions'][k]['median']
  def fmt(x):return 'NA' if x is None else f'{x:.4g}'
  event=z['events'];lines.append(f"| {name} | {z['n']} | {fmt(med('E8'))} | {fmt(z['pooled_E8'])} | {fmt(med('S2'))} | {fmt(med('b'))} | {fmt(med('C6'))} | {'/'.join(str(z['floor_hits'][k]) for k in C.NAMES)} | {event['six_joint']['count']} | {z['max_run']} | {event['exact13']['count']} | {event['atleast13']['count']} | {event['mask']['count']} |")
 return '\n'.join(lines)+'\n'
def validate_tests():
 assert C.tests()=='PASS'
 # Each marginal has a known finite value; four bins have equal opportunity.
 bits=[]
 for block,n in zip((4,4,8,16),(2,1,2,8)):bits+=([1]*n+[0]*(block-n))
 z=C.summarize([{'bits':bits+[None]*32}]);m=z['marginals'];assert math.isclose(m[0],2/13) and math.isclose(m[1],8/13) and math.isclose(m[3],(2/4)/(11/28)/((8/16)/(3/12)))
 x=[2.5,6.5,12.5,24.5];w=[4,4,8,16];y=[math.log((n+.5)/o) for n,o in zip((2,1,2,8),w)];W=sum(w);slope=(W*sum(w[i]*x[i]*y[i] for i in range(4))-sum(w[i]*x[i] for i in range(4))*sum(w[i]*y[i] for i in range(4)))/(W*sum(w[i]*x[i]**2 for i in range(4))-sum(w[i]*x[i] for i in range(4))**2);assert abs(slope-m[2])<1e-14
 # Independent naive window oracle on a short synthetic pair.
 s=[[(i%7) for i in range(30)],[(i%7+8) for i in range(30)]];a=detect_many([{'S':s}])[0];b=C.direct_detector(s);assert a==b
 # Per-packet median and pooled event semantics have distinct expected values.
 assert statistics_median([0.,.5,1.,1.])==.75
 return {'masks':sum(2**n for n in range(10)),'run_cases':['exact13','17','broken','clipped64','interrupted'], 'marginals':4,'small_detector_oracle':'PASS','median':'PASS'}
def statistics_median(xs):
 import statistics
 return statistics.median(xs)
def pilot():
 clock('before pilot');t=time.monotonic();qs=all_originals();selected=[];seen=set()
 for q in qs:
  k=(q['stage'],q['id'],q['language'])
  if k not in seen:seen.add(k);selected.append(q)
 scores=records(selected,True);exp=[(q['stage'],q['id'],q['trial']) for q in selected];tmp=GEN/'pilot_records.jsonl';dump(tmp,scores);loaded=loadclosed(tmp);C.audit_identity(loaded,exp);tables=C.summarize_groups(loaded,exp);assert len(tables)==len(scores)
 for transform in ('duplicate','missing','identity','valid_hash_semantic'):
  altered=copy.deepcopy(loaded)
  if transform=='duplicate':altered[0]=copy.deepcopy(altered[1])
  if transform=='missing':altered.pop()
  if transform=='identity':altered[0]['identity']['trial']+=1
  if transform=='valid_hash_semantic':altered[0]['lag_counts'][0]+=1
  dump(GEN/'altered.jsonl',altered);h=hashfile(GEN/'altered.jsonl');assert len(h['sha256'])==64
  try:C.summarize_groups(loadclosed(GEN/'altered.jsonl'),exp)
  except (AssertionError,KeyError,ValueError):pass
  else:raise AssertionError('accepted corruption '+transform)
 assert len(report(tables))>100
 # Exercise comparator on synthetic old-style values without reading old values.
 assert not compare(adapt(loaded[0]),adapt(loaded[0]));assert compare({'S2':1},{'S2':2});assert compare({'x':1},{})
 elapsed=time.monotonic()-t;forecast=elapsed*544/len(selected)*2
 res={'status':'PASS','selected':[z['identity'] for z in loaded],'count':len(selected),'seconds':elapsed,'forecast_main_plus_clean_seconds':forecast,'corruptions_rejected':['duplicate','missing','identity','rehashed semantic counter'],'adapter_synthetic':'PASS','report':'PASS'}
 assert forecast < (10800-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()-1200)
 write(O/'PILOT_CHECK.json',res);clock('pilot checkpoint');return res

def main_run():
 clock('before main');qs=all_originals();rows=records(qs,True);p=GEN/'records.jsonl';dump(p,rows);rows=loadclosed(p);C.audit_identity(rows,expected());table=C.summarize_groups(rows,expected());write(GEN/'tables.json',table);(GEN/'table_report.md').write_text(report(table));write(O/'NEW_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'records':hashfile(p),'tables':hashfile(GEN/'tables.json'),'report':hashfile(GEN/'table_report.md'),'scope':'All original packet and pair fields, all stratum tables; historical scores opened only after this seal','preseal_exposures':'Historical H array lengths, as documented; physical checks preceded planned barrier.'});clock('main seal checkpoint')
 # Only now read numerical historical streams.
 comp=historical(rows);write(GEN/'comparison.json',comp);clock('historical comparison checkpoint')
 clean=GEN/'clean';clean.mkdir(exist_ok=True);again=C.summarize_groups(loadclosed(p),expected());write(clean/'tables.json',again);(clean/'table_report.md').write_text(report(again));assert (clean/'tables.json').read_bytes()==(GEN/'tables.json').read_bytes() and (clean/'table_report.md').read_bytes()==(GEN/'table_report.md').read_bytes();write(O/'VALIDATION.json',{'status':'PASS','packets':len(rows),'physical_characters':sum(z['physical_characters'] for z in rows),'clean_table_bytes_identical':True,'historical_packets_compared':comp['originals'],'historical_different_packets':comp['different_packets']});clock('clean reconstruction checkpoint')
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='test':print(json.dumps(validate_tests()))
 elif cmd=='pilot':pilot()
 elif cmd=='main':main_run()
 else:raise ValueError(cmd)
