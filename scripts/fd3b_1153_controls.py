"""Complete reduced puzzle images and semantic parsing; no Eye input."""
from fd3b_1153_solver import *

def toy_comp(f,pt):
 if f=='HUFF':return list(pt)
 if f=='ARITH':return bits(len(pt),2)+list(pt) # Uniform binary arithmetic range.
 if f=='LZW':
  # A2,2bitwords,4dictionary slots: clear2,end3; dictionary is full.
  return [d for z in [2,*pt,3] for d in bits(z,2)]
 if f=='LZ78':
  D={():0};out=[];i=0;nextid=1
  while i<len(pt):
   z=();j=i
   while j<len(pt) and z+(pt[j],) in D:z+=(pt[j],);j+=1
   w=max(1,(nextid-1).bit_length());a=2 if j==len(pt) else pt[j];out+=bits(D[z],w)+bits(a,2)
   if a<2:D[z+(a,)]=nextid;nextid+=1
   i=j+(a<2)
  return out
 # A2LZ77: window4,length2..5,literal0+1bit,match1+2distance+2length.
 out=[];i=0
 while i<len(pt):
  best=(0,0)
  for dist in range(1,min(4,i)+1):
   n=0
   while n<5 and i+n<len(pt) and pt[i+n]==pt[i+n-dist]:n+=1
   if n>best[0]:best=n,dist
  n,dist=best
  if n>=2:out += [1]+bits(dist-1,2)+bits(n-2,2);i+=n
  else:out += [0,pt[i]];i+=1
 return out

def toy_parse(f,ds):
 if f=='HUFF':out=list(ds)
 elif f=='ARITH':
  if len(ds)<2:raise ValueError('HEADER')
  n=integer(ds[:2]);out=ds[2:]
  if n!=len(out):raise ValueError('LENGTH')
 elif f=='LZW':
  if len(ds)%2:raise ValueError('ALIGN')
  words=[integer(ds[i:i+2]) for i in range(0,len(ds),2)]
  if len(words)<2 or words[0]!=2 or words[-1]!=3 or any(z>=2 for z in words[1:-1]):raise ValueError('CLEAR_END_CODE')
  out=words[1:-1]
 elif f=='LZ78':
  D=[()];out=[];i=0
  while i<len(ds):
   w=max(1,(len(D)-1).bit_length())
   if i+w+2>len(ds):raise ValueError('TAIL')
   k=integer(ds[i:i+w]);a=integer(ds[i+w:i+w+2]);i+=w+2
   if k>=len(D) or a>2:raise ValueError('INDEX')
   if a==2:
    if i!=len(ds) or k==0:raise ValueError('END')
    out+=D[k]
   else:
    z=D[k]+(a,)
    if z in D:raise ValueError('DUPLICATE')
    D.append(z);out+=z
 else:
  out=[];i=0
  while i<len(ds):
   b=ds[i];i+=1
   if not b:
    if i>=len(ds):raise ValueError('LITERAL')
    out.append(ds[i]);i+=1
   else:
    if i+4>len(ds):raise ValueError('MATCH')
    d=integer(ds[i:i+2])+1;n=integer(ds[i+2:i+4])+2;i+=4
    if d>len(out):raise ValueError('BEFORE_START')
    for _ in range(n):out.append(out[-d])
 if len(out)>3 or toy_comp(f,out)!=ds:raise ValueError('CANONICAL_OR_SOURCE_LIMIT')
 return out

def toy_pack(ds):
 ds=list(ds)+[1];ds += [0]*((-len(ds))%2);return tuple(integer(ds[i:i+2]) for i in range(0,len(ds),2))
def toy_unpack(xs):
 if any(x>=4 for x in xs):raise ValueError('RAW4')
 ds=[d for x in xs for d in bits(x,2)];pad=0
 while ds and not ds[-1]:ds.pop();pad+=1
 if pad>=2 or not ds or ds.pop()!=1:raise ValueError('PAD')
 return ds

def toy_layer(raw,layer,key,inverse=False):
 q=5
 if layer=='SUB':return tuple(key.index(c) for c in raw) if inverse else tuple(key[x] for x in raw)
 if layer=='DIFF':
  out=[];prev=0
  for c in raw:
   z=(prev+c-key[0])%q if inverse else (c-prev+key[0])%q;out.append(z);prev=z if inverse else c
  return tuple(out)
 return tuple((c+(-1 if inverse else 1)*key[t%len(key)])%q for t,c in enumerate(raw))

def reduced(f,case):
 layer=['ADD1','ADD2','DIFF','SUB','ADD1','ADD2'][case];keys=list(itertools.permutations(range(5))) if layer=='SUB' else list(itertools.product(range(5),repeat=2 if layer=='ADD2' else 1))
 sources=[tuple(p) for n in range(4) for p in itertools.product(range(2),repeat=n)];m=(3 if case%2==0 else 4) if f=='LZW' else (1+case%3)
 images=set();rejected_support=0;calls=0
 for key in keys:
  for p in sources:
   raw=toy_pack(toy_comp(f,p))
   if len(raw)!=m:continue
   ct=toy_layer(raw,layer,key);images.add(ct);calls+=1
 predicted=set();literal_by_key={}
 for ct in itertools.product(range(5),repeat=m):
  for key in keys:
   try:pt=toy_parse(f,toy_unpack(toy_layer(ct,layer,key,True)))
   except (ValueError,IndexError):continue
   assert toy_layer(toy_pack(toy_comp(f,pt)),layer,key)==ct;predicted.add(ct);break
 assert predicted==images,(f,case,len(images),len(predicted))
 # Complete reduced support refutation: raw4 never acquires5labels underSUB.
 if layer=='SUB':assert all(len(set(ct))<=4 for ct in images)
 return dict(codec=f,case=case,layer=layer,source_alphabet=2,max_source_length=3,printed_cells=m,all_sources=len(sources),all_keys=len(keys),all_ciphertexts=5**m,key_source_calls=calls,SAT=len(images),UNSAT=5**m-len(images),disagreements=0,scope='Complete explicit scaled analogue: outputfield5,2bit raw chunks0..3,sourceA2length0..3. Prefix grammar, dictionary semantics, rational uniform model, resetkey and canonical sentinel are independently parsed. No small-result lift to full83family.')

def full_huff_language():
 rows=[]
 for name in [c for c in CODECS if c.startswith('HUFF')]:
  d=huff_dfa(name)
  for case in range(6):
   n=1+case%2;accepted=0;witness=None
   # Six reduced numeric output domains, without changing any code tree.
   domain=[range(8),range(83),range(32),range(64),range(16),range(83)][case]
   for raw in itertools.product(domain,repeat=n):
    try:p=raw_decode(name,[list(raw)]);valid=True;assert raw_encode(name,p)==[list(raw)]
    except ValueError:valid=False
    assert bool(dfa_accept(d,raw))==valid;accepted+=valid
   rows.append(dict(codec=name,case=case,raw_domain=len(domain),cells=n,complete_packets=len(domain)**n,SAT=accepted,disagreements=0))
 return rows

def faults():
 rows=[]
 # Proved full-model prefix and padding errors.
 for name in [c for c in CODECS if c.startswith('HUFF')]:
  codes=tree(spec(name)['q'],spec(name)['tree']);prefix=next(c[:1] for c in codes.values() if len(c)>1);raw=pack(prefix,spec(name)['q'])
  try:raw_decode(name,[raw]);bad=False
  except ValueError:bad=True
  assert bad
  try:unpack([0],spec(name)['q']);pad=False
  except ValueError:pad=True
  assert pad;rows.append(dict(codec=name,proved_faults=2,unflushed_prefix_rejected=True,allzero_missing_sentinel_rejected=True,mutant='Treating a leftover code prefix or unbounded padding as a complete source falsely accepts these rawpackets.'))
 for name,ds in [('LZ78',[1]+bits(1,5)),('LZ77',[1]+bits(0,6)+bits(0,4)),('LZW',bits(27,12)+bits(29,12)+bits(28,12))]:
  try:expand(name,ds);bad=False
  except ValueError:bad=True
  assert bad
  o=solve(name,[[0],[1]],'ADD1',5) if name!='LZW' else solve(name,[[0]],'ADD1',5);assert o['status']=='UNSAT',o
  rows.append(dict(codec=name,proved_faults=2,illegal_forward_reference_rejected=True,mutant_packet=[[0],[1]] if name!='LZW' else [[0]],exact_solver_status=o['status'],mutant='Ignoring dictionary bounds or mandatory complete framing accepts this invalid token stream; complete unknown-shift solver rejects the stated packet.'))
 ds=bits(4096,16)
 try:arith_decode(ds);bad=False
 except ValueError:bad=True
 assert bad
 o=solve('ARITH',[[32]],'ADD1',5);assert o['status']=='UNSAT'
 rows.append(dict(codec='ARITH',proved_faults=2,length4096_rejected=True,missing_header_mutant_exact_solver=o['status']))
 return rows

def full_controls():
 rows=[]
 for name in CODECS:
  for i in range(6):
   rng=random.Random(1150060000+i);layer='ADD1' if i%2==0 else 'DIFF';key=draw_key(layer,1150060000+i)
   if spec(name)['q']==5:
    d=huff_dfa(name);remaining=max(L);good=[list(d['accept'])]
    for n in range(remaining):good.append([any(good[-1][j] for j in row) for row in d['transitions']])
    raw=[]
    for n in L:
     st=0;r=[]
     for j in range(n):
      opts=[x for x,k in enumerate(d['transitions'][st]) if good[n-j-1][k]];x=rng.choice(opts);r.append(x);st=d['transitions'][st][x]
     assert d['accept'][st];raw.append(r)
    pt=raw_decode(name,raw);ct=layer_encode(raw,layer,key)
   else:
    pt=[[rng.randrange(27) for _ in range(n)] for n in L];ct=encode(name,pt,layer,key)
   assert independent_encode(name,pt,layer,key)==ct;o=solve(name,ct,layer,45);assert o['status']=='SAT',(name,i,o)
   assert independent_encode(name,o['plaintext'],layer,o['key'])==ct
   p=G/f'controls/full_{name}_{i}.json';write(p,dict(seed=1150060000+i,codec=name,layer=layer,key=key,plaintext=pt,ciphertext=ct,output=o));rows.append(dict(codec=name,case=i,layer=layer,status=o['status'],printed_characters=sum(map(len,ct)),artifact=pin(p)))
   print('CONTROL',name,i,flush=True)
 return rows

def run():
 clock('stage3_controls_before');frozen(R/'CLASSDEF1153.json');tiny=[]
 for family in ['HUFF','LZ','ARITH']:
  rs=[reduced(('LZ78','LZW','LZ77')[i%3] if family=='LZ' else family,i) for i in range(6)];tiny.append(dict(family=family,instances=rs))
 # Six direct cardinality exhaustions on every restricted raw word/key;
 # support bound is a theorem for arbitrary length, not just these tiny words.
 ref=[]
 for i,n in enumerate([1,2,3,4,5,6]):
  images={tuple(k[x] for x in r) for k in itertools.permutations(range(5)) for r in itertools.product(range(4),repeat=n)};assert max(map(lambda x:len(set(x)),images))<=4
  ref.append(dict(case=i,raw_alphabet=4,printed_alphabet=5,length=n,all_keys=120,all_sources=4**n,distinct_packets=len(images),maximum_support=max(map(lambda x:len(set(x)),images)),refutation_verified=True))
 write(R/'EXHAUSTIVE1153.json',dict(status='PASS',reduced_class_instances=tiny,instances=18,exact_support_refutation_censuses=ref,literal_fulltree_packet_enumerations=full_huff_language(),full_size_lift=False))
 write(R/'FAULTS1153.json',dict(status='PASS',rows=faults(),COUNT_mutant='Averagedreach adapter tested separately inCOUNTGATE1150.'))
 full=full_controls();write(R/'CONTROLS1153.json',dict(status='PASS',full_size_packets=len(full),returned_keys=len(full),printed_characters=sum(r['printed_characters'] for r in full),rows=full))
 clock('stage3_controls_complete',full_packets=len(full));checkpoint('stage3 exact reduced grammar censuses faults and full-size unknown-key controls')
if __name__=='__main__':run()
