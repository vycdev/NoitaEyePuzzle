"""Fresh confirmation of direct-stage localization, with no composed repairs."""
import time,statistics
from fractions import Fraction
from collections import Counter
import source as s
from run import write,score
import replicate,audit,sweep,replay,diagnose

def draw(master,book):
    base,_=s.tree_source(book,s.derive(master,'source'),'P')
    text=s.project(base,s.FULL)
    assert text==s.graph_copy(base,s.FULL)
    for count in range(10000):
        key=s.key(master+10000000*count)
        c=s.encode(*key,text)
        if s.legal(c) and s.legal(s.encode(*key,base)):
            assert text==s.decrypt(c,key[1],key[2],key[0])
            return c,text,count
    raise RuntimeError(master)

def conflict(c,ws):
    groups={}
    for i,x,j,y,n in ws:
        entries=groups.setdefault((i,j,y-x),{})
        for h in range(n):
            entries[x+h]=(c[i][x+h],c[j][y+h])
    return any(s.first_conflict([g[x] for x in sorted(g)]) for g in groups.values())

def main():
    start=time.monotonic()
    detector=s.Detector(s.WORK)
    distance=audit.distance_detector()
    books=[s.corpus(lang) for lang in ('EN','FI')]
    s.law_free=diagnose.fast_audit
    stats=Counter()
    rows=[]
    wanted=s.ties(s.FULL)
    for i in range(1200):
        if time.monotonic()-start>=720: break
        master=48000001+i
        c,text,retries=draw(master,books[i%2])
        raw=list(map(list,detector(c)))
        assert raw==distance(c)
        margin=[[a,x+4,b,y+4,n-8] for a,x,b,y,n in raw]
        w=margin
        steps=0
        while conflict(c,w):
            trial,step=s.choose_trim(dict(lengths=s.L,glyphs=c,opening_pairs=s.PAIRS,n=83),w)
            assert 'conflict' in step
            replay.adjudicate(w,c,s.PAIRS,step,trial)
            w=trial
            steps+=1
        a,b=[score(v,text,wanted) for v in (margin,w)]
        if steps:
            first,peak,checked=replicate.contiguous(margin,w,text)
            second,_=sweep.distribution(margin,w,text)
            if first and second:
                assert first==second
                stats['dual']+=1
            if not first: stats['bitmask_cap']+=1
            if not second: stats['sweep_cap']+=1
            law=first or second
        else: law={b['false']:1}
        if law:
            assert b['false'] in law
            law=dict(sorted(law.items()))
        rows.append(dict(master=master,attempt=retries,margin=a,final=b,steps=steps,contiguous=law))
        if (i+1)%200==0: print(i+1,round(time.monotonic()-start,1),flush=True)
    stats['steps']=sum(r['steps'] for r in rows)
    stats['changed']=sum(r['steps']>0 for r in rows)
    ratios=[]
    gains=[]
    for r in rows:
        a,b=r['margin'],r['final']
        if b['pairs'] and r['contiguous']:
            gains.append(Fraction(a['false'],a['pairs'])-Fraction(b['false'],b['pairs']))
        if a['true']: ratios.append(b['true']/a['true'])
        stats.update(false_removed=a['false']-b['false'],true_removed=a['true']-b['true'],
                     direct_removed=a['direct']-b['direct'],left=b['false'])
    comparison=replicate.compare(rows,'contiguous')
    output=dict(n=len(rows),counts=stats,gain=float(sum(gains)/len(gains)),wins=sum(g>0 for g in gains),
                losses=sum(g<0 for g in gains),median_retention=statistics.median(ratios),
                comparison=comparison,seconds=time.monotonic()-start)
    print(output)
    write('direct.json',dict(summary=output,rows=rows))

if __name__=='__main__': main()
