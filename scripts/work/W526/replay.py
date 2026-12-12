"""Standalone physical, signature and null replay."""
from collections import Counter
import csv, json, hashlib, random, time
from pathlib import Path
from itertools import groupby

OUT=Path('results/work/W526')
def read():
    raw=json.loads(Path('data/derived/messages.json').read_text())['messages']
    groups={}
    with open('data/derived/trigrams.csv') as f:
        for name,rows in groupby(csv.DictReader(f),lambda x:x['message']):
            groups[name]=list(rows)
    panels={}
    for i in range(9):
        name=('east','west')[i%2]+str(1+i//2)
        label=name[0].upper()+name[-1]
        rows=raw[name]['rows']
        a=[]
        for y in range(0,len(rows),2):
            u,v=rows[y:y+2]
            if y==2:
                assert len(a)==26
            for j in range((len(u)+len(v))//3):
                c=3*(j//2)
                digits=[u[c],u[c+1],v[c]] if j%2==0 else [v[c+2],v[c+1],u[c+2]]
                d=''.join(str(z) for z in digits)
                line=groups[name][len(a)]
                assert int(line['row_pair'])==y//2 and line['digits_base5']==d
                assert int(line['value'])==int(d,5)
                a.append(int(d,5))
        assert a==raw[name]['values']
        panels[label]=a[1:]
    rank={v:i for i,v in enumerate(sorted(set(sum(panels.values(),[]))))}
    return {k:[rank[v] for v in b] for k,b in panels.items()}

def sig(seq):
    return [seq.index(x) for x in seq]

def phrases(mid):
    s='ONGELMAT'+mid+'ONGELMA'
    lower=s.lower()
    return [s,''.join(c if i in (0,8,13,19,21) else lower[i] for i,c in enumerate(s))]

def score(b,mid,audit=None):
    ref=[(t,sig(t),sum(c in t[:8] for c in t[8:])) for t in phrases(mid)]
    assert all(all(c in t[:8] for c in t[-7:]) for t,_,_ in ref)
    panel=[]
    for label,row in b.items():
        best=0
        for p in (9,25):
            loc=[*range(1,9),*range(p,p+20)]
            seq=[row[i] for i in loc]
            z=sig(seq)
            for mode,(t,pattern,n) in zip(['literal','initial'],ref):
                if z==pattern:
                    best=max(best,n)
                if audit is not None:
                    d=audit.pop(0)
                    assert (d['panel'],d['mode'],d['start'])==(label,mode,p)
                    assert d['heading_ok']==(pattern[:8]==z[:8])
                    assert d['prefix_ok']==(pattern[:21]==z[:21])
                    assert d['stem_clocks']==[j+1 for j in range(7) if seq[j]==seq[j+21]]
                    bad=[j for j in range(28) if z[j]!=pattern[j]]
                    if bad:
                        i,j,kind=d['first']
                        assert j==loc[min(bad)]
                        assert (row[i]==row[j])==(kind=='merge')
                        assert (t[loc.index(i)]==t[loc.index(j)])==(kind=='split')
        panel.append(best)
    return sum(v>0 for v in panel),sum(panel)

def main():
    start=time.monotonic()
    b=read()
    primary=json.loads((OUT/'primary.json').read_text())
    assert list(score(b,'SAUNASYSTEMON',primary['trials']))==primary['score']
    assert not primary['trials']
    checks={}
    for text in phrases('SAUNASYSTEMON'):
        plant=sig(text)
        assert plant!=sig(text[:-1]+text[3])
        assert score({'X':[82]+plant+[81]*17},'SAUNASYSTEMON')==(1,15)
        assert score({'X':[82]+plant[:8]+[80,81]*8+plant[8:]},'SAUNASYSTEMON')==(1,15)
    for arm in 'NTI':
        h=hashlib.sha256()
        counts=Counter()
        for i in range(999):
            r=random.Random(int(hashlib.sha256(f'W526|{arm}|{i}'.encode()).hexdigest(),16))
            x={}
            for k,orig in b.items():
                a=orig
                if arm=='N':
                    while True:
                        rest=list(orig[1:])
                        r.shuffle(rest)
                        a=[orig[0]]+rest
                        if all(a[j]!=a[j-1] for j in range(1,len(a))):
                            break
                x[k]=a
                h.update(bytes(a))
            mid=''
            for word in (['SAUNA','SYSTEM','ON'] if arm=='I' else ['SAUNASYSTEMON']):
                u=list(word)
                if arm!='N':
                    r.shuffle(u)
                mid+=''.join(u)
            v=score(x,mid)
            counts[str(v)]+=1
            h.update(mid.encode())
            h.update(bytes(v))
        checks[arm]=dict(hist=counts,sha256=h.hexdigest())
        if arm!='I':
            assert h.hexdigest()==primary[arm]['sha256'] and counts==primary[arm]['hist']
    checks['seconds']=time.monotonic()-start
    print(checks)
    (OUT/'replay.json').write_text(json.dumps(checks,indent=2)+'\n')

if __name__=='__main__':
    main()
