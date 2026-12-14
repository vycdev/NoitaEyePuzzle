from draws import *
import subprocess,time
from collections import Counter

def analyze(c,it):
    wire,key=c['wire'],c['key']
    a,b,h=key
    m=running.PALETTES[c['language']]
    minimum=min(Counter(sum(wire,[])).values())
    assert minimum>=3
    rivals=[]
    for pair in running.PAIRS:
        if pair==(a,b):continue
        x=audit.invert(wire,(*pair,h))
        rivals.append(sum(max(row)>=m for row in x))
        assert x==[[h]+running.restore(r,pair) for r in running.ranks(wire)]
    assert min(rivals)>=3
    panels=[]
    valid=[]
    for j,w in enumerate(wire):
        records=[]
        while True:
            line=next(it)
            if line=='END':break
            records.append(list(map(int,line.split())))
        assert len(records)==sum(83-len(set(w[t-1:t+2])) for t in range(1,len(w)))
        panels.append(records)
        valid.append([(d,j,i,v) for i,v,d,*_ in records if d>=0])
    counts=Counter()
    hist=Counter()
    maximum=-1
    witness=None
    for j,records in enumerate(panels):
        cross=[r for k,v in enumerate(valid) if k!=j for r in v]
        for i,v,d,n,peak,u,n2,other,t,y in records:
            counts['edits']+=1
            counts['known_unique']+=n==1
            counts['known_far']+=peak>20
            counts['same_panel_unique']+=n+n2==1
            counts['same_panel_far']+=max(peak,other)>20
            options=[(peak,j,i,u),(other,j,t,y)]
            if d>=0 and cross:
                p,k,r,s=max(cross)
                options.append((p+d,k,r,s))
                counts['alphabetic']+=1
            total=n+n2+(len(cross) if d>=0 else 0)
            counts['unique']+=total==1
            counts['repairs']+=total
            worst,k,r,s=max(options)
            hist[str(worst)]+=1
            assert (worst==0)==(total==1)
            counts['far']+=worst>20
            if worst>maximum:
                maximum=worst
                witness=[j,i,v,k,r,s]
    j,i,v,k,r,s=witness
    received=[row[:] for row in wire]
    received[j][i]=v
    candidate=[row[:] for row in received]
    candidate[k][r]=s
    for w in [wire,received,candidate]:
        packet_shape(w)
        text=audit.invert(w,key)
        assert audit.forward(text,key)==emit(text,key)==w
    assert hamming(candidate,received)==hamming(wire,received)==1
    assert max(map(max,text))<m and hamming(c['plain'],text)==maximum
    # The extremal witness is a genuine competitor if maximum is positive.
    print(key,minimum,min(rivals),counts,maximum,witness,flush=True)
    return dict(counts=counts,max_distance=maximum,hist=hist,witness=witness,
                min_frequency=minimum,rivals=rivals,alphabetic_by_panel=list(map(len,valid)))

if __name__=='__main__':
    start=time.monotonic()
    cases=generate(sources()[0],'development',False)
    lines=[]
    for c in cases:
        for w,x in zip(c['wire'],c['plain']):
            lines.append(' '.join(map(str,[*c['key'][:2],running.PALETTES[c['language']],len(w),*w,*x[1:]])))
    raw=subprocess.check_output([BULK/'repair'],text=True,input='\n'.join(lines)+'\n').splitlines()
    cpu=float(raw.pop())
    it=iter(raw)
    rows=[analyze(c,it) for c in cases]
    assert next(it,None) is None
    assert sum(r['counts']['edits'] for r in rows)==read(OUT/'damage.json')['groups']['original0']['legal']
    write(OUT/'repair.json',dict(cpu=cpu,wall=time.monotonic()-start,rows=rows))
