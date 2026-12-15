"""Recheck practice incompatibility sets without the peer program or masks."""
import json
import time
import sys
from itertools import combinations
from inputs import OUT, save, W
from controls import practice
from peers import screens

def certificates():
    def read(name):
        return json.loads((OUT/(name+'.json')).read_text())
    known={}
    for c in read('separate')['cells']:
        known[c['i']]=dict(c['certs'])
    for name in ('extra','common'):
        add=read(name)
        for c in add['cells']:
            if c['sites']:
                assert c['j'] not in known[add['i']]
                known[add['i']][c['j']]=c['sites']
    return known

def build(rows,w,stop):
    # Rebuild visits by adding partial sums of the registered word.
    h=[sum(w[:i+1]) for i in range(len(w))]
    events=[set() for _ in range(82)]
    for row in rows:
        acc=0
        for t,y in enumerate(row):
            acc+=y
            cycles,j=divmod(t,len(w))
            e=(acc+h[j]+cycles*h[-1])%82
            state=stop*pow(16807,t+1,W.P)%W.P
            events[e].add((y,state))
    return [sorted(a) for a in events]

count=getattr(int,'bit_count',lambda x:bin(x).count('1'))
full=(1<<82)-1
arcs=[[sum(1<<((e-j)%82) for j in range(1,d+1)) for d in range(82)] for e in range(82)]

def check(events,samp,m,points,book=None):
    # At every cut, count the places actually left rather than computing
    # a list of possible letter sizes. A forced peer consumes one place.
    obs=[]
    for e,ev in enumerate(events):
        cuts=[]
        for y,s in ev:
            q=m*s//W.P if samp=='F' else (2*(m-1)*s+W.P)//(2*W.P)
            cuts.append((arcs[e][y],q))
        cuts.append((arcs[e][-1],m-1))
        obs.append(cuts)
    def fits(e,other,forced=0):
        prior=0
        slots=0
        for arc,demand in obs[e]:
            goal=demand-int(bool(forced&arc))
            room=count(other&arc)
            if goal<prior or goal-prior>room-slots:return False
            prior,slots=goal,room
        return True
    pairs=list(combinations(points,2))
    peers=[full^(1<<e) for e in range(82)]
    while True:
        alive=sum(1<<i for i in range(82) if fits(i,peers[i]))
        peers=[v&alive if alive>>e&1 else 0 for e,v in enumerate(peers)]
        if book is not None:
            for e in range(82):
                if book.count(book[e])==m:
                    assert all(peers[e]>>j&1 for j in range(82) if j!=e and book[j]==book[e])
        pairs=[(e,j) for e,j in pairs if peers[e]>>j&1]
        if book is None and not pairs:return
        changed=False
        for i,v in enumerate(peers):
            lower=v&((1<<i)-1)
            while lower:
                flag=lower&-lower
                lower^=flag
                j=flag.bit_length()-1
                other=peers[i]&peers[j]
                if count(other)>=m-2 and fits(i,other,flag) and fits(j,other,1<<i):continue
                peers[i]^=flag
                peers[j]^=1<<i
                changed=True
        if not changed:
            assert not pairs,(m,pairs)
            return

def main():
    start=time.process_time()
    known=certificates()
    lines=practice(return_inputs=True)
    inputs=[lines[i].split() for i in known]
    words,t=screens(inputs,1)
    summary=[]
    for (i,certs),v,ws in zip(known.items(),inputs,words):
        G,stop,samp=int(v[6]),int(v[1]),v[2]
        data=iter(map(int,v[8:]))
        rows=[[next(data) for _ in range(next(data))] for j in range(9)]
        true=tuple(map(int,v[-82-int(v[4]):-82]))
        plant=build(rows,true,stop)
        for m in set(v[-82:].count(a) for a in v[-82:]):
            if m>1:check(plant,samp,m,[],v[-82:])
        for j,points in certs.items():
            assert len(set(points))==G+1 and min(points)>=0 and max(points)<82 and ws[j]!=true
            ev=build(rows,ws[j],stop)
            for m in range(2,84-G):
                check(ev,samp,m,points)
            assert time.process_time()-start+t<150
        summary.append([i,len(certs),len(certs)*G*(G+1)//2,82-G])
        print(summary[-1],time.process_time()-start,flush=True)
    assert sum(x[1] for x in summary)==141
    save('certificates',dict(rows=summary,python=time.process_time()-start,native=t))

def indices():
    """Only for linking the proof sets to the preceding peer screen."""
    from peers import masks, lower
    start=time.process_time()
    result=certificates()
    lines=[s.split() for s in practice(return_inputs=True)]
    words,t=screens(lines,1)
    cases=[]
    for v,ws in zip(lines,words):
        data=iter(map(int,v[8:]))
        rows=[[next(data) for _ in range(next(data))] for j in range(9)]
        cases.append((82,int(v[6]),v[2],int(v[1]),rows,ws))
    output,u=masks(cases,1)
    for i,(v,ws,values) in enumerate(zip(lines,words,output)):
        expected={j for j,a in enumerate(values) if lower(a)<=int(v[6])}
        true=ws.index(tuple(map(int,v[-82-int(v[4]):-82])))
        assert true not in result.get(i,{})
        assert expected==set(result.get(i,{}))|{true}
    print('exact coverage of all alternative indices',t,u,time.process_time()-start)


if __name__=='__main__':
    if sys.argv[1:]==['indices']:indices()
    else:main()
