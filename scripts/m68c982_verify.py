"""Independent puzzle witness replay; imports no search code."""
from m68c982_common import *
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
 row={'name':name,'witnesses':records};log(OUT/'CERTIFICATES982.jsonl',row);return row
