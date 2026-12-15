"""Reproduce the W791 supplied cases, then the nulls and target, for support.cpp."""
import subprocess
from common import (books,stream,LOG,D,LENS,K,W,moves,encode,load_eyes,packets,save,TMP)
from check import sample
from literal import values
from itertools import product

def supplied():
    sources=list(books())
    for rep,lang,rev,odd,f in product(range(3),range(2),range(2),range(2),(1,3)):
        rng=stream(f'plant{rep}{lang}{rev}{odd}{f}')
        text,alpha=sources[lang]
        model=moves(LOG[::-1] if rev else LOG)
        order,slots,omits,_,setting=sample(rng,lang,odd,model[0],[(5,0,1)[rep]])
        _,a,b,_=setting
        rows=[]
        actual=[]
        for h,n in enumerate(LENS):
            n-=f-1
            q=rng.randrange(len(text)-n)
            letters=[order.index(alpha[i]) for i in text[q:q+n]]
            if h==8:
                letters[-len(order)-1:-1]=range(len(order))
                letters[-1]=letters[0]
            row=encode(letters,slots,omits,model[1])
            rows.append([K.C0[h],66,5][:f]+row)
            actual.append([slots[z] for z in letters])
        yield f'P{rep}{lang}{rev}{odd}{f}',D,rows,[f,rev,a%83,b],actual

def inputs():
    cases=list(supplied())+[(name,d,w,[0]*4,[[]]*9) for name,d,w in packets(load_eyes()[0])]
    data=[values(j for _,j in LOG),str(len(cases))]
    for name,d,w,known,actual in cases:
        data.extend([name,values(known),values(d)])
        for row,sites in zip(w,actual):
            data.append(values([len(row)]+row+sites))
    return '\n'.join(data)+'\n'

if __name__=='__main__':
    out={'cpu':{},'packets':{}}
    for line in subprocess.check_output([TMP/'support'],input=inputs(),text=True).splitlines():
        if line.startswith('tiny'):
            out['tiny']=int(line.split()[1])
        elif line.startswith('cpu'):
            _,name,t=line.split()
            out['cpu'][name]=float(t)
        else:
            name,body=line.split(' ',1)
            pre,*h=body.split(' ;')
            vals=pre.split()
            rec=dict(zip('frame reverse distinct queries ambiguous open'.split(),map(int,vals[:6])))
            hist=[' '.join(vals[6:])]+h[:-1]
            for field,s in zip(['fail27','fail30','fail37','singleton','bound'],hist):
                rec[field]=dict(tuple(map(int,tok.split(':'))) for tok in s.split())
                assert sum(rec[field].values())==6889
            out['packets'].setdefault(name,[]).append(rec)
            print(name,rec['frame'],rec['reverse'],rec['open'],max(rec['fail37']),flush=True)
    assert len(out['cpu'])==65 and len(out['packets'])==17
    save('support.json',out)
