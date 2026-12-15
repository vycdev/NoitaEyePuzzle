"""Rebuild the four split scores, sampling streams and primary decisions from scratch."""
import sys
import csv
import json
import random
import struct
import time
import math
from fractions import Fraction
from pathlib import Path
sys.path.insert(0,'scripts/work/W796')
from independent import rounded,perm,mt
out=Path('results/work/W808')
tmp=Path('generated/work_W808')

def data(name):
    return json.loads((out/(name+'.json')).read_text())

def words(*k):
    return mt(random.Random('808/'+'/'.join(k)).getrandbits(64))

def raw():
    rows={s+str(i):[] for i in range(1,6) for s in ('east','west') if i<5 or s=='east'}
    with open('data/derived/trigrams.csv') as f:
        for record in csv.DictReader(f):
            r=rows[record['message']]
            assert int(record['index'])==len(r)
            r.append(int(record['digits_base5'],5))
    return list(rows.values())

def bitcount(x):
    return bin(x).count('1')

def prepare(rows):
    # Right shifts may cross panels. Restrict start bits separately for every gap.
    mask=[0]*83
    valid=[0]*6
    offset=0
    for row in rows:
        for j,g in enumerate(row[51:]):
            mask[g]|=1<<(offset+j)
        n=len(row)-51
        for d in range(2,13,2):
            valid[d//2-1]|=((1<<(n-d))-1)<<offset
        offset+=n
    eq=[v & sum(x & (x>>(2*i+2)) for x in mask) for i,v in enumerate(valid)]
    return mask,valid,eq

def count(pre,B):
    mask,valid,eq=pre
    r=[]
    for base in B:
        for group in (base[::2],base[:41]):
            plus=sum(mask[g] for g in group)
            digits=[0]*4
            seen=0
            for d in range(1,13):
                carry=plus>>(d-1)
                for k,v in enumerate(digits):
                    digits[k]=v^carry
                    carry&=v
                if d%2:continue
                i=d//2-1
                hit=valid[i]
                for k,v in enumerate(digits):
                    hit &= v if (d//2)>>k&1 else ~v
                first=hit&~seen
                seen|=hit
                r.extend(map(bitcount,(valid[i],hit,eq[i],hit&eq[i],first,first&eq[i])))
    return tuple(r)

def score(v):
    s=Fraction(0)
    for j in range(0,36,6):
        n,h,g,x,a,y=v[j:j+6]
        s+=x-Fraction(h*g,n)
    return s

def control():
    refs={}
    case=struct.Struct('<B144H')
    checks=data('practice')
    scale=checks['scale']
    with (out/'controls.tsv').open() as f:
        t={r['law']:r for r in csv.DictReader(f,delimiter='\t')}
    for lang in ('EN','FI'):
        for phase in ('reference','own','fixed'):
            series=[[] for _ in range(8)]
            for row in case.iter_unpack((tmp/(phase+lang+'.counts')).read_bytes()):
                cell=row[0]
                a=series[cell]
                idx=cell%2*2+(len(a)%4>=2)
                v=[score(row[j:j+36]) for j in range(1,145,36)]
                a.append(v[idx] if phase=='reference' else max(v))
            for cell,values in enumerate(series):
                name='-'.join((lang,'100' if cell>=4 else '50','c3' if cell%4>=2 else 'c1','D' if cell%2 else 'D9'))
                if phase=='reference':
                    ref=refs[name]=sorted(values)
                    assert len(ref)==4999
                    assert [int(t[name][k]) for k in ('min','cut','median')]==[ref[j]*scale for j in (0,49,2499)]
                else:
                    assert len(values)==500
                    flags=[x<refs[name][49] for x in values]
                    assert int(t[name][phase])==sum(flags)
                    if phase=='fixed':
                        for j,orientation in enumerate(('forward','backward')):
                            assert sum(flags[j::2])==int(t[name][orientation])
    assert checks['power']==all(int(v['own'])<=10 and int(v['fixed'])>=450 for v in t.values())
    return refs,scale,checks['power']

def audit():
    start=time.monotonic()
    refs,scale,power=control()
    print('control audit',round(time.monotonic()-start,3),flush=True)
    records={**data('batch')['data'],**data('eyes')['data']}
    assert len(records)==17
    for tag,rec in records.items():
        rows=raw()
        B=[rounded(0,j) for j in (9,82)]
        if tag.startswith('body'):
            pi=perm(83,words('batch',tag))
            rows=[[pi[g] for g in row] for row in rows]
        if tag.startswith('head'):
            pi=perm(74,words('batch',tag))
            B=[[b[x] for x in pi] for b in B]
        pre=prepare(rows)
        obs=count(pre,B)
        scores=[score(obs[i:i+36]) for i in range(0,144,36)]
        assert rec['scores']==[x*scale for x in scores]
        best=max(scores)
        ranks={k:1+sum(y<=best for y in v) for k,v in refs.items()}
        assert rec['lower']==ranks
        with (tmp/(tag+'.nulls')).open('rb') as f:
            assert f.read(288)==struct.pack('<144H',*obs)
            high=[]
            for kind,n in [('head',74),('body',83)]:
                stream=words(kind,tag)
                hits=0
                expected=data('nulls')[kind] if tag=='eyes' else None
                for i in range(1999):
                    pi=perm(n,stream)
                    if kind=='head':
                        b2=[[b[j] for j in pi] for b in B]
                    else:
                        # Applying pi to all emitted labels is equivalent to applying
                        # pi^-1 to every initial label, with the original rows retained.
                        inv=[0]*83
                        for j,z in enumerate(pi):inv[z]=j
                        b2=[[inv[g] for g in b] for b in B]
                    v=count(pre,b2)
                    assert f.read(288)==struct.pack('<144H',*v)
                    y=max(score(v[j:j+36]) for j in range(0,144,36))
                    hits+=y>=best
                    if expected is not None:assert expected[i]==y*scale
                high.append(hits+1)
            assert not f.read(1)
        assert high==rec['upper']
        decision='UNCLEAR'
        if power and max(high)<=20:decision='SIGNAL'
        elif power and max(ranks.values())<=50:decision='NOTHING'
        assert decision==rec['decision']
        print(tag,high,max(ranks.values()),decision,round(time.monotonic()-start,3),flush=True)
    (out/'audit.json').write_text(json.dumps(dict(seconds=round(time.monotonic()-start,3),
        checked_practice=16*5999,checked_menus=17*3999,checked_lag_rows=17*3999*24))+'\n')
if __name__=='__main__':audit()
