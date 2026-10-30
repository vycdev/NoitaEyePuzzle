"""Continuation: rehearse the complete finalizer, then a fresh frozen cohort."""
import json,random,statistics,hashlib,sys,time,math
import main595 as m
from counter595 import count
P=m.P;G=P/'generated'/'forward';m.G=G

def finalizer(rows, published):
 summary=m.summary(rows);rng=random.Random(595999999);tables={}
 for source in ('factory','U3'):
  for family in ('K0','TC6'):
   key=source+'/'+family+'/carrier';a=summary[key];splits={}
   for lang in ('en','fi'):
    x=[r for r in rows if r['source']==source and r['family']==family and r['kind']=='carrier' and r['language']==lang];v=[r['lengths']['24']['conditioned_positions'] for r in x]
    boots=[statistics.median([v[rng.randrange(len(v))] for _ in v]) for _ in range(1000)];splits[lang]={'n':len(v),'band':m.qr(v),'median_bootstrap_95':m.qr(boots)[::2]}
   raw=[round(v*867) for v in a['24']['raw']['band']];conditioned=[round(v*867) for v in a['24']['conditioned']['band']];rate=a['24']['rate']['band']
   def placement(v,band):return 'BELOW' if v<band[0] else 'ABOVE' if v>band[2] else 'WITHIN'
   tables[key]={'raw_867':raw,'conditioned_867':conditioned,'eligible_pairs_band':a['24']['eligible_pairs']['band'],'rate_band':rate,'rho':a['rho'],'language':splits,'published_placement':None if published is None else {'raw':placement(published[0],raw),'conditioned':placement(published[1],conditioned),'rate':placement(published[2],rate)}}
 return {'summary':summary,'tables':tables}

def rehearsal():
 m.clock('forward finalizer rehearsal start');r=json.loads((P/'generated'/'pilot_rows.json').read_text());t=time.monotonic();first=finalizer(r,None);m.save(G/'rehearsal_unplaced.json',first);assert finalizer(json.loads((P/'generated'/'pilot_rows.json').read_text()),None)==json.loads((G/'rehearsal_unplaced.json').read_text())
 # Exercise the real placement function with toy values, not the published constants.
 placed=finalizer(r,(1,2,.0001));m.save(G/'rehearsal_placed.json',placed);assert finalizer(r,(1,2,.0001))==json.loads((G/'rehearsal_placed.json').read_text());assert all(x['published_placement'] is not None for x in placed['tables'].values());assert count([[0,1,2,3],[4,5,6,7]],4)['match_rate'] is None
 elapsed=time.monotonic()-t;old=json.loads((P/'PILOT.json').read_text());forecast=old['twice_full_forecast_seconds']+elapsed*2;status='PASS' if forecast<5400 else 'BUDGET_STOP';m.save(P/'FORWARD_REHEARSAL.json',{'status':status,'full_finalizer_unplaced_and_placed_rebuilt':True,'scalar':'toy (1,2,.0001), published constants not inserted','pilot_blocks':8,'seconds':elapsed,'twice_full_forecast_seconds':forecast,'threshold_seconds':5400,'delivery_reserved_seconds':1200});m.clock('forward finalizer rehearsal checkpoint');assert status=='PASS'

def jobs():
 result=m.jobs();books={x['book']:(x,s) for x,s in m.inputs()}
 for j in result:
  j['trial']+=100008;info,s=books[j['book']];r=random.Random(j['trial']);alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if j['language']=='fi' else '')+' ';starts=[r.randrange(len(s)-n+1) for n in m.L];a=[s[p:p+n] for p,n in zip(starts,m.L)]
  for group,z in [(list(range(9)),2),([3,4,5,6,7,8],5),([4,6,7,8],9),([6,7,8],20),([0,1,2],24)]:
   for i in group[1:]:a[i]=a[group[0]][:z]+a[i][z:]
  j['starts']=starts;j['u3']=[[alpha.index(c) for c in x] for x in a]
 assert len({j['trial'] for j in result})==64
 return result

def production():
 m.clock('forward fresh production start');packets=m.generate(jobs(),'main');rows=[]
 for x in packets:
  rr=m.score(x);rows+=rr
  for i in range(0,12,3):assert rr[i]['lengths']==rr[i+1]['lengths']
 m.save(G/'rows.json',rows);f=finalizer(rows,None);m.save(G/'UNPLACED.json',f);m.clock('forward synthetic summaries frozen')
 # Only the three previously published scalar constants, after the synthetic freeze.
 placed=finalizer(rows,(604,254,23/83436));assert all({k:v for k,v in placed['tables'][key].items() if k!='published_placement'}=={k:v for k,v in f['tables'][key].items() if k!='published_placement'} for key in f['tables']);m.save(G/'PLACED.json',placed);m.clock('forward scalar placement checkpoint')

def replay():
 m.clock('forward replay start');js=json.loads((G/'main_jobs.json').read_text());chosen=sum(([j for j in js if j['language']==lang][:4] for lang in ('en','fi')),[]);(G/'replay').mkdir();new=m.generate(chosen,'replay/replay');orig={x['trial']:x for x in map(json.loads,(G/'main_packets.jsonl').read_text().splitlines())};rows=json.loads((G/'rows.json').read_text())
 for x in new:
  assert x==orig[x['trial']];assert m.score(x)==m.score(x,slow=True)==[y for y in rows if y['trial']==x['trial']]
 assert finalizer(rows,None)==json.loads((G/'UNPLACED.json').read_text());assert finalizer(rows,(604,254,23/83436))==json.loads((G/'PLACED.json').read_text())
 m.save(P/'FORWARD_REPLAY.json',{'status':'PASS','trials':[x['trial'] for x in new],'canonical_packet_score_match':True,'slow_oracle':True,'both_finalizers_rebuilt':True,'independent_physical_engine_all_originals':True});m.clock('forward replay checkpoint')

def audit():
 m.clock('forward independent sharing audit start');packets=list(map(json.loads,(G/'main_packets.jsonl').read_text().splitlines()));rows=json.loads((G/'rows.json').read_text());checked=0
 for packet in packets:
  for source,body in packet['pt'].items():
   marks=[bytearray(len(x)) for x in body]
   for (i,j),cut in m.cuts.items():
    other=bytes(body[j]);end=len(other)-15
    for p in range(cut,len(body[i])-15):
     needle=bytes(body[i][p:p+16]);pos=other.find(needle,cut)
     while 0<=pos<end:
      marks[i][p:p+16]=b'\1'*16;marks[j][pos:pos+16]=b'\1'*16;pos=other.find(needle,pos+1)
   share=sum(sum(x) for x in marks)/1027;assert all(r['plaintext16']==share for r in rows if r['trial']==packet['trial'] and r['source']==source);checked+=1
 m.save(P/'FORWARD_SHARING_AUDIT.json',{'status':'PASS','source_packets':checked});m.clock('forward sharing audit checkpoint')

def close():
 m.clock('forward closeout start');f=json.loads((G/'PLACED.json').read_text());u=json.loads((G/'UNPLACED.json').read_text());packets=list(map(json.loads,(G/'main_packets.jsonl').read_text().splitlines()));rows=json.loads((G/'rows.json').read_text());nulls=[x for x in rows if x['kind']=='null'];m.save(P/'FORWARD_TABLES.json',{'tables':f['tables'],'proxy_supported':f['summary']['proxy_supported'],'source_max_attempts':max(x['source_attempts'] for x in packets),'shuffle_max_attempts':max(max(x['null_attempts']) for x in nulls),'unplaced_sha256':hashlib.sha256((G/'UNPLACED.json').read_bytes()).hexdigest()});m.save(P/'FORWARD_SUMMARY.json',f['summary']);files={}
 for p in sorted(G.rglob('*')):
  if p.is_file():b=p.read_bytes();files[str(p.relative_to(G))]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
 m.save(P/'FORWARD_MANIFEST.json',{'generated':files,'dependencies':'See MANIFEST.json and ALLOWLIST.json for unchanged factory/book pins','regeneration':'Run rehearsal, production, replay, audit, close in order; see report'});m.clock('forward closeout checkpoint');print(json.dumps(json.loads((P/'FORWARD_TABLES.json').read_text()),indent=2))
if __name__=='__main__':{'rehearsal':rehearsal,'production':production,'replay':replay,'audit':audit,'close':close}[sys.argv[1]]()
