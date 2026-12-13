from packing import *
import subprocess
def relax(g):
    labels=sorted(g)
    sets=maximal(g)+[[v] for v in labels]
    n=len(labels)
    inp=f'{n} {len(sets)}\n'+''.join(str(len(s))+' '+' '.join(str(labels.index(v)) for v in s)+'\n' for s in sets)
    first,*more=subprocess.check_output([TMP/'lp'],input=inp.encode()).splitlines()
    w=dict(zip(labels,map(float,first.split())))
    primal=[(sets[int(i)],float(y)) for line in more for i,y in [line.split()]]
    for scale in range(1,201):
        a={v:round(scale*z) for v,z in w.items()}
        if all(sum(a[v] for v in s)<=scale for s in sets) and sum(a.values())/scale>sum(w.values())-.01:break
    return primal,a,scale

def branch(g,k):
    primal,w,s=relax(g)
    if sum(w.values())>s*k:
        assert all(sum(w[v] for v in row)<=s for row in maximal(g))
        return None,[s,w]

    if len(primal)<=k:
        seen=set()
        groups=[]
        for c,y in primal:
            groups.append(sorted(set(c)-seen))
            seen.update(c)
        assert seen==set(g)
        return groups,None

    raise ValueError("LP gap remains")

if __name__=='__main__':
    xs=[s[1:] for s in inputs()]
    for m in [388,390,385]:
        x=[xs[i] for i in bits(m)]
        g,_=events(x)
        groups,proof=branch(g,{388:26,390:27,385:25}[m])
        print(m,bool(groups),flush=True)
        if groups:verify(x,[],groups)
        (TMP/f'branch{m}.json').write_text(json.dumps([groups,proof]))
