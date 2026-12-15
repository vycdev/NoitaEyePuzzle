"""Follow-up 1. Complete multiplicities and a separate seam recurrence."""
from fixed import *

def seam(g,b,Q,lo=2,hi=16):
    h=max(map(len,g))
    # Maps from a possible start to its label at each point it covers.
    vals=[[[Q[s].index(x) for x in row[s:s+hi]] for row in g] for s in range(h)]
    pre=[0]*(h+1)
    post=[0]*(h+1)
    edges=[[] for _ in pre]
    for s in range(h):
        if s==0 and any(row[0]==b for row in vals[s]):continue
        for e in range(s+1,min(h,s+hi)+1):
            if e>s+1 and any(len(r)>e-1-s and r[e-s-1]==r[e-s-2] for r in vals[s]):break
            if e<h:
                if e-s<lo:continue
                if any(len(r)>e and vals[s][p][e-1-s]==vals[e][p][0] for p,r in enumerate(g)):continue
            edges[s].append(e)
    pre[0]=1
    for s in range(h):
        for e in edges[s]:pre[e]+=pre[s]
    post[h]=1
    for s in reversed(range(h)):post[s]=sum(post[e] for e in edges[s])
    assert pre[h]==post[0]
    return pre,post,edges

def main(route):
    lib(route)
    tic=time.process_time()
    start=time.monotonic()
    out=[]
    aliases={}
    for tag,rows,decks in packets():
        data=[]
        for cell in CELLS:
            stop,frame,inv=cell
            g=body(rows,frame)
            b=bar(decks[stop],frame)
            h=max(map(len,g))
            one=dict(menu=paths(h))
            for key,spans,blocked in [('joint',links(frame),b),('bars',[],b),('copies',links(frame),83)]:
                # The head can change the first comparison but no others.
                barred=any(masks(stop,inv,h)[0].index(r[0])==blocked for r in g)
                alias=(cell,key,'unchanged' if tag.startswith('heads') or tag=='eyes' else tag,barred)
                if alias not in aliases:
                    m,tr=solve(route,g,spans,stop,inv,blocked,count=True,budget=2.4 if tag!='eyes' else 80)
                    if tr:
                        d=replay(rows,decks,cell,tr,ranges=spans)
                        assert d['failed']==0 and (key=='copies' or not d['bars'])
                    aliases[alias]=(tag,m)
                other,m=aliases[alias]
                if key=='bars':
                    a,_,_=seam(g,b,masks(stop,inv,h))
                    assert a[-1]==m['ways']
                one[key]=m if tag==other else dict(alias=other,ways=m['ways'])
            data.append(one)
        print(tag,[(i,x['joint']['ways'],x['copies']['ways']) for i,x in enumerate(data) if x['copies']['ways']!=0],round(time.process_time()-tic,3),flush=True)
        out.append(dict(tag=tag,cases=data))
    dump('count_'+route+'.json',dict(cells=CELLS,packets=out,cpu=time.process_time()-tic,elapsed=time.monotonic()-start))

if __name__=='__main__':main(sys.argv[1])
