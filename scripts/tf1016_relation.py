"""Development-only relation-level A4 form consumer, finite oracle and power pilot.

Never consumes Eye values. Four E1/W1 branch positions and the third primary
field are unspecified; all other form letters are literal exact constraints.
"""
from tf1016_common import *
from tf1016_freeze import entries
from tf1016_plants import menu_plant
from tf1016_models import readers,pull
from tf1016_physical import encrypt,decode

def run(name,ct,known,A,N=83,cap=300,mode=0,fault=0,table=None,rt=28):
 check(cap);ds=[list(range(A)),list(range(A)),[0],[0]];args=[N,A,len(ct),A,cap,10000,mode,fault,-1,rt]
 for d in ds:args+=[len(d)]+d
 args+=[-1]*N
 for c,k in zip(ct,known):args+=[len(c),len(k)]+c+k
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');assert not ip.exists()and not op.exists();ip.write_text(' '.join(map(str,args))+'\n');start=time.monotonic()
 with ip.open()as fi,op.open('w')as fo:subprocess.run([str(G/'relation_engine'),str(table or(G/'tables'/f'{A}_M61_A4.actions'))],stdin=fi,stdout=fo,check=True,timeout=cap+15)
 raw=[json.loads(s)for s in op.read_text().splitlines()];s=raw[-1];hs=[h for h in raw if'q'in h];assert len(hs)==s['hits'];s.update(name=name,A=A,N=N,cap=cap,fault=fault,wall_seconds=time.monotonic()-start,input_sha256=sha(ip),output_sha256=sha(op));append(G/'RELATION_CALLS1016.jsonl',s)
 if N==83 and not fault:
  for h in hs:
   assert encrypt('M61_A4',h['w'],h['q'],h['text'],A)==ct and decode('M61_A4',h['w'],h['q'],ct,A)==h['text']
   assert all(a<0 or a==h['text'][b][t]for b,row in enumerate(known)for t,a in enumerate(row))
 return s,hs

def reduced_actions(N=6,A=2):
 rs=[3*a for a in range(A)];out={};buf=bytearray()
 for u in range(A):
  for v in range(A):
   readers_old=[2*((a+v)%A)for a in range(A)];H=[None]*N
   for p,r in zip(rs,readers_old):H[p]=r
   rest=iter(p for p in range(N)if p not in readers_old)
   for p in range(N):
    if H[p]is None:H[p]=next(rest)
   inv=[H.index(p)for p in range(N)];rows=[]
   for a in range(A):
    b=(a+v)%A
    if b==0:old=[(p+1)%N for p in range(N)]
    else:
     bank=list(range(0,2*A,2));P=list(range(N))
     for group in[bank,[p for p in range(N)if p not in bank]]:
      shift=(b+u)%len(group)if group==bank else(3*b+u)%len(group)
      for i,p in enumerate(group):P[p]=group[(i+shift)%len(group)]
     old=[P[(p+1)%N]for p in range(N)]
    row=[inv[old[H[p]]]for p in range(N)];assert sorted(row)==list(range(N));rows.append(row);buf.extend(row)
   out[u,v,0,0]=rows
 p=G/'tables/reduced_A4.actions';p.write_bytes(buf);return out,p

def red_encode(w,q,pt,actions,N=6):
 rows=actions[tuple(w)];out=[]
 for text in pt:
  d=[q.index(p)for p in range(N)];body=[]
  for a in text:body.append(d[3*a]);d=[d[p]for p in rows[a]]
  out.append(body)
 return out

def oracle(ct,known,actions,N=6,A=2):
 # Enumerate every legal keyword and complete naming; decode in a separate
 # forward physical positions-of-cards representation, not lazy engine sites.
 hits=set()
 for w,rows in actions.items():
  inverse=[[P.index(p)for p in range(N)]for P in rows]
  for q in itertools.permutations(range(N)):
   texts=[];valid=True
   for b,cipher in enumerate(ct):
    positions=list(q);text=[]
    for t,y in enumerate(cipher):
     p=positions[y]
     if p%3 or p//3>=A:valid=False;break
     a=p//3
     if t<len(known[b])and known[b][t]>=0 and a!=known[b][t]:valid=False;break
     text.append(a);positions=[inverse[a][p]for p in positions]
    if not valid:break
    texts.append(tuple(text))
   if valid:hits.add((w,q,tuple(texts)))
 return hits

def sig(h):return(tuple(h['w']),tuple(h['q']),tuple(map(tuple,h['text'])))

def finite():
 clock('stage4_finite_before');actions,table=reduced_actions();rng=random.Random(1016600000);cases=[];checks=[];faults={1:False,2:False,3:False}
 for i in range(12):
  # Include actual postfork returns with unequal plaintext readers. The form
  # constraint at a return must transport readers, never assert copied letters.
  for attempt in range(100000):
   w=list(rng.choice(list(actions)));q=list(range(6));rng.shuffle(q);x=[rng.randrange(2)for _ in range(5)];y=x[:1]+[rng.randrange(2)for _ in range(4)];ct=red_encode(w,q,[x,y],actions)
   if x[1]!=y[1]and ct[0][3]==ct[1][3]and x[3]!=y[3]:break
  else:raise AssertionError('No reduced unequal-reader return witness')
  known=[x[:],y[:]]
  for b in range(2):
   for t in[1,2,3]:known[b][t]=-1
  if i%3==2:ct[1][-1]=(ct[1][-1]+1)%6
  truth=oracle(ct,known,actions);s,hs=run(f'REL_TINY_{i:02}',ct,known,2,N=6,cap=10,mode=1,table=table,rt=3);got={sig(h)for h in hs};assert s['exhaustive']and got==truth,(i,len(got),len(truth))
  case=dict(i=i,ct=ct,known=known,oracle_keys=len(truth),consumer_keys=len(got),input_sha256=s['input_sha256'],output_sha256=s['output_sha256']);checks.append(case);cases.append((ct,known,truth))
 for fault in[1,2,3]:
  for i,(ct,known,truth)in enumerate(cases):
   s,hs=run(f'REL_FAULT{fault}_{i:02}',ct,known,2,N=6,cap=10,mode=1,fault=fault,table=table,rt=3)
   if {sig(h)for h in hs}!=truth:faults[fault]=True;break
  assert faults[fault],fault
 write(R/'RELATION_FINITE1016.json',dict(passed=True,instances=checks,faults_caught=faults,fault_definitions={'1':'missing body1 reset','2':'copied letter substituted for transported-reader equation','3':'reversed permutation composition'},oracle='all4keywords ×720complete namings, independently move positions of cards',full_key_sets_equal=True));clock('stage4_finite_done',instances=12,faults=3)

def known(entry,A):
 k=[[ABC[A].index(c)for c in s]for s in entry['prefixes']]
 for b in[0,1]:
  for t in range(24,28):k[b][t]=-1
 for t in range(24,30):k[2][t]=-1
 return k

def make_return(e,source,A,seed):
 # This is development conditioning on a supplied synthetic key, explicitly
 # separate from all owner gates. It gives the relation consumer a real return.
 kr=random.Random(seed+10000);w=[kr.choice(d)for d in[list(range(A)),list(range(A)),[0],[0]]];q=list(range(83));kr.shuffle(q);rs=readers(A);P=[pull('M61_A4',tuple(w),a,A)for a in range(A)];rng=random.Random(seed+5000)
 texts=[[ABC[A].index(c)for c in s]for s in e['prefixes']];d=list(range(83))
 for a in texts[0][:24]:d=[d[p]for p in P[a]]
 for attempt in range(100000):
  ds=[d[:],d[:]];branches=[[],[]];good=True
  for t in range(4):
   a,b=rng.randrange(A),rng.randrange(A)
   if(t==0 and len({a,b,texts[2][24]})<3)or ds[0][rs[a]]==ds[1][rs[b]]:good=False;break
   branches[0].append(a);branches[1].append(b);ds=[[ds[j][p]for p in P[c]]for j,c in enumerate([a,b])]
  if good and ds[0][rs[texts[0][28]]]==ds[1][rs[texts[1][28]]]:break
 else:raise AssertionError('No return-conditioned form draw in100000trials')
 for b in[0,1]:texts[b][24:28]=branches[b]
 edited=dict(e,prefixes=[''.join(ABC[A][a]for a in b)for b in texts]);ans,ct=menu_plant(edited,source,A,seed)
 assert ans['w']==w and ans['q']==q and ct[0][28]==ct[1][28]and all(ct[0][t]!=ct[1][t]for t in range(24,28));ans.update(return_conditioning_attempts=attempt+1,original_entry=e['id'],development_only=True)
 return ans,ct

def power():
 clock('stage4_power_before');books=read(ROOT/'results/marathon74_1012_20261104/POWER_BOOKS1012.json')['books'];arms=[]
 for A in[27,30]:
  es=entries(A);real=[e for e in es if e['kind']=='real'];contexts=[]
  for i,book in enumerate([b for b in books if b['A']==A]):
   src=ROOT/book['path']
   if not src.exists():
    import urllib.request
    raw=urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{book["book"]}/pg{book["book"]}.txt',timeout=40).read();assert hashlib.sha256(raw).hexdigest()==book['raw_sha256'];text=raw.decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',text);b=re.search(r'\*\*\* END OF .*?\*\*\*',text);text=unicodedata.normalize('NFC',text[a.end():b.start()].lower());text=''.join(c for c in re.sub(r'\s+',' ',text)if c in ABC[A]).strip()
   else:text=src.read_text()
   assert hashlib.sha256(text.encode()).hexdigest()==book['normalized_sha256'];rng=random.Random(1016700000+100*A+i);e=rng.choice(real);ans,ct=make_return(e,text,A,1016710000+100*A+i);ans.update(book=book['book']);name=f'REL_POWER_A{A}_p{i}';write(G/'answers'/(name+'.json'),ans);write(G/'inputs'/(name+'.json'),dict(ct=ct))
   k=known(e,A);wrong=[z for z in es if known(z,A)!=k];chosen=rng.sample(wrong,20);contexts.append(dict(name=name,ct=ct,truth=e,wrong=chosen,book=book['book'],calls=[]))
  write(R/f'RELATION_POWER_INPUT_SEAL_A{A}_1016.json',dict(answers=[dict(name=c['name'],sha256=sha(G/'answers'/(c['name']+'.json')))for c in contexts],known_free='b0/1positions24..27 andb2primaryfield24..29;14unknown expanded positions',return_condition='supplied synthetic key conditioning ensures4unequal ciphertext positions then exactreturnat28',wrong_entries=20,cap_seconds=300,gate_credit=False))
  for c in contexts:
   for j,e in enumerate([c['truth']]+c['wrong']):
    if elapsed()+300+1200>=13200:c['halt']='TIME_LIMIT';break
    s,hs=run(f'{c["name"]}_{j:02}',c['ct'],known(e,A),A,cap=300);c['calls'].append(dict(truth=j==0,entry=e['id'],**s));print('relation power',A,c['name'],j,s['status'],len(hs),round(s['wall_seconds'],3),flush=True)
  write(R/f'RELATION_POWER_OUTPUT_SEAL_A{A}_1016.json',dict(outputs=[dict(name=s['name'],sha256=s['output_sha256'])for c in contexts for s in c['calls']],sealed_before_answers=True))
  grades=[]
  for c in contexts:
   ans=read(G/'answers'/(c['name']+'.json'));hs=[]
   for s in c['calls']:
    hs.extend(h for h in[json.loads(t)for t in(G/'outputs'/(s['name']+'.jsonl')).read_text().splitlines()]if'q'in h)
   hs.sort(key=lambda h:(h['w'],h['q']));h=hs[0]if hs else None;residual=[[b,t,a,z]for b,(x,y)in enumerate(zip(ans['text'],h['text']))for t,(a,z)in enumerate(zip(x,y))if a!=z]if h else[];correct=1027-len(residual)if h else 0
   wrong=[s for s in c['calls']if not s['truth']];passed=correct>=1007 and len(c['calls'])==21 and all(s['status']=='EMPTY'and s['exhaustive']for s in wrong)
   grades.append(dict(book=c['book'],correct=correct,total=1027,residual=residual,selected_key=dict(w=h['w'],q=h['q'])if h else None,success=passed,calls=len(c['calls']),truth_seconds=c['calls'][0]['wall_seconds']if c['calls']else None,truth_keys=c['calls'][0]['hits']if c['calls']else 0,wrong_calls=len(wrong),wrong_keys=sum(s['hits']for s in wrong),wrong_caps=sum(not s['exhaustive']for s in wrong),all_caps=sum(not s['exhaustive']for s in c['calls']),return_conditioning_attempts=ans['return_conditioning_attempts']))
  arms.append(dict(A=A,plants=grades,successes=sum(g['success']for g in grades)));write(G/f'RELATION_POWER_CONTEXTS_A{A}.json',contexts);write(R/'RELATION_POWER1016.json',dict(arms=arms,development_only=True,gate_credit=False,eye_frozen=False))
 clock('stage4_power_done')

def main():
 clock('stage4_before');remaining=13200-elapsed();assert (R/'EYE_RESULT1016.json').exists()
 if remaining<3600:
  write(R/'RELATION_DISPOSITION1016.json',dict(status='DESIGN_ONLY',reason='Fewer than60conservative machine minutes remain afterEye stage',remaining_seconds=remaining));return
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/tf1016_relation.cpp'),'-o',str(G/'relation_engine')],check=True)
 write(R/'RELATION_BUILD1016.json',dict(source_sha256=sha(ROOT/'scripts/tf1016_relation.cpp'),binary_sha256=sha(G/'relation_engine'),parent_source_sha256=sha(ROOT/'scripts/m74_1012_engine30.cpp'),changes='14unspecified exact-prefix positions; explicit all-pair fork inequalities and transported-reader return equation; same action tables and complete lazy naming; no tolerant errors',remaining_seconds=remaining,workers=1,development_only=True))
 finite();power();write(R/'RELATION_DISPOSITION1016.json',dict(status='COMPLETED',new1434=True,development_only=True,owner_gate=False,eye_run=False));clock('stage4_checkpoint')
if __name__=='__main__':main()
