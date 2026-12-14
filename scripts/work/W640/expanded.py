"""Audit the remaining W572 horizon projections without changing the offered scores."""
from collections import Counter,defaultdict
from time import process_time as cpu
from unittest.mock import patch
import trial,maps,rivals
from inputs import out,save
from solve import menu,timed
from multiple import digest,grids,cells,unrestricted
from reverse640 import support,dist
from screen640 import data,compare

def allmoves(i,r):
    h=trial.read(trial.R/'horizons.json')['rows'][str(i)]
    moves=set()
    for f in h['fails']:
        m=r['generator'][:]
        for j,x in f['delta']: m[j]=x
        moves.add(tuple(m))
    offers=list(map(tuple,r['offers']))
    assert len(moves)+1==h['n'] and tuple(r['generator']) not in moves
    return offers+sorted(moves-set(offers)),h['status']

def main():
    start=cpu()
    multi=trial.read(out/'multiple.json')
    rows=[]
    for i,(p,r) in enumerate(data(),1):
        cs=cells(p)
        base=bytes(p['crib'][a][b] for a,b in cs)
        def delta(w): return [(*c,x,y) for c,x,y in zip(cs,base,w) if x!=y]
        moves,status=allmoves(i,r)
        runs=[]
        fit=defaultdict(list)
        caps=[]
        examples={}
        for j,m in enumerate(moves,1):
            times=[]
            try:
                (words,_),t=timed(grids,p,m)
                times.append(t)
                if j<=len(r['offers']):
                    assert digest(words)==multi['rows'][i-1]['runs'][j-1]['digest']
                else:
                    sat,t=timed(unrestricted,p,m)
                    times.append(t)
                    assert bool(sat)==bool(words)
                    if sat:
                        w,t=timed(support,p,m)
                        times.append(t)
                        assert words==w.keys() and sat[0] in words
                        examples[j]=w
                        print('omitted',i,j,len(w),flush=True)
            except TimeoutError:
                caps.append(j)
                a,_,tc=compare(p,m)
                times+=tc
                words=set()
                for u,v,x in a:
                    w=bytearray(base)
                    w[cs.index((u,v))]=x
                    words.add(bytes(w))
            for w in words: fit[w].append(j)
            runs.append([j,len(words),digest(words),times])
            if j%50==0: print('progress',i,j,cpu()-start,flush=True)
        assert fit[base]==[r['rank']]
        hist=defaultdict(Counter)
        closest={}
        for w in sorted(fit):
            ranks=fit[w]
            d=dist(base,w)
            tag='tie' if len(ranks)>1 else 'true' if ranks==[r['rank']] else 'wrong'
            hist[d][tag]+=1
            if tag!='true' and (tag not in closest or d<closest[tag]['distance']):
                closest[tag]=dict(distance=d,edits=delta(w),ranks=ranks,
                                  witnesses={j:examples[j][w] for j in ranks if j in examples})
        empty=sum(map(len,menu(p,27,30).values()))-sum(hist[1].values())
        rows.append(dict(pair=i,status=status,caps=caps,runs=runs,hist=dict(sorted(hist.items())),
                         closest=closest,empty_one=empty))
        print(i,len(moves),caps,hist[1],cpu()-start,flush=True)
        save('expanded.json',dict(cpu=cpu()-start,rows=rows))

if __name__=='__main__':
    with patch.object(maps,'components',rivals.faster()): main()
