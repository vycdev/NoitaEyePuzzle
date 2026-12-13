from threshold import *
def gen(P,i):
    r=rng('four',i); hand=set(r.sample(range(83),41))
    while True:
        Q=[]
        for p in P:
            q=p[:1]
            while len(q)<len(p):
                v=r.randrange(83)
                if v!=q[-1] and (len(q)<4 or len({w in hand for w in [*q[-4:],v]})==2):
                    q.append(v)
            Q.append(q)
        if len(set(sum(Q,[])))==83:break
    check([[p] for p in Q],''.join(str(int(v in hand)) for v in range(83)),42,5)
    return Q

def flex(s,P,S):
    parts=pieces(P,S,'body')
    E=sum(clauses(parts,5),[])
    b,_=s(E,42);check(parts,b,42,5)
    todo=set(itertools.combinations(range(83),2)); log=[]
    while todo:
        a,d=min(todo); same=b[a]==b[d]
        extra=[(a,d)] if same else [(a,83),(d,83),(83,84)]
        z,c=s(E+extra,42+(not same),83+2*(not same),200000)
        if z in '-?':
            if z=='-': assert verify(E+extra,42+(not same),83+2*(not same))[0]=='-'
            todo.remove((a,d)); log.append([a,d,c,z])
            continue
        z=z[:83];check(parts,z,42,5)
        new={(i,j) for i,j in todo if (z[i]==z[j])==(b[i]==b[j])}
        assert (a,d) not in new
        log.append([a,d,c,len(todo)-len(new)])
        todo=new
    return log

def main():
    t=time.monotonic();P,S=read();s=Solver()
    out={'pairs':flex(s,P,S)}
    print('pairs',len(out['pairs']),Counter(str(x[-1]) for x in out['pairs'] if isinstance(x[-1],str)),flush=True)
    for arm,m in [('N',99),('four',24)]:
        out[arm]=[]
        for i in range(m):
            Q=gen(P,i) if arm=='four' else control(P,arm,i)
            row=[]
            for f,k,cap in [('inner',4,83)]+[(g,5,42) for g in (*frames,'inner')]:
                parts=split(Q,S,f)
                b,c=s(sum(clauses(parts,k),[]),cap,lim=200000)
                if b not in '-?':check(parts,b,cap,k)
                if arm=='four' and k==5:assert b not in '-?'
                row.append([b if b in '-?' else '+',c])
            out[arm].append(row)
        print(arm,[Counter(x[0] for x in col) for col in zip(*out[arm])],flush=True)
    out['seconds']=time.monotonic()-t
    (D/'flex.json').write_text(json.dumps(out)+'\n')
if __name__=='__main__':main()
