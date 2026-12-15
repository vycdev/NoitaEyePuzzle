"""A no result after erasing visits also excludes the original and every superset."""
from base import *
sys.path.insert(0,str(HERE))
from stops import Engine
import resource

def practice():
    start=time.monotonic();counts=Counter()
    for lang in (0,1):
        r=rng('edit/'+str(lang));txt=M.old.P.kal(lang)
        for i in range(24):
            _,B,_,_,label,a,N=sample('free',lang,i,r)
            f=3;book=books()[label]
            ws=[]
            for j,n in enumerate(M.old.P.LENS):
                z=r.randrange(len(txt)-200)
                xs=encode(B,f,book,a,N,txt[z:z+n-f])
                ws.append([W.C0[j],66,5]+xs)
            ev,full=M.ranks(ws,B,f)
            for j,w in enumerate(ws):
                c=[2,3,len(w)-1,r.randrange(3,len(w))][(i+j)%4]
                old=w[c]
                adjacent=set(w[c-1:c+2])
                w[c]=r.choice([x for x in B if x not in adjacent])
                changed=[(g,[h for h in B if h!=g].index(x),t) for t,(g,x) in enumerate(zip(w[2:],w[3:]))]
                diff={t for t,(left,right) in enumerate(zip(changed,full[j])) if left!=right}
                assert diff and diff<={c-3,c-2}
                keep=[e for e in changed if e[2] not in (c-3,c-2)]
                replay(keep,a,book,N)
                w[c]=old
                counts[len(diff)]+=1
    save('edit_controls',dict(packets=48,changed_transitions=counts,elapsed=time.monotonic()-start))

def blocks(T):
    return [(lo,min(lo+11,T-1)) for lo in range(0,T-1,11)]

def main(route,part,mode):
    start=time.monotonic();parent=time.process_time()
    R=Engine(route)
    labels=list(patterns())
    used=0;nodes=0;rows=[]
    primary=part=='eyes'
    if mode=='retry':
        prior=json.loads((OUT/('edit_'+route+'_'+part+'.json')).read_text())
        extra=defaultdict(list)
        for name,deck,height,level in prior['rows']:
            for lo,hi,codes in level:
                for i,c in enumerate(codes):
                    if c=='2' and (not primary or hi==lo+1):extra[name,deck,lo,hi].append(i)
    for name,ws,D in packets():
        if (name=='eye')!=primary:continue
        for deck,B in D.items():
            also,ev,raw=traces(ws,B)
            events=ev if route=='pairs' else raw
            T=max(t for g,y,t in events)+1
            todo={v:list(range(len(labels))) for v in blocks(T)}
            if mode=='retry':
                todo={(lo,hi):inds for (tag,b,lo,hi),inds in extra.items() if tag==name and b==deck}
            stats=Counter();record=[]
            while todo:
                intervals=sorted(todo)
                pack=[[e for e in events if e[2]<lo or e[2]>hi] for lo,hi in intervals]
                R.batch(pack)
                codes=[['.']*len(labels) for v in intervals]
                pending=defaultdict(list)
                for i,label in enumerate(labels):
                    which=[j for j,v in enumerate(intervals) if i in todo[v]]
                    if not which:continue
                    if primary:
                        limit=(.06 if len(record)==0 else .12) if mode=='first' else 6.0
                        if used+limit*len(which)>350:break
                    else:
                        limit=.0035 if mode=='first' else .016
                        if used+limit*len(which)>(79 if mode=='first' else 70):break
                    results=R.book(books()[label],which,limit)
                    for j,(code,n,dt) in zip(which,results):
                        codes[j][i]=str(code)
                        nodes+=n;used+=dt;stats[code]+=1
                        lo,hi=intervals[j]
                        if primary and code and hi>lo+1:
                            m=(lo+hi)//2
                            pending[lo,m].append(i);pending[m,hi].append(i)
                R.end()
                record.extend([[lo,hi,''.join(codes[j])] for j,(lo,hi) in enumerate(intervals)])
                todo=pending
            rows.append([name,deck,T,record])
            print(name,deck,T,stats,used,flush=True)
    R.close()
    child=resource.getrusage(resource.RUSAGE_CHILDREN)
    save('edit_'+route+'_'+part+('_retry' if mode=='retry' else ''),
         dict(books=labels,fields='packet deck T [lo hi status_by_book]',code='0 no 1 yes 2 cap . skipped',
              nodes=nodes,inner=used,cpu=child.ru_utime+child.ru_stime,parent=time.process_time()-parent,
              elapsed=time.monotonic()-start,rows=rows))
if __name__=='__main__':
    if sys.argv[1]=='controls':practice()
    else:main(*sys.argv[1:])
