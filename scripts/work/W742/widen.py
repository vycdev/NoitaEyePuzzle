"""Every start, including punctuation-equivalent spaces and stripped text."""
from collections import defaultdict, Counter
import random
from common import *
from assign import Limit, solve
from free import reach, reverse_check


@functools.lru_cache(None)
def all_data(lang):
    data,_,_=source(lang)
    stripped=data.replace(bytes([len(W.ALPHA[lang])-1]),b'')
    return data,stripped


@functools.lru_cache(None)
def offsets(n,t):
    return array.array('i',range(n-t+1))


def posted(p,src,idx,swap=False):
    """Produce all compatible pairs, replaying with a transposed right-to-left join."""
    u=1 if swap else 0
    left,right=idx[u],idx[1-u]
    seen=defaultdict(int); agree=defaultdict(int)
    for j,key in enumerate(right):
        mode,i=key
        s=src[mode]
        packet=p[1-u]
        prev=0
        for t in range(len(packet.y)):
            x=s[i+t]
            b=(packet.y[t]+packet.k[t]+prev)%packet.n
            seen[b]|=1<<j;agree[b,x]|=1<<j
            prev=x
    masks={(b,x):z^agree[b,x] for b,z in seen.items() for x in range(p[0].A)}
    start=(1<<len(right))-1
    for key in left:
        mode,i=key
        seq=src[mode][i:i+len(p[u].y)]
        m=start
        for x,a,b,q in p[u].events(seq):
            m&=~masks.get((b,x),0)
            if not m:break
        while m:
            other=right[(m&-m).bit_length()-1]
            yield (other,key) if u else (key,other)
            m&=m-1


def direct(p,src,idx):
    # Independent pairing via union of all forbidden names at each site.
    hits={}
    for i,(mode,j) in enumerate(idx[0]):
        s=src[mode][j:j+len(p[0].k)]
        for x,a,b,q in p[0].events(s):
            name=hits.setdefault(b,{})
            name[x]=name.get(x,0)|(1<<i)
    forbidden={(b,x):sum(v for y,v in names.items() if y!=x) for b,names in hits.items()
               for x in range(p[0].A)}
    start=(1<<len(idx[0]))-1
    for key in idx[1]:
        mode,j=key
        s=src[mode][j:j+len(p[1].k)]
        bad=0
        for x,a,b,q in p[1].events(s):
            bad|=forbidden.get((b,x),0)
            if bad==start:break
        m=start^bad
        while m:
            yield idx[0][(m&-m).bit_length()-1],key
            m&=m-1


def base(st,ps,gs,src,sets,lim):
    idx=[];local=[]
    for p,t in zip(ps,(24,20)):
        keep=[]
        for mode,txt in enumerate(src):
            starts=sets[len(idx)][mode]
            local_p=p.head(t)._replace(A=p.A-mode)
            code,bad,_=screen(local_p,txt,starts,remaining=lim.deadline-time.process_time())
            assert (code,bad)==screen(local_p,txt,starts,True,remaining=lim.deadline-time.process_time())[:2]
            local.append([code.count(i) for i in range(4)])
            keep.extend((mode,starts[i]) for i,c in enumerate(code) if c==3)
        idx.append(keep)
    p=[v.head(t) for v,t in zip(ps,(24,20))]
    joins=[]
    for pair in posted(p,src,idx):
        lim.visit(True)
        joins.append(pair)
    assert sorted(joins)==sorted(direct(p,src,idx))
    tab=[[0]*5 for _ in range(4)]
    for md in range(4):
        pairs=[(i,j) for (a,i),(b,j) in joins if a*2+b==md]
        if not pairs:continue
        L,R=src[md//2],src[md%2]
        both=p[0].pair(p[1])._replace(A=p[0].A-int(md==3))
        data=b''.join(L[i:i+24]+R[j:j+20] for i,j in pairs)
        ij=array.array('i',range(0,len(data),44))
        codes=screen(both,data,ij,remaining=lim.deadline-time.process_time())[0]
        assert codes==screen(both,data,ij,True,remaining=lim.deadline-time.process_time())[0]
        assert 0 not in codes
        for z,(i,j) in zip(codes,pairs):
            if z==3:
                seq=L[i:i+24]+R[j:j+20]
                if not getattr(lim,'dry',False):
                    z,wit=solve(both,seq,lim)
                else:
                    lim.pending.append([md,i,j])
                if z==4:
                    st.alpha=W.ALPHA[st.lang][:both.A]
                    forward(st,wit,seq[:24],gs[0][:24])
                    forward(st,wit,seq[24:],gs[1][:20])
                    st.alpha=W.ALPHA[st.lang]
            tab[md][z]+=1
    return dict(cell=label(st),local=local,cartesian=len(idx[0])*len(idx[1]),outcomes=tab,nodes=lim.nodes)


def free40(st,ps,gs,src,sets,lim):
    groups=[];best=[];lens=[]
    for p,ss in zip(ps,sets):
        group=[]
        for mode,txt in enumerate(src):
            # Include even starts near the end. Use every eligible start
            # at 40 for the maximum if it reaches at least 40.
            padded=txt+b'\0'*24
            q=p._replace(A=1)
            raw=reach(q,padded,ss[mode])
            assert raw==reach(q,padded,ss[mode],1)
            vals=[(i,min(raw[j],len(txt)-i)) for j,i in enumerate(ss[mode]) if raw[j]>=40]
            best.append(max((v for i,v in vals),default=0))
            group.extend((mode,i) for i,v in vals)
            lens.append(dict(vals))
        groups.append(group)
    p=[q.head(40) for q in ps]
    pairs=[]
    for ij in posted(p,src,groups):
        lim.visit(True);pairs.append(ij)
    assert sorted(pairs)==sorted(direct(p,src,groups))
    ready=[0,0]
    for (a,i),(b,j) in pairs:
        for index,t in enumerate([40,64]):
            if lens[a][i]<t or lens[2+b][j]<t:continue
            pp=ps[0].head(t).pair(ps[1].head(t))
            seq=src[a][i:i+t]+src[b][j:j+t]
            book={}
            for x,_,k,_ in pp.events(seq):
                if book.setdefault(k,x)!=x:break
            else:
                if len(book)-len(set(book.values()))<=82-pp.A+int(a==b==1):
                    alt=[v._replace(A=pp.A-int(a==b==1)) for v in ps]
                    reverse_check(alt,seq,(0,t),(t,t),st,gs)
                    ready[index]+=1
    return dict(local=[len(v) for v in lens],best_at_least40=best,pairs=len(pairs),feasible=ready)


def main():
    before=time.process_time();rng=random.Random(742)
    rows=[];controls=0
    for st in settings():
        src=all_data(st.lang)
        st.book=''.join(rng.sample(st.book,len(st.book)))
        a,b=rng.choice((0,1)),rng.choice((0,1))
        if a==b:b=1-a
        loc=[rng.randrange(len(src[md])-64) for md in (a,b)]
        ss=[[array.array('i',[i]) if md==j else array.array('i') for j in (0,1)]
             for i,md in zip(loc,(a,b))]
        gs=[W.encode(st,''.join(st.alpha[x] for x in src[md][i:i+64])) for md,i in zip((a,b),loc)]
        ps=[packet(st,g) for g in gs]
        assert base(st,ps,gs,src,ss,Limit())['outcomes'][2*a+b][-1]==1
        assert free40(st,ps,gs,src,ss,Limit())['feasible']==[1,1]
        controls+=1
    checkpoint=time.process_time()
    wires,_=inputs()
    for st in settings():
        lim=Limit(before+1500)
        lim.dry=True;lim.pending=[]
        gs=[w[st.start:st.start+64] for w in wires]
        ps=[packet(st,g) for g in gs]
        assert ps==[packet(st,g,True) for g in gs]
        src=all_data(st.lang)
        sets=[[offsets(len(txt),t) for txt in src] for t in (24,20)]
        row=base(st,ps,gs,src,sets,lim)
        if st.sel=='key':
            sets=[[offsets(len(txt),40) for txt in src]]*2
            row['free']=free40(st,ps,gs,src,sets,lim)
        row['remaining']=lim.pending
        rows.append(row)
        save('widen.json',dict(cpu=time.process_time()-before,controls_cpu=checkpoint-before,controls=controls,
             lengths=[list(map(len,all_data(i))) for i in (0,1)],cells=rows))
        if lim.pending:print(label(st),len(lim.pending),flush=True)
        if len(rows)%16==0:print(len(rows),round(time.process_time()-before,3),flush=True)
    save('widen.json',dict(cpu=time.process_time()-before,controls_cpu=checkpoint-before,controls=controls,
         lengths=[list(map(len,all_data(i))) for i in (0,1)],cells=rows))
    print([sum(d) for d in zip(*(v for r in rows for v in r['outcomes']))])


if __name__=='__main__':main()
