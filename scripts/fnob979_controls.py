"""Exact tuple controls, supplied-truth legality, three required injected faults."""
from fnob979_common import *
from fnob979_native import Beam,CB
# Load pinned independent predecessor specifications without their path-writing
# common modules. Only pure functions and the ordinary math/itertools globals.
ns=dict(math=math,itertools=itertools,functools=__import__('functools'))
exec((ROOT/'scripts/fnc972_reference.py').read_text().replace('from fnc972_common import *',''),ns)
encrypt,decode,maps=[ns[k]for k in ['encrypt','decode','maps']]
ns2=dict(maps=maps,Counter=__import__('collections').Counter)
old=(ROOT/'scripts/fnb977_recount.py').read_text();exec(old[old.index('def physical('):old.index('\ndef main(')],ns2);physical=ns2['physical']
def sig(h):return(tuple(h['word']),tuple(h['q']),tuple(map(tuple,h['plaintext'])))
def verify(h,ct,rule,A,N=83):
 assert sorted(h['q'])==list(range(N)),'NON_BIJECTIVE_NAMING'
 assert encrypt(h['plaintext'],h['word'],h['q'],rule,A,N)==ct,'PHYSICAL_REENCRYPTION'
 assert decode(ct,h['word'],h['q'],rule,A,N)==h['plaintext'],'PHYSICAL_DECODE'
 return True

def exact972(beam,ct,rule,A,crib,N,allowed):
 lib=beam.lib;P=C.c_void_p;lib.search972.argtypes=[C.c_int,C.c_int,C.c_int,C.c_int,P,P,P,P,C.c_int,C.c_int,C.c_double,C.c_uint64,C.c_int,CB,P,P]
 lengths=list(map(len,ct));known=sum([p+[-1]*(len(r)-len(p))for r,p in zip(ct,crib)],[]);hits=[]
 def emit(w,q,p,n):hits.append(dict(word=list(C.cast(w,C.POINTER(C.c_int))[:6]),q=list(C.cast(q,C.POINTER(C.c_int))[:N]),plaintext=split(list(C.cast(p,C.POINTER(C.c_int))[:n]),lengths)))
 cb=CB(emit);st=(C.c_uint64*10)();dep=(C.c_int*len(ct))();lib.search972(N,A,RULES.index(rule),len(ct),ints(lengths),ints(sum(ct,[])),ints(known),ints(sum(allowed,[])),2,0,30,100000000,0,cb,st,dep)
 assert not st[6]and not st[7];return hits

def main():
 checkpoint('stage1_controls_before');t=time.monotonic();beam=Beam();rng=random.Random(979010001);rows=[]
 for rule in RULES:
  for A,N in [(3,11),(4,13),(27,59),(30,67)]:
   w=[rng.randrange(2)for _ in range(6)];q=list(range(N));rng.shuffle(q);pt=[[rng.randrange(A)for _ in range(9)],[rng.randrange(A)for _ in range(8)]];ct=encrypt(pt,w,q,rule,A,N)
   selected=rng.sample(range(N),3);sites=[q[c]for c in selected];allowed=[[int(p==q[c]or(c in selected and p in sites))for p in range(N)]for c in range(N)];crib=[row[:(0 if A<5 else 3)]for row in pt]
   expect=set()
   for ww in itertools.product(range(2),repeat=6):
    for pp in itertools.permutations(sites):
     qq=q[:]
     for c,p in zip(selected,pp):qq[c]=p
     text=decode(ct,ww,qq,rule,A,N)
     if text is not None and all(r[:len(p)]==p for r,p in zip(text,crib)):expect.add((ww,tuple(qq),tuple(map(tuple,text))))
   old=exact972(beam,ct,rule,A,crib,N,allowed);z=beam.run(ct,rule,A,crib,N=N,domain=2,allowed=allowed,canonical=False,language=False,width=100000,cap=30,maxexp=100000000)
   got=set(map(sig,z['hits']));assert z['exhaustive']and got==expect==set(map(sig,old)),('FAILED_CONTROL',rule,A,N,z['status'],len(got),len(expect),len(old),z['stats'])
   for h in z['hits']:verify(h,ct,rule,A,N)
   write(G/f'controls/{rule}_A{A}.json',dict(ciphertext=ct,crib=crib,allowed=allowed,N=N,A=A,rule=rule,beam=z,exact972=old,enumerated=sorted(expect)))
   rows.append(dict(rule=rule,A=A,N=N,tuples=384,keys=len(got),leaf_sets_equal=True,expansions=z['stats']['expansions']))
  checkpoint('stage1_exact_control_checkpoint',rule=rule,cases=len(rows))
 retention=[]
 for rule in RULES:
  for A in [27,30]:
   for pi in range(2):
    ident=f'{rule}_A{A}_{pi}';inp=read(OG/f'inputs/{ident}.json');ans=read(OG/f'answers/{ident}.json');pt=ans['source']['plaintext'];ww=[x%(12 if rule=='H2'else(3 if j<3 else 4)if rule=='H3'else 13 if rule=='B3'else 16 if rule=='L1'else A)for j,x in enumerate(ans['word'])]
    z=beam.run(inp['ciphertext'],rule,A,pt,width=1,cap=10,language=False,truth=pt,word=ww,q=ans['q'],forceword=True)
    assert z['hits']and z['stats']['truth_exit_wave']==0 and any(h['plaintext']==pt for h in z['hits']),('FAILED_CONTROL_RETENTION',ident,z['stats'])
    for h in z['hits']:verify(h,inp['ciphertext'],rule,A)
    write(G/f'controls/{ident}_retention.json',z);retention.append(dict(plant=ident,characters=1027,true_path_legal=True,true_word_forced=True))
 checkpoint('stage1_truth_retention_checkpoint',cases=len(retention))
 faults=[];inp=read(OG/'inputs/H3_A27_0.json');ans=read(OG/'answers/H3_A27_0.json');h=dict(word=ans['word'],q=ans['q'],plaintext=ans['source']['plaintext']);verify(h,inp['ciphertext'],'H3',27)
 bad=json.loads(json.dumps(h));bad['q'][1]=bad['q'][0]
 try:verify(bad,inp['ciphertext'],'H3',27)
 except AssertionError as e:faults.append(dict(fault='naming not bijective',caught=True,reason=str(e)))
 else:raise AssertionError('FAILED_CONTROL_UNCAUGHT_BIJECTION')
 # Fault injection inside the production scheduler: skip an available forced
 # head. Its invariant guard must report FAILED_CONTROL, not a beam result.
 z=beam.run(inp['ciphertext'],'H3',27,[r[:n]for r,n in zip(h['plaintext'],OPEN)],fault=1,width=16,cap=10,word=[x%(3 if j<3 else 4)for j,x in enumerate(h['word'])],forceword=True,language=False)
 assert z['status']=='FAILED_CONTROL',('FAILED_CONTROL_UNCAUGHT_SKIPPED_FORCED',z['stats']);faults.append(dict(fault='forced event skipped',caught=True,reason='C++ scheduler invariant'))
 # Tie unlike reset prefixes inside the C++ tie table; the complete-prefix
 # equality invariant must reject it before any search.
 ct=[[0,2,3],[1,2,4]];z=beam.run(ct,'T1',27,[[],[]],fault=2,width=16,language=False)
 assert z['status']=='FAILED_CONTROL';faults.append(dict(fault='wrong shared-opening tie',caught=True,reason='C++ ciphertext-prefix equality invariant'))
 models=read(B977/'MODELS.json')
 for m in models['models']:assert sha(ROOT/m['path'])==m['sha256']
 write(R/'SHARED_OPENINGS.json',dict(rules=RULES,alphabets=[27,30],all_force_equal_plaintext=True,proof='Induct on prefix length. Equal previous plaintext under the same fixed key and per-body reset yields the same physical deck and three-letter shift. Equal next ciphertext labels identify the same card, hence reader site. The injective read bank and modular shift give exactly one next letter. Base case uses the common reset deck. This argument is independent of the six short-rule action definitions. It requires equal whole prefixes, not merely equal shifted substrings.',implementation='Earliest body with the same entire ciphertext prefix is representative. Assign one independent letter and advance all its tied body heads. Score every copied body letter at its real multiplicity.'))
 write(R/'CONTROLS.json',dict(label='CONTROLS_PASS',exact_set_cases=rows,tuple_trials=9216,retention=retention,faults=faults,models_sha256=sha(B977/'MODELS.json'),same_frozen_model_hashes=True,scope='24 reduced exact sets vs972 and independent tuple enumeration, both real alphabets included;24 supplied true-letter/word legality controls, not beam recovery;3 deliberate invariant/leaf faults caught.'))
 charge('controls',time.monotonic()-t);checkpoint('stage1_controls_checkpoint',exact_cases=len(rows),truth_paths=len(retention),faults=len(faults))
if __name__=='__main__':main()
