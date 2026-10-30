#!/usr/bin/env python3
"""Serial pilot, full recount, physical/slow/seed audit for step 681."""
import collections, hashlib, json, os, pathlib, shutil, subprocess, sys, time
import audit681 as A
import consumer681 as C
D=A.D;G=D/'generated';SRC=A.SRC
FIELDS=('R','J','M','component_histogram','passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','lag_counts','opportunities','S2','E8','occupancy_1_4','occupancy_5_8','occupancy_9_16','occupancy_17_32','occupancy_33_64','hits','joint','group_corner','point','R_alone','J_alone','M_alone','E','doubles','run13','passage_histogram')
def readlines(path):
 with path.open() as f:
  for l in f:
   if l.strip():yield json.loads(l)
def emit(name,x):A.save(name,x)
def compact(p):
 r=A.score(p['S'],p['H']);r.update({k:p[k] for k in ('id','trial','language','book')});return r
def diff(r,old):return {k:[r[k],old.get(k)] for k in FIELDS if r[k]!=old.get(k)}
def physical(p):
 k=p['key'];n=len(k['deck']); guards=selected=0
 if 'tapes' in k:
  for swaps,action in zip(k['tapes'],k['actions']):
   order=list(range(n))
   for x,y in swaps:order[x],order[y]=order[y],order[x]
   assert [k['S'][x] for x in order]==action
 for plain,cipher in zip(p['pt'],p['S']):
  for decode,seq,expected in ((False,plain,cipher),(True,cipher,plain)):
   deck=k['deck'][:];queue=[None]*k['d'];history=[];last=None;out=[];g=sel=0
   for value in seq:
    shift=0 if k['kind']=='K0' else sum(history) if k['kind']=='LF4' else sum(v+1 for v in queue if v is not None)
    sites=[]
    for a in range(len(k['read'])):
     site=2*((a+shift)%(n//2)) if k['kind']=='RAIL' else k['read'][(shift-a if k['kind']=='LF4' else a+shift)%len(k['read'])]
     if k['guard'] and last is not None and deck[site]==last:site=k['spare'];g+=1
     sites.append(site)
    if decode:c=value;symbol=sites.index(deck.index(value));out.append(symbol)
    else:symbol=value;c=deck[sites[symbol]];out.append(c)
    sel+=int(k['guard'] and sites[symbol]==k['spare'])
    action=queue.pop(0) if k['d'] else symbol
    move=k['S'] if action is None else k['actions'][action]
    deck=[deck[i] for i in move]
    if k['d']:queue.append(symbol)
    if k['kind']=='LF4':history=(history+[symbol])[-3:]
    last=c
   assert out==expected
   if not decode:guards+=g;selected+=sel
 assert (guards,selected)==(p['guards'],p['selected_guards'])
 return sum(map(len,p['pt']))
def slow_discover(S):
 cuts=[max([0]+[next((k for k,(x,y) in enumerate(zip(s,t)) if x!=y),min(len(s),len(t))) for t in S[:i]]) for i,s in enumerate(S)]
 found=[]
 for i in range(9):
  for j in range(i+1,9):
   a,b=S[i],S[j]
   for delta in range(1-len(a),len(b)):
    low=max(cuts[i],cuts[j]-delta,0,-delta);high=min(len(a),len(b)-delta)
    if high-low<24:continue
    previous=-1
    for start in range(low,high):
     m={};rev={};end=start;equal=0
     while end<high:
      x,y=a[end],b[end+delta]
      if (x in m and m[x]!=y) or (y in rev and rev[y]!=x):break
      m[x]=y;rev[y]=x;equal+=x==y;end+=1
     size=end-start
     if end!=previous and size>=24 and 4*equal<=size and size-len(m)>=3:
      found.append({'i':i,'j':j,'start':start,'end':end,'other_start':start+delta,'other_end':end+delta,'offset':delta,'length':size,'strength':size-len(m),'distinct':len(m),'literal_equalities':equal,'arrows':[list(z) for z in sorted(m.items())]})
     previous=end
 return found
def setup():
 t=time.monotonic();dest=G/'factory';dest.mkdir(parents=True,exist_ok=True)
 manifest=json.loads((SRC/'GENERATED_MANIFEST.json').read_text());entries={x['path']:x for x in manifest['files']};pins=[]
 for p in (SRC/'generated/public').rglob('*'):
  if not p.is_file():continue
  rel=str(p.relative_to(SRC.parents[1]));v=entries[rel];h=hashlib.sha256(p.read_bytes()).hexdigest();assert h==v['sha256'] and p.stat().st_size==v['bytes'];pins.append({'path':str(p),'sha256':h,'bytes':p.stat().st_size})
 for p in (SRC/'reused611').rglob('*'):
  if not p.is_file():continue
  rel=str(p.relative_to(SRC.parents[1]));data=subprocess.check_output(['git','show','99caea60:'+rel],cwd=D);h=hashlib.sha256(p.read_bytes()).hexdigest();assert h==hashlib.sha256(data).hexdigest();pins.append({'path':str(p),'sha256':h,'bytes':p.stat().st_size,'commit':'99caea60'})
 if not (dest/'reused611').exists():shutil.copytree(SRC/'reused611',dest/'reused611')
 if not (dest/'public').exists():shutil.copytree(SRC/'generated/public',dest/'public')
 shutil.copy2(SRC/'worker661.cjs',dest/'worker661.cjs')
 emit('FACTORY_INPUTS.json',{'authenticated':pins,'shared_factory':'worker661.cjs and reused611 closure','canonical_discovery':'shared pinned factory, with separate slow audit'})
 return time.monotonic()-t
def regenerate(jobs,name):
 dest=G/'factory';out=dest/name;out.mkdir(exist_ok=False);(out/'jobs.json').write_text(json.dumps(jobs))
 env=os.environ.copy();env.update({'EDIT_NAMESPACE':'661000000','NOITA_DATA_ROOT':str(dest/'public'),'TMPDIR':str(G),'XDG_CACHE_HOME':str(G),'UV_THREADPOOL_SIZE':'1'})
 deadline=__import__('datetime').datetime(2026,10,30,14,13,5,tzinfo=__import__('datetime').timezone.utc).timestamp()
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(dest/'worker661.cjs'),str(out/'jobs.json'),str(out/'packets.jsonl'),str(deadline)],env=env,check=True,timeout=max(1,A.clock('regeneration_worker')-1200))
 return list(readlines(out/'packets.jsonl'))
def tables(rows,out):
 out.mkdir(exist_ok=False);summary=C.summarize(rows);verdict=A.decision(rows)
 other=C.verdicts(rows)
 def same(x,y):
  if isinstance(x,dict):return x.keys()==y.keys() and all(same(x[k],y[k]) for k in x)
  if isinstance(x,list):return len(x)==len(y) and all(same(a,b) for a,b in zip(x,y))
  if isinstance(x,(int,float)) and isinstance(y,(int,float)):return abs(x-y)<=1e-12*max(1,abs(x),abs(y))
  return x==y
 assert same(verdict,other),'independent verdict consumer differs'
 for s in summary:(out/('SUMMARY_'+s.upper()+'.json')).write_text(json.dumps(summary[s],sort_keys=True,indent=2)+'\n')
 (out/'TABLES.md').write_text(C.table(summary));(out/'QUANTILES.md').write_text(C.quantiles(summary));(out/'VERDICT.json').write_text(json.dumps(verdict,sort_keys=True,indent=2)+'\n');(out/'VERDICT.md').write_text(A.markdown(verdict))
 return summary,verdict
def selectpilot():
 jobs=json.loads((SRC/'generated/main/jobs.json').read_text());full=collections.Counter(q['trial'] for q in jobs);selected={'en':[],'fi':[]};books={'en':set(),'fi':set()}; candidates={'en':[],'fi':[]}
 for r in readlines(SRC/'generated/main/rows.jsonl'):
  if r['id']!='K0' or full[r['trial']]!=5:continue
  lang=r['language'];b=r['book']['id']
  if b not in books[lang]:books[lang].add(b);selected[lang].append(r['trial'])
  else:candidates[lang].append(r['trial'])
  if all(len(books[x])>=n for x,n in (('en',3),('fi',6))) and all(len(selected[x])+len(candidates[x])>=8 for x in selected):break
 for lang in selected:
  selected[lang]=(selected[lang]+candidates[lang])[:8]
 assert all(len(v)==8 for v in selected.values()) and sum(map(len,books.values()))>=9
 ids=set(selected['en']+selected['fi']);return jobs,selected,ids
def pilot():
 A.clock('pilot_before');t0=time.monotonic();fixed=setup();jobs,selected,ids=selectpilot();arch={}
 for r in readlines(SRC/'generated/main/rows.jsonl'):
  if r['trial'] in ids:arch[r['id'],r['trial']]=r
  if len(arch)==80:break
 packets=[];scanstart=time.monotonic()
 for p in readlines(SRC/'generated/main/packets.jsonl'):
  if p['trial'] in ids:packets.append(p)
  if len(packets)==80:break
 scan_read=time.monotonic()-scanstart;assert len(packets)==len(arch)==80
 groups={}
 for p in packets:
  t=p['trial'];v=(p['language'],p['book'],p['pt'],p['source_hash']);assert t not in groups or groups[t]==v;groups[t]=v
  assert p['id'] in A.ARMS
 differences=[];start=time.monotonic()
 for p in packets:
  r=compact(p);z=diff(r,arch[p['id'],p['trial']]);
  if z:differences.append({'id':p['id'],'trial':p['trial'],'fields':z})
  h=A.partition_bfs(1027,list(A.graph_edges(p['H'])));assert A.measures(h)['component_histogram']==r['component_histogram']
 scan_seconds=time.monotonic()-start
 # Time slow rediscovery and physical re-encoding separately; validate the sampled packet.
 start=time.monotonic();assert slow_discover(packets[0]['S'])==packets[0]['H'];slow=time.monotonic()-start
 start=time.monotonic();physical(packets[0]);phys=time.monotonic()-start
 start=time.monotonic();reg=regenerate([q for q in jobs if q['trial']==packets[0]['trial']],'pilot_regen');reg_seconds=time.monotonic()-start
 originals=[p for p in packets if p['trial']==packets[0]['trial']];assert reg==originals
 rich=[]
 for v in A.fixture(10,0):rich.append(dict(v,book={'id':1},doubles=0,passage_histogram={'24':1},component_histogram={'1':1027},R=0,J=0,M=0,S2=50,E8=0.,joint=v['group_corner'],point=v['E'],run13=False,R_alone=False,J_alone=False,M_alone=False))
 start=time.monotonic();tables(rich,G/'pilot_reporting');report=time.monotonic()-start
 forecast_scan=scan_seconds/80*45056
 forecast_read=scan_read/80*45056 # conservative: pilot read includes skipped rows and setup
 # Full slow audit 80, physical at most 123, true regeneration 40; setup already paid.
 remaining=forecast_scan+forecast_read+slow*80+phys*123+reg_seconds*8+report*2
 allowable=min(5400,A.clock('pilot_forecast')-1200)
 result={'status':'PASS' if not differences and 2*remaining+1200<=min(5400,A.clock('pilot_gate')) else 'INCOMPLETE','trials':selected,'books':{lang:sorted({groups[t][1]['id'] for t in selected[lang]}) for lang in selected},'packets':80,'differences':differences,'seconds':{'fixed_setup':fixed,'main_read_sample':scan_read,'main_scan_80':scan_seconds,'full_reporting':report,'slow_discovery_per_packet':slow,'physical_per_packet':phys,'true_regeneration_five':reg_seconds,'pilot_total':time.monotonic()-t0},'forecast':{'remaining_work':remaining,'double_plus_delivery':2*remaining+1200,'ceiling_min_90min_and_remaining_cap':min(5400,A.clock('pilot_ceiling'))},'note':'Exposed 16-block instrument gate; no fresh effect-power claim.'}
 emit('PILOT.json',result);A.clock('pilot_checkpoint');print(json.dumps(result,sort_keys=True),flush=True)
 if result['status']!='PASS':raise RuntimeError('Pilot incomplete or doubled forecast exceeds 90-minute/cap limit')

def main():
 A.clock('main_before');assert json.loads((D/'PILOT.json').read_text())['status']=='PASS';t0=time.monotonic();jobs=json.loads((SRC/'generated/main/jobs.json').read_text());keys={(q['id'],q['trial']) for q in jobs};old={}
 for r in readlines(SRC/'generated/main/rows.jsonl'):
  k=(r['id'],r['trial']);assert k not in old and k in keys;old[k]=r
 assert set(old)==keys
 differences=[];seen=set();blocks={};counts=collections.Counter();out=G/'own_rows.jsonl'
 with out.open('x') as f:
  for p in readlines(SRC/'generated/main/packets.jsonl'):
   k=(p['id'],p['trial']);assert k in keys and k not in seen;seen.add(k)
   digest=hashlib.sha256(json.dumps(p['pt'],separators=(',',':'),ensure_ascii=False).encode()).hexdigest();assert digest==p['source_hash']
   identity=(p['language'],p['book'],digest)
   assert p['trial'] not in blocks or blocks[p['trial']]==identity;blocks[p['trial']]=identity
   assert (p['language'],p['book'])==(old[k]['language'],old[k]['book'])
   r=compact(p);z=diff(r,old[k]);
   if z:differences.append({'id':k[0],'trial':k[1],'fields':z})
   f.write(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n');counts[p['id']]+=1
   if len(seen)%4096==0:print('recount',len(seen),'elapsed',round(time.monotonic()-t0,1),flush=True);A.clock('main_'+str(len(seen)))
 assert seen==keys and len(blocks)==16384
 emit('DISCREPANCIES.json',{'count':len(differences),'rows':differences});A.clock('main_discrepancies_sealed')
 rs=list(readlines(out));summary,verdict=tables(rs,G/'own_report')
 archive_diff={}
 for scope in ('all','en','fi'):
  expected=json.loads((SRC/('SUMMARY_'+scope.upper()+'.json')).read_text())
  if summary[scope]!=expected:archive_diff[scope]='summary differs; see generated own_report'
 for n in ('TABLES.md','QUANTILES.md','VERDICT.md'):
  if (G/'own_report'/n).read_bytes()!=(SRC/n).read_bytes():archive_diff[n]='Markdown differs'
 emit('MAIN.json',{'status':'PASS' if not differences and not archive_diff else 'DISAGREES','carriers':len(rs),'blocks':len(blocks),'allocation':dict(counts),'raw_discrepancies':len(differences),'table_discrepancies':archive_diff,'verdict':verdict,'seconds':time.monotonic()-t0});A.clock('main_checkpoint')

def validate():
 A.clock('validation_before');rows=list(readlines(G/'own_rows.jsonl'));by={(r['id'],r['trial']):r for r in rows};pilot=json.loads((D/'PILOT.json').read_text());ids=set(pilot['trials']['en']+pilot['trials']['fi']);regenids=set(pilot['trials']['en'][:4]+pilot['trials']['fi'][:4]);E={k for k,r in by.items() if r['E']};chosen=[];slow=[];characters=0
 start=time.monotonic()
 for p in readlines(SRC/'generated/main/packets.jsonl'):
  k=(p['id'],p['trial'])
  if k in E or p['trial'] in ids:characters+=physical(p);chosen.append({'id':p['id'],'trial':p['trial'],'E':k in E})
  if p['trial'] in ids:slow.append(p)
 physical_time=time.monotonic()-start;assert E<={(v['id'],v['trial']) for v in chosen} and len(slow)==80
 A.clock('validation_physical_checkpoint');start=time.monotonic();audits=[]
 for p in slow:
  h=slow_discover(p['S']);assert h==p['H'];r=compact(dict(p,H=h));saved=by[p['id'],p['trial']];assert all(r[f]==saved[f] for f in FIELDS)
  assert A.measures(A.partition_bfs(1027,list(A.graph_edges(h))))['component_histogram']==r['component_histogram'];audits.append({'id':p['id'],'trial':p['trial'],'language':p['language']})
 slowtime=time.monotonic()-start;A.clock('validation_slow_checkpoint')
 jobs=json.loads((SRC/'generated/main/jobs.json').read_text());start=time.monotonic();reg=regenerate([x for x in jobs if x['trial'] in regenids],'main_regen');regtime=time.monotonic()-start;expected=[p for p in slow if p['trial'] in regenids];assert len(reg)==len(expected)==40 and reg==expected
 for p in reg:assert compact(p)==by[p['id'],p['trial']]
 A.clock('validation_regeneration_checkpoint');start=time.monotonic();summ,ver=tables(rows,G/'separate_report');reported=G/'own_report';assert all(p.read_bytes()==(reported/p.name).read_bytes() for p in (G/'separate_report').iterdir());consumer_time=time.monotonic()-start
 emit('VALIDATION.json',{'status':'PASS','all_E_carriers':len(E),'all_E_ids':[{'id':a,'trial':t} for a,t in sorted(E)],'physical_unique_packets':len(chosen),'physical_characters':characters,'physical_coverage':chosen,'slow_distinct_blocks':sorted(ids),'slow_packets':audits,'regenerated_blocks':sorted(regenids),'regenerated_packets':len(reg),'regenerated_full_object_identity':True,'consumer_canonical_report_match':True,'seconds':{'physical':physical_time,'slow':slowtime,'regeneration':regtime,'consumer':consumer_time}});A.clock('validation_checkpoint')
if __name__=='__main__':{'pilot':pilot,'main':main,'validate':validate}[sys.argv[1]]()
