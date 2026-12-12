"""Known title sensitivity to three adjacent verse strips in noisy packets."""
import json, time, unicodedata, re, sys
from pathlib import Path
from itertools import product
import trial570 as t
import replay, power, bounds

def verse(lang,formatted):
    if not formatted: return dict(power.texts())[lang]
    book,s,e={'EN':('english_pg5186',1242,1516),'FI':('finnish_pg7000',98,447)}[lang]
    path=Path(f'data/reference_texts/kalevala_{book}.txt')
    text=' '.join(path.read_text().splitlines()[s-1:e-1])
    text=unicodedata.normalize('NFC',text).upper().replace('’',"'").replace('—','-')
    text=' '.join(''.join(c for c in text if c in bounds.sets['P']).split())
    return list(map(t.A.index,text))

def plant(j,k,b,source,w):
    rand=t.rng('Partial',j)
    for offset in range(len(source)-3*w+1):
        bases=[]
        for i,n in enumerate(power.LENGTHS):
            x=[None]*n
            if i<3:
                for u,v in enumerate(source[offset+i*w:offset+(i+1)*w]):
                    h=(n-w)//2+u
                    x[t.inverse(n,b)[h]]=(v+ord(k[h%len(k)])-65)%83
            if any(a==c and a is not None for a,c in zip([66]+x,x)): break
            bases.append(x)
        if len(bases)==9: break
    assert len(bases)==9
    xs=[]
    for i,base in enumerate(bases):
        while True:
            x=[rand.randrange(83) if c is None else c for c in base]
            if t.old.legal(x): break
        p=t.dec(x,k,b)
        assert t.independent(p,k,b)==x and t.old.render(p)==replay.read(x,k,b)
        if i<3:
            h=(len(x)-w)//2
            assert p[h:h+w]==source[offset+i*w:offset+(i+1)*w]
        xs.append(x)
    return xs,offset

def actual(xs,idx):
    # A separate run-length check includes every actual synthetic score.
    rows=t.evaluate(xs,t.keys)
    for row in rows:
        peak=0
        for txt in row['texts']:
            length=0
            for c in txt:
                length=length+1 if c.isalpha() or c==' ' else 0
                peak=max(length,peak)
        assert peak==row['score']
    return rows[idx]['score'],max(r['score'] for i,r in enumerate(rows) if i!=idx)

def reaches(xs,menu,threshold):
    # L is a contiguous cyclic interval [-15,29] of ranks. A width-w
    # run is tested directly in inverse order.
    route_wires=[[bytes(x[i] for i in t.inverse(len(x),b)) for x in xs] for b in t.routes]
    for k in menu:
        offsets=bytes((15+83-ord(c)+65)%83 for c in k)*24
        for group in route_wires:
            for x in group:
                run=0
                for c,z in zip(x,offsets):
                    if (c+z)%83<45:
                        run+=1
                        if run>=threshold: return True
                    else: run=0
    return False

def check(xs,menu,threshold):
    # Independently build a failing-window union from the primary scatter.
    for k,b in product(menu,t.routes):
        for x in xs:
            invalid=0
            for i,c in zip(t.route(len(x),b),x):
                if not t.pat.fullmatch(t.A[(c-t.A.index(k[i%len(k)]))%83]):
                    invalid|=1<<i
            v=invalid
            shift=1
            while 2*shift<=threshold:
                v|=v>>shift
                shift*=2
            if shift<threshold: v|=v>>(threshold-shift)
            mask=(1<<(len(x)-threshold+1))-1 if len(x)>=threshold else 0
            if v&mask!=mask: return True
    return False

def main(part):
    before=time.monotonic()
    report=[]
    for j,(mode,lang,k,b) in enumerate(product(['14','24','40','40P'],['EN','FI'],t.keys,t.routes)):
        if j%2!=part: continue
        w=int(mode[:2])
        xs,offset=plant(j,k,b,verse(lang,mode=='40P'),w)
        true,other=actual(xs,j%16)
        peak=max(true,other)
        row=dict(j=j,mode=mode,lang=lang,key=k,kind=b,offset=offset,true=true,other=other)
        for arm in ['N1','Title']:
            hits=[]
            for case in range(199):
                packet,menu=t.null(arm,case,xs)
                decision=reaches(packet,menu,peak)
                if decision or case%20==0: assert decision==check(packet,menu,peak)
                if decision: hits.append(case)
            row[arm]=hits
        a,c=sorted([len(row['N1']),len(row['Title'])])
        row['pass']=a<=4 and c<=9
        report.append(row)
        if len(report)%16==0: print(part,mode,sum(x['pass'] for x in report[-16:]),time.monotonic()-before,flush=True)
    (t.out/f'partial{part}.json').write_text(json.dumps(dict(rows=report,seconds=time.monotonic()-before))+'\n')

if __name__=='__main__': main(int(sys.argv[1]))
