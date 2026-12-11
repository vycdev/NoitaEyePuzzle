"""Independent exact contiguous placement law with a scanline frontier."""
from collections import defaultdict, Counter
import json,time
import source as s
from audit import convolution
from replicate import compare
import diagnose
from run import write,score

def distribution(margin,final,text):
    groups=defaultdict(list)
    for w,f in zip(margin,final):
        groups[w[0],w[2],w[3]-w[1]].append((w,f))
    packet={0:1}
    peak=0
    for (i,j,d),items in groups.items():
        required=len(s.ties([f for w,f in items]))
        jobs=[(w[1],w[1]+w[-1]-f[-1],f[-1]) for w,f in items]
        lo=min(x for x,y,n in jobs)
        hi=max(y+n for x,y,n in jobs)
        states={((1<<len(jobs))-1,lo,0,0):1}
        for t in range(lo,hi):
            due=sum(1<<k for k,(x,y,n) in enumerate(jobs) if y==t)
            ready=sum(1<<k for k,(x,y,n) in enumerate(jobs) if x<=t<y)
            miss=int(text[i][t]!=text[j][t+d])
            actions={}
            nxt=Counter()
            for (todo,right,size,errors),weight in states.items():
                if todo not in actions:
                    choices=[]
                    allowed=ready&todo
                    sub=allowed
                    while True:
                        start=sub|(due&todo)
                        width=max((n for k,(x,y,n) in enumerate(jobs) if start>>k&1),default=0)
                        choices.append((todo^start,t+width))
                        if not sub: break
                        sub=(sub-1)&allowed
                    actions[todo]=choices
                for remaining,end in actions[todo]:
                    stop=max(right,end)
                    active=stop>t
                    new=size+active
                    if new+max(0,stop-t-1)>required or new+hi-t-1<required: continue
                    nxt[remaining,max(stop,t+1),new,errors+active*miss]+=weight
                if len(nxt)>500000: return None,peak
            peak=max(peak,len(nxt))
            states=nxt
        law=Counter()
        for (todo,right,size,errors),weight in states.items():
            assert not todo and right==hi and size==required
            law[errors]+=weight
        assert law
        packet=convolution(packet,law)
    return dict(sorted(packet.items())),peak

def main():
    start=time.monotonic()
    books=[s.corpus('FI'),s.corpus('EN')]
    detector=s.Detector(s.WORK)
    s.law_free=diagnose.fast_audit
    selected=[r for h in range(2) for r in json.loads((s.OUT/f'band{h}.json').read_text())['selected']]
    result={}
    trials=[]
    peak=checks=0
    for r in selected:
        master=r['master']
        _,_,arms=s.twins(books[master%2],master)
        c,text,windows=arms[0]
        wanted=s.ties(windows)
        a=[[i,x+4,j,y+4,n-8] for i,x,j,y,n in detector(c)]
        w=a
        while True:
            w,step=s.choose_trim(dict(lengths=s.L,glyphs=c,opening_pairs=s.PAIRS,n=83),w)
            if not step: break
        assert score(a,text,wanted)==r['margin'] and score(w,text,wanted)==r['final']
        law,maximum=distribution(a,w,text)
        peak=max(peak,maximum)
        if r['contiguous']:
            assert law=={int(x):n for x,n in r['contiguous'].items()}
            checks+=1
        else:
            result['missing_master']=master
            result['recovered']=law
        trials.append(dict(r,contiguous=law))
    assert checks==46
    def forced(maximum):
        rows=[r if r['master']!=result['missing_master'] else
              dict(r,contiguous={r['margin']['false'] if maximum else 0:1}) for r in trials]
        return compare(rows,'contiguous')
    result.update(checks=checks,peak=peak,low=forced(True),high=forced(False))
    if result['recovered']:
        result['all']=compare(trials,'contiguous')
    result['seconds']=time.monotonic()-start
    print(result)
    write('sweep.json',result)

if __name__=='__main__': main()
