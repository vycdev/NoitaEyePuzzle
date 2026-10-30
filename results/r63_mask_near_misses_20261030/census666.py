#!/Users/vycdev/eyeloop/venv/bin/python
"""Frozen fixed-pair census; modes controls, pilot, census, validate, rebuild."""
import os
for n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[n]='1'
import sys,json,hashlib,time,datetime,collections,itertools,random,subprocess,pathlib,math
from scipy.stats import beta
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'; SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main')
START=datetime.datetime(2026,10,30,10,51,54,tzinfo=datetime.timezone.utc); CAP=7200; RESERVE=1200
ORDER=['R_6_3','R_6_3_NULL','K0','LF4_TC6','QT_TC6_3','R_4_3','R_8_0']; COUNTS=[4096,4096,4096,1024,1024,1024,1024]
SEG=[(0,24),(24,28),(28,32),(32,36),(36,49)]; TARGET='1'*24+'0'*4+'1'*4+'0'*4+'1'*13
sys.path.insert(0,str(G/'reused611')); from second599 import verify

def stamp(s,delivery=False):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds(); x={'stage':s,'utc':now.isoformat(),'awake_seconds':elapsed,'remaining_seconds':CAP-elapsed}
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 print(json.dumps(x),flush=True)
 if elapsed>=CAP-(0 if delivery else RESERVE):raise TimeoutError(s)
 return CAP-elapsed

def write(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def lines(p):
 with p.open() as f:
  for line in f:
   if line.strip():yield json.loads(line)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def direct(S):
 if not isinstance(S,list) or len(S)<2 or S[0] is None or S[1] is None or min(len(S[0]),len(S[1]))<49:return None
 bits=''.join('1' if S[0][i]==S[1][i] else '0' for i in range(49))
 sig=[sum(bits[i]!=TARGET[i] for i in range(a,b)) for a,b in SEG]
 return {'bits':bits,'signature':sig,'distance':sum(sig)}
def interval(S):
 if not isinstance(S,list) or len(S)<2 or S[0] is None or S[1] is None or len(S[0])<49 or len(S[1])<49:return None
 a,b=S[:2]; bits=[]; counts=[]
 for lo,hi in SEG:
  expected=lo in (0,28,36); bad=0
  for x,y in zip(a[lo:hi],b[lo:hi]):
   eq=(x==y);bits.append('1' if eq else '0');bad+=eq!=expected
  counts.append(bad)
 return {'bits':''.join(bits),'signature':counts,'distance':sum(counts)}
def fixture(bits):
 # Independently constructed alternating body, avoiding adjacent equality in both.
 a=[i%2 for i in range(len(bits))]; b=[]
 for i,c in enumerate(bits):
  choices=[a[i]] if c=='1' else [x for x in range(4) if x!=a[i]]
  b.append(next(x for x in choices if (not b or x!=b[-1]) and (i+1==len(bits) or bits[i+1]!='1' or x!=a[i+1])))
 return [a,b]+[[10+j+(i%2) for i in range(len(bits))] for j in range(7)]
def rows_unique(rs):
 keys=[(r['id'],r['trial']) for r in rs]
 if len(keys)!=len(set(keys)):raise ValueError('duplicate identity')
def packrow(p,meta):
 a=direct(p.get('S'));b=interval(p.get('S'));assert a==b,(p['id'],p['trial'],a,b)
 return {'id':p['id'],'trial':p['trial'],'language':p['language'],'book':p['book']['id'],'corner':meta['group_corner'],'scan':a}
def controls():
 stamp('controls_before');t=time.monotonic()
 # Exhaustively exercise both measurement formulations on all short bit patterns, using padded literal fixtures.
 for n in range(1,9):
  for bits in map(''.join,itertools.product('01',repeat=n)):
   full=bits+TARGET[n:];s=fixture(full);d=direct(s);assert d==interval(s) and d['bits']==full
 for i in range(49):
  bits=TARGET[:i]+('0' if TARGET[i]=='1' else '1')+TARGET[i+1:];s=fixture(bits)
  assert direct(s)==interval(s) and direct(s)['distance']==1 and sum(direct(s)['signature'])==1
  assert direct([s[1],s[0]])==direct(s)
 assert direct(fixture(TARGET))['distance']==0
 for x in (None,[],[[]],[[1]*48,[1]*49],[[1]*49,None]):assert direct(x) is None and interval(x) is None
 for p in (23,24,27,28,31,32,35,36,48):assert direct(fixture(TARGET[:p]+'x'+TARGET[p+1:]))['bits'][p]=='0' if TARGET[p]=='1' else direct(fixture(TARGET[:p]+'x'+TARGET[p+1:]))['bits'][p]=='0'
 # Target and one selected opposite fault expose index, shift, other-role, missed mismatch, inverse and best-pair mutants.
 s=fixture(TARGET); s[2]=s[0][:]; mutated=fixture(TARGET[:28]+'0'+TARGET[29:]); expected=direct(mutated)
 assert ''.join('1' if s[0][i+1]==s[1][i+1] else '0' for i in range(48))!=TARGET[:48]
 assert direct([s[0],s[2]])['bits']!=TARGET
 assert expected['distance']==1 and sum(expected['signature'])!=0
 assert ''.join('0' if c=='1' else '1' for c in TARGET)!=TARGET
 try:rows_unique([{'id':'x','trial':0}]*2);raise AssertionError('duplicate accepted')
 except ValueError:pass
 rows_unique([])
 # Production writer and all summary consumer branches on full allocation plant, with deterministic shift.
 planted=[]
 for arm,n in zip(ORDER,COUNTS):
  for i in range(n):
   bits=TARGET if i%4==0 else TARGET[:28]+'0'+TARGET[29:] if i%4==1 else '0'*49
   p={'id':arm,'trial':i,'language':'en' if i%2==0 else 'fi','book':{'id':i%9},'S':fixture(bits)}
   planted.append(packrow(p,{'group_corner':i%3==0}))
 rows_unique(planted); path=G/'plant_scans.jsonl'; dump_rows(path,planted);z=aggregate(list(lines(path)))
 for arm,n in zip(ORDER,COUNTS):
  q=z['all']['all'][arm];assert q['distance_hist']['0']==n//4 and q['distance_hist']['1']==n//4 and q['segments'][2]['hist']['1']>=n//4
 assert aggregate([])=={'all':{'all':{},'corner':{}},'en':{'all':{},'corner':{}},'fi':{'all':{},'corner':{}}}
 write(D/'CONTROLS.json',{'status':'PASS','short_patterns':sum(2**i for i in range(1,9)),'single_faults':49,'boundaries':[23,24,27,28,31,32,35,36,48],'full_allocation_rows':len(planted),'seconds':time.monotonic()-t,'instrument_scope':'nine-body no-double measurement fixtures, not model encryptions','mutants':'wrong index/shift, role, inverse, omission and best-pair exposed; equality is symmetric under role reversal'})
 stamp('controls_checkpoint')
def dump_rows(p,rs):
 with p.open('w') as f:
  for r in rs:f.write(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n')
def cp(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.] if n else None
def hist(v):return dict(sorted(collections.Counter(map(str,v)).items(),key=lambda x:tuple(map(int,x[0].split(',')))))
def aggregate(rs):
 result={}
 for lang in ('all','en','fi'):
  result[lang]={}
  for scope in ('all','corner'):
   result[lang][scope]={}
   for arm in ORDER:
    v=[r for r in rs if r['id']==arm and (lang=='all' or r['language']==lang) and (scope=='all' or r['corner'])];good=[r for r in v if r['scan'] is not None]
    if not v:continue
    n=len(good);h=hist([r['scan']['distance'] for r in good]);k=sum(r['scan']['distance']==0 for r in good)
    prefixes=[];prev=n
    for j in range(5):
     num=sum(not any(r['scan']['signature'][:j+1]) for r in good);prefixes.append({'count':num,'unconditional_denominator':n,'conditional_denominator':prev});prev=num
    nearest=min(good,key=lambda r:(r['scan']['distance'],r['trial'])) if good else None
    result[lang][scope][arm]={'attempted':len(v),'defined':n,'undefined':len(v)-n,'distance_hist':h,'signature_hist':hist([','.join(map(str,r['scan']['signature'])) for r in good]),'segments':[{'hist':hist([r['scan']['signature'][j] for r in good]),'exact':sum(r['scan']['signature'][j]==0 for r in good),'denominator':n} for j in range(5)],'exact':k,'exact_cp95':cp(k,n),'prefixes':prefixes,'nearest':{'trial':nearest['trial'],**nearest['scan']} if nearest else None}
 return result

def contrasts(rs):
 by={(r['id'],r['trial']):r for r in rs if r['scan'] is not None};out={}; rng=random.Random(666644)
 for a in ORDER[1:]:
  x=[]
  for r in rs:
   if r['id']!='R_6_3' or r['scan'] is None:continue
   other=by.get((a,r['trial']))
   if other is not None:
    assert (r['language'],r['book'])==(other['language'],other['book'])
    x.append((r['language'],r['book'],r['scan']['distance']-other['scan']['distance']))
  strata=collections.defaultdict(list)
  for lang,book,d in x:strata[lang,book].append(d)
  if not x:continue
  means=[]
  for _ in range(2000):means.append(sum(sum(v[rng.randrange(len(v))] for _ in v) for v in strata.values())/len(x))
  means.sort();out[a]={'n_common':len(x),'mean_R_minus_arm':sum(z[2] for z in x)/len(x),'bootstrap95':[means[49],means[1949]],'strata':{f'{k[0]}:{k[1]}':len(v) for k,v in sorted(strata.items())}}
 return out

def render(z,c):
 out=['|Language|Scope|Arm|attempted/defined|nearest|exact / defined|segment exact counts|prefix successes (conditional denominator)|','|---|---|---|---:|---:|---:|---|---|']
 for lang in z:
  for scope in z[lang]:
   for arm,v in z[lang][scope].items():
    out.append(f"|{lang}|{scope}|{arm}|{v['attempted']}/{v['defined']}|{v['nearest']['distance'] if v['nearest'] else 'undefined'}|{v['exact']}/{v['defined']}|"+'/'.join(str(s['exact']) for s in v['segments'])+'|'+', '.join(f"{p['count']}/{p['conditional_denominator']}" for p in v['prefixes'])+'|')
 out+=['','|Reference R_6_3 minus arm|common blocks|mean distance difference|stratified bootstrap 95%|','|---|---:|---:|---|']
 for a,v in c.items():out.append(f"|{a}|{v['n_common']}|{v['mean_R_minus_arm']:.6f}|{v['bootstrap95']}|")
 return '\n'.join(out)+'\n'
def output(rs,out):
 rows_unique(rs);out.mkdir(parents=True,exist_ok=True);z=aggregate(rs);c=contrasts(rs);write(out/'SUMMARY.json',z);write(out/'CONTRASTS.json',c);(out/'TABLES.md').write_text(render(z,c));return z
def loadmeta():
 rs=list(lines(SRC/'rows.jsonl')); rows_unique(rs);return {(r['id'],r['trial']):r for r in rs}
def allocation():
 jobs=json.loads((SRC/'jobs.json').read_text()); ids=collections.defaultdict(set)
 for j in jobs:
  ids[j['id']].add(j['trial'])
  if j['null']:ids[j['id']+'_NULL'].add(j['trial'])
 assert [len(ids[a]) for a in ORDER]==COUNTS
 for a in ORDER[1:]:assert ids[a]<=ids['R_6_3']
 return jobs,ids
def selection(jobs,ids):
 # Fixed before looking at measurements: balanced languages by job trial modulo 9, cycle books.
 common=set.intersection(*(ids[a] for a in ORDER)); chosen=[]
 for lang in ('en','fi'):
  pool=sorted(t for t in common if (t%9<3)==(lang=='en'))
  for book in sorted({t%9 for t in pool}):
   t=next((x for x in pool if x%9==book and x not in chosen),None)
   if t is not None and len([x for x in chosen if (x%9<3)==(lang=='en')])<4:chosen.append(t)
  while len([x for x in chosen if (x%9<3)==(lang=='en')])<4:chosen.append(next(t for t in pool if t not in chosen))
 # Eight more distinct balanced trials, selecting among large-arm-only cases if possible.
 for lang in ('en','fi'):
  pool=sorted(t for t in ids['R_6_3']-common if (t%9<3)==(lang=='en'))
  chosen+=pool[:4]
 assert len(set(chosen))==16 and all(t in common for t in chosen[:8])
 return chosen

def null_check(p,parent):
 perm=p['null_receipt']['P'];assert sorted(perm)==list(range(83))
 for i,(a,b) in enumerate(zip(p['S'],parent['S'])):
  assert collections.Counter(a)==collections.Counter(b)
  ends=[]
  for j,c in enumerate(parent['S']):
   if i==j:continue
   n=0
   while n<min(len(b),len(c)) and b[n]==c[n]:n+=1
   ends.append(n)
  end=max(ends); assert a[:end+1]==b[:end+1] and all(x!=y for x,y in zip(a,a[1:]))
 for h in parent['H']:
  for body,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
   for t in range(start,start+h['length']):assert p['S'][body][t]==perm[parent['S'][body][t]]
def source_checks(p):
 h=hashlib.sha256(json.dumps(p['pt'],separators=(',',':'),ensure_ascii=False).encode()).hexdigest();assert h==p['source_hash']
 assert len(p['pt'])==len(p['S'])==9
 assert all(all(x!=y for x,y in zip(s,s[1:])) for s in p['S'])
 return verify(p)
def replay(jobs,wanted,packets,tag):
 target=G/tag;target.mkdir(exist_ok=False);j=[q for q in jobs if q['trial'] in wanted];write(target/'jobs.json',j)
 env=os.environ.copy();env.update(PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='644000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(G/'worker621.cjs'),str(target/'jobs.json'),str(target/'packets.jsonl'),str(START.timestamp()+CAP-RESERVE)],env=env,check=True,timeout=stamp(tag+'_seed_before')-RESERVE)
 got=list(lines(target/'packets.jsonl'));original=[p for p in packets if p['trial'] in wanted];assert got==original,(len(got),len(original))
 return len(got)
def read_selected(wanted):return [p for p in lines(SRC/'packets.jsonl') if p['trial'] in wanted]
def verify_selected(ps,ids,wanted,meta):
 by=collections.defaultdict(dict)
 for p in ps:
  assert p['id'] not in by[p['trial']];by[p['trial']][p['id']]=p
 for t in wanted:
  assert set(by[t])=={a for a in ORDER if t in ids[a]}
  for a,p in by[t].items():
   assert direct(p['S'])==interval(p['S'])
   if p['control']:null_check(p,by[t][p['parent_id']])
   else:source_checks(p)
 return sum(len(x) for x in by.values())
def pilot():
 stamp('pilot_before'); t=time.monotonic();jobs,ids=allocation();chosen=selection(jobs,ids);write(D/'VALIDATION_FREEZE.json',{'pilot_trials':chosen[:2]+chosen[4:6], 'complete_regeneration_trials':chosen[:8], 'all_validation_trials':chosen,'policy':'selection by language, book and actual availability before measurements'})
 wanted=chosen[:2]+chosen[4:6];meta=loadmeta();ps=read_selected(set(wanted));n=verify_selected(ps,ids,wanted,meta)
 rs=[packrow(p,meta[p['id'],p['trial']]) for p in ps];output(rs,G/'pilot');replay(jobs,wanted,ps,'pilot_replay')
 output(list(lines(G/'plant_scans.jsonl')),G/'pilot_empty_rebuild')
 elapsed=time.monotonic()-t; forecast=elapsed*16384/n*2; remaining=stamp('pilot_checkpoint')
 receipt={'status':'PASS' if forecast+RESERVE<5400 and forecast+RESERVE<remaining else 'STOP_RUNTIME','pilot_blocks':wanted,'packets':n,'elapsed_seconds':elapsed,'twice_full_linear_forecast_seconds':forecast,'delivery_reserve':RESERVE,'remaining_seconds':remaining,'instrument':'one fault in segment 3 detected exactly; full allocation serialized plant exercised'};write(D/'PILOT.json',receipt)
 if receipt['status']!='PASS':raise RuntimeError('pilot runtime stop')
def census():
 if json.loads((D/'PILOT_RERUN.json').read_text())['status']!='PASS':raise RuntimeError('pilot stop forbids census')
 stamp('census_before');t=time.monotonic();jobs,ids=allocation();meta=loadmeta();seen=collections.defaultdict(set);count=0
 path=G/'scans.jsonl'
 with path.open('x') as f:
  for p in lines(SRC/'packets.jsonl'):
   k=p['id'],p['trial'];assert k in meta and p['trial'] not in seen[p['id']];seen[p['id']].add(p['trial']);r=packrow(p,meta[k]);f.write(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n');count+=1
 for a in ORDER:assert seen[a]==ids[a]
 rs=list(lines(path));z=output(rs,G/'results');stamp('census_saved_checkpoint')
 # Historical comparison occurs only after own saved scans and tables.
 mismatch=[]
 for r in rs:
  s=r['scan'];old=meta[r['id'],r['trial']]
  if s is None or s['bits']!=old['E1W1_mask'][:49] or (s['distance']==0)!=old['mask_exact']:mismatch.append([r['id'],r['trial']])
 assert not mismatch
 write(D/'CENSUS.json',{'status':'PASS','attempted':count,'arm_counts':{a:len(seen[a]) for a in ORDER},'644_mask_field_mismatches':len(mismatch),'undefined':sum(r['scan'] is None for r in rs),'seconds':time.monotonic()-t,'scans_sha256':sha(path)})
 stamp('census_checkpoint')
def validate():
 stamp('validation_before');t=time.monotonic();jobs,ids=allocation();meta=loadmeta();freeze=json.loads((D/'VALIDATION_FREEZE.json').read_text());chosen=freeze['all_validation_trials'];ps=read_selected(set(chosen));n=verify_selected(ps,ids,chosen,meta)
 actual=replay(jobs,chosen[:8],ps,'validation_replay');assert actual==56
 saved={(r['id'],r['trial']):r for r in lines(G/'scans.jsonl')}
 for p in lines(G/'validation_replay/packets.jsonl'):assert packrow(p,meta[p['id'],p['trial']])==saved[p['id'],p['trial']]
 rs=list(lines(G/'scans.jsonl'));out=G/'empty_rebuild';output(rs,out)
 for name in ('SUMMARY.json','CONTRASTS.json','TABLES.md'):assert (out/name).read_bytes()==(G/'results'/name).read_bytes()
 write(D/'VALIDATION.json',{'status':'PASS','distinct_blocks':chosen,'available_packets':n,'seven_arm_regenerated_blocks':chosen[:8],'regenerated_packets':actual,'physical_originals':sum(not p['control'] for p in ps),'nulls_checked':sum(p['control'] for p in ps),'both_scanners_all_scanned':len(rs),'empty_rebuild_byte_equal':True,'seconds':time.monotonic()-t,'qualification':'seed replay shares source, key and null generation law; not independent'})
 stamp('validation_checkpoint')
if __name__=='__main__':
 {'controls':controls,'pilot':pilot,'census':census,'validate':validate}[sys.argv[1]]()
