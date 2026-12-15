"""Small exact comparisons, supplied full packets, and return after edits."""
import itertools, subprocess, statistics, time
from collections import Counter
from inputs import (W,C,L,CTRL,GEN,STOPS,LENS,CELLS,word,source,save,line,
                    decks,encode,events,random,ranks)

def run_pair(lines,prog="scan",options=()):
    out=[]
    times=[]
    for route in [0,1]:
        raw=subprocess.check_output([GEN/prog,str(route),'600',*options],input=''.join(lines),text=True)
        times.append(sum(float(s[4:]) for s in raw.splitlines() if s.startswith('cpu ')))
        out.append([list(map(int,s.split())) for s in raw.splitlines() if s[0].isdigit()])
    return out,times

def tiny(tag=""):
    rng=random.Random('813/tiny'+tag)
    lines=[];expected=[]
    cnt=Counter()
    for n in range(3,7):
        parts=list(CTRL.set_partitions(n))
        # Precompute true counts by literal forward arc walks for each
        # partition. A bit indexes a complete partition, not a phase.
        good=Counter()
        groups=Counter()
        for index,part in enumerate(parts):
            flag=1<<index
            groups[len(set(part))]|=flag
            for b in range(n):
                pool={i for i in range(n) if part[i]==part[b]}
                for y in range(n):
                    q=CTRL.arc_count(pool,(b-y)%n,b,n)
                    good[b,y,len(pool),q]|=flag
        for samp in ('X' if tag else 'RF'):
            for trial in range(6):
                stop=rng.choice(STOPS)
                lengths=[1,3,6,9,10,14]
                ys=[[rng.randrange(n) for _ in range(lengths[trial])] for _ in range(1+trial%3)]
                lines.append(line(n,stop,samp,ys,(1,3),n-1,2))
                ok=Counter()
                s=stop
                for t in range(lengths[trial]):
                    s=C.nxt(s)
                    for b,y in itertools.product(range(n),repeat=2):
                        for m in range(1,n+1):
                            if samp!='F':ok[b,y,t]|=good[b,y,m,C.rnd(s,m)]
                            if samp!='R':ok[b,y,t]|=good[b,y,m,(m*s)//W.P]
                for length in (1,2,3):
                    ans=[]
                    for w in itertools.product(range(n),repeat=length):
                        bits=(1<<len(parts))-1
                        for row in ys:
                            b=0
                            for t,y in enumerate(row):
                                b=(b+w[t%length]+y)%n
                                bits &= ok[b,y,t]
                        assert bits&groups[n]
                        value=sum(1<<g for g in groups if g<n and bits&groups[g])
                        ans.append(value)
                        cnt['words']+=1
                        cnt['partition_word_pairs']+=len(parts)
                        cnt['nontrivial_partitions']+=bin(bits).count('1')-1
                        cnt['words_with_book' if value else 'words_excluded']+=1
                    expected.append(ans)
    out,times=run_pair(lines,"ordered" if tag in ("ordered","wide") else "scan")
    for r,rows in enumerate(out):
        assert len(rows)==2*len(expected)
        for i,ans in enumerate(expected):
            assert rows[2*i+1]==ans,(i,rows[2*i+1],ans)
            if tag in ("ordered","wide"):
                assert rows[2*i][2:]==out[1-r][2*i][2:]
            else:assert rows[2*i][10]==out[1-r][2*i][10]
        idx=2 if tag in ('ordered','wide') else 8
        cnt['cover_checks_'+str(r)]=sum(x[idx] for x in rows[::2])
        cnt['cover_fail_'+str(r)]=sum(x[idx]-x[idx+1] for x in rows[::2])
    return dict(cnt,packets=len(lines),cpu=times)

def practice(tag='',lens=range(1,7),return_inputs=False):
    rng=random.Random('813/practice'+tag)
    lines=[];rows=[]
    for z in range(48):
        lang=z%2
        rep=z//24
        d,f,samp=CELLS[(z//2)%12]
        length=lens[(z//2+3*rep)%len(lens)]
        if tag:samp='X'
        B=decks()[d]
        stop=STOPS[d]
        w=word(rng,82,length)
        alphabet=W.ALPHA[lang]
        book=CTRL.random_book(rng,lang,'freq' if rep==0 else 'unequal')
        text=source(lang)
        texts=[]
        for i,n in enumerate(LENS):
            start=rng.randrange(len(text)-(n-f)+1)
            part=text[start:start+n-f]
            if i in (1,2,7,8):
                k=(24 if i<3 else 20)-(f-1)
                part=texts[0 if i<3 else 6][:k]+part[k:]
            texts.append(part)
        glyphs=[encode(x,B,f,stop,samp,book,w) for x in texts]
        ws=[[W.C0[i],66,5][:f]+g for i,g in enumerate(glyphs)]
        ys=ranks(ws,B,f,0)
        ev=L.cell_events(B,w,'draw',stop,B[0] if f==1 else 5,glyphs)
        assert [(a,b,s) for r in ev for a,b,s in r]==[
            ((b-y)%82,b,s) for t,y,b,s in events(ys,w,stop)]
        stats=Counter()
        for x,r in zip(texts,ev):
            assert ''.join(book[b] for a,b,s in r)==x
            for a,b,s in r:
                stats['wrap']+=a>b
                stats['empty']+=a==b
                stats['single']+=book.count(book[b])==1
        if samp=='R':
            st=W.Setting('D' if d else 'D9',stop,f,lang,'group','NOITA','book','draw')
            st.k,st.book=w,book
            for x,g in zip(texts,glyphs):
                assert W.encode(st,x)==g==CTRL.encode_fault(st,x)[0]
            for e,cons in L.by_entry(ev,82).items():
                m=book.count(book[e])
                assert L.single_chain(e,cons,'draw',82,m)
                assert not C.single_infeasible(e,[(a,('d',s)) for a,s in cons],m)
        lines.append(line(82,stop,samp,ys,(length,length),len(alphabet),1,
                          w+[alphabet.index(c) for c in book]))
        rows.append(dict(id=z,lang=W.LANGS[lang],cell=[d,f,samp],L=length,S=sum(w)%82,**stats))
    if return_inputs:return lines
    answers,times=run_pair(lines)
    assert answers[0]==answers[1] and len(rows)==len(answers[0])
    for r,v in zip(rows,answers[0]):
        r.update(zip(['ceil','forced','incompatible','total','digest'],v))
    assert all(r['wrap'] for r in rows) and (min(lens)>6 or any(r['incompatible'] for r in rows))
    if tag in ('ordered','wide'):
        checks,extra=run_pair(lines,'ordered')
        for r,a,b in zip(rows,*checks):
            assert a[2:]==b[2:] and a[2]==1
            r['non_last']=[a[1],b[1]]
        return dict(rows=rows,cpu=times,ordered_cpu=extra)
    return dict(rows=rows,cpu=times)

def forks():
    out=[]
    for lang in range(2):
        text=source(lang)
        alphabet=W.ALPHA[lang]
        for k in range(1,5):
            rng=random.Random('813/forks/%s/%s'%(lang,k))
            dist=Counter()
            for i in range(2000):
                d,f,samp=CELLS[i%12]
                B,stop=decks()[d],STOPS[d]
                w=word(rng,82,1+i//12%6)
                book=CTRL.random_book(rng,lang,'freq' if i//72%2==0 else 'unequal')
                start=rng.randrange(len(text)-63)
                x=text[start:start+64]
                y=x[:20]+''.join(rng.choice(alphabet.replace(a,'')) for a in x[20:20+k])+x[20+k:]
                g,h=(encode(z,B,f,stop,samp,book,w) for z in (x,y))
                assert g[:20]==h[:20] and g[20]!=h[20]
                q=next((j for j in range(1,41) if g[20+j:24+j]==h[20+j:24+j]),41)
                dist[q]+=1
            out.append(dict(lang=W.LANGS[lang],k=k,median=statistics.median(dist.elements()),
                            quick=sum(dist[j] for j in range(1,5)),counts=dist))
    return out

if __name__=='__main__':
    import sys
    tag=sys.argv[1] if len(sys.argv)>1 else ''
    jobs=[('tiny',tiny),('practice',practice),('forks',forks)]
    if tag:
        lengths=range(int(sys.argv[2]),int(sys.argv[3])+1)
        jobs=[(tag+'tiny',lambda:tiny(tag)),(tag+'practice',lambda:practice(tag,lengths))]
    for name,fn in jobs:
        t=time.monotonic(); v=fn()
        result={'value':v,'elapsed':time.monotonic()-t}
        save(name,result)
        print(name,result['elapsed'],str(v)[:400],flush=True)
