"""Fresh puzzle-owner gates; no actual-input decode without a passed gate."""
from osf999_common import *
from osf999_pilot import null_plain
from osf999_power import source,plant
from osf999_solver import run,score,check
from osf999_laws import free_r
from osf999_fixed_partition import partition
def freeze():
 p=read(R/'PILOT999.json');eligible=p['eligible'];members=[m for m in eligible if m['route']!='free'or m.get('r_is_proven_minimum')]
 protocol=dict(members=members,ineligible_free=[m for m in eligible if m not in members],plants_per_member=4,nulls_per_member=4,restarts=32,steps=400000,cap_seconds=30,free_partitions=2,free_capacity_cap_seconds=20,thresholds=p['thresholds'],pilot_sha256=sha(R/'PILOT999.json'),solver_sha256=sha(ROOT/'scripts/osf999_solver.cpp'),wrapper_sha256=sha(ROOT/'scripts/osf999_solver.py'),binary_sha256=sha(G/'solver.dylib'),source_recipe_sha256=sha(ROOT/'scripts/osf999_source.py'),null_policy='Four IID-on-template matched nulls per member; exactly the same source equality components, alphabet, random table and budget. Eye-parent nulls separately use pinned997 certified block preservation.',success='At least3/4 plants >=98% correct characters, every residual certified by an alternative legal key that re-encrypts all1027 characters exactly; every null score below frozen threshold and no readable null text. All outputs globally sealed before reveal. Only exact accepted recovery under the declared model counts. No retries.',source_policy='Four distinct public books per alphabet; IDs/raw/exact/collapsed hashes disjoint from all committed public source manifests at freeze, including candidate reservations. Fresh audit before generation. No gate sources fetched when no eligible member.',seed_namespace='999500000+10000*member_index+100*case, key+1/null+2/solver+3',before_gate_generation=True)
 write(R/'GATE999.json',protocol)
 write(R/'EYE_RUN999.json',dict(members=members,gate_sha256=sha(R/'GATE999.json'),budget={k:protocol[k]for k in['restarts','steps','cap_seconds','free_partitions','free_capacity_cap_seconds']},thresholds=p['thresholds'],model_pins=read(R/'PINS999.json')['models'],nulls='Four unchanged997 block-preserving Eye-parent nulls first; certification mandatory. Seeds999900000+4*j+i, j=100+member_index,i=0..3.',eye='One frozen call per gated member. Marker written before call; no retry. Copy law never used as a plaintext crib.',selection='Maximum normalized order4 likelihood over frozen restarts/partitions. Print selected decode verbatim if score>=frozen acceptance score; readable prose and exact re-encryption still required for solution.',before_gate_generation=True))
 if not members:
  write(R/'GATE_RESULT999.json',dict(label='NO_ELIGIBLE_MEMBER',members=[],plants=0,nulls=0,reason='No Eye-capacity-compatible pilot recovered both fresh texts at98% with the frozen null-score margin. Unproved free minima cannot release a minimum-r Eye route.'))
  write(R/'EYE999_RESULT.json',dict(label='NOT_AUTHORIZED_NO_GATE',eye_calls=0,null_calls=0,readable=False,members=[]))
 print(canon(dict(gate_members=len(members))))
def sources():
 f=read(R/'GATE999.json')
 if not f['members']:return
 from osf999_sources import fetch
 import urllib.request
 inv=read(R/'SOURCE_INVENTORY999.json');ids=set(inv['excluded_ids']);hs=set(inv['excluded_hashes']);rows=[];chosen={}
 for A in sorted({m['A']for m in f['members']}):
  alpha='A'+str(A);chosen[alpha]=[]
  if A==27:candidates=range(73001,73401)
  else:
   with urllib.request.urlopen('https://www.gutenberg.org/browse/languages/fi.html',timeout=30)as response:page=response.read().decode()
   candidates=list(dict.fromkeys(map(int,re.findall(r'/ebooks/(\d+)',page))))
  for bid in candidates:
   if bid in ids:continue
   try:
    row=fetch(alpha,bid,100000);assert not hs.intersection(row[k]for k in['raw_sha256','normalized_sha256','collapsed_sha256']);chosen[alpha].append(bid)
    hs.update(row[k]for k in['raw_sha256','normalized_sha256','collapsed_sha256'])
   except Exception as e:row=dict(book=bid,alphabet=alpha,rejected=repr(e))
   ids.add(bid);rows.append(row);write(R/'GATE_SOURCES999.json',dict(chosen=chosen,rows=rows,complete=False,inventory_sha256=sha(R/'SOURCE_INVENTORY999.json')))
   if len(chosen[alpha])==4:break
  assert len(chosen[alpha])==4,('PUBLIC_SOURCE_POOL_EXHAUSTED',alpha)
 write(R/'GATE_SOURCES999.json',dict(chosen=chosen,rows=rows,complete=True,inventory_sha256=sha(R/'SOURCE_INVENTORY999.json')))
def make():
 assert(R/'PUSHED_GATE999.json').exists();f=read(R/'GATE999.json');jobs=[]
 if not f['members']:return
 sources=read(R/'GATE_SOURCES999.json');assert sources['complete']
 for j,memb in enumerate(f['members']):
  for i in range(8):
   seed=999500000+10000*j+100*i;A=memb['A'];bid=sources['chosen']['A'+str(A)][i%4];src=source(A,seed,bid);pt=src['plaintext'];nullinfo=None
   if i>=4:pt,nullinfo=null_plain(src,A,seed+2)
   m=dict(memb['map'])
   if memb['route']=='free':m['map']=[x%m['r']for x in random.Random(seed+8).sample(range(83),83)]
   ct,E=plant(pt,m,A,seed+1,memb['h']);name='GATE_'+memb['id']+'_'+str(i);public_map={k:v for k,v in m.items()if k!='map'}if memb['route']=='free'else m;inp=dict(name=name,member=memb['id'],route=memb['route'],ciphertext=ct,map=public_map,A=A,h=memb['h'],seed=seed+3)
   write(G/'inputs'/(name+'.json'),inp);write(G/'answers'/(name+'.json'),dict(kind='plant'if i<4 else'null',plaintext=pt,source=src,encoding=E,true_map=m,null_certificate=nullinfo));jobs.append(name)
 write(R/'GATE_INPUTS999.json',dict(jobs=jobs,inputs={n:sha(G/'inputs'/(n+'.json'))for n in jobs},answer_commitments={n:sha(G/'answers'/(n+'.json'))for n in jobs}))
def solve(inp,f):
 runs=[]
 if inp['route']=='free':
  for j in range(f['free_partitions']):
   z=partition(inp['ciphertext'],inp['A'],inp['map']['r'],inp['seed']+j+1,f['free_capacity_cap_seconds'])
   if 'partition'not in z:continue
   m=dict(id='RECOVERED_FREE',kind='free',r=inp['map']['r'],k=1,reset=True,map=z['partition']);rr=run(inp['ciphertext'],m,inp['A'],inp['seed']+j,h=inp['h'],restarts=f['restarts'],steps=f['steps'],cap=f['cap_seconds']);rr['recovered_map']=m;runs.append(rr)
 else:runs=[run(inp['ciphertext'],inp['map'],inp['A'],inp['seed'],h=inp['h'],restarts=f['restarts'],steps=f['steps'],cap=f['cap_seconds'])]
 return dict(selected=max(runs,key=lambda z:z.get('score',-1e100))if runs else dict(status='NO_PARTITION',score=-1e100),runs=runs)
def execute():
 f=read(R/'GATE999.json')
 if not f['members']:return
 from concurrent.futures import ThreadPoolExecutor,as_completed
 jobs=read(R/'GATE_INPUTS999.json')['jobs'];calls=[]
 def one(n):
  inp=read(G/'inputs'/(n+'.json'));out=solve(inp,f);write(G/'outputs'/(n+'.json'),out);return dict(name=n,score=out['selected'].get('score'),output_sha256=sha(G/'outputs'/(n+'.json')),calls=len(out['runs']))
 normal=[n for n in jobs if read(G/'inputs'/(n+'.json'))['route']!='free']
 for n in jobs:
  if n not in normal:calls.append(one(n));clock('gate_free_call',name=n)
 with ThreadPoolExecutor(max_workers=2)as pool:
  for future in as_completed([pool.submit(one,n)for n in normal]):calls.append(future.result());clock('gate_call',name=calls[-1]['name'])
 write(R/'GATE_SEAL999.json',dict(calls=calls,outputs={n:sha(G/'outputs'/(n+'.json'))for n in jobs},sealed_before_grading=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
def grade():
 f=read(R/'GATE999.json')
 if not f['members']:return
 seal=read(R/'GATE_SEAL999.json');rows=[]
 for name in read(R/'GATE_INPUTS999.json')['jobs']:
  assert sha(G/'outputs'/(name+'.json'))==seal['outputs'][name];inp=read(G/'inputs'/(name+'.json'));ans=read(G/'answers'/(name+'.json'));out=read(G/'outputs'/(name+'.json'))['selected'];p=out.get('plaintext',[]);correct=sum(a==b for a,b in zip(flatten(p),flatten(ans['plaintext'])));m=out.get('recovered_map',inp['map']);valid=out['status']=='LEGAL'and check(inp['ciphertext'],m,inp['A'],out['D'],p,inp['h'])['valid'];threshold=f['thresholds'][f'{inp["A"]}_{inp["h"]}'];ok=correct>=math.ceil(.98*1027)and valid and out.get('score',-1e100)>=threshold
  rows.append(dict(name=name,member=inp['member'],kind=ans['kind'],correct=correct,valid=valid,residual_equivalence_certified=valid,score=out.get('score'),threshold=threshold,qualifies=ok))
 members=[]
 for memb in f['members']:
  rr=[r for r in rows if r['member']==memb['id']];plants=[r for r in rr if r['kind']=='plant'];nulls=[r for r in rr if r['kind']=='null'];passed=sum(r['qualifies']for r in plants)>=3 and all(r['score']<r['threshold']for r in nulls);members.append(dict(member=memb['id'],plants_qualifying=sum(r['qualifies']for r in plants),plant_correct=[r['correct']for r in plants],null_scores=[r['score']for r in nulls],label='GATE_PASS'if passed else'GATE_FAIL'))
 write(R/'GATE_RESULT999.json',dict(rows=rows,members=members,plants=sum(r['kind']=='plant'for r in rows),nulls=sum(r['kind']=='null'for r in rows),sealed_before_grading=True,label='COMPLETE'))
def eye():
 f=read(R/'GATE999.json');gr=read(R/'GATE_RESULT999.json');passed={r['member']for r in gr['members']if r['label']=='GATE_PASS'}
 if not passed:
  write(R/'EYE999_RESULT.json',dict(label='NOT_AUTHORIZED_NO_GATE',eye_calls=0,null_calls=0,readable=False,members=[]));return
 assert(R/'PUSHED_GATE999.json').exists();ct=read(G/'EYE_INPUT.json')['ciphertext'];from osf999_nulls import null904
 from osf999_nullcert import certificate
 results=[]
 for j,memb in enumerate(f['members']):
  if memb['id']not in passed:continue
  marker=R/('EYE_STARTED_'+memb['id']+'.json');assert not marker.exists(),'ONE_EYE_RUN_PER_GATED_MAP';nulls=[]
  for i in range(4):
   seed=999900000+4*(100+j)+i;null,prod=null904(ct,seed)
   if null is None:nulls.append(dict(seed=seed,label='NULL_BUILD_BLOCKED',production=prod));break
   cert=certificate(ct,null,prod['permutation']);assert cert['label']=='NULL_CERTIFIED';inp=dict(route=memb['route'],map=memb['map'],A=memb['A'],h=memb['h'],ciphertext=null,seed=999800000+100*j+i);out=solve(inp,f);name=f'EYE_NULL_{memb["id"]}_{i}';write(G/'outputs'/(name+'.json'),out);nulls.append(dict(seed=seed,label='NULL_CERTIFIED',certificate=cert,score=out['selected'].get('score'),status=out['selected']['status'],output_sha256=sha(G/'outputs'/(name+'.json'))))
  if len(nulls)!=4 or any(z['label']!='NULL_CERTIFIED'for z in nulls):results.append(dict(member=memb['id'],label='NULL_PREREQUISITE_FAILED',nulls=nulls,eye_calls=0));continue
  write(marker,dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),gate_sha256=sha(R/'GATE999.json'),eye_run_sha256=sha(R/'EYE_RUN999.json'),nulls_completed_first=True))
  inp=dict(route=memb['route'],map=memb['map'],A=memb['A'],h=memb['h'],ciphertext=ct,seed=999850000+j);out=solve(inp,f);write(G/'outputs'/('EYE_'+memb['id']+'.json'),out);selected=out['selected'];threshold=f['thresholds'][f'{memb["A"]}_{memb["h"]}'];hit=selected.get('score',-1e100)>=threshold;res=dict(member=memb['id'],eye_calls=1,status=selected['status'],score=selected.get('score'),threshold=threshold,nulls=nulls,clears_score=hit,readable=False,exact_reencryption=selected.get('checks',{}).get('exact_reencryption',False))
  if hit:res['decode_verbatim']=[''.join(ALPH['A'+str(memb['A'])][a]for a in row)for row in selected['plaintext']];print(canon(dict(member=memb['id'],decode_verbatim=res['decode_verbatim'])))
  results.append(res);write(R/'EYE999_RESULT.json',dict(members=results,eye_calls=sum(z['eye_calls']for z in results),null_calls=sum(len(z['nulls'])for z in results),readable=False,label='COMPLETE'))
if __name__=='__main__':stage('stage3_'+sys.argv[1],dict(freeze=freeze,sources=sources,make=make,run=execute,grade=grade,eye=eye)[sys.argv[1]])
