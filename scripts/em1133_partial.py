from em1133_literal2 import *
def partial(ct,n=83,A=27,cap=60):
 txt=f'{n} {A} {len(ct)} {cap}\n'+' '.join(map(str,sizes('EDGE_ROTORS',n,A)))+'\n'+' '.join(map(str,ct))+'\n';r=subprocess.run([str(G/'partial')],input=txt,text=True,capture_output=True,timeout=cap+5);assert r.returncode==0,r.stderr;obj=json.loads(r.stdout)
 if obj['status']=='SAT':
  cy=literal2('EDGE_ROTORS',obj['key'],[obj['word']],n,A)[0];assert all(y<0 or cy[t]==y for t,y in enumerate(ct)),obj
 elif obj['status']=='UNSAT':assert obj['tested']==4*sum(math.gcd(u,n)==1 for u in range(1,n))*n
 return obj

def controls():
 clock('partial_certificate_controls_before');rows=[]
 for i in range(12):
  n=5;A=2;H=3;rng=random.Random(1133120000+i);ct=[rng.randrange(n) if rng.randrange(3) else -1 for _ in range(H)];expected=False
  for k in range(4):
   for u in range(1,n):
    for v in range(n):
     for word in itertools.product(range(A),repeat=H):
      cy=literal2('EDGE_ROTORS',[k,u,v],[word],n,A)[0]
      if all(y<0 or y==cy[t] for t,y in enumerate(ct)):expected=True;break
  r=partial(ct,n,A,10);assert (r['status']=='SAT')==expected and r['status']!='CAPPED';rows.append(dict(case=i,ct=ct,exists=expected,native=r))
 write(R/'PARTIAL_CORE_CONTROLS1133.json',dict(cases=rows,disagreements=0));clock('partial_certificate_controls_complete');checkpoint('stage4 independent partial-cell certificate controls before freeze')

def minimal_core(packet):
 row=packet[0];lo=0;hi=len(row);initial=partial(row);assert initial['status']=='UNSAT',initial
 while hi-lo>1:
  mid=(lo+hi)//2;r=partial(row[:mid]);assert r['status']!='CAPPED',r
  if r['status']=='UNSAT':hi=mid
  else:lo=mid
 base=row[:hi];keep=list(range(hi));calls=[]
 for t in list(keep):
  candidate=[base[j] if j in keep and j!=t else -1 for j in range(hi)];r=partial(candidate);calls.append(dict(deleted=t,status=r['status'],nodes=r['nodes'],seconds=r['seconds']));assert r['status']!='CAPPED',r
  if r['status']=='UNSAT':keep.remove(t)
 final=[base[j] if j in keep else -1 for j in range(hi)];zero=partial(final);assert zero['status']=='UNSAT';witness=[]
 for t in keep:
  test=[base[j] if j in keep and j!=t else -1 for j in range(hi)];r=partial(test);assert r['status']=='SAT';witness.append(dict(deleted_clock=t,key=r['key'],source_word=r['word']))
 proof=dict(status='UNSAT',domain=27224,prefix_length=hi,core=[dict(body=0,clock=t,glyph=base[t]) for t in keep],deletion_minimal=True,deletion_witnesses=witness,complete_independent_search=zero,calls=calls,method='Independent C++literal path search enumerates every affine key and every latent source continuation at deleted cells. Each retained-cell deletion has a full literal-checked plaintext/key witness. Only E1is required, so this necessary contradiction also excludes the full packet.')
 write(R/'EYE_MINIMAL_CORE_CERT1133.json',proof);return proof
if __name__=='__main__':controls()
