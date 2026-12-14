"""Cross-port and direct-seed audit after the fixed and coupled searches."""
from inverse import preimages
from positions import ref,R,G,P,TARGETS,json,collections,B,time
from coupled import locations,masks

def telescope_map(g):
    return int(g/4294967295.0*2147483639.0+1)
def lower_bound(raw):
    a,b=0,2**32
    while a<b:
        mid=(a+b)//2
        if telescope_map(mid)<raw:a=mid+1
        else:b=mid
    return a
def port_seed(w,x,y):
    # Independent reading of the JavaScript floating path.
    xx=x+((w&4095)^0xe6f)
    yy=y+(((w>>12)&4095)^0x262)
    a=int(xx*134217727.)%2**32
    prod=yy*134217727. if abs(xx)<=1 else (yy*3483.328+a)*yy
    b=int(prod)%2**32 if prod else 2
    g=ref.mix(a,b,w)
    return telescope_map(g)*pow(16807,1+w%4,P)%P

def get(name):
    return json.loads((R/(name+'.json')).read_text())

def main():
    start=time.monotonic()
    fields=TARGETS[:10]
    mul=lambda t,d:t*pow(16807,-d,P)%P
    wanted={mul(t,d):(q,d) for q,t in enumerate(fields) for d in range(10)}
    def js_preimages(ts):
        return {g for t in ts for d in range(1,14) for g in range(lower_bound(mul(t,d)),lower_bound(mul(t,d)+1))}
    diff=[len(js_preimages([t]) ^ preimages([t])) for t in fields]
    # Only literal zero of the full product is exceptional in JS. The coordinates
    # imply -7168<=Y<=21055; if a cancellation is possible it requires exactly
    # e=-Y*3483.328 as binary64. Invert e to check the integer X bounds.
    cancel=[]
    for y in range(-7168,0):
        v=-y*3483.328
        if v.is_integer():
            x=int(v)*pow(134217727,-1,2**32)%2**32
            if x>2**31:x-=2**32
            if -53760<=x<=58000 and abs(x)>1:cancel.append([x,y])
    assert not cancel
    bzero=[(i,x,y) for i,(x,y) in enumerate(B) if -4095<=y<=0]
    assert bzero==[(0,0,0)]
    assert all(int(r.split()[3])+610!=0 for r in (G/'primary.log').read_text().splitlines() if r.startswith('row ') and int(r.split()[1])!=1)
    assert min(y for x,y in B[2:9])>0
    special=collections.Counter();special_hits=[]
    for high in range(256):
        for low in range(4096):
            w=(high<<24)+(0x262<<12)+low
            a=port_seed(w,0,0)
            b=ref.seed_state(w,0,0)
            special['inputs']+=1
            special['differ']+=a!=b
            for port,s in enumerate((a,b)):
                if s in wanted:special_hits.append([port,w,s,*wanted[s]])
    # Direct paths. n is the unsigned word after the optional XOR. Halve once
    # above the threshold, then use the integer part in PM.
    direct=[]
    for q,t in enumerate(fields):
        for d in range(10):
            for k in (0,1):
                v=mul(t,d+k)
                for n in (v,2*v,2*v+1):
                    if n!=v and n<P:continue
                    w=n^(0xe4bc7e0 if k else 0)
                    val=(n*.5 if n>=P else float(n))
                    s=int(val)
                    for _ in range(k+d): s=ref.step(s)
                    assert s==t
                    direct.append([q,k,w,d,int(val),bool(not k and not d and val!=int(val))])
    directly={(h[0],h[2]) for h in direct}
    tests=[];coupled=[];cross=[];by_slot=[];mismatches=[]
    both=list(masks())
    for name in ['broad','extension']:
        for tag,q,w,x,y,s,d in get(name)['hits']:
            if port_seed(w,x,y)!=s:mismatches.append([name,w,x,y])
            tests.append([tag,q,w,x,y,s,d])
            if (q,w) in directly:cross.append([name,q,w])
            if tag>=9:
                for i,m in enumerate(both):
                    if locations(w,m).get(tag-9)==(x,y):by_slot.append([tag,q,w,i])
    for name in ['coupled_pilot','coupled']:
        for q,w,x,y,a,b,s,d in get(name)['hits']:
            if port_seed(w,x,y)!=s:mismatches.append([name,w,x,y])
            if (q,w) in directly:cross.append([name,q,w])
            coupled.append([q,w,x,y,a,b,s,d])
    stats=dict(seconds=time.monotonic()-start,preimage_diff=diff,possible_cancellations=cancel,
               zero_product=special,zero_hits=special_hits,port_mismatches=mismatches,slot_coincidences=by_slot,
               direct_fields=['target_id','placement','world','d','effective_start','fractional_at_d0'],
               direct_intersections=cross,direct=direct,fixed_tested=len(tests),coupled_tested=len(coupled))
    print({k:v for k,v in stats.items() if k!='direct'})
    (R/'ports.json').write_text(json.dumps(stats,separators=(',',':'))+'\n')
if __name__=='__main__':main()
