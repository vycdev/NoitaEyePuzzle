"""Specificity of the one full gap witness at its selected coordinates."""
from source import *
from replay import read,csv_rows
from itertools import product

def run():
    t0=time.perf_counter()
    arms,lines,d,nxt=roster()
    x=physical()[0]
    assert list(map(list,x))==csv_rows()
    h=json.loads((OUT/'context.json').read_text())
    assert h['exact']['full']==[[1464,2680,8,1,7,1,39,35]]
    anchor=''.join(lines[1464][0])
    assert anchor==''.join(lines[2680][0]) and len(anchor)==17
    stem=x[8][1:18]
    assert stem==x[7][1:18]
    u=x[8][39:58];v=x[7][35:53]
    assert not (set(u+v)&set(stem))
    assert set(u)&set(v)=={57}
    assert len(set(u))==19 and len(set(v))==17
    a=[(i,''.join(w)) for i,(r,w) in d.items() if r==4 and len(''.join(w))==19]
    b=[(i,''.join(w)) for i,(r,w) in d.items() if r!=4 and len(''.join(w))==18]
    aa=[(i,''.join(w)) for r,section in enumerate(read(True),1) for i,w in section if r==4 and len(''.join(w))==19]
    bb=[(i,''.join(w)) for r,section in enumerate(read(True),1) for i,w in section if r!=4 and len(''.join(w))==18]
    assert a==aa and b==bb
    both=stem+stem+u+v
    conflicts=[(i,j) for i,z in enumerate(both) for j in range(i) if z==both[j]]
    ok=[]
    for (i,s),(j,t) in product(a,b):
        w=anchor+anchor+s+t
        if all(w[l]==w[r] for l,r in conflicts):ok.append((i,j,s,t))
    assert (1465,2681,''.join(lines[1464][1]),''.join(lines[2680][1])) in ok
    inverse=defaultdict(list)
    for j,t in b:
        if len(set(zip(v,t)))==len(set(v)):inverse[t[v.index(57)]].append((j,t))
    found=[(i,j,s,t) for i,s in a for j,t in inverse[s[u.index(57)]]]
    assert found==ok
    placed={(i,j) for i,j,s,t in ok}
    same=[(i,j) for i,j in arms['exact'] if ''.join(lines[i][0])==anchor]
    equal=[(i,j) for i,j in same if len(''.join(lines[i][1]))==19 and len(''.join(lines[j][1]))==18]
    actual=[(i,j) for i,j in equal if (nxt[i],nxt[j]) in placed]
    report=dict(counts=[len(a),len(b),sum(map(len,inverse.values())),len(ok)],distinct=[len(set(s for i,s in a)),len(set(s for j,s in b)),len({(s,t) for i,j,s,t in ok})],
         anchorPairs=same,sameLengths=equal,retained=actual,firstRivals=[(i,j) for i,j,s,t in ok if i!=1465 and j!=2681][:5],
         conflicts=conflicts,shared=[u.index(57),v.index(57)],seconds=time.perf_counter()-t0)
    print(report)
    save('rivals',report)
if __name__=='__main__':run()
