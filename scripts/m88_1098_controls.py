"""Exact reduced oracles and independently proved impossible puzzle faults."""
from m88_1098_source import *
from m88_1098_independent import physical,literal_encode,empty_certificate,brute,replay_witness

def controls():
 clock('stage2_controls_before');rows=[]
 for fi,name in enumerate(read(R/'PROPOSALS1098.json')['kept']):
  clock('stage2_control_family_before',family=name);reduced=[];full=[];faults=[];failed=None
  try:
   for n in [7,8]:
    # Exhaust every naming independently for every member of a two-key reduced subfamily.
    rng=random.Random(1098020000+100*fi+n);pt=[[rng.randrange(3) for _ in range(14+b)] for b in range(3)];sig=list(range(n));rng.shuffle(sig);sm=member(name,1,n,3);ct=literal_encode(sm,pt,sig);assert encode(sm,pt,sig)==ct
    actual=set();expected=set();keys=0
    for key in [0,1]:
     m=member(name,key,n,3);obj=census(m,ct,30,65536);assert obj['status']=='COMPLETE';e,k=brute(m,ct);a={tuple(map(tuple,w['text'])) for w in obj['witnesses']};assert a==e;actual|=a;expected|=e;keys+=k
     for w in obj['witnesses']:replay_witness(m,ct,w,physical(m,ct))
    assert actual==expected
    reduced.append(dict(n=n,members=2,all_namings_per_member=math.factorial(n),complete_classes=len(actual),legal_keys=keys,exact=True))
   for k in range(2):
    rng=random.Random(1098023000+100*fi+k);key=rng.randrange(SIZES[NAMES.index(name)]);m=member(name,key);pt=[[rng.randrange(27) for _ in range(length)] for length in L];sig=list(range(83));rng.shuffle(sig);ct=literal_encode(m,pt,sig);assert ct==encode(m,pt,sig);obj=census(m,ct,30,65536,supplied=sig);assert obj['status']=='COMPLETE' and obj['classes']==1 and obj['witnesses'][0]['text']==pt
    p=G/f'controls/{name}_full{k}.json';write(p,dict(recipe=m,plaintext=pt,naming=sig,ciphertext=ct));full.append(dict(i=k,key=key,classes=1,seconds=obj['seconds'],control=pin(p)))
   # Three independently certified universal no-double violations at constrained cells.
   base=read(ROOT/full[0]['control']['path']);ct=base['ciphertext']
   for j,(b,t,u) in enumerate([(0,61,60),(1,0,1),(8,L[8]-1,L[8]-2)]):
    bad=copy.deepcopy(ct);bad[b][t]=bad[b][u];certs=[]
    for key in allkeys(name):
     m=member(name,key);cert=empty_certificate(m,bad);assert cert is not None
     certs.append(dict(key=key,certificate=cert))
    p=G/f'controls/{name}_fault{j}.json';write(p,dict(ciphertext=bad,changed=[b,t],source=[b,u],premise='Adjacent glyph repeated where every source bank pair is disjoint, so no glyph naming or source text can decode it.',certificates=certs,before_solver=True))
    # Seal independent proof before the first solver call on this fault.
    proof=pin(p);statuses=[]
    for key in allkeys(name):
     obj=census(member(name,key),bad,30,65536);assert obj['status']=='COMPLETE' and obj['classes']==0;statuses.append(obj['status'])
    faults.append(dict(i=j,proved_before_solver=proof,all_member_calls=len(statuses),all_unsat=True))
  except Exception as e:failed=repr(e)
  rows.append(dict(family=name,status='FAILED_CONTROL' if failed else 'PASS',failure=failed,reduced=reduced,supplied_key=full,faults=faults));write(R/'CONTROLS1098.json',dict(rows=rows,status='PASS' if all(r['status']=='PASS' for r in rows) else 'HAS_FAILED_CONTROL'))
  print('CONTROLS',name,rows[-1]['status'],failed,flush=True)
 clock('stage2_controls_complete',passed=[r['family'] for r in rows if r['status']=='PASS']);checkpoint('seal reduced oracles, supplied keys and independently impossible faults')
if __name__=='__main__':controls()
