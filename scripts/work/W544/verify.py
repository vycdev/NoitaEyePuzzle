"""Replay controls through the main loop, audit saved tables and count pool patterns."""
import itertools
import json
import random
import tempfile
import time
from collections import Counter
from pathlib import Path
import screen
from screen import OUT, BULK, V, digest, eyes, pairs, write
from replay import parse, encode, canonical
from classfree import ref


def read(name):
    return json.loads((OUT/(name+'.json')).read_text())


def controlled(ys):
    results=[]
    for h,s in enumerate(('ENV','ENC','FIV','FIC')):
        runs=list(parse(s[:2]))
        for c in range(6):
            rng=random.Random(int(digest(f'W544|late-{s}|{c}'.encode()),16))
            n=len(ys[(6*h+c)%9])
            r=rng.randrange(50)
            tags=runs[r]
            for i in range(rng.randrange(len(tags)-300),len(tags)-140):
                t=encode(tags[i:i+135],s[-1])[:n]
                if t[-1]!='V':
                    break
            assert len(t)==n and t[-1]!='V'
            tags=tags[i:i+135]
            seq=[4*ord(ch)+j for ch,j in tags]
            alphabet=rng.sample([x for x in range(83) if x!=66],82)
            table=dict(zip(dict.fromkeys(t),alphabet))
            y=[table[x] for x in t]
            for j in range(n-2,n//2,-1):
                bad=y[:]
                bad[j],bad[-1]=bad[-1],bad[j]
                if all(a!=b for a,b in zip([66]+bad,bad)) and pairs(t,bad)[0]<n:
                    break
            assert pairs(t,bad)[0]<n and Counter(bad)==Counter(y)
            cut=1+max(k for k,x in enumerate(t) if x=='V')
            with tempfile.TemporaryDirectory(dir=BULK) as root:
                screen.BULK=Path(root)
                a=screen.scan([seq],[y,bad,y[:cut]],s)
                raw=(Path(root)/(s+'.bin')).read_bytes()
                screen.BULK=BULK
            assert [0,1,0] in a['fits'] and [1,1,0] not in a['fits']
            assert list(raw[:6])==[n,253,*pairs(t,bad),cut,254]
            results.append([s,r+1,i,n,*pairs(t,bad),cut])
    return results


def main_results(ys):
    audit=read('audit')
    roles=read('roles')
    summary={}
    for s in audit:
        d=read(s)
        raw=(BULK/(s+'.bin')).read_bytes()
        assert d['bytes']==len(raw) and d['sha256']==digest(raw)
        assert not d['fits'] and sum(audit[s].values())==len(raw)//2
        runs=list(parse(s[:2]))
        z=0
        rows=[]
        for h,y in enumerate(ys):
            lengths=raw[2*h::18]
            assert Counter(lengths)=={int(k):v for k,v in d['hist'][h].items()}
            j,r,i,k,dangling=d['best'][h]
            assert max(lengths)==j and lengths.index(j)==sum(map(len,runs[:r-1]))+i
            t=encode(runs[r-1][i:i+135],s[-1])
            assert pairs(t,y)==(j,k) and (t[j-1]=='V')==dangling
            assert sum(roles[s]['panels'][h][:3])==len(lengths)
            rows.append([j,r,i,k,'token' if t[k]==t[j] else 'glyph'])
            z+=len(lengths)
        assert z*2==len(raw)
        summary[s]=rows
    return summary


def patterns():
    g=read('pool')
    local=read('local')
    assert local[:10]==local[10:]
    assert g[10]==local[0][:4]
    report={40:[],44:[]}
    for lang in ['EN','FI']:
        runs=list(parse(lang))
        for mark in [0,1]:
            all44=set()
            all40=set()
            for tags in runs:
                for i in range(len(tags)-39):
                    p=canonical(ref(tags,i,mark,44))
                    all40.add(p[:40])
                    if len(p)==44:
                        all44.add(p)
            report[40].append(len(all40))
            report[44].append(len(all44))
            print(lang,mark,len(all40),len(all44),flush=True)
    assert report[40]==g[0] and report[44]==g[10]
    return report


if __name__=='__main__':
    tic=time.perf_counter()
    ys=eyes()
    a=controlled(ys)
    b=main_results(ys)
    print('late',min(r[4] for r in a),time.perf_counter()-tic,flush=True)
    write('verification',dict(late=a,witnesses=b,patterns=patterns()))
    print(time.perf_counter()-tic)
