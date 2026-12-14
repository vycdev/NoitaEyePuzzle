"""Resolve all collisions remaining after the old-read projection."""
from collections import defaultdict, Counter
from common654 import data, cpu, allmoves, solve, save, OUT, damaged, restore, replace
from project654 import old_forward
from continuations import packet
from screen654 import panel
import forward654, reverse654, json

def run():
    start=cpu()
    rows=json.loads((OUT/'filter.json').read_text())['rows']
    assert [i for i in rows if rows[i]['directed']]==['2']
    p,r=data()[1]
    moves,_=allmoves(2,r)
    assert set(sum(p['crib'],[]))=={x for row in p['crib'] for x in row[:30]}
    clean=defaultdict(list)
    signatures={}
    times=defaultdict(float)
    for j,m in enumerate(moves,1):
        a,u=solve.timed(old_forward,p,m,limit=30)
        times[j]+=u
        sig,=a
        signatures[j]=sig
        clean[sig].append(j)
    # Every old reader is retained in the 8-panel filter. On this grid
    # every clean reader is old and each rank gives just one signature.
    assert len(clean)==448 and sum(len(g)==1 for g in clean.values())==439
    events=defaultdict(set)
    examples={}
    total=Counter()
    for i,x,y,possible in rows['2']['directed']:
        sig=signatures[x]
        q=packet(p,sig)
        text,obs=panel(q,i,30)
        a,t=solve.timed(forward654.solve_panel,text,q['glyphs'],i,obs,moves[y-1],27,30,limit=30)
        b,u=solve.timed(reverse654.solve_panel,text,q['glyphs'],i,obs,moves[y-1],27,30,limit=30)
        times[y]+=t+u
        assert a.keys()==b.keys()
        if y in clean[sig]:
            assert all((l,g,q['crib'][i][g]) in a for l,short in enumerate(obs)
                       for g in damaged(q['crib'][i],30)[short])
            total['cleanTieDirectedPanel']+=1
            continue
        if not a: continue
        source=forward654.clean(q['crib'],q['glyphs'],moves[x-1],27)
        solve.replay(q,moves[x-1],source)
        for (z,g,t),key in sorted(a.items()):
            assert [z,g,26 if t==26 else 0] in possible
            new=restore(obs[z],g,t)
            altered=replace(q,i,new)
            for w in key,b[z,g,t]: solve.replay(altered,moves[y-1],w)
            original=q['crib'][i]
            js=damaged(original,30)[obs[z]]
            h=sum(u!=v for u,v in zip(new,original))
            events[tuple(clean[sig]),i,tuple(js)].add((y,g,t,h))
            kind='position' if g in js else 'shift'
            if t==26 or original[js[0]]==26: kind+='_space'
            if x<=8 or y<=8: kind+='_offer'
            examples.setdefault(kind,dict(x=x,y=y,panel=i,deleted=js,gap=g,token=t,hamming=h,
                                    before=original[30:],after=new[30:],signature=list(sig),keyA=source,keyB=key))
    assert max(times.values())<30
    out=[]
    for (xs,i,js),alts in sorted(events.items()):
        kinds=['extraRival','fromUnique' if len(xs)==1 else 'fromTie']
        if all(g not in js for y,g,t,h in alts): kinds.append('onlyUnknown')
        if any(h>1 for y,g,t,h in alts): kinds.append('multiChange')
        if any(t==26 or p['crib'][i][js[0]]==26 for y,g,t,h in alts): kinds.append('space')
        if any(y<=8 for y,g,t,h in alts): kinds.append('toOffer')
        if any(x<=8 for x in xs): kinds.append('fromOffer')
        if any(x<=8 for x in xs) and any(y<=8 for y,g,t,h in alts): kinds.append('offerPair')
        total.update(kinds)
        out.append([xs,i,js,sorted(alts)])
    print(total,len(examples),max(times.values()),cpu()-start)
    save('cross.json',dict(cpu=cpu()-start,combinedCPU=times,wireCount=len(clean),denom=len(clean)*sum(len(damaged(r,30)) for r in p['crib']),
                           counts=total,events=out,examples=examples))
if __name__=='__main__': run()
