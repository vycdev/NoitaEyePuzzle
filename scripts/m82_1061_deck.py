"""Predeclared quotient of identical action tables, before any pilot or gate."""
from m82_1061_models import *
def canonical_params(model,u,v,a=27):
    pair=(u,v)
    if model=='FOLD4':return pair<=((u+3*v)%a,(-v)%a)
    if model=='RAIL3' and v in (0,a-3):
        partner=((u+1)%a,a-3) if v==0 else ((u-1)%a,0)
        return pair<=partner
    return True
def canonical_keys(model,n=83,a=27):
    return (k for k in keys(model,n,a) if canonical_params(model,k[0],k[1],a))
def canonical_domain(model,n=83,a=27):return sum(1 for _ in canonical_keys(model,n,a))
def action_quotient_audit(model,n=83,a=27):
    buckets=collections.defaultdict(list)
    for u,v,q in keys(model,n,a):
        if q:continue
        sig=bytes(x for ch in range(a) for x in action(model,(u,v,0),ch,n,a))
        buckets[sig].append((u,v))
    assert all([k for k in bucket if canonical_params(model,*k,a)]==[min(bucket)] for bucket in buckets.values())
    return dict(model=model,n=n,a=a,nominal_params=sum(map(len,buckets.values())),canonical_params=len(buckets),
                canonical_keys=len(buckets)*n,alias_multiplicities=dict(collections.Counter(map(len,buckets.values()))),
                proof='FOLD4 reverses the four sites:u->u+3v,v->-v. RAIL3 cyclically rotates a consecutive triple:(u,0)<->(u+1,A-3). Full action-table equality independently checks every parameter pair; reset q values are distinct. No packet-dependent equivalence quotient.')
def solve(model,cipher,label,n=83,a=27,fault=0,key=None,cap=60):
    packet=str(len(cipher))+'\n'+'\n'.join(str(len(row))+' '+' '.join(map(str,row)) for row in cipher)+'\n'
    args=[str(G/'engine'),str(DECKS.index(model)),str(n),str(a),str(fault)]
    if key is not None:args+=list(map(str,key))
    inp=G/f'inputs/call_{label}.txt';inp.write_text(packet);tick=time.monotonic()
    result=subprocess.run(args,input=packet,text=True,capture_output=True,timeout=cap,check=True)
    outpath=G/f'outputs/call_{label}.json';outpath.write_text(result.stdout);obj=json.loads(result.stdout)
    receipt=dict(label=label,model=model,n=n,a=a,fault=fault,supplied_key=key is not None,
      input=pin(inp),output=pin(outpath),wall_seconds=time.monotonic()-tick,starts=obj['starts'],events=obj['events'],
      finalizer_calls=obj['finalizer_calls'],keys=len(obj['keys']))
    with (G/'calls.jsonl').open('a') as f:f.write(json.dumps(receipt,sort_keys=True)+'\n')
    assert obj['status']=='COMPLETE' and obj['starts']==(1 if key is not None else canonical_domain(model,n,a))
    return obj,receipt
