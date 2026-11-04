"""Serial exact-crib puzzle controls, sealed owner gates and one Eye run/arm."""
from m72_1002_common import *
from m72_1002_counts import d1
from m72_1002_extract import normalized_map
from m72_1002_plants import menu_plant,keyed,PAIRS
from m72_1002_search import call,hits
from m72_1002_physical import encrypt,decode
from m72_1002_nulls import generate,independent_blocks,native_blocks,certificate

def cribs(e,A):return [[ALPH[A].index(c)for c in s]for s in e['prefixes']]
def entries(m):return [('real',i,e)for i,e in enumerate(m['real'])]+[(k,i,e)for k in ['D1','D2']for i,e in enumerate(m[k])]
def selected(hh):return min(hh,key=lambda h:(h['w'],h['q']))if hh else None

SAVED={x['name']:x for x in (json.loads(line) for line in (G/'calls1002.jsonl').read_text().splitlines())}if(G/'calls1002.jsonl').exists()else{}

def saved_call(name,ct,crib,A):
 if name in SAVED:
  row=SAVED[name];assert sha(G/'inputs'/(name+'.in'))==row['input_sha256']and sha(G/'outputs'/(name+'.jsonl'))==row['output_sha256'];return row
 return call(name,'M61_A4',ct,crib,A=A)

def sweep(phase,A,plant,ct,menu):
 rows=[];es=entries(menu)
 for k,(kind,i,e)in enumerate(es):
  name=f'{phase}_A{A}_p{plant}_{kind}_{i:04d}'
  s=saved_call(name,ct,cribs(e,A),A)
  rows.append(dict(kind=kind,index=i,plant=plant,phase=phase,entry=e['id'],**s))
  if(k+1)%200==0:
   write(G/f'progress_{phase}_{A}_{plant}.json',dict(completed=k+1,planned=len(es),caps=sum(not x['exhaustive']for x in rows),keys=sum(x['hits']for x in rows)))
   print(phase,A,plant,k+1,'/',len(es),flush=True)
 return rows

def seal(phase,rows):
 p=G/f'{phase}_calls.json';write(p,rows)
 write(R/f'{phase}_OUTPUT_SEAL1002.json',dict(calls=len(rows),calls_sha256=sha(p),outputs_digest=digest({s['name']:s['output_sha256']for s in rows}),before_grade=True,separation='same-executor procedural, not OS blindness'))

def grade(A,plant,phase,rr,ans,ct,hidden):
 positive=[s for s in rr if s['phase']==phase and s['A']==A and s['plant']==plant]
 hh=[h for s in positive if s['kind']=='real'for h in hits(s['name'])];h=selected(hh)
 correct=0;valid=False
 if h:
  assert decode('M61_A4',h['w'],h['q'],ct,A)==h['text']
  assert encrypt('M61_A4',h['w'],h['q'],h['text'],A)==ct
  assert encrypt('M61_A4',ans['w'],ans['q'],ans['text'],A)==ct
  correct=sum(a==b for x,y in zip(h['text'],ans['text'])for a,b in zip(x,y));valid=True
 controls=[s for s in positive if s['kind']!='real'or s['index']!=hidden]
 return dict(A=A,plant=plant,correct=correct,exact=correct==1027,valid=valid,all_residuals_legal_ciphertext_equivalent=valid,hidden=hidden,truth_keys=sum(s['hits']for s in positive if s['kind']=='real'and s['index']==hidden),wrong_real_keys=sum(s['hits']for s in controls if s['kind']=='real'),D1_keys=sum(s['hits']for s in positive if s['kind']=='D1'),D2_keys=sum(s['hits']for s in positive if s['kind']=='D2'),control_caps=sum(not s['exhaustive']for s in controls),caps=sum(not s['exhaustive']for s in positive),calls=len(positive),seconds=sum(s['wall_seconds']for s in positive),selected_w=h['w']if h else None,selected_naming=h['q']if h else None,residual=1027-correct)

def power():
 clock('stage2_power_before');plans=[];seals=[]
 if not (R/'POWER_INPUT_SEAL1002.json').exists():
  for arm in read(R/'MENU1002.json')['arms']:
   A=arm['A'];base=read(G/f'menu_A{A}.json');reserved=read(G/f'power_reserved_A{A}.json')
   if not base['real']:continue
   for i,e in enumerate(reserved):
    seed=1002200000+10000*A+i;rng=random.Random(seed);hidden=rng.randrange(len(base['real']));m=json.loads(canon(base));m['real'][hidden]=e;m['D1']=d1(m['real'],A)
    source_spec=next(s for s in read(R/'PROPOSALS1002.json')['sources']if s['id']==e['source']);source=normalized_map((ROOT/source_spec['path']).read_text(),A,'R1')[1]
    ans,ct=menu_plant(e,source,A,seed);ans['hidden']=hidden
    ip=G/'inputs'/f'POWER_A{A}_{i}.json';ap=G/'answers'/f'POWER_A{A}_{i}.json';mp=G/f'POWER_menu_A{A}_{i}.json';write(ip,dict(ct=ct));write(ap,ans);write(mp,m)
    seals.append(dict(A=A,plant=i,input_sha256=sha(ip),answer_sha256=sha(ap),menu_sha256=sha(mp),seed=seed,forks=36,copied_passages=18));plans.append((A,i,ct,m))
  write(R/'POWER_INPUT_SEAL1002.json',dict(plants=seals,before_solver=True))
 else:
  for row in read(R/'POWER_INPUT_SEAL1002.json')['plants']:
   A,i=row['A'],row['plant'];ip=G/'inputs'/f'POWER_A{A}_{i}.json';mp=G/f'POWER_menu_A{A}_{i}.json';assert sha(ip)==row['input_sha256']and sha(mp)==row['menu_sha256'];plans.append((A,i,read(ip)['ct'],read(mp)))
 rows=[]
 for A,i,ct,m in plans:rows+=sweep('POWER',A,i,ct,m)
 seal('POWER',rows);grades=[];arms=[]
 for A,i,ct,m in plans:
  ans=read(G/'answers'/f'POWER_A{A}_{i}.json');grades.append(grade(A,i,'POWER',rows,ans,ct,ans['hidden']))
 for A in [27,30]:
  gs=[g for g in grades if g['A']==A];m=read(G/f'menu_A{A}.json');d1bad=any(g['D1_keys']for g in gs)
  d2ready=len(m['D2'])>=math.ceil(len(m['real'])/10)
  legal_mode='D2_ONLY'if d1bad and d2ready else'D1_D2'
  eligible=len(gs)==2 and all(g['exact']and not g['wrong_real_keys']and not g['D2_keys']and g['control_caps']==0 for g in gs)and(not d1bad or d2ready)
  if A==27 and d1bad:eligible=False
  arms.append(dict(A=A,eligible=eligible,decoy_mode=legal_mode,D1_validated=not d1bad,D2_meets_ten_percent=d2ready,reason='PASS'if eligible else'NO_ENTRIES'if not gs else'D1_FAIL_NO_REQUIRED_CONTROL'if d1bad else'POWER_RECOVERY_OR_WRONG_CONTROL_FAIL'))
 write(R/'POWER1002.json',dict(rows=grades,arms=arms,calls=len(rows),keys=sum(s['hits']for s in rows),caps=sum(not s['exhaustive']for s in rows),seconds=sum(s['wall_seconds']for s in rows),owner_gate_credit=False))
 clock('stage2_power_checkpoint',arms=arms,calls=len(rows))

def gate_generate():
 from m72_1002_sourceplant import packet,provenance
 clock('stage3_gate_generate_before');f=read(R/'FREEZE1002.json');assert read(R/'GATE_PUSHED1002.json')['pushed']
 plans=[];seals=[]
 for arm in f['arms']:
  A=arm['A'];base=read(G/f'menu_A{A}.json')
  if arm['decoy_mode']=='D2_ONLY':base['D1']=[]
  books=[b for b in read(R/'FRESHNESS1002.json')['chosen']if b['A']==A]
  for i,book in enumerate(books):
   seed=1002300000+10000*A+i;src=packet(f'A{A}',book['book'],seed);provenance(src);pt=src['plaintext'];ans,ct=keyed(pt,A,seed+10000)
   rng=random.Random(1002400000+10000*A+i);hidden=rng.randrange(len(base['real']));e=dict(id=f'GATE_TRUE_A{A}_{i}',kind='real',prefixes=[''.join(ALPH[A][a]for a in b[:n])for b,n in zip(pt,SHAPES['A4'])]);m=json.loads(canon(base));m['real'][hidden]=e
   if m['D1']:m['D1']=d1(m['real'],A)
   ans.update(hidden=hidden,book=book['book'],source=src);write(G/'answers'/f'GATE_A{A}_{i}.json',ans);ip=G/'inputs'/f'GATE_A{A}_{i}.json';mp=G/f'GATE_menu_A{A}_{i}.json';write(ip,dict(ct=ct));write(mp,m)
   assert independent_blocks(ct)==native_blocks(ct,'938_943')
   null,cert=generate(ct,1002500000+10000*A+i,extra_pairs=PAIRS);assert cert['label']=='NULL_CERTIFIED',cert
   np=G/'inputs'/f'GATE_NULL_A{A}_{i}.json';write(np,dict(ct=null,certificate=cert))
   seals.append(dict(A=A,plant=i,book=book['book'],input_sha256=sha(ip),answer_sha256=sha(G/'answers'/f'GATE_A{A}_{i}.json'),menu_sha256=sha(mp),null_sha256=sha(np),seed=seed,forks=36,copy_pairs=18));plans.append(dict(A=A,plant=i))
 write(R/'GATE_INPUT_SEAL1002.json',dict(plants=seals,before_solver=True))
 write(G/'gate_plans.json',plans);clock('stage3_gate_generate_checkpoint',plants=len(plans))

def gate():
 clock('stage3_gate_before');plans=read(G/'gate_plans.json');rows=[]
 for p in plans:
  A,i=p['A'],p['plant'];m=read(G/f'GATE_menu_A{A}_{i}.json')
  rows+=sweep('GATE',A,i,read(G/'inputs'/f'GATE_A{A}_{i}.json')['ct'],m)
  rows+=sweep('GATE_NULL',A,i,read(G/'inputs'/f'GATE_NULL_A{A}_{i}.json')['ct'],m)
 seal('GATE',rows);grades=[];arms=[]
 for p in plans:
  A,i=p['A'],p['plant'];ans=read(G/'answers'/f'GATE_A{A}_{i}.json');ct=read(G/'inputs'/f'GATE_A{A}_{i}.json')['ct'];g=grade(A,i,'GATE',rows,ans,ct,ans['hidden']);nn=[s for s in rows if s['phase']=='GATE_NULL'and s['A']==A and s['plant']==i];g.update(null_calls=len(nn),null_keys=sum(s['hits']for s in nn),null_caps=sum(not s['exhaustive']for s in nn));g['passed']=g['correct']>=1007 and g['valid']and g['wrong_real_keys']==g['D1_keys']==g['D2_keys']==g['control_caps']==g['null_keys']==g['null_caps']==0;grades.append(g)
 for A in sorted({p['A']for p in plans}):
  gs=[g for g in grades if g['A']==A];arms.append(dict(A=A,recoveries=sum(g['passed']for g in gs),total=len(gs),passed=len(gs)==4 and sum(g['passed']for g in gs)>=3 and all(g['wrong_real_keys']==g['D1_keys']==g['D2_keys']==g['control_caps']==g['null_keys']==g['null_caps']==0 for g in gs)))
 write(R/'GATE_RESULT1002.json',dict(rows=grades,arms=arms,calls=len(rows),keys=sum(s['hits']for s in rows),caps=sum(not s['exhaustive']for s in rows),seconds=sum(s['wall_seconds']for s in rows)))
 clock('stage3_gate_checkpoint',arms=arms)


def eye():
 clock('stage4_before');f=read(R/'FREEZE1002.json');assert read(R/'GATE_PUSHED1002.json')['pushed'];assert read(R/'FRESHNESS_CLOSE1002.json')['credited']
 gs=read(R/'GATE_RESULT1002.json')['arms'];admitted=[x for x in f['arms']if next(g for g in gs if g['A']==x['A'])['passed']]
 assert admitted,'No admitted arm; do not open Eye packet'
 pin=read(R/'PINS1002.json')['packet_metadata_only'];path=Path(pin['path']);assert not (R/'EYE_ACCESS1002.json').exists()
 write(R/'EYE_ACCESS1002.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),path=str(path),allowance='one read shared by frozen alphabet arms',admitted=[x['A']for x in admitted],unexamined='Whether any frozen natural crib yields a legal complete A4 key; all-nine tree/copy facts are prior calibration, not new predictions.'))
 raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==pin['sha256'];packet=json.loads(raw);ct=packet['ciphertext'];validate_framing(ct);assert set(flatten(ct))==set(range(83));write(G/'EYE_INPUT.json',packet)
 assert independent_blocks(ct)==native_blocks(ct,'938_943')
 results=[];allrows=[];stop=False
 for arm in admitted:
  A=arm['A'];j=0 if A==27 else 1;m=read(G/f'menu_A{A}.json')
  if arm['decoy_mode']=='D2_ONLY':m['D1']=[]
  certs=[];nulls=[]
  for i in range(4):
   null,cert=generate(ct,1002900000+4*j+i);assert cert['label']=='NULL_CERTIFIED';nulls.append(null);certs.append(cert);write(G/'inputs'/f'EYE_NULL_A{A}_{i}.json',dict(ct=null,certificate=cert))
  write(R/f'EYE_NULL_CERTIFICATES_A{A}_1002.json',dict(rows=certs,before_search=True))
  rows=[]
  for phase,plant,parent in [('EYE_NULL',i,n)for i,n in enumerate(nulls)]+[('EYE',0,ct)]:
   for k,(kind,index,e)in enumerate(entries(m)):
    name=f'{phase}_A{A}_p{plant}_{kind}_{index:04d}';s=saved_call(name,parent,cribs(e,A),A);row=dict(phase=phase,plant=plant,kind=kind,index=index,entry=e['id'],**s);rows.append(row)
    if s['hits']:
     hs=hits(name)
     for h in hs:assert encrypt('M61_A4',h['w'],h['q'],h['text'],A)==parent
     label='EYE_LOOSE'if phase=='EYE_NULL'or kind!='real'else'EYE_CANDIDATE'
     text=[''.join(ALPH[A][a]for a in b)for b in hs[0]['text']]
     write(R/'EYE_HIT1002.json',dict(label=label,A=A,phase=phase,kind=kind,entry=e['id'],witness=hs[0],decoded_text=text,independent_physical_reencryption=True,solved_claim=False));print('IMMEDIATE_EYE_HIT',label,canon(text),flush=True);stop=True;break
    if(k+1)%200==0:
     write(G/f'progress_{phase}_{A}_{plant}.json',dict(completed=k+1,planned=len(entries(m)),caps=sum(not x['exhaustive']for x in rows),keys=sum(x['hits']for x in rows)));print(phase,A,plant,k+1,'/',len(entries(m)),flush=True)
   if stop:break
   if phase=='EYE_NULL'and any(not r['exhaustive']for r in rows):break
  allrows+=rows;seal(f'EYE_A{A}',rows)
  byclass={k:dict(calls=len(v),keys=sum(x['hits']for x in v),caps=sum(not x['exhaustive']for x in v),wall_seconds=sum(x['wall_seconds']for x in v),native_seconds=sum(x['seconds']for x in v))for k in ['EYE_NULL_real','EYE_NULL_D1','EYE_NULL_D2','EYE_real','EYE_D1','EYE_D2']for v in [[x for x in rows if x['phase']+'_'+x['kind']==k]]}
  complete=len(rows)==5*len(entries(m));caps=sum(not x['exhaustive']for x in rows);label=read(R/'EYE_HIT1002.json')['label']if stop else'EYE_EMPTY'if complete and not caps else'EYE_PARTIAL'
  results.append(dict(A=A,label=label,classes=byclass,calls=len(rows),planned=5*len(entries(m)),caps=caps,keys=sum(x['hits']for x in rows),exact_four_nulls_first=True,complete=complete));write(R/'EYE_RESULT1002.json',dict(arms=results,calls=len(allrows),keys=sum(x['hits']for x in allrows),caps=sum(not x['exhaustive']for x in allrows),stopped_for_hit=stop))
  clock('stage4_arm_checkpoint',A=A,label=label,calls=len(rows))
  if stop:break
 clock('stage4_checkpoint',arms=results)

if __name__=='__main__':
 {'power':power,'generate':gate_generate,'gate':gate,'eye':eye}[sys.argv[1]]()
