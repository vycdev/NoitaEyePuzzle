from trial import src,rng,OUT
from audit import wire
from states import packet
import json,time,subprocess
def plant(m,i):
    g=rng('local'+str(m),i)
    labels=g.sample(range(83),83)
    Y=[]
    for n in src.lens:
        row=[]
        counts=[0]*20
        v=g.randrange(4)
        for _ in range(n):
            x=g.randrange(23)
            if x>=20:
                row.append(labels[x+60])
                if x<20+m and m<4:counts=[0]*20
                continue
            row.append(labels[4*x+(v if m==4 else counts[x])])
            v=(v+1+x)%4
            counts[x]=(counts[x]+1)%4
        Y.append(row)
    return packet(m,Y,labels[80:])
def matching(Y):
    graph={r:[3*x+k for x in range(83) if x!=r and all(r not in y or x in y[:y.index(r)] for y in Y)
              for k in range(3)] for r in range(83)}
    # Alternating paths to unused right slots.
    match={}
    def augment(r,visited):
        for v in graph[r]:
            if v in visited:continue
            visited.add(v)
            if v not in match or augment(match[v],visited):
                match[v]=r
                return True
        return False
    for r in graph:augment(r,set())
    assert len(set(match.values()))==len(match) and all(v in graph[r] for v,r in match.items())
    # Directly verify a vertex cover of the same size, an independent upper bound.
    left=set(graph)-set(match.values())
    while True:
        right={v for r in left for v in graph[r]}
        more={match[v] for v in right}
        if more<=left:break
        left.update(more)
    cover=set(graph)-left
    assert len(cover)+len(right)==len(match)
    assert all(r in cover or v in right for r in graph for v in graph[r])
    return dict(forced=sum(not g for g in graph.values()),size=len(match),cover=[len(cover),len(right)])
def run(text):
    return subprocess.check_output(['generated/work_W607/local'],input=text,text=True).splitlines()
if __name__=='__main__':
    tic=time.perf_counter()
    assert run(''.join(plant(m,i) for i in range(1,25) for m in range(5)))==['ok']*120
    Y=wire()[1]
    result=matching(Y)
    print(result,flush=True)
    lines=run(packet(-1,Y,[]))
    result['X']=[list(map(int,l.split())) for l in lines[:9]]
    result['leader']=[{i:v for i,v in enumerate(map(int,l.split())) if v} for l in lines[9:]]
    assert result['leader'][0]=={result['forced']:1}
    print(result,time.perf_counter()-tic)
    (OUT/'local.json').write_text(json.dumps(result))
