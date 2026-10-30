#!/Users/vycdev/eyeloop/venv/bin/python
import collections,datetime,hashlib,json,os,pathlib,shutil,subprocess,sys,time
import measure690 as m,consumer690 as c,raw_audit690 as a
ROOT=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle');OUT=m.D;G=m.G
FOLDERS={'644':'r63_held_out_card_20261030','661':'repeat_map_delay_tension_20261030'}
ARMS={'644':['K0','R_6_3','R_6_3_NULL','LF4_TC6','QT_TC6_3','R_4_3','R_8_0'],'661':['K0','R_6_3','R_8_0','R_6_2','R_4_3']}
BOOKS=[1400,1342,5186,11940,13691,13920,36190,7000,45046]
START=datetime.datetime.fromisoformat('2026-10-30T11:45:27+00:00')
def clock(s):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':s,'utc':now.isoformat(),'elapsed_seconds':elapsed})+'\n')
 if elapsed>9600:raise TimeoutError('delivery reserve')
 return elapsed

def physical(p,orig):
 if p['id']=='R_6_3_NULL':
  assert p['parent_id']=='R_6_3';P=p['null_receipt']['P'];assert sorted(P)==list(range(83))
  for i,(x,y) in enumerate(zip(p['S'],orig['S'])):
   ends=[]
   for j,z in enumerate(orig['S']):
    if i==j:continue
    k=0
    while k<min(len(y),len(z)) and y[k]==z[k]:k+=1
    ends.append(k)
   assert x[:max(ends)+1]==y[:max(ends)+1] and collections.Counter(x)==collections.Counter(y) and all(q!=r for q,r in zip(x,x[1:]))
  for h in orig['H']:
   for i,start in [(h['i'],h['start']),(h['j'],h['other_start'])]:assert p['S'][i][start:start+h['length']]==[P[z] for z in orig['S'][i][start:start+h['length']]]
 else:
  from second599 import verify
  verify(p)

def choose(base):
 allids=list(range(base,base+1024));selected=[]
 for rem in range(9):selected.append(next(t for t in allids if t%9==rem))
 for language in ('en','fi'):
  while sum(('en' if t%9<3 else 'fi')==language for t in selected)<9:
   selected.append(next(t for t in allids if t not in selected and ('en' if t%9<3 else 'fi')==language))
 return selected

def pilot(study):
 clock('pilot_'+study+'_before');t0=time.monotonic();folder=FOLDERS[study];src=ROOT/'results'/folder; base=int(study)*1000000+200000
 ids=choose(base); slow=[t for lang in ('en','fi') for t in ids if ('en' if t%9<3 else 'fi')==lang][:0]
 slow=[t for t in ids if t%9<3][:8]+[t for t in ids if t%9>=3][:8];regen=slow[:4]+slow[8:12]
 assert len(ids)==18 and len(set(ids))==18 and len({t%9 for t in slow})==9
 jobs=json.loads((src/'generated/main/jobs.json').read_text());wanted=[j for j in jobs if j['trial'] in set(regen)];
 # Authoritative public-book files and exact manifest pins.
 manifest=json.loads((OUT.parent/folder/'GENERATED_MANIFEST.json').read_text());pins=[]
 for ent in manifest['files']:
  if '/generated/public/' not in ent['path']:continue
  p=ROOT/ent['path'];h=hashlib.sha256(p.read_bytes()).hexdigest();assert p.stat().st_size==ent['bytes'] and h==ent['sha256'];pins.append(ent)
 assert len(pins)==9
 code=(src/'reused611/vendor/results/marathon31_delayed_commit_20261030/source.cjs').read_text();worker=(src/('worker621.cjs' if study=='644' else 'worker661.cjs')).read_text();assert 'Books.load()[q.source_trial%9]' in code and 'source_trial:trial' in worker
 ps={};rs={}
 with (src/'generated/main/packets.jsonl').open() as f,(src/'generated/main/rows.jsonl').open() as g:
  for pl,rl in zip(f,g,strict=True):
   p=json.loads(pl);r=json.loads(rl);t=p['trial']
   if t not in ids:continue
   key=(t,p['id']);assert key not in ps and p['id'] in ARMS[study] and p['book']['id']==BOOKS[t%9] and p['language']==('en' if t%9<3 else 'fi');assert p['book']['language']==p['language'];ps[key]=p;rs[key]=r
   if len(ps)==18*len(ARMS[study]):break
 assert len(ps)==18*len(ARMS[study]);setup=time.monotonic()-t0
 # Own reducers on every selected row.
 t=time.monotonic();compact=[m.reduce_packet(ps[k],rs[k]) for k in ps];reduction=time.monotonic()-t
 t=time.monotonic();dest=G/('pilot_'+study);table=c.write(compact,ARMS[study],dest);assert c.audit(compact,ARMS[study],table);consumers=time.monotonic()-t
 sys.path.insert(0,str(src/'reused611'));t=time.monotonic()
 for k,p in ps.items():physical(p,ps.get((k[0],'R_6_3')))
 physical_s=time.monotonic()-t
 # Raw fields on one original and, in 644, one null; canonical detector independently called on same sample.
 sample=[ps[(ids[0],ARMS[study][0])]]
 if study=='644':sample.append(ps[(ids[0],'R_6_3_NULL')])
 t=time.monotonic()
 for p in sample:a.audit(p,rs[(p['trial'],p['id'])])
 detector=ROOT/'results/repeat_map_delay_tension_20261030/detector661.cjs'
 env=os.environ.copy();env.update(UV_THREADPOOL_SIZE='1',TMPDIR=str(G),XDG_CACHE_HOME=str(G))
 proc=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(detector)],input=json.dumps([p['S'] for p in sample]),text=True,capture_output=True,check=True,env=env)
 assert json.loads(proc.stdout)==[p['H'] for p in sample];discovery=time.monotonic()-t
 # Regenerate eight complete source blocks in empty owned closure.
 t=time.monotonic();rep=G/('replay_'+study);rep.mkdir(exist_ok=False);shutil.copytree(src/'reused611',rep/'reused611');shutil.copytree(src/'generated/public',rep/'generated/public');workername='worker621.cjs' if study=='644' else 'worker661.cjs';shutil.copyfile(src/workername,rep/workername)
 (rep/'jobs.json').write_text(json.dumps(wanted));env.update(EDIT_NAMESPACE=study+'000000',NOITA_DATA_ROOT=str(rep/'generated/public'))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(rep/workername),str(rep/'jobs.json'),str(rep/'packets.jsonl'),str(START.timestamp()+9600)],check=True,env=env)
 replay=[json.loads(l) for l in (rep/'packets.jsonl').open()];assert len(replay)==8*len(ARMS[study]);assert all(p==ps[(p['trial'],p['id'])] and m.reduce_packet(p,rs[(p['trial'],p['id'])])==next(r for r in compact if (r['trial'],r['arm'])==(p['trial'],p['id'])) for p in replay)
 regeneration=time.monotonic()-t
 result={'study':study,'ids':ids,'slow_16':slow,'regeneration_8':regen,'packet_count':len(ps),'book_pins':pins,'setup_io_seconds':setup,'reduction_seconds':reduction,'per_carrier_seconds':reduction/len(ps),'consumers_seconds':consumers,'physical_seconds':physical_s,'raw_and_canonical_discovery_seconds':discovery,'raw_packets':len(sample),'regeneration_seconds':regeneration,'replayed_packets':len(replay),'status':'PASS'}
 (OUT/('PILOT_'+study+'.json')).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');clock('pilot_'+study+'_checkpoint');print(json.dumps(result),flush=True)
 return result
if __name__=='__main__':
 for study in ('644','661'):pilot(study)
