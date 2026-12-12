"""Restrict warnings to two actual same-alignment contradiction endpoints."""
from common import *
from transfer import segments
from replicate import interior
from mirrors import secondary

def bands():
    outer=segments()
    books={}
    for i,filename in enumerate(['english_pg5186','finnish_pg7000']):
        inp=Path('data/reference_texts/kalevala_'+filename+'.txt').read_text('utf-8-sig')
        parts=re.split(r'(?m)^(?:RUNE [IVXL]+\.| +\w+ runo) *$',inp)[1:]
        assert len(parts)==50
        parts[-1]=parts[-1].partition('GLOSSARY' if not i else '*** END OF')[0]
        if i==0: parts=[x.strip().partition('\n')[2] for x in parts]
        full=[ord(x)-97 if x!=' ' else 26 for x in s.normalize(' '.join(parts))]
        n=len(full)
        books[i]=full[n//5:n//4]
        books[i+2]=full[3*n//4:n-n//5]
        assert outer[i]+books[i]+book(['EN','FI'][i])+books[i+2]+outer[i+2]==full
    return books

def choices(c,raw):
    w=margin(raw)
    clash=replay.direct([s.coordinates(v) for v in w],c)
    if not clash: return []
    spans=structure(raw)
    a=paths(spans)
    b=interior(raw)
    assert a==boolean(spans)
    assert [a,b]==secondary(raw)[0]
    packet=dict(glyphs=c,n=83,lengths=s.L,opening_pairs=s.PAIRS)
    events=[]
    while clash:
        trial,step=s.choose_trim(packet,w)
        replay.adjudicate(w,c,s.PAIRS,step,trial)
        assert clash==step['conflict']
        i,j,d=clash['alignment']
        x,y=clash['conflict_left_clocks']
        e=i,x,j,x+d
        f=i,y,j,y+d
        assert (c[i][x]==c[i][y])!=(c[j][x+d]==c[j][y+d])
        lost=set(step['lost_unique_pairs'])
        assert e in lost or f in lost
        decision=int(e in lost)-int(f in lost)
        # +1 always means flag earlier. 0 means no preference.
        def prefer(p,q): return int(p<q)-int(p>q)
        depths=[max(spans[g])[1] for g in (e,f)]
        flags=[decision,prefer(*depths) or decision,prefer(a[e],a[f]),prefer(b[e],b[f])]
        events.append([*e,*f,*flags,*depths,a[e],a[f],b[e],b[f]])
        w=trial
        clash=replay.direct([s.coordinates(v) for v in w],c)
    return events

def main(shard):
    start=time.monotonic()
    books=bands()
    det=s.Detector(WORK)
    s.WORK=WORK/f'shard{shard}'
    s.WORK.mkdir(exist_ok=True)
    alt=distance_detector()
    out=[]
    for i in range(2400*shard,2400*(shard+1)):
        if time.monotonic()-start>1200: break
        master=BASE+80000+i
        t,_,arms=s.twins(books[i%4],master)
        c=arms[0][0]
        raw=list(map(list,det(c)))
        assert alt(c)==raw
        out.append([master,t,choices(c,raw)])
        if len(out)%600==0: print('clash',shard,len(out),time.monotonic()-start,flush=True)
    seal=save(WORK/f'clash{shard}.json',out)
    summary=dict(rank=seal,n=len(out),sizes=[len(books[i]) for i in range(4)],seconds=time.monotonic()-start)
    save(OUT/f'clash_seal{shard}.json',summary)
    print(summary)
if __name__=='__main__': main(int(sys.argv[1]))
