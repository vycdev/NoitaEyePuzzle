"""W804 main decision. Work from the repository root with -B."""
import json
from time import process_time,monotonic
from collections import Counter
import model as M
from model import B,L,I,IDS
from decision import process,decide


def invariant(w):
    # Full equality pattern with c0 excluded, numbered by first use.
    index={}
    return [[index.setdefault(g,len(index)) for g in row[1:]] for row in w]


def run():
    assert len(json.loads((M.OUT/'repeated.json').read_text())['cases'])==36
    assert len(json.loads((M.OUT/'practice.json').read_text())['cases'])==36
    t,w=process_time(),monotonic()
    wires=M.prepare(True)
    failures=M.splits(wires)
    print('split failures',Counter(z[1] for z in failures),flush=True)
    records,words={},{}
    elapsed={}
    with process() as proc:
        for name,packet,decks in M.packets(wires):
            target=name=='eyes'
            if name=='R0' or target:
                a=b=0
                t0=process_time()
                budget=1498 if target else 598
            assert invariant(wires)==invariant(packet)
            assert all(d[74:]==tuple(B.C0) for d in decks.values())
            rows=[]
            lit={}
            aliases=set()
            statics=set()
            for cid in IDS:
                c=I.cell(cid,decks)
                ys,ev=I.traces(c,packet)
                if ys is None:
                    assert c.frame==1 and all(x[1]==c.B[0] for x in packet)
                    rows.append(dict(cid=cid,F='forbidden',S='forbidden'))
                    continue
                lit[cid]=M.literal(c,packet,ys)
                inputs=(c.Q,c.B,tuple(c.C),c.frame,tuple(c.tape))
                statics.add(inputs)
                for word in L.KEYS:
                    alpha,h=M.key(c,word)
                    aliases.add((inputs,alpha,tuple(h)))
                stats,R,edges,rev=M.check(c,packet,ys)
                if not R:
                    outcome=dict(F='reset')
                else:
                    # Only spend CPU when a free decision is still needed.
                    remaining=budget-(process_time()-t0)
                    left=1 if not all(edges.values()) else (len(IDS)-IDS.index(cid))
                    limits=(max(0,(remaining-a)/left),max(0,(remaining-b)/left))
                    outcome,sol=decide(proc,30,edges,rev,limits)
                    a+=outcome['a']
                    b+=outcome['b']
                    if sol is not None:
                        M.replay_free(c,packet,ys,min(R),sol)
                rows.append(dict(cid=cid,**stats,**outcome))
                if target:
                    print(cid,rows[-1],flush=True)
            assert len(statics)==len(lit) and len(aliases)==len(lit)*8
            lens=[len(x) for settings in lit.values() for word,texts,done in settings for x in texts]
            complete=[(cid,word,p,texts[B.PANELS.index(p)]) for cid,settings in lit.items()
                      for word,texts,done in settings for p in done]
            if complete:
                print(name,'complete',complete,flush=True)
            records[name]=dict(rows=rows,settings=len(aliases),lengths=Counter(lens),complete=complete)
            if target:
                words=lit
            print(name,Counter(r['F'] for r in rows),Counter(r['S'] for r in rows),
                  'max literal',max(lens),flush=True)
            elapsed['eyes' if target else 'nulls']=dict(search=a,replay=b,common=process_time()-t0)
            assert max(a,b)+(process_time()-t0)<budget+2
    M.save('literal',words)
    M.save('main',dict(splits=failures,packets=records,cpu=elapsed,python=process_time()-t,wall=monotonic()-w))
    print(elapsed,flush=True)


if __name__=='__main__':
    run()
