"""Input-only controls for the frozen menu, with all outputs sealed before grading."""
from b2_eye_crib_common import *

def verify_freeze():
 z=read(R/'EYE_FREEZE.json')
 for p,h in z['files'].items():assert sha(ROOT/p)==h,('FREEZE_PIN',p)
 for r in read(R/'PINS.json')['files']:assert sha(ROOT/r['path'])==r['sha256']
 return z

def generate():
 checkpoint('stage2_generation_before');t=time.monotonic();freeze=verify_freeze();menu=read(R/'MENU.json');f=filler();manifest=[]
 for n in ['control_inputs','control_answers','control_outputs']:(G/n).mkdir(exist_ok=True)
 for A in [27,30]:
  entries=menu['alphabets'][str(A)]
  for i in range(4):
   q=read(G/f'null_{A}_{i}.json');indices=random.Random(921030000+A*100+i).sample(range(len(entries)),256)
   case=f'null_{A}_{i}';obj=dict(case=case,A=A,ciphertext=q['ciphertext'],searches=[dict(id=f'menu{j}',menu_index=j,crib=entries[j]['symbols']) for j in indices]);ip=G/f'control_inputs/{case}.json';write(ip,obj);manifest.append(dict(case=case,A=A,kind='NULL',input_sha256=sha(ip),entries=256))
  for i,bid in enumerate(freeze['protocol']['positive_books'][str(A)]):
   seed=921040000+A*100+i;p=f.natural(A,bid,seed);k=ENC.key(random.Random(seed+1),A);cipher=ENC.encode(p['plaintext'],**k);true=p['plaintext'][0][:6];rng=random.Random(921030000+A*100+100+i)
   possible=[j for j,e in enumerate(entries) if e['symbols']!=true];ids=rng.sample(possible,255);searches=[dict(id=f'menu{j}',menu_index=j,crib=entries[j]['symbols']) for j in ids];at=rng.randrange(256);searches.insert(at,dict(id='inserted_true',menu_index=None,crib=true))
   fault=true[:];fault[5]=(fault[5]+1)%A;searches.append(dict(id='one_character_fault',menu_index=None,crib=fault))
   case=f'plant_{A}_{i}';obj=dict(case=case,A=A,ciphertext=cipher,searches=searches);answer=dict(plaintext=p['plaintext'],key=k,source=p,at=at);ip=G/f'control_inputs/{case}.json';ap=G/f'control_answers/{case}.json';write(ip,obj);write(ap,answer);manifest.append(dict(case=case,A=A,kind='PLANT',input_sha256=sha(ip),answer_sha256=sha(ap),entries=257))
 write(R/'CONTROL_INPUTS.json',dict(rows=manifest,freeze_sha256=sha(R/'EYE_FREEZE.json'),outputs_not_generated=True,scope='Synthetic919 nulls are diagnostics only; literal target-histogram admission remains pending.'))
 charge('stage2_control_generation',time.monotonic()-t);checkpoint('stage2_generation_complete',packets=len(manifest))

def search():
 checkpoint('stage2_search_before');t=time.monotonic();verify_freeze();native=Native();seals=[];nr=0
 for row in read(R/'CONTROL_INPUTS.json')['rows']:
  case=row['case'];ip=G/f'control_inputs/{case}.json';assert sha(ip)==row['input_sha256'];q=read(ip);op=G/f'control_outputs/{case}.jsonl';assert not op.exists(),'Do not overwrite outputs'
  with op.open('w') as f:
   for h in q['searches']:
    if used()+time.monotonic()-t>3650:raise RuntimeError('MACHINE_RESERVE')
    s=native.search(q['ciphertext'],q['A'],h['crib']);r=dict(id=h['id'],menu_index=h['menu_index'],crib=h['crib'],**s);f.write(canon(r)+'\n');nr+=1
    if nr%128==0:print('controls',nr,'last',case,'keys',s['count'],'elapsed',round(time.monotonic()-t,2),flush=True)
  seals.append(dict(case=case,output_sha256=sha(op),rows=len(q['searches'])))
  write(R/'CONTROL_PROGRESS.json',dict(outputs=seals,rows=nr,sealed=False))
 write(R/'CONTROL_SEAL.json',dict(outputs=seals,rows=nr,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),all_outputs_sealed_before_answer_grading=True,input_commitment_sha256=sha(R/'CONTROL_INPUTS.json')))
 charge('stage2_input_only_control_search',time.monotonic()-t);checkpoint('stage2_outputs_sealed',rows=nr)

def grade():
 checkpoint('stage2_grade_before');t=time.monotonic();verify_freeze();seal=read(R/'CONTROL_SEAL.json');counts=collections.defaultdict(collections.Counter);details=[]
 for row,sr in zip(read(R/'CONTROL_INPUTS.json')['rows'],seal['outputs']):
  case=row['case'];op=G/f'control_outputs/{case}.jsonl';assert sha(op)==sr['output_sha256'];out=[json.loads(x) for x in op.read_text().splitlines()];q=read(G/f'control_inputs/{case}.json');assert len(out)==row['entries'];A=row['A'];co=counts[A]
  if row['kind']=='PLANT':
   ap=G/f'control_answers/{case}.json';assert sha(ap)==row['answer_sha256'];ans=read(ap)
  for h,s in zip(q['searches'],out):
   assert h['id']==s['id'] and h['crib']==s['crib'];co['searches']+=1;co['caps']+=s['capped'];co['hits']+=s['count']
   if row['kind']=='NULL':co['null_entries']+=1;co['null_entries_with_keys']+=s['count']>0;passed=not s['capped'] and s['count']==0
   elif h['id']=='inserted_true':
    passed=not s['capped'] and s['count']==1 and s['hits'][0]['key']==ans['key'] and s['hits'][0]['plaintext']==ans['plaintext']
    if passed:
     assert PH.physical(ans['plaintext'],ans['key'])==q['ciphertext'];assert PH.physical(q['ciphertext'],ans['key'],True)==ans['plaintext'];co['exact_plants']+=1;co['correct_characters']+=1027;co['full_reencryptions']+=1
   elif h['id']=='one_character_fault':co['faults']+=1;passed=not s['capped'] and s['count']==0;co['faults_passed']+=passed
   else:co['wrong_entries']+=1;co['wrong_entries_with_keys']+=s['count']>0;passed=not s['capped'] and s['count']==0
   co['failed_rows']+=not passed
  details.append(dict(case=case,A=A,kind=row['kind'],entries=len(out),keys=sum(s['count'] for s in out),caps=sum(s['capped'] for s in out)))
 for A in [27,30]:
  co=counts[A];co['synthetic_controls_pass']=int(co['exact_plants']==2 and co['null_entries']==1024 and co['faults_passed']==2 and co['failed_rows']==0)
 write(R/'CONTROLS.json',dict(alphabets={str(A):dict(v) for A,v in counts.items()},details=details,synthetic_controls_only=True,literal_eye_matched_null_gate_passed=False,eye_admission=False,reason='Framing-only inputs available to this run give lengths/tree and passage positions, but not the nine label histograms plus fixed-opening values needed to condition904 null759 literally on the eyes. 919 nulls preserve synthetic parents, which is a different null experiment. Raw Eye access is forbidden until this control gate passes.'))
 charge('stage2_control_grade',time.monotonic()-t);checkpoint('stage2_complete',synthetic_pass=all(c['synthetic_controls_pass'] for c in counts.values()),literal_eye_null_admission=False)
if __name__=='__main__':
 if len(sys.argv)>1:globals()[sys.argv[1]]()
 else:generate();search();grade()
