from census729 import *
import subprocess

def lines(path):
 with open(path) as f:
  for line in f: yield json.loads(line)
def auth(stage):
 manifest=json.loads((OLD/'GENERATED_MANIFEST.json').read_text()); m={x['path']:x for x in manifest['files']};out={}
 for part in ('jobs.json','packets.jsonl','rows.jsonl'):
  rel='results/marathon35_20261030/generated/'+stage+'/'+part;p=OLD/'generated'/stage/part;h=hashlib.sha256()
  with p.open('rb') as f:
   for chunk in iter(lambda:f.read(4*1024*1024),b''):h.update(chunk)
  assert h.hexdigest()==m[rel]['sha256'] and p.stat().st_size==m[rel]['bytes'];out[rel]={'sha256':h.hexdigest(),'bytes':p.stat().st_size}
 return out

def compare(p,r,slow=False):
 sc=C.scalar_count(p['S'],p['H']); st=C.structure_count(p['S'],p['H']);lag=slow_lags(p['S']);g=graph(p['H'])
 for name in ('passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','max_offsets'):
  assert st[name]==r[name],(p['trial'],p['id'],name,st[name],r[name])
 for name in ('doubles','b','C6'):
  assert sc[name]==r[name],(p['trial'],p['id'],name)
 assert lag==(r['lag_counts'],r['opportunities']); assert all(g[k]==r[k] for k in ('R','J','M','component_histogram'))
 d=derive(r); assert d['joint']==r['joint'] and d['corner']==r['group_corner'] and d['E']==r['E'] and d['S2']==r['S2']
 assert all((d[k+'_num']/d[k+'_den'] if d[k+'_den'] else None)==r['occupancy_'+v] for k,v in [('early','1_4'),('next','5_8')])
 if slow:
  from validate710 import bfs
  assert bfs(p['H'])==g
  h=slow_detect(p['S']);assert h==p['H'];f=slow_floors(p['S'],h)
  for k in ('passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures'):assert f[k]==r[k],(p['trial'],p['id'],k)
 return d

def replay(jobs,packets,ids,name):
 out=G/'closure'/name;out.mkdir(exist_ok=False); path=out/'jobs.json';path.write_text(json.dumps([x for x in jobs if x['trial'] in ids]))
 env=os.environ.copy();env.update(PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='710000000',NOITA_DATA_ROOT=str(G/'closure/public'),TMPDIR=str(G),XDG_CACHE_HOME=str(G))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(G/'closure/worker710.cjs'),str(path),str(out/'packets.jsonl'),str(START+9600)],env=env,check=True,timeout=max(1,START+9600-time.time()))
 generated={(p['trial'],p['id']):p for p in lines(out/'packets.jsonl')}; assert generated=={k:v for k,v in packets.items() if k[0] in ids}
 return len(generated)

def pilot():
 checkpoint('pilot_before');start=time.monotonic(); pins=auth('pilot');jobs=json.loads((OLD/'generated/pilot/jobs.json').read_text()); rs=list(lines(OLD/'generated/pilot/rows.jsonl')); # pilot also includes R_6_1; explicitly filter
 jobs=[x for x in jobs if x['id'] in ROLES[::2]]; rs=[x for x in rs if x['id'] in ROLES];by,tr,matched=join(jobs,rs,False)
 chosen=[];bookcount=collections.Counter()
 for t in matched:
  book=by[t,'K0']['book']['id']
  if bookcount[book]<2:chosen.append(t);bookcount[book]+=1
 assert len(chosen)==18 and len(bookcount)==9 and all(v==2 for v in bookcount.values())
 ps={(p['trial'],p['id']):p for p in lines(OLD/'generated/pilot/packets.jsonl') if p['trial'] in chosen and p['id'] in ROLES}
 assert len(ps)==108
 fast=slow=physical=0
 for t in chosen:
  checkpoint('pilot_block_'+str(t))
  for a in ROLES:
   p=ps[t,a];r=by[t,a];tick=time.monotonic();compare(p,r,False);fast+=time.monotonic()-tick
   tick=time.monotonic();h=slow_detect(p['S']);assert h==p['H'];f=slow_floors(p['S'],h)
   for k in ('passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures'):assert f[k]==r[k],(t,a,k)
   slow+=time.monotonic()-tick;tick=time.monotonic()
   if p['control']:S.null_verify(p,ps[t,p['parent_id']])
   else:verify(p)
   physical+=time.monotonic()-tick
 tick=time.monotonic();count=replay(jobs,ps,chosen[:8],'pilot_replay'); assert count==48
 elapsed=time.monotonic()-start
 # Scale full scalar recount by packet ratio, plus 16 slow blocks, paired replay, bootstrap and reserve; conservative doubled.
 regeneration=time.monotonic()-tick
 forecast=2*(fast*26112/108+slow*96/108+physical*3072/108+regeneration+180);remaining=START+10800-time.time();result=dict(status='PASS' if forecast+1200<remaining else 'INSUFFICIENT_TIME',excluded=True,blocks=chosen,books=dict(bookcount),carriers=108,replayed=count,elapsed_seconds=elapsed,component_seconds=dict(fast=fast,slow=slow,physical=physical,regeneration=regeneration),complete_forecast_doubled_seconds=forecast,reserve_seconds=1200,remaining_seconds=remaining,authentication=pins)
 save('PILOT.json',result);checkpoint('pilot_after');return result
if __name__=='__main__':
 p=pilot();print(json.dumps(p),flush=True)

def main():
 checkpoint('main_before');pins=auth('main');jobs=json.loads((OLD/'generated/main/jobs.json').read_text());rs=list(lines(OLD/'generated/main/rows.jsonl'));by,tr,matched=join(jobs,rs)
 # Choose by book, with 8 blocks of each language, before examining packet outcomes.
 selected=[]
 for lang in ('en','fi'):
  books=sorted({by[t,'K0']['book']['id'] for t in matched if by[t,'K0']['language']==lang}); groups=[[t for t in matched if by[t,'K0']['book']['id']==b] for b in books];i=0
  while len([t for t in selected if by[t,'K0']['language']==lang])<8:
   for group in groups:
    if i<len(group) and len([t for t in selected if by[t,'K0']['language']==lang])<8:selected.append(group[i])
   i+=1
 assert len(selected)==16 and len(set(selected))==16 and len({by[t,'K0']['book']['id'] for t in selected})==9
 seeds=selected[:4]+selected[8:12];save('PREASSIGN.json',dict(slow_blocks=selected,seed_blocks=seeds,rule='sorted books round robin separately in each language; first four per language selected for regeneration',status='FROZEN'))
 packets={};seen=set();sources={};slowcount=physical=nulls=0
 for p in lines(OLD/'generated/main/packets.jsonl'):
  k=(p['trial'],p['id']);assert k in by and k not in seen;seen.add(k);r=by[k];assert p['book']==r['book'] and p['language']==r['language'] and p['control']==r['control']
  old=sources.setdefault(p['trial'],p['source_hash']);assert old==p['source_hash']
  compare(p,r,p['trial'] in selected)
  if p['trial'] in matched:packets[k]=p
  if p['trial'] in selected:slowcount+=1
  if len(seen)%512==0:checkpoint('main_packet_'+str(len(seen)))
 assert seen==set(by) and slowcount==96
 for t in matched:
  for a in ROLES[::2]:
   verify(packets[t,a]);physical+=1;assert packets[t,a+'_NULL']['parent_id']==a;S.null_verify(packets[t,a+'_NULL'],packets[t,a]);nulls+=1
 count=replay(jobs,packets,seeds,'main_replay');assert count==48
 save('RECOUNT.json',dict(status='PASS',packets=len(seen),physical_originals=physical,null_checks=nulls,slow_carriers=slowcount,seed_replayed=count,authentication=pins))
 checkpoint('main_recount_after')
 # Persist primitive rows, then build report from that saved input.
 fields=['trial','id','book','language','control','doubles','lag_counts','opportunities',*FLOORS,'closure_status','triangle_failures','R','J','M','b','C6']
 with (G/'primitives.jsonl').open('w') as f:
  for r in rs:f.write(json.dumps({k:r[k] for k in fields},sort_keys=True,separators=(',',':'))+'\n')
 prim=list(lines(G/'primitives.jsonl'));bp,tp,mp=join(jobs,prim);out=report(bp,tp,mp);save('CENSUS.json',out)
 for a in ROLES:
  old=json.loads((OLD/'SUMMARY_ALL.json').read_text())[a]
  got=(out['full'] if a in ROLES[::2] else out['matched']['all'])[a]
  assert got['joint']==old['joint']['count'] and got['corner']==old['group_corner']['count'] and got['E']==old['E']['count'],(a,got,old)
 save('RECONCILIATION.json',dict(status='PASS',fields=['joint','corner','E'],historical_label='FAILED_CONTROL'))
 checkpoint('main_report_after')
