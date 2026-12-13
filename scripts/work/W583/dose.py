from screen import *

def prefix(v,moves):
    q=v
    for a,b,t,u,w in moves:
        q=step(q,t,u,w)
        assert clean(q) and q[t:t+2]==[b,a]
    return q

def subwin(cells,drop):
    keep=[j for j in range(4) if j!=drop]
    scores=[sum(cells[4*i+k][0]-cells[4*i+k][1] for i,k in zip(keep,t)) for t in permutations(keep)]
    return int(scores[0]>max(scores[1:]))

def main():
    t=perf_counter()
    p=load()
    rows=[]
    goals=[1,12,12,1]
    doses=[0,1,2,4,8,12]
    for i in range(256):
        base=shuffle(p,rng('dosebase',i))
        base[::2]=p[::2]
        r=rng('doseedit',i)
        moves=[plant(base,j,r,g)[1] for j,g in zip(range(0,8,2),goals)]
        ref=[details(shuffle(p,rng(f'doseref-{i}',k)))[1][0] for k in range(199)]
        row=[]
        for d in doses:
            q=base.copy()
            for j,m in enumerate(moves):
                q[2*j+1]=prefix(base[2*j+1],m['moves'][:d])
            verify(p,q)
            c,s=details(q)
            tail=1+sum(x>=s[0] for x in ref)
            sig=s[0]>0 and tail<=10
            win=s[0]>max(s[1:])
            row.append([int(sig),int(win),int(sig and win),subwin(c,0),subwin(c,3),s[0],tail])
        rows.append(dict(dose=row,achieved=[m['placed'] for m in moves],attempts=[m['attempts'] for m in moves]))
        if i%64==63:print(i+1,perf_counter()-t,flush=True)
    stats=[[sum(y) for y in list(zip(*x))[:5]] for x in zip(*(z['dose'] for z in rows))]
    seconds=perf_counter()-t
    print(stats,sum(z['achieved']!=goals for z in rows),seconds)
    (out/'dose.json').write_text(json.dumps(dict(doses=doses,stats=stats,rows=rows,seconds=seconds))+'\n')

if __name__=='__main__':main()
