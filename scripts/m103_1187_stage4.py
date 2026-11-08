"""Freeze before a single public packet import; equal naming-hidden legality."""
from m103_1187_models import *
from m103_1187_certifier import certify
from m103_1187_independent import encrypt as independent_encrypt
from concurrent.futures import ThreadPoolExecutor,as_completed
END=START+dt.timedelta(seconds=11100)

def freeze(names):
 clock('stage4_freeze_before');g=read(R/'GATE1187.json');passed={x['name']:x for x in g['summary'] if x['passed']};assert all(n in passed for n in names)
 write(R/'FREEZE1187.json',dict(before_Eye_input=True,designs=names,conditional_second_round=dict(authorized=True,names=['SOW_RETURN','ROUTE_RELEASE','CABLE_TUCK','GRAIN_RETURN','SPELL_SUSTAIN','DUPLEX_ECHO'],eligibility='Afterfrozenleftover(c),A1WITNESS/A2PASS/A2cPASSandA3resolved;allqualifyingleftover(a)exactlanguage-freelegality,notrecovery. Sameoneimportcacheand12sealedcontrols. Nooriginalsourceimportagain.',key_count='82*83=6806',cap=60,raised_cap=120,code=[pin('scripts/m103_1187_round2.py'),pin('scripts/m103_1187_round2_worker.py'),pin('scripts/m103_1187_round2_eye.py')]),route='Exactnaminghiddenlegalityonly:allselectedgatesarecribrungs;noactualEyecribisinvented,nolanguageprojectionorreadableclaimfromprefixSAT.',gates=pin(R/'GATE1187.json'),models=pin('scripts/m103_1187_models.py'),common=pin('scripts/m103_1187_common.py'),certifier=[pin('scripts/m103_1187_certifier.py'),pin('scripts/m103_1187_independent.py'),pin('scripts/m103_1187_readability.py')],solver=[pin('scripts/m103_1187_engine.py'),pin('scripts/m103_1187_solver.py'),pin('scripts/m103_1187_cp.py'),pin('scripts/m103_1187_native.cpp')],controller=pin('scripts/m103_1187_stage4.py'),packet_sha256=PACKET_SHA,input_allowlist=['data/derived/messages.json'],raw_sha256='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',imports=1,framing='933/959,c0dropped,ninebodiesreset,lengths98/102/117/101/136/123/118/119/113',known_information='Allninepublicforks,49mask,noadjacentdoubles,83labels,copiedisomorphblocks,K50areexposed;nofreshmessageprediction.',iid_seeds=list(range(1187600000,1187600004)),opening_seeds=list(range(1187600100,1187600104)),parent_seeds=list(range(1187300000,1187300004)),null=pin('scripts/m103_1187_null.py'),horizons=[98,255,512,1027],prefix='Rowmajorconcatenatedcells,truncateatH',query_seconds=60,raised_query_seconds=120,per_packet_seconds=360,workers=2,library_threads=1,memory_cap=6*1024**3,stage_end=END.isoformat(),schedule='Fairhorizonroundsat98,255,512,1027 forEyeandall12controls;UNSATimplieshigherUNSATandSATimplieslowerSAT;retainwitness. Afterprimaryrounds,raised120sforCAPifroom,thenexactbisectiononallpacketswithbounds. Nodeadline-truncatedcaps. EveryresultremainsUNKNOWNunlessproved.',ranking='Firstdeathinterval[dlo,dhi],rightcensoredthrough1027ifSATfull;ascendingrankboundsretainingties. SURVIVAL_EXCESS iff Eye lower>=everycontrolupper+25;EARLY_DEATH_EXCESS iffEyeupper<=everycontrollower-25;NO_EXCESSifboundsprovebothseparationsfalse;elseUNKNOWN_CAPPED.',readability='EveryfullSATindependentlyre-encryptedandA27v3reportedwithcontrolrate;prefixSATisalegalwitnessnotrecoveredEyeplaintext',readability_rule=pin(R/'READABILITY1187.json'),leftover='Raisedcapfirstdeathrefinementforeachqualifiedresolvedengine;unresolvedenginecapsdonotqualifyadditionalEyeinference.'))
 checkpoint('FREEZE1187 fixed Eye legality horizons and twelve matched controls after passed crib gates')
 rel=str((R/'FREEZE1187.json').relative_to(ROOT));assert subprocess.check_output(['git','show','origin/main:'+rel])==(R/'FREEZE1187.json').read_bytes();write(R/'FREEZE_PUSH_RECEIPT1187.json',dict(commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),freeze=pin(R/'FREEZE1187.json'),pushed=True,utc=dt.datetime.now(dt.timezone.utc).isoformat()))

def prepare():
 clock('stage4_single_import_before');assert read(R/'FREEZE_PUSH_RECEIPT1187.json')['pushed'];assert not (R/'EYE_IMPORT1187.json').exists();f=read(R/'FREEZE1187.json');raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==f['raw_sha256'];d=json.loads(raw)['messages'];ct=[d[n]['values'][1:] for n in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']];assert list(map(len,ct))==L
 from m103_1187_column import statistic
 assert statistic(ct)==50
 ip=G/'inputs/eye_once.json';write(ip,dict(ciphertext=ct));assert pin(ip)['sha256']==PACKET_SHA;write(R/'EYE_IMPORT1187.json',dict(packet=pin(ip),known_K_confirmed=50,raw_reads=1,canonical_sha=PACKET_SHA,freeze=pin(R/'FREEZE_PUSH_RECEIPT1187.json'),before_calls=True));rows=[dict(kind='Eye',case=0,input=pin(ip))]
 for kind,base,c in [('iid',1187600000,False),('opening',1187600100,True)]:
  for i in range(4):
   p=G/f'inputs/eye_control_{kind}_{i}.json';packet=random_packet(base+i,c);assert packet==random_packet(base+i,c);write(p,dict(ciphertext=packet));rows.append(dict(kind=kind,case=i,seed=base+i,input=pin(p),seed_replayed=True))
 for i in range(4):
  spec=G/f'inputs/eye_parent_spec_{i}.json';p=G/f'inputs/eye_parent_{i}.json';write(spec,dict(parent=ct,seed=1187300000+i));cr=child('scripts/m103_1187_null.py',[spec,p],30,'eye_parent_'+str(i));x=read(p) if p.exists() else dict(status='CAP');assert x['status']=='PASS',x;rows.append(dict(kind='parent',case=i,seed=1187300000+i,input=pin(p),seed_replayed=x['seed_replayed'],changes=x['changes']))
 write(R/'EYE_CONTROL_SEAL1187.json',dict(rows=rows,before_any_calls=True));return rows

def query(case,h,cap):
 name=case['name'];tag=f"eye_{name}_{case['kind']}{case['case']}_{h}_{cap}";ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';ct=read(ROOT/case['input']['path'])['ciphertext'];write(ip,dict(name=name,ct=prefix(ct,h),seconds=cap,tag=tag));cr=child('scripts/m103_1187_engine.py',[ip,op],cap+8,tag);r=read(op) if op.exists() else dict(status='CAPPED');result=dict(horizon=h,cap=cap,status=r['status'],input=pin(ip),output=pin(op) if op.exists() else None,monitor=cr['reason']);case['spent']+=r.get('seconds',cap)
 if r['status']=='SAT':
  for w in r.get('witnesses',[]):assert independent_encrypt(name,w['key'],w['plaintext'])==prefix(ct,h)
  result['independent_scalar_replay']=True
  case['lo']=max(case['lo'],h)
  if h==1027:
   result['certification']=certify(name,ct,r)
   for w in r.get('witnesses',[]):print('FULL_SAT_PUZZLE_TEXT',name,case['kind'],case['case'],json.dumps([''.join(ABC[a] for a in row) for row in w['plaintext']]),flush=True)
 elif r['status']=='UNSAT':case['hi']=h if case['hi'] is None else min(case['hi'],h)
 case['trace'].append(result);savecase(case);return case

def savecase(case):
 case['bracket']=[case['lo']+1,case['hi']];case['first_death']=case['hi'] if case['hi'] is not None and case['hi']==case['lo']+1 else None;case['exact']=case['first_death'] is not None or case['lo']==1027
 case['required_horizons']=[dict(horizon=h,status='SAT_IMPLIED' if case['lo']>=h else 'UNSAT_IMPLIED' if case['hi'] is not None and case['hi']<=h else 'CAPPED' if any(q['horizon']==h for q in case['trace']) else 'UNRUN_TIME_LIMIT') for h in (98,255,512,1027)]
 write(G/f"outputs/eye_case_{case['name']}_{case['kind']}{case['case']}.json",case)

def compare(cases,name):
 sub=[x for x in cases if x['name']==name];eye=next(x for x in sub if x['kind']=='Eye');controls=[x for x in sub if x['kind']!='Eye'];a=eye['lo']+1;b=eye['hi'] if eye['hi'] is not None else float('inf');bounds=[(x['lo']+1,x['hi'] if x['hi'] is not None else float('inf')) for x in controls];surv=all(a>=d+25 for c,d in bounds);early=all(b<=c-25 for c,d in bounds);surv_impossible=any(b< c+25 for c,d in bounds);early_impossible=any(a>d-25 for c,d in bounds);label='SURVIVAL_EXCESS' if surv else 'EARLY_DEATH_EXCESS' if early else 'NO_EXCESS' if surv_impossible and early_impossible else 'UNKNOWN_CAPPED'
 return dict(name=name,label=label,Eye_death_interval=[a,eye['hi']],ascending_rank_interval=[1+sum(d<a for c,d in bounds),1+sum(c<=b for c,d in bounds)],denominator=13,exact=all(x.get('first_death') is not None for x in sub),full_SAT=sum(x['lo']==1027 for x in sub),readable_Eye=any(q.get('certification',{}).get('readable',False) for q in eye['trace']),readable_controls=sum(any(q.get('certification',{}).get('readable',False) for q in x['trace']) for x in controls),scope='Cappedintervalsrankasunknown,notanexactempiricalrankorpvalue;25cellsrequiredforseparation.')

def main():
 names=[x['name'] for x in read(R/'GATE1187.json')['summary'] if x['passed']];freeze(names)
 if not names:write(R/'EYE1187.json',dict(status='NO_PASSED_GATE',Eye_imports=0,rows=[]));checkpoint('stage4 no released Eye trial');return
 inputs=prepare();cases=[dict(name=name,**row,lo=0,hi=None,spent=0,trace=[]) for name in names for row in inputs]
 def runjobs(jobs):
  with ThreadPoolExecutor(max_workers=2) as pool:
   futures=[pool.submit(query,*j) for j in jobs]
   for f in as_completed(futures):f.result()
  write(R/'EYE_PROGRESS1187.json',dict(cases=[{k:v for k,v in c.items() if k!='trace'} for c in cases],comparisons=[compare(cases,n) for n in names]))
 for h in (98,255,512,1027):
  jobs=[]
  for c in cases:
   if c['lo']>=h or (c['hi'] is not None and c['hi']<=h):continue
   if dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=math.ceil((len(jobs)+1)/2)*70)>END:break
   jobs.append((c,h,60))
  runjobs(jobs)
 # Raised-cap retries, then bisection; every accepted elementary job retains
 # its full cap and obeys the per-packet measured search budget.
 for phase in ('raised','bisect'):
  while dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=130)<END:
   jobs=[]
   for c in cases:
    if c['exact']:continue
    if phase=='raised':
     hs=[q['horizon'] for q in c['trace'] if q['status']=='CAPPED' and q['cap']==60 and not any(z['horizon']==q['horizon'] and z['cap']==120 for z in c['trace'])]
     hs=[h for h in hs if h>c['lo'] and (c['hi'] is None or h<c['hi'])];h=hs[0] if hs else None;cap=120
    else:
     h=(c['lo']+(c['hi'] if c['hi'] is not None else 1027))//2;cap=60
     if h<=c['lo'] or any(q['horizon']==h for q in c['trace']):h=None
    if h is None or c['spent']+cap>360:continue
    if dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=math.ceil((len(jobs)+1)/2)*(cap+10))>END:break
    jobs.append((c,h,cap))
   if not jobs:break
   runjobs(jobs)
 for c in cases:savecase(c)
 write(R/'EYE1187.json',dict(Eye_imports=1,comparisons=[compare(cases,n) for n in names],case_files=[pin(G/f"outputs/eye_case_{c['name']}_{c['kind']}{c['case']}.json") for c in cases],readable_Eye=any(compare(cases,n)['readable_Eye'] for n in names),case_budget=360,actual_solver_calls=sum(len(c['trace']) for c in cases),unrun_horizon_slots=sum(r['status']=='UNRUN_TIME_LIMIT' for c in cases for r in c['required_horizons']),all_returned_keys_scalar_replayed=True))
 write(R/'EYE_PAYLOAD_PINS1187.json',dict(files=[pin(p) for folder in ('inputs','outputs','logs') for p in sorted((G/folder).glob('eye*')) if p.is_file()],hashed_inside_Stage4=True,all_returned_keys_independently_replayed=True,original_imports=1))
 clock('stage4_complete');checkpoint('stage4 frozen Eye legality and twelve matched-control rank intervals')
if __name__=='__main__':main()
