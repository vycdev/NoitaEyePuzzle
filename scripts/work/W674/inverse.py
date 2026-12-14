"""Verify direct search independently through raw hash preimages, then extend."""
import os
from positions import G,R,ref,P,TARGETS,B,run,subprocess,time,json,hashlib,collections

def preimages(targets,length=10,offset=0):
    possible=set()
    for t in targets:
        for i in range(1+offset,length+4+offset):
            raw=t*pow(16807,-i,P)%P
            for j in range(-32,33):
                g=(2*raw+j)&ref.MASK
                if ref.seed_map(g)==raw: possible.add(g)
    return possible

def check(name,rows,targets,previous=None,length=10,offset=0,timeout=2700):
    raw=preimages(targets,length,offset)
    desired=collections.defaultdict(list)
    for i,t in enumerate(targets):
        for d in range(offset,offset+length): desired[t*pow(16807,-d,P)%P].append((i,d))
    req=str(len(raw))+'\n'+' '.join(map(str,sorted(raw)))+'\n'+''.join(' '.join(map(str,r))+'\n' for r in rows)
    out=G/(name+'.log')
    t0=time.monotonic()
    with out.open('w') as f:
        subprocess.run([G/'inverse'],input=req,text=True,stdout=f,check=True,timeout=timeout)
    secs=time.monotonic()-t0
    hits=[];done=[]
    count=sum(lo*num for tag,x,y,lo,high,num in rows)
    for line in out.read_text().splitlines():
        cmd,*vs=line.split()
        if cmd=='row':
            done.append(tuple(map(int,vs)))
            continue
        tag,x,y,w,g=map(int,vs)
        assert g in raw
        s=ref.seed_state(w,x,y)
        sg=ref.seed_map(g)
        for _ in range((w%4)+1): sg=ref.step(sg)
        assert sg==s
        for q,d in desired[s]:
            assert pow(16807,d,P)*s%P==targets[q]
            hits.append([tag,q,w,x,y,s,d])
    assert [a[:3] for a in done]==[r[:3] for r in rows]
    if previous:
        sums=[tuple(map(int,l.split()[1:4]+l.split()[-1:])) for l in (G/(previous+'.log')).read_text().splitlines() if l.startswith('row ')]
        assert sums==done
        assert sorted(hits)==sorted(json.loads((R/(previous+'.json')).read_text())['hits'])
    counts=[0]*len(targets)
    for h in hits: counts[h[1]]+=1
    print(name,len(done),count,secs,counts[:10],flush=True)
    stats=dict(seconds=secs,inputs=count,rows=len(rows),verified_previous=previous,
               bytes=out.stat().st_size,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
               raw_values=len(raw),matches=len(hits),counts=counts,hits=sorted(hits))
    (R/(name+'.json')).write_text(json.dumps(stats,separators=(',',':'))+'\n')
    return stats

def main():
    for name,n in [('primary',1000),('broad',10)]:
        rows=[]
        for line in (G/(name+'.log')).read_text().splitlines():
            if line.startswith('row '):
                tag,x,y,lo,hi,total=map(int,line.split()[1:])
                assert lo==0 and hi<=2**24
                rows.append((tag,x,y,hi,0,1))
        check('verify_'+name,rows,TARGETS[:n],previous=name)
    pilot=check('trial',[(1,19,-33,2**22,10,16)],TARGETS[:10])
    indices=list(range(len(B))) if os.getenv('W674_REPLAY') or pilot['seconds']*64*len(B)<2400 else [0,1,2,9]
    print('extending',indices,flush=True)
    rows=[(i,*B[i],2**24,1,255) for i in indices]
    check('extension',rows,TARGETS[:10])

if __name__=='__main__': main()
