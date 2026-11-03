"""Independent saved-witness replay; imports no puzzle search implementation."""
from m68_980_common import *
from engrt949_model import order

def reencrypt(text,w,q,A,R):
 assert sorted(q)==list(range(83))
 assert all(v in d for v,d in zip(w,domains(A,R)))
 readers=[83*a//A for a in range(A)];supports=[readers[:14],[p for p in range(83)if p not in readers][:13]]
 # Track each card's position, opposite to the production engine's deck pulls.
 actions=[]
 for a in range(A):
  trans=list(range(83))
  for support in supports:
   ordinals=order(R,len(support),a,w)
   for j in [0,2,4]:
    x,y=support[ordinals[j]],support[ordinals[j+1]];trans[x],trans[y]=trans[y],trans[x]
  actions.append(trans)
 out=[]
 for body in text:
  positions=q[:];result=[]
  for t,a in enumerate(body):
   assert 0<=a<A
   site=readers[(a+sum(x+1 for x in body[max(0,t-3):t]))%A]
   result.append(positions.index(site))
   positions=[(p-1)%83 for p in positions]
   if t>=3:positions=[actions[body[t-3]][p]for p in positions]
  out.append(result)
 return out

def cross972(ct,h,A,R,cap=10):
 lib=C.CDLL(str(GEN/'cross972.dylib'));P=C.c_void_p
 lib.verify_key980.argtypes=[C.c_int,C.c_int,P,P,P,P,P]
 ints=lambda x:(C.c_int*len(x))(*x)
 t=time.monotonic();checked=lib.verify_key980(A,RULES.index(R),ints(list(map(len,ct))),ints(sum(ct,[])),ints(sum(h['text'],[])),ints(h['w']),ints(h['q']))
 charge('cross972',time.monotonic()-t)
 assert checked==1027,('972 backward-key verification failed',R,A,checked)
 return {'matching_key':True,'positions_checked':checked,'mode':'Unchanged972 Search.backward with all six word coordinates supplied; no key search.'}

def certify(name,ct,hits,A,R,truth=None):
 records=[]
 for i,h in enumerate(hits):
  t=time.monotonic();assert reencrypt(h['text'],h['w'],h['q'],A,R)==ct;charge('physical_replay',time.monotonic()-t)
  check=cross972(ct,h,A,R)
  differences=[]if truth is None else [[b,j]for b in range(9)for j,(x,y)in enumerate(zip(h['text'][b],truth[b]))if x!=y]
  records.append({'witness':i,'correct':None if truth is None else 1027-len(differences),'differences':differences,'legal_key':True,'exact_reencryption':True,'equivalence_certificate':'This complete legal key emits exactly every supplied ciphertext character; the differing plaintext is therefore in that ciphertext equivalence class.','cross972':check})
 row={'name':name,'witnesses':records};log(OUT/'CERTIFICATES980.jsonl',row);return row

def recount():
 boundary('6 independent recount begin');audit_start=time.monotonic();calls=[json.loads(s)for s in (OUT/'CALLS.jsonl').read_text().splitlines()];counts={'calls':0,'witnesses':0,'exhaustive':0,'empty':0,'capped':0};certs={r['name']:r for r in map(json.loads,(OUT/'CERTIFICATES980.jsonl').read_text().splitlines())};inputs_checked=0;residual_characters=0
 for c in calls:
  inp=GEN/'calls'/(c['name']+'.in');out=GEN/'calls'/(c['name']+'.jsonl')
  assert sha(inp)==c['input_sha256']and sha(out)==c['output_sha256'];data=[json.loads(s)for s in out.read_text().splitlines()];s=data[-1];hs=data[:-1]
  assert len(hs)==s['hits']==c['hits'];assert s['exhaustive']==c['exhaustive']and s['status']==c['status']
  v=inp.read_text().split();at=8
  for _ in range(6):at+=1+int(v[at])
  at+=83;ct=[];crib=[]
  for _ in range(int(v[3])):
   n,k=map(int,v[at:at+2]);at+=2;ct.append(list(map(int,v[at:at+n])));at+=n;crib.append(list(map(int,v[at:at+k])));at+=k
  assert at==len(v)
  plant_name=c['name'].split('_S')[0];answer=load(DATA/'answers'/(plant_name+'.json'));truth=answer['source']['plaintext'];shape=next(s for s in SHAPES if '_'+s+'_'in c['name'])
  assert list(map(len,crib))==SHAPES[shape]
  assert all(x[:n]==y[:n]for x,y,n in zip(crib,truth,OPEN))
  if c['name'].endswith('_truth'):assert all(x==y[:n]for x,y,n in zip(crib,truth,SHAPES[shape]))
  else:assert any(x!=y[:n]for x,y,n in zip(crib,truth,SHAPES[shape]))
  inputs_checked+=1
  for h in hs:
   assert reencrypt(h['text'],h['w'],h['q'],c['A'],c['rule'])==ct
   assert all(b[:len(p)]==p for b,p in zip(h['text'],crib))
   if c['name'].endswith('_truth'):
    correct=sum(x==y for b,d in zip(h['text'],truth)for x,y in zip(b,d));assert correct in next(r for r in load(OUT/'PILOT_PROGRESS980.json')['rows']if r['name']==c['name'])['correct'];residual_characters+=1027-correct
  assert len(certs[c['name']]['witnesses'])==len(hs)
  counts['calls']+=1;counts['witnesses']+=len(hs);counts['exhaustive']+=int(s['exhaustive']);counts['empty']+=int(s['status']=='EMPTY');counts['capped']+=int(not s['exhaustive'])
 for p,r in load(OUT/'PINS980.json')['files'].items():assert sha(p)==r['sha256'],p
 # Independent menu checks: literal alphabets, every complete shape projection,
 # all36 forks and every known portion of the18 six-context copied fields.
 menu_checks={};index=load(OUT/'MENU_INDEX980.json');L=LENGTHS
 groups=[([0,1,2],[28,31,34]),([0,1,2],[64,67,70]),([3,4,5,6,7],[28,31,34,37,40]),([3,8],[65,73]),([5,8],[78,39])]
 for A in [27,30]:
  real_keys={s:set()for s in SHAPES}
  for kind in ['real','decoy']:
   item=index[f'A{A}_{kind}'];path=ROOT/item['path'];assert sha(path)==item['sha256'];entries=[json.loads(s)for s in path.read_text().splitlines()];assert len(entries)==item['entries'];fork_checks=copy_checks=0;families={}
   for e in entries:
    text=e['prefixes'];families[e['family']]=families.get(e['family'],0)+1
    assert list(map(len,text))==[max(v[b]for v in SHAPES.values())for b in range(9)]
    assert all(ch in alphabet(A)for b in text for ch in b)
    for i in range(9):
     for j in range(i+1,9):
      n=24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5
      assert text[i][:n]==text[j][:n]and text[i][n]!=text[j][n];fork_checks+=1
    for bs,ss in groups:
     for i in range(len(bs)):
      for j in range(i+1,len(bs)):
       for k in range(-6,34):
        x,y=ss[i]+k,ss[j]+k
        if x<len(text[bs[i]])and y<len(text[bs[j]]):assert text[bs[i]][x]==text[bs[j]][y];copy_checks+=1
    for shape,lengths in SHAPES.items():
     key=tuple(s[:n]for s,n in zip(text,lengths))
     assert key not in real_keys[shape]
     if kind=='real':real_keys[shape].add(key)
   if kind=='real':assert all(v==250 for v in families.values())and len(families)==8
   menu_checks[f'A{A}_{kind}']={'entries':len(entries),'fork_checks':fork_checks,'known_copy_character_checks':copy_checks,'families':families}
 # A concrete naming fault must fail both independent mechanisms.
 p=load(DATA/'inputs/H3_A27_0.json');a=load(DATA/'answers/H3_A27_0.json');h={'w':[v%len(d)for v,d in zip(a['word'],domains(27,'H3'))],'q':a['q'],'text':a['source']['plaintext']};assert reencrypt(h['text'],h['w'],h['q'],27,'H3')==p['ciphertext'];cross972(p['ciphertext'],h,27,'H3')
 bad=dict(h,q=h['q'][:]);bad['q'][0],bad['q'][1]=bad['q'][1],bad['q'][0];assert reencrypt(bad['text'],bad['w'],bad['q'],27,'H3')!=p['ciphertext']
 try:cross972(p['ciphertext'],bad,27,'H3')
 except AssertionError:fault_caught=True
 else:raise AssertionError('Injected naming fault escaped972 verifier')
 save(OUT/'RECOUNT980.json',{'counts':counts,'pin_files':len(load(OUT/'PINS980.json')['files']),'input_prefixes_checked':inputs_checked,'residual_characters_across_all_truth_witnesses':residual_characters,'menu_checks':menu_checks,'injected_naming_fault_caught':fault_caught,'status':'PASS','search_imported':False})
 charge('independent_recount_inclusive',time.monotonic()-audit_start)
 boundary('6 independent recount checkpoint')
if __name__=='__main__':recount()
