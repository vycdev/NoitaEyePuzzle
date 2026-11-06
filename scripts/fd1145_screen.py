"""Exact scope-limited invariant screen and exhaustive small controls.

A missing full-size certificate remains UNKNOWN; finite toy witnesses are
never promoted to a full83-site result. None of the1054 detected windows is
asserted to certify copied plaintext. No Eye input is opened in this stage.
"""
from fd1145_sources import *
from fd1145_survey import CATALOGUE
FACTS=['ISO_NONIDENTITY_OFFSET','NONCOMMUTING_PARTIAL_MAPS','CLOSURE_CYCLES','NO_ADJACENT_DOUBLES','ALL83_NEAR_FLAT','OPENING_RESET_MASK','OPENING_CARRY1144','F1100']
RANGE={r[0]:r[4] for r in CATALOGUE if r[4] is not None and r[4]<83}

def maps_for(packet):
 maps=[]
 for i,j in itertools.combinations(range(len(packet)),2):
  for s in range(len(packet[i])):
   for t in range(len(packet[j])):
    n=min(len(packet[i])-s,len(packet[j])-t)
    if n<1:continue
    a,b=packet[i][s:s+n],packet[j][t:t+n]
    if pattern(a)!=pattern(b):continue
    f=dict(zip(a,b));maps.append((i,j,s,t,n,f))
 return maps

def tiny_facts(packet,required_labels):
 maps=maps_for(packet);noncomm=False
 for *_,f in maps:
  for *_,g in maps:
   for x in set(f)&set(g):
    if g[x] in f and f[x] in g and f[g[x]]!=g[f[x]]:noncomm=True
 iso=any(s!=t and any(x!=y for x,y in f.items()) for i,j,s,t,n,f in maps)
 closures=False
 if len(packet)>=3:
  for a in maps:
   for b in maps:
    for c in maps:
     if a[:2]==(0,1) and b[:2]==(1,2) and c[:2]==(0,2) and a[2]==c[2] and a[3]==b[2] and b[3]==c[3]:closures=True;break
    if closures:break
   if closures:break
 flat=flatten(packet);C=collections.Counter(flat)
 opening=len(packet)>1 and packet[0][0]==packet[1][0] and (len(packet[0])<2 or len(packet[1])<2 or packet[0][1]!=packet[1][1])
 return [iso,noncomm,closures,not any(x==y for row in packet for x,y in zip(row,row[1:])),len(C)>=required_labels and max(C.values())-min(C.values())<=1,opening,opening,any(packet[b][t]==packet[c][t+1] for b in range(len(packet)) for c in range(len(packet)) if b!=c for t in range(min(len(packet[b]),len(packet[c])-1)))]

def independent_fact(packet,k,required):
 # Straight scalar witness checks; no use of tiny_facts or maps_for.
 if k==3:return all(row[t]!=row[t+1] for row in packet for t in range(len(row)-1))
 if k==4:
  labels=set(x for row in packet for x in row);counts=[sum(row.count(g) for row in packet) for g in labels]
  return len(labels)>=required and max(counts)-min(counts)<=1
 if k in [5,6]:return len(packet)>1 and packet[0][0]==packet[1][0] and (min(map(len,packet[:2]))<2 or packet[0][1]!=packet[1][1])
 if k==7:return any(packet[i][t]==packet[j][t+1] for i in range(len(packet)) for j in range(len(packet)) if i!=j for t in range(min(len(packet[i]),len(packet[j])-1)))
 arrows=[]
 for i in range(len(packet)):
  for j in range(i+1,len(packet)):
   for s in range(len(packet[i])):
    for u in range(len(packet[j])):
     n=min(len(packet[i])-s,len(packet[j])-u);pairs=list(zip(packet[i][s:s+n],packet[j][u:u+n]));f={};inv={};ok=True
     for a,b in pairs:
      if a in f and f[a]!=b or b in inv and inv[b]!=a:ok=False;break
      f[a]=b;inv[b]=a
     if ok:arrows.append((i,j,s,u,n,f))
 if k==0:return any(s!=u and any(a!=b for a,b in f.items()) for i,j,s,u,n,f in arrows)
 if k==1:
  for A in arrows:
   for B in arrows:
    f,g=A[-1],B[-1]
    for x in range(max(max(flatten(packet)),0)+1):
     if x in f and x in g and f[x] in g and g[x] in f and f[g[x]]!=g[f[x]]:return True
  return False
 return any(A[:2]==(0,1) and B[:2]==(1,2) and C[:2]==(0,2) and A[2]==C[2] and A[3]==B[2] and B[3]==C[3] for A in arrows for B in arrows for C in arrows)

def involutions(n,fixed_free=True):
 return [p for p in itertools.permutations(range(n)) if all(p[p[x]]==x and (not fixed_free or p[x]!=x) for x in range(n))]

def toy_encode(id,key,plain,q,case):
 # Each reduced class is explicitly specified here; the key domain is fully
 # enumerated below. Restricted toy subfamilies do not prove a broad kill.
 packet=reshape(list(plain),[2,2,2]);out=[];state=0
 for b,row in enumerate(packet):
  if case%2==0:state=0
  if id in ['BIFID25','TRIFID27','QTRIFID125','DIGIT_TRANS']:
   d=2 if id=='BIFID25' else 3;side=2;stream=[[x//(side**j)%side for j in range(d-1,-1,-1)] for x in row]
   axes=key;ds=[stream[t][axis] for axis in axes for t in range(len(row))];rr=[sum(ds[t+j]*side**(d-1-j) for j in range(d)) for t in range(0,len(ds),d)];out.append(rr);continue
  if id in ['HILL83','HILL5']:
   a,bb,c,d=key;x,y=row;out.append([(a*x+bb*y)%q,(c*x+d*y)%q]);continue
  if id=='PLAYFAIR25':
   # Filler-free2x2 rectangle member, actual historical filler preprocessing
   # only reduces the legal source set and cannot defeat the alphabet bound.
   x,y=[key[a] for a in row];r,s=x//2,y//2;c,d=x%2,y%2
   rr=[2*r+(c+1)%2,2*s+(d+1)%2] if r==s else [2*((r+1)%2)+c,2*((s+1)%2)+d] if c==d else [2*r+d,2*s+c];out.append(rr);continue
  if id in ['TRANS_SUB','GRILLE','CYLINDER26']:
   order=[1,0] if case%2 else [0,1];out.append([key[row[t]] for t in order]);continue
  if id in ['ENIGMA26','ENIGMA83']:
   R=key;rr=[]
   for t,a in enumerate(row):
    shift=(state+t)%q;rr.append((R[(a+shift)%q]-shift)%q)
   state=(state+len(row))%q;out.append(rr);continue
  if id=='M209':
   pins,lug=key;rr=[]
   for a in row:
    kick=sum(lug[j] and pins[2*j+state%2] for j in range(2));rr.append((kick-a)%q);state+=1
   out.append(rr);continue
  if id in ['ALBERTI26','TRITHEMIUS83','RUNKEY27','CA_STREAM']:
   rr=[]
   for t,a in enumerate(row):
    shift=key[(state+t)%len(key)];rr.append((a+shift)%q)
   state+=len(row);out.append(rr);continue
  # Small dictionary, homophone, compression-plus-substitution and Feistel
  # controls use their explicit bijective one-symbol subfamily. No claim
  # about the unimplemented broad family follows from this restriction.
  out.append([key[a] for a in row])
 return out

def reduced_general(id,case):
 q=4 if id in ['BIFID25','PLAYFAIR25','ENIGMA26'] else 8 if id in ['TRIFID27','QTRIFID125'] else 3
 if id=='ENIGMA83':q=[1,3,5,1,3,5][case];keys=involutions(q)
 elif id=='ENIGMA26':keys=involutions(q)
 elif id in ['BIFID25','TRIFID27','QTRIFID125','DIGIT_TRANS']:keys=list(itertools.permutations(range(2 if id=='BIFID25' else 3)))
 elif id in ['HILL83','HILL5']:keys=[K for K in itertools.product(range(q),repeat=4) if (K[0]*K[3]-K[1]*K[2])%q]
 elif id=='M209':keys=list(itertools.product(itertools.product(range(2),repeat=4),itertools.product(range(2),repeat=2)))
 elif id in ['ALBERTI26','TRITHEMIUS83','RUNKEY27','CA_STREAM']:keys=list(itertools.product(range(q),repeat=2))
 else:keys=list(itertools.permutations(range(q)))
 # Full source domain of this explicitly restricted A2 toy member; rotate
 # the two embedded source ranks across6cases. This varies actual inputs.
 embed=[case%q,(case+1)%q];plains=list(itertools.product(embed,repeat=6));seen={};calls=0
 for key in keys:
  for p in plains:
   ct=toy_encode(id,key,p,q,case);calls+=1;signature=tuple(flatten(ct))
   if signature not in seen:seen[signature]=(ct,key,p)
 required=q+1 if id in RANGE else q
 exists=[False]*8;witnesses={}
 for sig,(ct,key,p) in seen.items():
  fs=tiny_facts(ct,required)
  for k,yes in enumerate(fs):
   if yes and not exists[k]:
    assert independent_fact(ct,k,required)
    exists[k]=True;witnesses[FACTS[k]]=dict(key=key,plaintext=p,ciphertext=ct)
 if id in RANGE:assert not exists[4]
 if id=='ENIGMA83':assert not keys and not any(exists)
 path=G/f'controls/{id}_{case}.json';write(path,dict(case=case,q=q,source_ranks=embed,all_keys=len(keys),all_sources=len(plains),literal_key_source_calls=calls,unique_ciphertexts=len(seen),exists=dict(zip(FACTS,exists)),witnesses=witnesses,scope='Complete enumeration of the explicitly specified small member/subfamily. A2 source,3bodies/2cells. Carry mode alternates reset/continuous local state; tiny opening is1equal/1different. Full1054 thresholds and all15CH1144carry definitions are NOT replaced by these reductions.'))
 return dict(case=case,q=q,key_source_calls=calls,unique_ciphertexts=len(seen),exists=dict(zip(FACTS,exists)),artifact=pin(path),full_size_lift=False)

def reduced_full_support(id,case):
 # Enumerate every output/source pair. For a pad there is exactly one
 # compatible key per pair. For a digit permutation there are product D!
 # keys for each equal-count pair. This counts ALL key/source tuples,
 # including duplicate outputs, without a huge redundant factorial loop.
 N=[2,3,4,2,3,4][case];A=3;q=4;source=list(itertools.product(range(A),repeat=N));outputs=list(itertools.product(range(q),repeat=N));admitted=set();pairs=0;key_source_tuples=0
 def ds(row):return sum(([x//2,x%2] for x in row),[])
 for p in source:
  pd=ds(p)
  for c in outputs:
   cd=ds(c)
   okay=id!='DIGIT_TRANS' or collections.Counter(pd)==collections.Counter(cd)
   if okay:
    pairs+=1;admitted.add(c);key_source_tuples+=math.prod(math.factorial(v) for v in collections.Counter(pd).values()) if id=='DIGIT_TRANS' else 1
 if id=='DIGIT_TRANS':
  expected={c for c in outputs if ds(c).count(0)>=N};assert admitted==expected
  assert key_source_tuples==math.factorial(2*N)*A**N
 else:
  assert admitted==set(outputs) and key_source_tuples==q**N*A**N
 # Full literal key enumeration independently audits6small transposition
 # instances N<=3; all4/6/8digit instances above are pair-factorized exact.
 if N<=3 and id=='DIGIT_TRANS':
  literal_images=set();literal_count=0
  for K in itertools.permutations(range(2*N)):
   for p in source:
    d=ds(p);z=[d[j] for j in K];literal_images.add(tuple(2*z[t]+z[t+1] for t in range(0,len(z),2)));literal_count+=1
  assert literal_images==admitted and literal_count==key_source_tuples
 shape=[1,N-1] if N<4 else [2,2];exists=[False]*8;wit={}
 for c in admitted:
  packet=reshape(list(c),shape);fs=tiny_facts(packet,q)
  for k,yes in enumerate(fs):
   if yes and not exists[k]:assert independent_fact(packet,k,q);exists[k]=True;wit[FACTS[k]]=packet
 p=G/f'controls/{id}_{case}.json';write(p,dict(case=case,N=N,alphabet=q,A=A,complete_sources=A**N,complete_ciphertexts=q**N,complete_key_source_tuples=key_source_tuples,feasible_ciphertexts=len(admitted),existence=dict(zip(FACTS,exists)),witnesses=wit,criterion='zero_digits>=N' if id=='DIGIT_TRANS' else 'ALL_CIPHERTEXTS',scope='Base2/two-digit analogue; full key/source multiplicities and complete ciphertext set. Source ranks0,1,2 all contain0;0,1 encode every remaining single bit pair. Both pads use q4here; their distinct83/125full versions checked separately.'))
 return dict(case=case,N=N,key_source_tuples=key_source_tuples,output_source_pairs=len(outputs)*len(source),artifact=pin(p),exists=dict(zip(FACTS,exists)),criterion_matches_exhaustive=True)

def faults():
 # A fixed-point-free involution says c!=p at one clock. It does not say
 # c[t]!=c[t+1]. Both distinct plaintexts below emit1 at adjacent clocks.
 R0=(1,0,3,2);ct=toy_encode('ENIGMA26',R0,[0,2,0,2,0,2],4,0)
 assert ct[0]==[1,1]
 bad_refutation=dict(claim='No-self-encryption forbids adjacent ciphertext doubles',accepted=not any(x==y for row in ct for x,y in zip(row,row[1:])),ciphertext=ct,plaintext=[0,2,0,2,0,2],reflector=R0)
 assert not bad_refutation['accepted']
 good=solve('DIGIT_TRANS',[[0,1]])
 wrong=copy.deepcopy(good);wrong['key'][0]=wrong['key'][1]
 try:literal('DIGIT_TRANS',wrong['key'],wrong['plaintext']);accepted=True
 except AssertionError:accepted=False
 assert not accepted
 # Direct small odd involution census,6distinct keyspace/cardinality runs.
 parity=[]
 for n in [1,3,5,2,4,6]:
  inv=involutions(n);pred=0 if n%2 else math.factorial(n)//(2**(n//2)*math.factorial(n//2));assert len(inv)==pred
  parity.append(dict(n=n,fixed_free_involutions=len(inv),formula=pred,all_permutations=math.factorial(n)))
 return dict(status='PASS',rejected_false_refutation=bad_refutation,rejected_false_witness=dict(model='DIGIT_TRANS',reason='Duplicated source-digit index is not a permutation, even when repeated values hide it.',accepted=accepted),odd_reflector_exhaustion=parity)

def full_witnesses():
 prepare_metrics();saved=read(G/'outputs/joint_witness.json');ct=saved['ciphertext'];m=metrics(ct);assert all(checks(m).values()),checks(m);assert m['zero_digits']>=sum(L)
 rows=[]
 for id in MODELS:
  out=solve(id,ct);assert out['status']=='SAT' and literal(id,out['key'],out['plaintext'])==ct
  p=G/f'outputs/full_witness_{id}.json';write(p,out|dict(ciphertext=ct));rows.append(dict(id=id,full_size_witness=pin(p),metrics=m,checks=checks(m),plaintext_scope='Arbitrary A27 source, not public prose or a power/gate plant.',reencrypts=True))
 return rows

def main():
 clock('stage2_screen_before');assert read(R/'FAMILY_SURVEY1145.json')['classes_surveyed']==27
 full=full_witnesses();toy=[]
 for row in CATALOGUE:
  id=row[0];print('EXHAUSTIVE',id,flush=True)
  cs=[reduced_full_support(id,i) if id in MODELS else reduced_general(id,i) for i in range(6)];toy.append(dict(id=id,instances=cs))
 write(R/'EXHAUSTIVE1145.json',dict(status='PASS',classes=27,instances=162,facts_per_instance=8,class_fact_checks=27*6*8,rows=toy,qualification='Exhaustive reduced controls check stated small models and shared proof lemmas. Small non-existence is never lifted to a full class. UNKNOWN full cells have no accepted argument; they are not refutations.'))
 write(R/'FAULTS1145.json',faults());table=[];fw={r['id']:r for r in full}
 for id,name,parent,prior,bound,*_ in CATALOGUE:
  cells={f:dict(status='UNKNOWN',reason='No full83-site proof or jointly framed A27 witness for this cell; reduced evidence is retained without extrapolation.',reduced_instances=6) for f in FACTS}
  verdict='UNKNOWN';argument=None
  if id in RANGE:
   verdict='REFUTED';argument=f'For every key, input and reset/carry schedule, each unpacketized output belongs to one fixed alphabet of at most{bound}glyphs. A fixed injective renaming and any cell permutation preserve that bound; the83distinct-label fact is impossible. Homophones, packing, changing glyph alphabets or fractionated output define a different row.'
   cells['ALL83_NEAR_FLAT']=dict(status='REFUTED',fact='83 distinct output labels',bound=bound,argument=argument,reduced_instances=6)
  elif id=='ENIGMA83':
   verdict='REFUTED';argument='An involution partitions its sites into1cycles and2cycles. Fixed-point-free requires an even cardinality. Exactly83sites is odd, so the declared reflector keyspace is empty, irrespective of text. An84th hidden site or a fixed point changes this class.'
   cells={f:dict(status='REFUTED',fact='Nonempty legal model on83sites',argument=argument,reduced_instances=6) for f in FACTS}
  elif id in MODELS:
   verdict='ADMITTED';cells={f:dict(status='WITNESS',certificate=fw[id]['full_size_witness'],reduced_instances=6) for f in FACTS}
   cells['OPENING_CARRY1144']=dict(status='WITNESS_BASE_FRAMING_ONLY',certificate=fw[id]['full_size_witness'],reduced_instances=6,scope='The displayed packet has all36openingforks and49mask. Pads indexed by packet positions admit the same target after any known bijective carry/output primer, by solving each pad locally. The non-streaming whole-packet transposition has no terminal transducer state; FINAL_STATE/REPLAY carry semantics are not part of this class. Carry extensions are separately UNKNOWN, not claimed excluded or tested as literal1144hosts.')
  table.append(dict(id=id,name=name,prior_status=prior,verdict=verdict,decisive_argument=argument,cells=cells))
 carry=dict(rule='1144carry proofs concern two specified hosts, not universal cipher operations. Porting a state carry to a block/digit/word codec requires new rules.',base_framing='All3admittedjointwitnesses reproduce the full published opening tree under their declared packet-key framing.',pad_extensions='Any deterministic additive output primer independent of current source is absorbed locally into the fresh pad; source/ciphertext primers can be processed in order. Stream rotations/full replay require a new key-index rule, so not inferred from1144.',unresolved_extensions=['Final-state carry for a non-streaming permutation','Replay action for block/compression codecs','Shared short key/reset schedule for independent pads'],no_universal_carry_exclusion=True)
 write(R/'FAMILY_SCREEN1145.json',dict(status='COMPLETE_WITH_EXPLICIT_UNKNOWN_CELLS',rows=table,counts=dict(collections.Counter(r['verdict'] for r in table)),joint_witnesses=full,carry_scope=carry,transport_qualification='1085 gives equal partitions iff a finite copied-word relabelling exists; universal continuation maps must commute with transitions. Detected partial maps need not be universal. Noncommuting observed maps alone refute none of these broad classes.',digit_range_qualification='Literal base5trigrams have125possiblevalues.83observedlabels leave42unused patterns, but a reversible digit permutation/addition need not map the entire125state alphabet into83. A sample entirely inside0..82 is a membership restriction, not a contradiction. Unknown glyph renaming destroys zero-count information; DIGIT_TRANS is the canonical numeric embedding only.',flatness_qualification='Pearson<=180 and max<=35 are the pinned1054synthetic admission envelope, not exact equality to Eye frequencies. The83distinct-label bound is exact and suffices for12scopedrefutations.',Eye_reads=0))
 clock('stage2_complete',refuted=12,admitted=3,unknown=12,reduced_instances=162);checkpoint('stage2 exact12class bounds three joint witnesses and explicit unknown matrix')
if __name__=='__main__':main()
