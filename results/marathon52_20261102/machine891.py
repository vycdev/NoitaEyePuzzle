from runtime891 import *
LIB891=None
def register(pt,k):
 A=len(k['read']);faces=k['deck'][:2*A];rng=random.Random(seed('register-edge',digest(k)));table=[[rng.randrange(2)for _ in range(A)]for _ in range(A+1)];out=[]
 for body in pt:
  prev=A;phase=0;c=[]
  for a in body:
   phase=1-phase if a==prev else table[prev][a];c.append(faces[2*a+phase]);prev=a
  out.append(c)
 return out
def encode891(pt,k,law):
 global LIB891
 if law=='M1':return register(pt,k),dict(resets=0)
 if LIB891 is None:
  LIB891=C.CDLL(str(G/'machine891.dylib'));LIB891.encode891.argtypes=[C.c_void_p,C.c_int]+[C.c_void_p]*4+[C.c_int]*2+[C.c_void_p]*2
 ints=lambda a:(C.c_int*len(a))(*a);out=[];stats=[0]*4
 for p in pt:
  c=(C.c_int*len(p))();s=(C.c_int*4)();rc=LIB891.encode891(ints(p),len(p),ints(k['deck']),ints(k['read']),ints(sum(k['actions'],[])),ints(k['S']),len(k['read']),int(law[1]),c,s);assert rc==0,('ENCODE891',rc)
  out.append(list(c));stats=[a+b for a,b in zip(stats,s)]
 assert all(a!=b for row in out for a,b in zip(row,row[1:])),'DOUBLES'
 return out,dict(zip(['guards','selected','resets','coalesced'],stats))

def inverse891(ciphertext,k,law):
 # Inverse-location implementation, no calls to producer or its flush routine.
 A=len(k['read']);result=[];stats=[0]*4
 if law=='M1':
  faces=k['deck'][:2*A];lookup={v:i//2 for i,v in enumerate(faces)}
  for body in ciphertext:result.append([lookup[c]for c in body])
  assert register(result,k)==ciphertext,'REGISTER_BRANCH'
  return result,dict(resets=0)
 for body in ciphertext:
  places={c:i for i,c in enumerate(k['deck'])};plain=[];pending=[];previous=None;word=[]
  for c in body:
   site=places[c];spare=next(i for i in range(83)if i not in k['read'])
   if previous is not None and places[previous]in k['read']:
    stats[0]+=1
    if site==spare:site=places[previous];stats[1]+=1
   a=(k['read'].index(site)-sum(x+1 for x in pending[-3:]))%A
   old=pending[-3]if len(pending)>=3 else None
   pull=k['S']if old is None else k['actions'][old]
   if law=='M4'and old is not None and old in pending[-2:]:pull=k['S'];stats[3]+=1
   undo={origin:dest for dest,origin in enumerate(pull)};places={face:undo[loc]for face,loc in places.items()}
   pending.append(a);plain.append(a);previous=c;reset=False
   if law=='M2':
    if a==A-1:
     v=0
     for x in word:v=(33*v+x+1)&((1<<64)-1)
     reset=bool(word)and v%8==0;word=[]
    else:word.append(a)
   elif law=='M3':reset=len(plain)>=3 and plain[-1]==plain[-3]and plain[-1]!=plain[-2]
   if reset:places={c:i for i,c in enumerate(k['deck'])};pending=[];stats[2]+=1
  result.append(plain)
 return result,dict(zip(['guards','selected','resets','coalesced'],stats))
def machine_packet(s,k,m,law,index,stage):
 S,stats=encode891(s['pt'],k,law);back,check=inverse891(S,k,law);assert back==s['pt']and check==stats,'MACHINE_ROUNDTRIP'
 p=makepacket(s,k,m,law,index,stage,S);p['row'].update(machine_stats=stats,depth_hist=depths(s['pt']));return p
