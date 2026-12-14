"""Portable replay of the most difficult keyword cells. Standard library
only. No native solver or import of W709, no unknown letters inferred.
"""
from pathlib import Path
from collections import defaultdict, Counter
import csv
import json
import re
import itertools
import time
import unicodedata

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'results/work/W742'
ALL=(1<<82)-1


def sources():
    for lang,title,extra in [('EN27','english_pg5186',''),('FI30','finnish_pg7000','ÅÄÖ')]:
        u=(ROOT/f'data/reference_texts/kalevala_{title}.txt').read_text(encoding='utf-8')
        alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+extra+' '
        text=re.sub('[^A-Z'+extra+']+',' ',unicodedata.normalize('NFC',u).upper()).strip()
        starts=[m.start() for m in re.finditer(r'[^ ]+',text) if m.start()+64<=len(text)]
        yield lang,(bytes(alpha.index(ch) for ch in text),starts)


def frames():
    panels={'east1':[], 'east4':[]}
    with (ROOT/'data/derived/trigrams.csv').open() as f:
        for r in csv.DictReader(f):
            if r['message'] not in panels:continue
            w=panels[r['message']]
            assert int(r['index'])==len(w)
            a,b,c=map(int,r['digits_base5'])
            w.append((5*a+b)*5+c)
    d=list(range(83));m=2147483647
    for step in range(1,83):
        s=234899046*pow(16807,step,m)%m
        i=83-step
        low,frac=divmod(i*s,m)
        j=low+(frac*2>m)
        d[i],d[j]=d[j],d[i]
        if step not in (9,82):continue
        for frame in (1,3):
            traces=[]
            for w in panels.values():
                prev=d[0] if frame==1 else 5
                y=[]
                for card in w[frame:frame+64]:
                    copy=d.copy()
                    copy.remove(prev)
                    y.append(copy.index(card))
                    prev=card
                traces.append(y)
            yield ('D9' if step==9 else 'D',frame),traces


def pools(src,starts,y,groups):
    # Each candidate is a list of dictionaries z -> name by key character.
    result=[]
    for i in starts:
        pools=[]
        for group in groups:
            owned={}
            for t in group:
                site=(y[t]+(src[i+t-1] if t else 0))%82
                x=src[i+t]
                if owned.setdefault(site,x)!=x:break
            else:
                occ=sum(1<<z for z in owned)
                byname=defaultdict(int)
                for z,x in owned.items():byname[x]|=1<<z
                pools.append((owned,occ,dict(byname)))
                continue
            break
        else:result.append((i,pools))
    return result


def joins(left,right):
    byclass=defaultdict(lambda:defaultdict(int))
    for j,(_,pools) in enumerate(right):
        for h,(sites,_,_) in enumerate(pools):
            for z,x in sites.items():byclass[h,z][x]|=1<<j
    common={k:sum(v.values()) for k,v in byclass.items()}
    for i,L in left:
        live=(1<<len(right))-1
        for h,(sites,_,_) in enumerate(L):
            for z,x in sites.items():
                key=h,z
                live&=~common.get(key,0)|byclass[key].get(x,0)
                if not live:break
            if not live:break
        while live:
            j,R=right[(live&-live).bit_length()-1]
            yield i,j,L,R
            live&=live-1


def domains(L,R,a,b):
    # Test translating b's sites onto a. For each b site all occupied
    # positions of a except its own name are forbidden destinations.
    A,B=L[a],R[a]
    both=A[1]|B[1]
    result=ALL
    for side in (L,R):
        for z,x in side[b][0].items():
            blocked=both&~(A[2].get(x,0)|B[2].get(x,0))
            result&=~((blocked>>z)|(blocked<<(82-z)))
            if not result:return 0
    return result


def contradiction(L,R,letters):
    n=len(letters);d={}
    # Directly enumerate each of the 82 translations. Do not rely on the
    # mask arithmetic above in verifying a three-class contradiction.
    for a,b in itertools.combinations(range(n),2):
        one=dict(L[a][0]);one.update(R[a][0])
        two=dict(L[b][0]);two.update(R[b][0])
        legal={v for v in range(82) if all(one.get((k+v)%82,x)==x for k,x in two.items())}
        assert legal and sum(1<<z for z in legal)==domains(L,R,a,b)
        d[a,b]=legal;d[b,a]={-z%82 for z in legal}
    for a,b,c in itertools.combinations(range(n),3):
        if not any((u+v)%82 in d[a,c] for u in d[a,b] for v in d[b,c]):
            return dict(triple=letters[a]+letters[b]+letters[c],
                        sizes=[len(d[a,b]),len(d[b,c]),len(d[a,c])])
    changed=True
    while changed:
        changed=False
        for a,b,c in itertools.permutations(range(n),3):
            old=d[a,c]
            d[a,c]=old&{(u+v)%82 for u in d[a,b] for v in d[b,c]}
            if not d[a,c]:return dict(triple=None)
            if old!=d[a,c]:changed=True
    raise AssertionError('no contradiction')


def main():
    before=time.process_time()
    src=dict(sources());traces=dict(frames())
    ref=json.loads((OUT/'patterns.json').read_text())
    rows=[];total=0
    for r in ref['cells']:
        word,phase=ref['groups'][r['group']][0]
        if word=='period8' or not r['counts'][1]:continue
        seq=(word*16)[phase:phase+64]
        letters=sorted(set(seq),key=lambda c:(-seq.count(c),c))
        groups=[[i for i,k in enumerate(seq) if k==v] for v in letters]
        seqs=[pools(*src[r['lang']],y,groups) for y in traces[r['deck'],r['frame']]]
        assert list(map(len,seqs))==r['local']
        pairs=list(itertools.combinations(range(len(groups)),2))
        tests=0;hard=[]
        for i,j,L,R in joins(*seqs):
            tests+=1
            if all(domains(L,R,a,b) for a,b in pairs):
                hard.append(dict(offsets=[i,j],**contradiction(L,R,letters)))
        assert tests==r['candidates']<=2000000 and len(hard)==r['counts'][1]
        rows.append(dict(word=word,phase=phase,deck=r['deck'],frame=r['frame'],
                         lang=r['lang'],tests=tests,hard=hard))
        total+=len(hard)
        if len(rows)%4==0:print(len(rows),total,time.process_time()-before,flush=True)
        if time.process_time()-before>=1500:raise TimeoutError
    assert total==56
    info=dict(cells=rows,triples=sum(bool(k['triple']) for r in rows for k in r['hard']),
              cpu=time.process_time()-before)
    (OUT/'triples.json').write_text(json.dumps(info,indent=1)+'\n')
    print(info['triples'],info['cpu'])


if __name__=='__main__':main()
