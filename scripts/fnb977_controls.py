"""Exact finite puzzle controls, truth-path retention, and leaf fault checks."""
from fnb977_common import *
from fnb977_native import Beam,CB
from fnc972_reference import encrypt,decode,maps
# No predecessor method that writes an output or compiles an asset is called.
def sig(h):return(tuple(h['word']),tuple(h['q']),tuple(map(tuple,h['plaintext'])))
def exact972(beam,ct,rule,A,crib,N,allowed):
 lib=beam.lib;P=C.c_void_p
 lib.search972.argtypes=[C.c_int,C.c_int,C.c_int,C.c_int,P,P,P,P,C.c_int,C.c_int,C.c_double,C.c_uint64,C.c_int,CB,P,P]
 lengths=list(map(len,ct));known=sum([p+[-1]*(len(r)-len(p))for r,p in zip(ct,crib)],[]);hits=[]
 def emit(w,q,p,n):hits.append(dict(word=list(C.cast(w,C.POINTER(C.c_int))[:6]),q=list(C.cast(q,C.POINTER(C.c_int))[:N]),plaintext=split(list(C.cast(p,C.POINTER(C.c_int))[:n]),lengths)))
 cb=CB(emit);st=(C.c_uint64*10)();dep=(C.c_int*len(ct))()
 lib.search972(N,A,RULES.index(rule),len(ct),ints(lengths),ints(sum(ct,[])),ints(known),ints(sum(allowed,[])),2,0,30,50000000,0,cb,st,dep)
 assert not st[6]and not st[7]
 return hits

def verify(h,ct,rule,A,N=83):
 assert sorted(h['q'])==list(range(N)),'NON_BIJECTIVE_NAMING'
 assert all(0<=a<A for a in h['word'])
 assert encrypt(h['plaintext'],h['word'],h['q'],rule,A,N)==ct,'PHYSICAL_REENCRYPTION'
 assert decode(ct,h['word'],h['q'],rule,A,N)==h['plaintext'],'PHYSICAL_DECODE'
 return True

def main():
 checkpoint('stage1_controls_before');t=time.monotonic();beam=Beam();rng=random.Random(977010001);rows=[]
 # 24 cases include actual A27 and A30 on reduced N59/N67 decks, as well as
 # exhaustive A3/A4 examples. Binary six-digit action words; 3! naming sites.
 for ri,rule in enumerate(RULES):
  for A,N in [(3,11),(4,13),(27,59),(30,67)]:
   w=[rng.randrange(2)for _ in range(6)];q=list(range(N));rng.shuffle(q)
   pt=[[rng.randrange(A)for _ in range(9)],[rng.randrange(A)for _ in range(8)]];ct=encrypt(pt,w,q,rule,A,N)
   selected=rng.sample(range(N),3);sites=[q[c]for c in selected]
   allowed=[[int(p==q[c]or(c in selected and p in sites))for p in range(N)]for c in range(N)]
   crib=[row[:(0 if A<5 else 3)]for row in pt]
   expect=set();tuples=0
   for ww in itertools.product(range(2),repeat=6):
    for pp in itertools.permutations(sites):
     qq=q[:]
     for c,p in zip(selected,pp):qq[c]=p
     text=decode(ct,ww,qq,rule,A,N);tuples+=1
     if text is not None and all(r[:len(p)]==p for r,p in zip(text,crib)):expect.add((ww,tuple(qq),tuple(map(tuple,text))))
   old=exact972(beam,ct,rule,A,crib,N,allowed)
   z=beam.run(ct,rule,A,crib,N=N,domain=2,allowed=allowed,canonical=False,language=False,width=100000,cap=30,maxexp=50000000)
   got=set(map(sig,z['hits']));assert z['exhaustive']and got==expect==set(map(sig,old)),('FAILED_CONTROL',rule,A,N,z['status'],len(got),len(expect))
   for h in z['hits']:verify(h,ct,rule,A,N)
   ident=f'{rule}_A{A}';write(G/f'controls/{ident}.json',dict(ciphertext=ct,crib=crib,allowed=allowed,N=N,A=A,rule=rule,beam=z,exact972=old,enumerated=sorted(expect)))
   rows.append(dict(rule=rule,A=A,N=N,tuples=tuples,keys=len(got),text_classes=len({x[2]for x in got}),beam_exhaustive=True,beam_equals972_and_independent=True,expansions=z['stats']['expansions']))
  checkpoint('stage1_exact_controls_checkpoint',rule=rule,cases=len(rows))
 retention=[]
 for rule in RULES:
  for A in [27,30]:
   for pi in range(2):
    ident=f'{rule}_A{A}_{pi}';inp=read(OG/f'inputs/{ident}.json');ans=read(OG/f'answers/{ident}.json');pt=ans['source']['plaintext']
    ww=[x%(12 if rule=='H2'else(3 if j<3 else 4)if rule=='H3'else 13 if rule=='B3'else 16 if rule=='L1'else A)for j,x in enumerate(ans['word'])]
    # Oracle follows all true letters AND forces the planted action digits.
    # This checks legality, never claims unknown-word beam recovery.
    z=beam.run(inp['ciphertext'],rule,A,pt,width=1,cap=10,language=False,truth=pt,word=ww,q=ans['q'],forceword=True)
    assert z['hits']and z['stats']['truth_exit_event']==0 and any(h['plaintext']==pt for h in z['hits']),('FAILED_CONTROL_RETENTION',ident,z['stats'])
    for h in z['hits']:verify(h,inp['ciphertext'],rule,A)
    write(G/f'controls/{ident}_retention.json',z);retention.append(dict(plant=ident,characters=1027,true_path_legal=True,word_forced=True,language_weight=0,truth_exit=0))
 checkpoint('stage1_truth_retention_checkpoint',cases=len(retention))
 # Three deliberately corrupted candidate/decoder paths must be rejected by
 # the independent exact physical leaf verifier before any pilot starts.
 fault=[];inp=read(OG/'inputs/H3_A27_0.json');ans=read(OG/'answers/H3_A27_0.json');h=dict(word=ans['word'],q=ans['q'],plaintext=ans['source']['plaintext']);verify(h,inp['ciphertext'],'H3',27)
 bad=json.loads(json.dumps(h));bad['q'][1]=bad['q'][0]
 try:verify(bad,inp['ciphertext'],'H3',27)
 except AssertionError as e:fault.append(dict(fault='naming not bijective',caught=True,reason=str(e)))
 else:raise AssertionError('FAILED_CONTROL_BIJECTION_FAULT')
 acts=maps('H3',27,ans['word']);bank={83*a//27:a for a in range(27)}
 def corrupted(direction=False,reset=True):
  D=[ans['q'].index(p)for p in range(83)];out=[]
  for row in inp['ciphertext']:
   if reset:D=[ans['q'].index(p)for p in range(83)]
   text=[]
   for ti,c in enumerate(row):
    site=D.index(c)
    if site not in bank:return None
    text.append((bank[site]-sum(a+1 for a in text[-3:]))%27)
    pull=acts[text[ti-3]]if ti>=3 else list(range(1,83))+[0]
    if direction:pull=[pull.index(i)for i in range(83)]
    D=[D[p]for p in pull]
   out.append(text)
  return out
 for name,kw in [('wrong rule direction',dict(direction=True)),('missing body reset',dict(reset=False))]:
  text=corrupted(**kw);assert text!=h['plaintext'],('FAILED_CONTROL_UNCAUGHT',name)
  if text is None:reason='illegal physical read'
  else:
   bad=dict(h,plaintext=text)
   try:verify(bad,inp['ciphertext'],'H3',27)
   except AssertionError as e:reason=str(e)
   else:raise AssertionError('FAILED_CONTROL_UNCAUGHT_'+name)
  fault.append(dict(fault=name,caught=True,reason=reason))
 models=read(R/'MODELS.json');assert models['freeze_before_decode']and models['leak_check']['ids_disjoint']and models['leak_check']['normalized_hashes_disjoint']
 write(R/'CONTROLS.json',dict(label='CONTROLS_PASS',exact_set_cases=rows,tuple_trials=sum(x['tuples']for x in rows),retention=retention,faults=fault,leak_check=models['leak_check'],scope='Reduced exact complete nominal key/naming/text sets against972 and separate finite enumeration, actualA27/A30 included. Truth retention supplies true letters and word only as a legality oracle. Faults exercise independent physical leaf rejection, not C++ source mutation.'))
 charge('controls',time.monotonic()-t);checkpoint('stage1_controls_checkpoint',exact_cases=len(rows),truth_paths=len(retention),faults=len(fault))
if __name__=='__main__':main()
