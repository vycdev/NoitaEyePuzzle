"""One mistaken glyph. Delete every original repaired edge incident to it.
Recompute transitive closure. Test each candidate by a necessary comparison
first, then certify existence against the entire remaining slot graph.
"""
from errors import *

@lru_cache(None)
def options(frame):
    groups,labels,ranges=axes(frame)
    E=d.edges(frame)
    points={}
    for i,k in labels.items():
        if k not in groups:continue
        axis=groups.index(k)
        edges=[e for e in E if i not in e]
        labs=d.j.components(edges)
        lost=[]
        for p,a,q,b,n,u in ranges[1]:
            j=axis-u
            x=p*d.N+a+j
            y=q*d.N+b+j
            lost.append(0<=j<n and labs.get(x,x)!=labs.get(y,y))
        if any(lost):
            raw=w.NAMES[i//d.N]+'@'+str(i%d.N+frame)
            points.setdefault(axis,[]).append((raw,i,tuple(lost)))
    return points

def collect(wire,decks,cell,b,rule,found):
    n=kernel().get_singles(None)
    if not n:return 0,0
    buf=(C.c_uint64*n)()
    assert kernel().get_singles(buf)==n
    stop,frame,inv=cell
    choices=options(frame)
    ranges=axes(frame)[2][1]
    g=c.body(wire,frame)
    Q=c.masks(stop,inv,len(b))
    invQ=c.masks(stop,1-inv,len(b))
    E=d.edges(frame)
    count=0
    tested=0
    for pos in range(0,n,4):
        code,mult,lo,hi=buf[pos:pos+4]
        count+=mult
        opts=[(u,*option) for u in range(lo,hi+1) for option in choices[u] if option[0] not in found]
        if not opts:continue
        tr,_=calendar(decode(code,rule[-1]),b)
        # Necessary test. Only maps where the deleted coordinate disconnects
        # the two sides can escape a mismatched column pair.
        for j,(p,a,q,bb,m,axis) in enumerate(ranges):
            if all(opt[3][j] for opt in opts):continue
            v=set()
            x=set()
            y=set()
            for k in range(m):
                l=invQ[tr[a+k]][g[p][a+k]]
                r=invQ[tr[bb+k]][g[q][bb+k]]
                v.add((l,r));x.add(l);y.add(r)
            if len(x)!=len(v) or len(y)!=len(v):
                opts=[opt for opt in opts if opt[3][j]]
                if not opts:break
        if not opts:continue
        z=[[invQ[s][x] for x,s in zip(row,tr)] for row in g]
        assert not c.failures(z,d.bar(wire,decks[stop],frame))
        assert not any([Q[s][x] for x,s in zip(z[p],tr)]!=row for p,row in enumerate(g))
        for u,raw,i,_ in opts:
            edges=[e for e in E if i not in e]
            tested+=1
            if d.check_slots(z,edges,2):
                found[raw]=dict(axis=u,cell=cell,rule=name(rule))
    return count,tested

def check(wire,decks,cell,prior,found,skip=False):
    tic=time.process_time()
    stop,frame,inv=cell
    h=max(map(len,wire))-frame
    data=materials(wire,decks,cell)[1]
    ranges=axes(frame)[2][1]
    totals=Counter()
    for x,rule in zip(prior['rules'],RULES):
        b=bins2(stop,h,rule)
        upper=x['minimum']
        y,samples=score(data,b,rule[-1],ranges,1,upper)
        for k in ('legal','classes','minimum','count','one'):assert y[k]==x[k],k
        assert y['hist'][:upper+1]==x['hist'][:upper+1]
        assert upper>=1
        if upper==1 and not skip:
            n,tests=collect(wire,decks,cell,b,rule,found)
            assert n==x['count']
            totals.update(positive=n,slot_tests=tests)
        totals.update(nodes=y['nodes'])
    return dict(cell=cell,minimum=prior['minimum'],**totals,cpu=time.process_time()-tic)

def run_checks(eyes,begin,upto):
    t=time.process_time()
    start=time.monotonic()
    arm='eyes' if eyes else 'controls'
    out='reverse_errors_'+arm
    rows=preflight()
    saved=read(out) if begin else dict(packets=[],cpu=0,wall=0)
    assert len(saved['packets'])==begin
    packets=saved['packets']
    tags=[('eyes',rows,w.DECKS)] if eyes else list(controls(rows))
    for pi in range(begin,upto):
        packet=read('errors_'+arm)['packets'][pi]
        tag,wire,decks=tags[pi]
        assert packet['tag']==tag
        cases=[]
        found={}
        for x in packet['cases']:
            if 'rules' not in x:
                cases.append(x)
                continue
            cell=tuple(x['cell'])
            y=check(wire,decks,cell,x,found)
            cases.append(y)
            print(tag,cell,round(y['cpu'],2),len(found),round(saved['cpu']+time.process_time()-t,2),flush=True)
            assert saved['cpu']+time.process_time()-t<(950 if eyes else 460)
        packets.append(dict(tag=tag,cases=cases,coordinates=found))
        save(out,dict(packets=packets,cpu=saved['cpu']+time.process_time()-t,wall=saved['wall']+time.monotonic()-start))

if __name__=='__main__':run_checks(sys.argv[1]=='eyes',int(sys.argv[2]),int(sys.argv[3]))
