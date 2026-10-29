"""Step 306 serial controller, closed records, controls and descriptive tables."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
 os.environ[name]='1'
import collections, copy, datetime as dt, hashlib, itertools, json, pathlib, statistics, subprocess, sys, time
sys.dont_write_bytecode=True
import instruments as I
OUT=pathlib.Path(__file__).resolve().parent; REPO=OUT.parents[1]; GEN=OUT/'generated'
H=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/marathon18_late_resync_20261029')
START=dt.datetime.fromisoformat('2026-10-29T20:57:50+00:00'); CAP=10800
ARMS=['TB3','FA16','SR12']; CELLS=[f'L{L}Q{q}' for L in (8,24,48) for q in (0,1,2)]
OPEN=[24,24,24,5,9,5,20,20,20]; LENGTHS=[98,102,117,101,136,123,118,119,113]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
BASE_FIELDS=['deck','read','S','actions','pairs','attempts','favorites','regionF','regionN','shuffleCross']
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def read(p):return json.loads(p.read_text())
def rows(p):return [json.loads(s) for s in p.read_text().splitlines() if s]
def write(p,x):p.write_text(''.join(json.dumps(z,sort_keys=True,separators=(',',':'))+'\n' for z in x))
def pin(p):
 b=p.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def jhash(x):return hashlib.sha256(json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def clock(stage):
 now=dt.datetime.now(dt.timezone.utc);used=(now-START).total_seconds();z=dict(stage=stage,utc=now.isoformat(),charged_seconds=used,remaining_seconds=CAP-used)
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True);assert used<CAP;return used
def balanced(start,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  k=0 if start%9<3 else 1
  if len(a[k])<n//2:a[k].append(start)
  start+=1
 return [x for pair in zip(*a) for x in pair]
def node(mode,jobs,dest):
 assert not dest.exists();src=dest.with_suffix('.jobs.json');dump(src,jobs)
 env=os.environ.copy();env.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'))
 with dest.with_suffix('.log').open('w') as log:
  subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'adapter.cjs'),mode,str(src),str(dest)],cwd=REPO,env=env,stdout=log,stderr=log,timeout=1800,check=True)
 return rows(dest)
def seal(name,extra=None):
 files=['SOURCE_SPEC.md','adapter.cjs','instruments.py','study.py','reconstruct.py','SELECTORS.json','ACCESS.json','PINS.json']
 dump(OUT/name,dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files={n:pin(OUT/n) for n in files},**(extra or {})))
def check_seal(name):
 s=read(OUT/name);assert all(pin(OUT/n)==p for n,p in s['files'].items());return s
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def tree(pt):return [lcp(pt[i],pt[j]) for i in range(9) for j in range(i+1,9)]
def source_check(ss,ids):
 assert len(ss)==9*len(ids) and {(s['trial'],s['cell']) for s in ss}==set(itertools.product(ids,CELLS));damage=[]
 bytrial=collections.defaultdict(list)
 for s in ss:
  bytrial[s['trial']].append(s);pt=copy.deepcopy(s['base_pt']);owners=[[-1]*len(x) for x in pt]
  assert tree(pt)==PREFIX and [len(x) for x in pt]==LENGTHS
  assert s['language']==('en' if s['trial']%9<3 else 'fi') and jhash(s['base_key'])==s['base_key_hash'] and jhash(pt)==s['base_source_hash']
  for z,e in enumerate(s['ops']):
   counts=collections.Counter()
   for i in e['members']:
    for k,a in enumerate(e['tokens']):
     t=e['at']+k
     if t>=len(pt[i]):counts['clipped']+=1;continue
     if t<=OPEN[i]:counts['protected']+=1;continue
     counts['applied']+=1;counts['changed']+=a!=pt[i][t];pt[i][t]=a;owners[i][t]=z
   assert e['intended']==len(e['members'])*len(e['tokens'])
   assert all(e[k]==counts[k] for k in ('applied','changed','protected','clipped'))
  assert pt==s['pt'] and jhash(pt)==s['source_hash'] and tree(pt)==PREFIX and [len(x) for x in pt]==LENGTHS
  assert all(pt[i][:OPEN[i]+1]==s['base_pt'][i][:OPEN[i]+1] for i in range(9))
  for z,e in enumerate(s['ops']):
   loc=[(i,e['at']+k,a) for i in e['members'] for k,a in enumerate(e['tokens']) if OPEN[i]<e['at']+k<len(pt[i])]
   surviving=sum(owners[i][t]==z for i,t,a in loc);matching=sum(pt[i][t]==a for i,t,a in loc)
   eq=[all(t<len(pt[i]) and pt[i][t]==pt[e['members'][0]][t] for i in e['members']) for t in range(e['at'],e['at']+len(e['tokens']))]
   pref=next((i for i,v in enumerate(eq) if not v),len(eq))
   assert (surviving,matching,sum(eq),pref,e['applied']-surviving)==tuple(e[k] for k in ('surviving_assignments','final_matching','realized_all_equal','realized_prefix','overwritten'))
  for e in s['baseline_events']:
   assert e['final_matching']==sum(pt[e['body']][e['at']+k]==a for k,a in enumerate(e['tokens']))
   assert e['untouched_assignments']==sum(owners[e['body']][e['at']+k]==-1 for k in range(len(e['tokens'])))
  damaged=sum(e['final_matching']<len(e['tokens']) for e in s['baseline_events'])
  plain=[I.direct(pt[i],pt[j]) for i in range(9) for j in range(i+1,9)]
  damage.append(dict(trial=s['trial'],cell=s['cell'],language=s['language'],book=s['book'],rejections=s['rejections'],forks=[{k:e[k] for k in ('fork','intended','applied','protected','clipped','overwritten','final_matching','realized_prefix','realized_all_equal')} for e in s['ops'] if e['kind']=='fork'],extra=[{k:e[k] for k in ('members','at','intended','applied','overwritten','final_matching','realized_prefix','realized_all_equal')} for e in s['ops'] if e['kind']=='extra'],baseline_copies=len(s['baseline_events']),damaged_baseline_copies=damaged,baseline_token_count=sum(len(e['tokens']) for e in s['baseline_events']),baseline_surviving_tokens=sum(e['final_matching'] for e in s['baseline_events']),plaintext_returns=sum(p['returns'] for p in plain),plaintext_opportunities=sum(p['opportunities'] for p in plain),plaintext_Lmax=max(p['Lmax'] for p in plain)))
 for ss0 in bytrial.values():
  assert len({s['base_key_hash'] for s in ss0})==len({s['base_source_hash'] for s in ss0})==1
  assert all(s['base_key']==ss0[0]['base_key'] and s['base_pt']==ss0[0]['base_pt'] for s in ss0)
 return damage
def validate_packets(qs,ss,ids):
 expected={(t,c,a) for t in ids for c in CELLS for a in ARMS}
 assert len(qs)==len(expected) and {(q['trial'],q['cell'],q['id']) for q in qs}==expected
 sources={(s['trial'],s['cell']):s for s in ss}
 for q in qs:
  s=sources[q['trial'],q['cell']];assert q['pt']==s['pt'] and q['source_hash']==s['source_hash'] and q['base_key_hash']==s['base_key_hash']
  assert q['language']==s['language'] and q['book']==s['book'] and q['key']['id']==q['id'] and q['key']['trial']==q['trial']
  assert all(q['key'][k]==s['base_key'][k] for k in BASE_FIELDS)
  assert tree(q['S'])==PREFIX and [len(x) for x in q['S']]==LENGTHS
  assert all(all(x!=y for x,y in zip(a,a[1:])) for a in q['S'])
def pair_row(q,i,j,stream=False):
 f=I.streaming if stream else I.direct;x=f(q['S'][i],q['S'][j]);assert x==I.streaming(q['S'][i],q['S'][j])
 p=I.direct(q['pt'][i],q['pt'][j])
 return dict(cell=q['cell'],trial=q['trial'],arm=q['id'],language=q['language'],i=i,j=j,eligible=x is not None,plaintext_returns=p['returns'],plaintext_opportunities=p['opportunities'],plaintext_Lmax=p['Lmax'],**(x or {}))
def records(qs,ids,dest,stream=False):
 dest.mkdir(parents=True,exist_ok=True);rr=[];ww=[];nn=[];pp=[];fixed=set(ids[:2])
 for q in qs:
  traces=I.physical(q);pp.append(dict(cell=q['cell'],trial=q['trial'],arm=q['id'],characters=sum(map(len,q['pt'])),guards=sum(x['guards'] for x in q['trace'])))
  for i in range(9):
   for j in range(i+1,9):
    r=pair_row(q,i,j,stream);rr.append(r)
    spans=[(r['d']+lag,n,'long_run') for lag,n in r['runs'] if n>=13]
    if r['mask']:spans.append((r['d'],25,'fixed_mask'))
    if q['trial'] in fixed and (i,j)==(0,1):spans.append((r['d'],min(65,len(q['S'][i])-r['d'],len(q['S'][j])-r['d']),'preselected_pair'))
    for start,n,kind in spans:
     checks=[]
     for t in range(start,start+n):
      x,y=traces[i][t],traces[j][t]
      checks.append(dict(position=t,plaintext_equal=q['pt'][i][t]==q['pt'][j][t],ciphertext_equal=q['S'][i][t]==q['S'][j][t],fifo_equal=x['history']==y['history'],previous_equal=x['last']==y['last'],guard_equal=x['guard']==y['guard'],guard_operation_equal=x['guard_operation']==y['guard_operation'],deck_chart_equal=x['chart']==y['chart'],full_state_equal=x['history']==y['history'] and x['last']==y['last'] and x['deck']==y['deck']))
     w=dict(cell=q['cell'],trial=q['trial'],arm=q['id'],pair=[i,j],d=r['d'],start=start,length=n,kind=kind,onset=[traces[i][start],traces[j][start]],through=checks)
     if kind=='long_run':
      assert all(x['ciphertext_equal'] for x in checks)
      end=start+n;assert start==r['d']+1 or q['S'][i][start-1]!=q['S'][j][start-1]
      assert end==min(len(q['S'][i]),len(q['S'][j]),r['d']+65) or q['S'][i][end]!=q['S'][j][end]
     (nn if kind=='preselected_pair' else ww).append(w)
 for name,z in [('pairs',rr),('witnesses',ww),('fixed_pairs',nn),('physical',pp)]:write(dest/(name+'.jsonl'),z)
 return dict(files={n:pin(dest/n) for n in ['pairs.jsonl','witnesses.jsonl','fixed_pairs.jsonl','physical.jsonl']},packets=len(qs),pairs=len(rr),witnesses=len(ww),fixed_pairs=len(nn),characters=sum(p['characters'] for p in pp),guards=sum(p['guards'] for p in pp))
def check_rows(qs,rr):assert rr==[pair_row(q,i,j) for q in qs for i in range(9) for j in range(i+1,9)]
def summary(rr):
 out={}
 for cell in CELLS:
  out[cell]={}
  for arm in ARMS:
   out[cell][arm]={}
   for lang in ('all','en','fi'):
    r=[x for x in rr if x['cell']==cell and x['arm']==arm and (lang=='all' or x['language']==lang)]
    groups=collections.defaultdict(list)
    for x in r:groups[x['trial']].append(x)
    n=len(groups)
    if not n:continue
    run=sum(any(x.get('Lmax',0)>=13 for x in g) for g in groups.values());mask=sum(any(x.get('mask',False) for x in g) for g in groups.values());hist=collections.Counter(n for x in r for lag,n in x.get('runs',[]));returns=sum(x.get('returns',0) for x in r);numer=sum(x.get('RF_numerator',0) for x in r)
    out[cell][arm][lang]=dict(groups=n,run_groups=run,run_ci=I.cp(run,n),mask_groups=mask,mask_ci=I.cp(mask,n),eligible_groups=sum(any(x['eligible'] for x in g) for g in groups.values()),mask_eligible_groups=sum(any(x.get('mask_eligible',False) for x in g) for g in groups.values()),d24_eligible_groups=sum(any(x.get('d24_eligible',False) for x in g) for g in groups.values()),eligible_pairs=sum(x['eligible'] for x in r),mask_eligible_pairs=sum(x.get('mask_eligible',False) for x in r),d24_eligible_pairs=sum(x.get('d24_eligible',False) for x in r),mask_pairs=sum(x.get('mask',False) for x in r),d24_mask_pairs=sum(x.get('strict24',False) for x in r),d24_mask_groups=sum(any(x.get('strict24',False) for x in g) for g in groups.values()),hist=dict(sorted(hist.items())),max=max(hist,default=0),N4=sum(x.get('N4',0) for x in r),N8=sum(x.get('N8',0) for x in r),returns=returns,RF_numerator=numer,RF=numer/returns if returns else None,plaintext_returns=sum(x.get('plaintext_returns',0) for x in r),plaintext_opportunities=sum(x.get('plaintext_opportunities',0) for x in r))
 return out
def discordance(rr):
 grouped=collections.defaultdict(list)
 for r in rr:grouped[r['cell'],r['arm'],r['trial']].append(r)
 events={}
 for k,g in grouped.items():events[k]={'mask':any(x['mask'] for x in g),'run':any(x['Lmax']>=13 for x in g)}
 out=[]
 # Every arm pair within every cell, and every cell pair within every arm.
 for lang in ('all','en','fi'):
  ids=sorted({r['trial'] for r in rr if lang=='all' or r['language']==lang})
  contrasts=[('arm',c,a,c,b) for c in CELLS for a,b in itertools.combinations(ARMS,2)]+[('cell',c,a,d,a) for a in ARMS for c,d in itertools.combinations(CELLS,2)]
  for typ,c,a,d,b in contrasts:
   for event in ('mask','run'):
    paired=[t for t in ids if (c,a,t) in events and (d,b,t) in events]
    if not paired:continue
    counts=collections.Counter((events[c,a,t][event],events[d,b,t][event]) for t in paired)
    out.append(dict(type=typ,language=lang,left=[c,a],right=[d,b],event=event,left_only=counts[True,False],right_only=counts[False,True],both=counts[True,True],neither=counts[False,False]))
 return out
def source_summary(damage):
 out={}
 for cell in CELLS:
  out[cell]={}
  for lang in ('all','en','fi'):
   ds=[d for d in damage if d['cell']==cell and (lang=='all' or d['language']==lang)]
   if not ds:continue
   fs=[f for d in ds for f in d['forks']];ex=[e for d in ds for e in d['extra']]
   out[cell][lang]=dict(groups=len(ds),rejections=sum(d['rejections'] for d in ds),fork_events=len(fs),intended=sum(f['intended'] for f in fs),applied=sum(f['applied'] for f in fs),protected=sum(f['protected'] for f in fs),clipped=sum(f['clipped'] for f in fs),overwritten=sum(f['overwritten'] for f in fs),final_matching=sum(f['final_matching'] for f in fs),realized_prefix_mean=statistics.mean(f['realized_prefix'] for f in fs),realized_prefix_range=[min(f['realized_prefix'] for f in fs),max(f['realized_prefix'] for f in fs)],realized_all_equal_mean=statistics.mean(f['realized_all_equal'] for f in fs),extra_events=len(ex),extra_overwritten=sum(e['overwritten'] for e in ex),extra_fully_surviving=sum(e['final_matching']==e['applied'] for e in ex),baseline_copies=sum(d['baseline_copies'] for d in ds),damaged_baseline_copies=sum(d['damaged_baseline_copies'] for d in ds),baseline_surviving_tokens=sum(d['baseline_surviving_tokens'] for d in ds),baseline_token_count=sum(d['baseline_token_count'] for d in ds),plaintext_returns=sum(d['plaintext_returns'] for d in ds),plaintext_opportunities=sum(d['plaintext_opportunities'] for d in ds))
 return out
def report(rr,dest):
 a=summary(rr);dump(dest/'AGGREGATE.json',a);dump(dest/'DISCORDANCE.json',discordance(rr))
 lines=['cell,arm,language,groups,mask_groups,run_groups,eligible_pairs,mask_eligible_pairs,d24_eligible_pairs,d24_mask_pairs,N4,N8,RF']
 for c in CELLS:
  for arm in ARMS:
   for lang,s in a[c][arm].items():lines.append(','.join(map(str,[c,arm,lang]+[s[k] for k in lines[0].split(',')[3:]])))
 (dest/'TABLE.csv').write_text('\n'.join(lines)+'\n');return a
def reconstruct(dest,packets,pairs):
 subprocess.run([sys.executable,str(OUT/'reconstruct.py'),str(packets),str(pairs),str(dest)],check=True,cwd=REPO,timeout=1800)
 assert read(dest/'AGGREGATE.json')==json.loads(json.dumps(summary(rows(pairs))));return read(dest/'RECONSTRUCTION.json')
def control_pipeline(qs,dest):
 dest.mkdir(exist_ok=True);checks={};I.controls()
 # Extra absolute boundaries, exact 25 positions, d=0/24, no returns and clipped runs.
 for d in (0,1,24):
  for n in (24,25,29,70):
   a=[0]*(d+n);b=[0]*d+[1]*4+[0]*4+[1]*4+[0]*max(0,n-12);b=b[:len(a)]
   x=I.direct(a,b);assert x==I.streaming(a,b)
   assert (x is None)==(d==0)
   if d:assert x['mask']==(n>=25)
 assert I.direct([0]*90,[0]+[1]*89)['returns']==0
 checks['short_masks_boundaries']=dict(binary_strings=4094,absolute_boundaries='PASS')
 ss=rows(GEN/'fixture_sources.jsonl');ids=read(OUT/'SELECTORS.json')['fixture']
 for name,altered in [('missing',qs[:-1]),('duplicate',qs[:-1]+qs[:1])]:
  try:validate_packets(altered,ss,ids)
  except AssertionError:checks[name+'_rejected']=True
  else:raise AssertionError('accepted '+name)
 truncated=copy.deepcopy(qs);truncated[0]['S'][0].pop()
 try:validate_packets(truncated,ss,ids)
 except AssertionError:checks['truncated_rejected']=True
 else:raise AssertionError('accepted truncation')
 base=qs[:1];unchanged=[pair_row(q,i,j) for q in base for i in range(9) for j in range(i+1,9)]
 write(dest/'unchanged.jsonl',unchanged);check_rows(base,rows(dest/'unchanged.jsonl'));report(unchanged,dest);reconstruct(dest/'unchanged_clean',GEN/'fixture_packets.jsonl',GEN/'fixture_records/pairs.jsonl')
 for length in (13,17):
  qq=copy.deepcopy(base);q=qq[0];a,b=q['S'][0],q['S'][1];d=24
  for t in range(d):b[t]=a[t]
  for t in range(d,min(len(a),len(b))):b[t]=(a[t]+1)%83
  for lo,hi in [(d+4,d+8),(d+12,d+12+length)]:b[lo:hi]=a[lo:hi]
  for state in ('positive','broken'):
   if state=='broken':b[d+18]=(a[d+18]+1)%83
   rs=[pair_row(z,i,j) for z in qq for i in range(9) for j in range(i+1,9)];write(dest/f'{state}{length}_packets.jsonl',qq);write(dest/f'{state}{length}_pairs.jsonl',rs)
   check_rows(qq,rows(dest/f'{state}{length}_pairs.jsonl'));agg=report(rs,dest)
   assert rs[0]['mask']==(state=='positive')
   reconstruct(dest/f'{state}{length}_clean',dest/f'{state}{length}_packets.jsonl',dest/f'{state}{length}_pairs.jsonl');checks[f'{state}{length}_serialized_report_clean']=True
 # A content hash alone must not validate scientific records.
 bad=copy.deepcopy(unchanged);bad[0]['mask']=not bad[0]['mask'];write(dest/'corrupt.jsonl',bad);digest=pin(dest/'corrupt.jsonl')
 try:check_rows(base,rows(dest/'corrupt.jsonl'))
 except AssertionError:checks['valid_hash_semantic_corruption_rejected']=pin(dest/'corrupt.jsonl')==digest
 else:raise AssertionError('accepted scientific corruption')
 reject=subprocess.run([sys.executable,str(OUT/'reconstruct.py'),str(GEN/'fixture_packets.jsonl'),str(dest/'corrupt.jsonl'),str(dest/'corrupt_clean')],capture_output=True,text=True)
 assert reject.returncode!=0;checks['clean_reconstruction_rejects_valid_hash_corruption']=True
 # Planned-size full pipeline effect; deliberately altered ciphertext instruments.
 effect=[]
 for state in ('positive','broken'):
  q=rows(dest/f'{state}17_packets.jsonl')[0]
  for n in range(32):
   z=copy.deepcopy(q);z['trial']=306000000+n;z['cell']='L8Q0' if state=='broken' else 'L48Q2';effect.append(z)
 # Isolate the target pair so incidental pairs cannot alter the instrument endpoint.
 er=[pair_row(q,0,1) for q in effect];write(dest/'effect_packets.jsonl',effect);write(dest/'effect_pairs.jsonl',er);ea=report(rows(dest/'effect_pairs.jsonl'),dest)
 assert ea['L8Q0'][ARMS[0]]['all']['mask_groups']==0 and ea['L48Q2'][ARMS[0]]['all']['mask_groups']==32
 assert I.cp(0,32)[1]<I.cp(32,32)[0]
 reconstruct(dest/'effect_clean',dest/'effect_packets.jsonl',dest/'effect_pairs.jsonl')
 checks['planned32_instrument_effect']=dict(zero_ci=I.cp(0,32),all_ci=I.cp(32,32),step=1/32,language_step=1/16,zero16_ci=I.cp(0,16),limitation='Altered ciphertext, duplicated base instrument, target pair only; detection is not physical power or an independent population sample.')
 dump(dest/'CONTROLS.json',checks);return checks
def preparation():
 clock('before preparation');sel={stage:balanced(start,n) for stage,start,n in [('fixture',306000000,2),('pilot',306010000,4),('main',306100000,32)]};sel['seed_replay']=sel['main'][:2];dump(OUT/'SELECTORS.json',sel)
 pins=read(REPO/'results/fixed_arm_long_return_census_20261029/PINS.json');verified=[]
 for p in pins['historical_pins']:
  actual=pin(pathlib.Path(p['path']));assert actual=={k:p[k] for k in ('bytes','sha256')},p['path'];verified.append(p)
 dump(OUT/'PINS.json',dict(historical_pins=verified,factory={n:pin(H/n) for n in ['source.cjs','tc109.cjs','encoders.cjs']},provenance='Original 271 factory closure; source law replaced only as specified. No 305/307-309, excluded live or pending-continuation outputs read.'))
 seal('SOURCE_FREEZE.json')
 for stage in ('fixture','pilot','main'):
  clock('before '+stage+' source-only');sp=GEN/(stage+'_sources.jsonl');ss=rows(sp) if sp.exists() else node('source',sel[stage],sp);ds=source_check(ss,sel[stage]);write(GEN/(stage+'_source_damage.jsonl'),ds)
  dump(OUT/(stage.upper()+'_SOURCE_FEASIBILITY.json'),dict(sources=len(ss),source_pin=pin(GEN/(stage+'_sources.jsonl')),damage_pin=pin(GEN/(stage+'_source_damage.jsonl')),summary=source_summary(ds),replacements=[],status='PASS'));clock('after '+stage+' source-only')
 seal('PREP_SEAL.json',{'source_files':{stage:pin(GEN/(stage+'_sources.jsonl')) for stage in ('fixture','pilot','main')}})
def pilot():
 clock('before pilot');check_seal('PREP_SEAL.json');sel=read(OUT/'SELECTORS.json');start=time.monotonic()
 fs=rows(GEN/'fixture_sources.jsonl');fp=GEN/'fixture_packets.jsonl';fq=rows(fp) if fp.exists() else node('encode',fs,fp);validate_packets(fq,fs,sel['fixture']);records(fq,sel['fixture'],GEN/'fixture_records')
 controls=control_pipeline(fq,GEN/'controls')
 ps=rows(GEN/'pilot_sources.jsonl');qs=node('encode',ps,GEN/'pilot_packets.jsonl');validate_packets(qs,ps,sel['pilot']);closed=records(qs,sel['pilot'],GEN/'pilot_records');assert closed['packets']==108
 pr=rows(GEN/'pilot_records/pairs.jsonl');check_rows(qs,pr);report(pr,GEN/'pilot_records');reconstruct(GEN/'pilot_clean',GEN/'pilot_packets.jsonl',GEN/'pilot_records/pairs.jsonl')
 regen=node('encode',ps,GEN/'pilot_regen.jsonl');assert regen==qs
 elapsed=time.monotonic()-start;forecast=2*elapsed*(8+8+1+1);remaining=CAP-clock('after pilot')
 assert forecast+1200<remaining,'twice-pilot forecast fails delivery reserve'
 dump(OUT/'PILOT.json',dict(status='PASS',ids=sel['pilot'],packets=108,closed=closed,controls=controls,seconds=elapsed,twice_pilot_forecast_seconds=forecast,forecast_scope='8x pilot main, 8x complete clean physical rebuild, 1x seed replay, 1x controls; multiplied by two; all fixture overhead included in pilot elapsed.',planned_count_resolution=1/32,planned_zero_upper=I.cp(0,32)[1],language_zero_upper=I.cp(0,16)[1]))
 seal('MAIN_FREEZE.json',{'pilot':pin(OUT/'PILOT.json'),'source_files':{stage:pin(GEN/(stage+'_sources.jsonl')) for stage in ('fixture','pilot','main')}})
def main():
 clock('before main');seal0=check_seal('MAIN_FREEZE.json');assert read(OUT/'PILOT.json')['status']=='PASS';sel=read(OUT/'SELECTORS.json')
 assert all(pin(GEN/(s+'_sources.jsonl'))==p for s,p in seal0['source_files'].items());ss=rows(GEN/'main_sources.jsonl');qs=node('encode',ss,GEN/'main_packets.jsonl');validate_packets(qs,ss,sel['main']);ds=source_check(ss,sel['main']);assert ds==rows(GEN/'main_source_damage.jsonl')
 closed=records(qs,sel['main'],GEN/'main_records');assert closed['packets']==864 and closed['pairs']==31104
 closed.update(packets_pin=pin(GEN/'main_packets.jsonl'),source_damage_pin=pin(GEN/'main_source_damage.jsonl'),utc=dt.datetime.now(dt.timezone.utc).isoformat());dump(OUT/'CLOSED_SEAL.json',closed);clock('after main record closure')
def validation():
 clock('before validation');check_seal('MAIN_FREEZE.json');sel=read(OUT/'SELECTORS.json');ss=rows(GEN/'main_sources.jsonl');qs=rows(GEN/'main_packets.jsonl');closed=read(OUT/'CLOSED_SEAL.json');assert pin(GEN/'main_packets.jsonl')==closed['packets_pin']
 assert all(pin(GEN/'main_records'/n)==p for n,p in closed['files'].items());rr=rows(GEN/'main_records/pairs.jsonl');check_rows(qs,rr)
 # Complete physical/scientific reconstruction in a clean owned destination.
 clean=records(qs,sel['main'],GEN/'clean_full',stream=True);assert clean['files']==closed['files']
 reconstruct(GEN/'clean_table',GEN/'main_packets.jsonl',GEN/'main_records/pairs.jsonl');a=report(rr,OUT);assert json.loads(json.dumps(a))==read(GEN/'clean_table/AGGREGATE.json')
 rs=node('source',sel['seed_replay'],GEN/'seed_sources.jsonl');assert rs==[s for s in ss if s['trial'] in sel['seed_replay']]
 rq=node('encode',rs,GEN/'seed_packets.jsonl');assert rq==[q for q in qs if q['trial'] in sel['seed_replay']]
 ds=source_check(ss,sel['main']);dump(OUT/'SOURCE_SHARING.json',source_summary(ds))
 ws=rows(GEN/'main_records/witnesses.jsonl');counts={}
 for arm in ARMS:
  w=[x for x in ws if x['arm']==arm and x['kind']=='long_run'];counts[arm]=dict(runs=len(w),plaintext_all=sum(all(t['plaintext_equal'] for t in x['through']) for x in w),fifo_onset=sum(x['through'][0]['fifo_equal'] for x in w),previous_onset=sum(x['through'][0]['previous_equal'] for x in w),guard_operation_onset=sum(x['through'][0]['guard_operation_equal'] for x in w),deck_chart_onset=sum(x['through'][0]['deck_chart_equal'] for x in w),full_state_onset=sum(x['through'][0]['full_state_equal'] for x in w))
 dump(OUT/'VALIDATION.json',dict(status='PASS',full_clean_physical=clean,seed_groups=len(sel['seed_replay']),seed_sources=len(rs),seed_packets=len(rq),direct_stream_pair_agreement=len(rr),state_witnesses=counts,mask_witnesses=sum(w['kind']=='fixed_mask' for w in ws),fixed_pair_classifications=[dict(cell=x['cell'],trial=x['trial'],arm=x['arm'],has_long_run=any(r['cell']==x['cell'] and r['trial']==x['trial'] and r['arm']==x['arm'] and r['i']==0 and r['j']==1 and r['Lmax']>=13 for r in rr)) for x in rows(GEN/'main_records/fixed_pairs.jsonl')]))
 clock('after validation')
def manifest():
 clock('before delivery manifest');files={str(p.relative_to(GEN)):pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()};dump(OUT/'GENERATED_MANIFEST.json',dict(files=files,commands=['/Users/vycdev/eyeloop/venv/bin/python results/natural_source_fixed_mask_sensitivity_20261029/study.py '+s for s in ('prepare','pilot','main','validate','manifest')],dependencies='Python 3.12 scipy; Node; no installs. Set pools 1 in study.py. Original historical paths must be available; regenerate in a fresh owned directory with the same code and seals.',bulk_ignored=True));clock('after delivery manifest')
if __name__=='__main__':
 {'prepare':preparation,'pilot':pilot,'main':main,'validate':validation,'manifest':manifest}[sys.argv[1]]()
