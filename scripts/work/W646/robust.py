"""Panel damage certificates and exact selector accuracy for single-rank corruption."""
from draws import *
import math,itertools,time
from collections import Counter

def bound(c,tables,replay):
    lang=c['language']
    # Unnormalized natural logs. Invalid penalty dominates any training probability.
    assert all(sum(ctx.values())+size<10**9 for size,_,ctx in replay.values())
    def score(row,language):
        return math.fsum(running.term(q,running.PALETTES[language],tables[language])
                         for q in zip(row,row[1:],row[2:],row[3:]))
    true=[score(r,lang) for r in c['plain']]
    nt=[len(b)-3 for b in c['plain']]
    low=[n*running.PENALTY for n in nt]
    masks=[list(itertools.combinations(range(9),k)) for k in range(10)]
    rows=[]
    for a,b in running.PAIRS:
        key=a,b,c['key'][2]
        wire=emit(c['plain'],key)
        packet_shape(wire)
        z=running.ranks(wire)
        exact=[math.inf]*10
        cheap=[math.inf]*10
        for pair in running.PAIRS:
            if pair==(a,b):continue
            gains=[]
            penalties=[]
            independent=audit.invert(wire,(*pair,0))
            for i,r in enumerate(z):
                y=running.restore(r,pair)
                assert y==independent[i][1:]
                opt=max(score(y,l)+max(running.term((h,*y[:3]),size,tables[l])
                                        for h in range(29))
                        for l,size in running.PALETTES.items())
                penalty=running.PENALTY*sum(max(y[j:j+4])>=29 for j in range(len(y)-3))
                assert opt<=penalty+1e-8
                gains.append(true[i]-opt)
                penalties.append(true[i]-penalty)
            drops=sorted((u-v for u,v in zip(gains,low)),reverse=True)
            for k,subsets in enumerate(masks):
                val=sum(gains)-sum(drops[:k])
                simple=sum(penalties)-max(sum(penalties[i]-low[i] for i in s) for s in subsets)
                assert simple<=val+1e-7
                exact[k]=min(exact[k],val)
                cheap[k]=min(cheap[k],simple)
        assert cheap[1]>0.01
        rows.append(dict(a=a,b=b,margin=exact,penalty=cheap))
    return rows

def sensitivity(c,tables,replay,expected):
    a,b,h=c['key']
    wire=c['wire']
    results=Counter()
    examples={}
    # Head affects only first tetragram of each body. Cache exact openings
    # for edits after tick three, and all unaffected suffix terms.
    def terms(row,l):
        return [running.term(q,running.PALETTES[l],tables[l])
                for q in zip(row,row[1:],row[2:],row[3:])]
    def heads(text,l):
        return [[running.term((v,*r[:3]),running.PALETTES[l],tables[l]) for r in text]
                for v in range(29)]
    tails=[r[1:] for r in c['plain']]
    cached={l:heads(tails,l) for l in replay}
    counts=Counter(sum(wire,[]))
    for j,w in enumerate(wire):
        rest={l:[v for i,t in enumerate(tails) if i!=j for v in terms(t,l)] for l in replay}
        for t in range(1,len(w)):
            if counts[w[t]]==1:continue
            for y in range(83):
                if y in w[t-1:t+2]:continue
                q=w[:]
                q[t]=y
                row=running.ranks([q])[0]
                x=running.restore(row,(a,b))
                damaged=sum(u!=v for u,v in zip(x,tails[j]))
                results['legal']+=1
                results['errors']+=damaged
                if damaged>20:
                    results['outside']+=1
                    continue
                new=tails[:]
                new[j]=x
                scores=[]
                for l in replay:
                    base=rest[l]+terms(x,l)
                    opens=cached[l] if t>3 else heads(new,l)
                    idx=max(range(29),key=lambda p:math.fsum(opens[p]))
                    possible=[k for k in range(29) if math.fsum(opens[k])>=math.fsum(opens[idx])-1e-8]
                    scores.extend((math.fsum(base+opens[k])/1000,k,l) for k in possible)
                top=max(scores)[0]
                win={k for s,k,l in scores if s==top}
                if len(win)>1:
                    results['abstain']+=1
                    continue
                head=win.pop()
                errors=damaged+9*(head!=h)
                results['head_wrong']+=head!=h
                results['head_changed']+=head!=expected
                results['pass' if errors<=20 else 'head_loss']+=1
                for target in [20,21]:
                    if (errors<=20)==(target==20):
                        if target not in examples or abs(errors-target)<abs(examples[target][0]-target):
                            examples[target]=(errors,j,t,y,head,top)
    for errors,j,t,y,head,top in examples.values():
        u=[r[:] for r in wire]
        u[j][t]=y
        out=running.solve(u,tables)
        audit.verify(u,out,replay)
        assert out['best']==top and out['offer']['key']==[a,b,head]
        assert hamming(c['plain'],out['offer']['text'])==errors
    assert sum(results[k] for k in ('pass','outside','head_loss','abstain'))==results['legal']
    return dict(counts=results,examples=list(examples.values()))

if __name__=='__main__':
    start=time.process_time()
    books,counts,replay=sources()
    tables=running.tables_for(counts)
    cases=generate(books,'development',False)
    groups=read(OUT/'damage.json')['groups']
    rows=[]
    for i,c in enumerate(cases):
        margins=bound(c,tables,replay)
        head=read(OUT/'development.json')['cases'][i]['results'][0]['offer']['key'][2]
        data=sensitivity(c,tables,replay,head)
        rows.append(dict(margins=margins,edits=data))
        print(i,data,flush=True)
    for k in ('legal','errors'):
        assert sum(r['edits']['counts'][k] for r in rows)==groups['original0'][k]
    write(OUT/'robust.json',dict(cpu=time.process_time()-start,rows=rows))
