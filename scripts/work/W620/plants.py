"""Language sensitivity without an implicit selection for feasible runos."""
from check import *


def census(b,n,key):
    # One high bit per byte. Every emission is below 128, so XOR
    # differences occupy seven bits. The high bit stays set after a
    # per-byte subtraction of one iff the two emissions differ.
    total=len(b)-n+1
    ones=int.from_bytes(bytes([1])*total,'little')
    high=ones<<7
    possible=high
    prev=66*ones
    for pos,k in plan(n,key):
        x=int.from_bytes(b[pos:pos+total],'little')+k*ones
        possible &= ((x^prev)|high)-ones
        if not possible:
            break
        prev=x
    starts=[i for i,v in enumerate(possible.to_bytes(total,'little')) if v]
    for i in starts:
        assert legal(list(encode(b[i:i+n],key)))
    return len(starts)


def modify(p,key,radix):
    w=encode(p,key)
    z=bytearray(p)
    last=66
    for y,(pos,k) in zip(w,plan(len(p),key)):
        if y==last:
            z[pos]=(z[pos]+1)%radix
        last=(z[pos]+k)%83
    assert legal(list(encode(z,key)))
    return z


def run():
    start=time.monotonic()
    report={}
    for lang,book in audit_books().items():
        table={}
        for i,b in book.items():
            for gram in words6(b):
                table[gram]=table.get(gram,0)|(1<<i)
        actual=[hits([other(w,a) for w in labels_cached],table) for a in MENU]
        rows=[]
        for mode in ('len','sum'):
            key=mode,1,0
            for i,b in book.items():
                legal_counts=[census(b,n,key) for n in SIZES]
                g=rng('plain-'+lang+'-'+mode,i)
                plain=[]
                for n in SIZES:
                    j=g.randrange(len(b)-n+1)
                    plain.append(b[j:j+n])
                fixed=[modify(p,key,26 if lang=='EN' else 29) for p in plain]
                changed=sum(u!=v for x,y in zip(plain,fixed) for u,v in zip(x,y))
                row=dict(mode=mode,i=i,legal=legal_counts,changed=changed)
                for tag,source in [('plain',plain),('fixed',fixed)]:
                    packet=[encode(p,key) for p in source]
                    assert [other(w,key) for w in packet]==source
                    vals=[]
                    ties=0
                    for a in MENU:
                        ps=[other(w,a) for w in packet]
                        vals.append(hits(ps,table,1<<i))
                        ties+=int(score(ps[4])==135)
                    correct=vals.pop(MENU.index(key))
                    row[tag]=[ties,correct,max(vals)]
                rows.append(row)
        print(lang,max(actual),sum(all(x['legal']) for x in rows),time.monotonic()-start)
        report[lang]=dict(rows=rows,actual=actual)
    report['seconds']=time.monotonic()-start
    (OUT/'plants.json').write_text(json.dumps(report)+'\n')


if __name__=='__main__':
    labels_cached=labels()
    run()
