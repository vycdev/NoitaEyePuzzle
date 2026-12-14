"""Reproduce the exact displacement vector and replay all 28 fixed offsets."""
from positions import ref,R,G,subprocess,csv,json,time,collections,hashlib,TARGETS,P
from ports import get

def main():
    start=time.monotonic()
    rows=[]
    for line in (G/'primary.log').read_text().splitlines():
        if line.startswith('row '):
            tag,x,y,lo,hi,total=map(int,line.split()[1:])
            rows.append((tag,x,y,lo,hi))
    with open('results/eye_placement_trace_20261025/EXAMPLE_LOCATIONS.csv') as file:
        for i,r in enumerate(csv.DictReader(file)):
            w=int(r['seed'])
            rows.append((5+i,int(r['x']),int(r['y']),w,w+1))
    inputs=sum(hi-lo for _,_,_,lo,hi in rows)
    assert inputs==7499776+108
    text=str(len(TARGETS))+'\n'+' '.join(map(str,TARGETS))+'\n'+''.join(' '.join(map(str,row))+'\n' for row in rows)
    bulk=G/'distances.u32'
    raw=subprocess.check_output([G/'distance',bulk],input=text,text=True)
    found=sorted([list(map(int,l.split())) for l in raw.splitlines()])
    assert bulk.stat().st_size==4*inputs
    assert [h for h in found if h[0]<5 and h[-1]<10]==sorted(get('primary')['hits'])
    offsets=list(range(10))+[k*n for n in (82,83) for k in range(1,10)]
    states=collections.defaultdict(list)
    for q,t in enumerate(TARGETS):
        for d in offsets:
            states[t*pow(16807,-d,P)%P].append((q,d))
    req=str(len(states))+' 1\n'+' '.join(map(str,states))+'\n'+text.split('\n',2)[2]
    direct=subprocess.check_output([G/'position','large'],input=req,text=True)
    verify=[]
    for line in direct.splitlines():
        if line.startswith('hit '):
            tag,idx,w,x,y,s,_=map(int,line.split()[1:])
            assert s==ref.seed_state(w,x,y)
            for q,d in states[s]:
                v=s
                for _ in range(d):v=ref.step(v)
                assert v==TARGETS[q]
                verify.append([tag,q,w,x,y,s,d])
    assert found==sorted(verify)
    hits=[r for r in found if r[-1]>=10]
    nulls=len({r[1] for r in hits if r[1]})
    p=(1+nulls)/1000 if any(r[1]==0 for r in hits) else 1
    stats=dict(seconds=time.monotonic()-start,inputs=inputs,offsets=offsets[10:],hits=hits,
               short=[h for h in found if h[-1]<10],new_null_targets=nulls,p_any=p,
               file_bytes=bulk.stat().st_size,sha256=hashlib.sha256(bulk.read_bytes()).hexdigest())
    print(inputs,len(hits),[r for r in hits if not r[1]],nulls,p,stats['seconds'])
    (R/'distance.json').write_text(json.dumps(stats,separators=(',',':'))+'\n')
if __name__=='__main__':main()
