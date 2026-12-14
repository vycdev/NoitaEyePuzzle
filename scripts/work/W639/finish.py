"""Cross-check compact receipts and serialize rectangular UTF-8 TSVs."""
import csv, hashlib, json
from pathlib import Path
from math import comb
from prepare639 import D,O,prior

def read(name):
    p=O/(name+'.tsv')
    header,*body=[s.split() for s in p.read_text().splitlines()]
    if name=='screen':
        header[-1]='coordinates'
        for row in body:
            row[8:]=[','.join(row[8:])]
            assert len(row[8].split(','))==int(row[7])
    assert all(len(row)==len(header) for row in body)
    with p.open('w') as f:
        csv.writer(f,delimiter='\t',lineterminator='\n').writerows([header,*body])
    return body

def main():
    raw=['inputs','lines','enlines']
    for name in raw:
        data=(D/name).read_bytes()
        meta=json.loads((O/(name+'.json')).read_text())
        assert len(data)==meta['bytes'] and hashlib.sha256(data).hexdigest()==meta['sha256']
    names=prior.names
    lengths=dict(zip(names,prior.lens))
    assert sum(lengths.values())==1018
    cols=read('screen')
    assert len(cols)==144
    assert len(read('plants'))==192
    assert len(read('failures'))==sum(int(c[7]) for c in cols)
    base={(l,a,i):int(n) for l,a,i,b,n,*_ in cols if b=='0'}
    assert len(base)==72 and sum(base.values())==36832316
    for series in ['erase','wordloss']:
        for lang in ['EN','FI']:
            t=read(series+lang)
            assert len(t)==72
            costs={}
            for l,a,p,j,n,v,*_ in t:
                assert int(n)==base[l,a,p] and l==lang and int(v)>0
                costs[a,p,j]=int(v)
            assert all(costs[a,p,'0']>=costs[a,p,'1'] for a,p,_ in costs)
    words=read('words')
    hits={(l,p,h,q,b):int(v) for l,p,h,q,b,n,v,*_ in words}
    assert len(hits)==288
    for l,p,h,q,b in hits:
        assert hits[l,p,h,q,b]<=hits[l,p,h,'1',b]<=hits[l,p,'occ','1','0']
        assert hits[l,p,h,q,b]<=hits[l,p,h,q,'0']
    sizes={(l,p):int(z) for l,p,n,cap,z,*_ in read('lengths')}
    assert len(sizes)==18
    for lang in ['EN','FI']:
        rows=read('breaks'+lang)
        vals={}
        for l,p,n,k,v,r,s,x,y in rows:
            assert int(n)==base[l,'I',p] and l==lang
            assert sum(t!='-1' for t in (x,y))<=int(k)
            assert all(t=='-1' or 0<int(t)<lengths[p] for t in (x,y))
            vals[p,k]=int(v)
        for p in names:assert sizes[lang,p]==vals[p,'0']>=vals[p,'1']>=vals[p,'2']
    c=read('closure')
    assert len(c)==360
    for d in 'IF':
        rows=read('damage'+d)
        count=0
        for p,a,n,v,m,u,w,x,y in rows:
            n,v,m,x,y=map(int,(n,v,m,x,y))
            if a=='two':
                if x>=0:
                    assert 0<=x<y<lengths[p] and n==v+1
                    assert n==comb(lengths[p],2)-comb(lengths[p]-x,2)+y-x
                else: assert n==v==comb(lengths[p],2)
            else:assert n==lengths[p]-(a=='gap')
            count+=n
            assert (m>29)==(v==n)
        print(d,'damage trials',count)
    rearr=read('reorder')
    assert len(rearr)==36
    minima={}
    for m,p,n,h,b,*_ in rearr:
        assert int(n)==base['FI','I',p] and (int(h)==0)==(int(b)>0)
        if m=='0':assert int(h)==hits['FI',p,'occ','1','0']
        minima[p,m]=int(b)
    for p in names:
        for a in ('2','3'):assert minima[p,'0']>=minima[p,'1']>=minima[p,a]
    for lang in ('EN','FI'):
        lines=read('linebanks'+lang)
        assert len(lines)==2
        for l,d,n,h,v,*_ in lines:
            assert l==lang and int(n)==base[l,d,'E3'] and int(v)==0
            if l=='FI':assert int(h)==0
    checkpoint=read('checkpoints')
    for offset in ('0','1'):
        history=[r for r in checkpoint if r[0]==offset]
        assert len(history)==(20 if offset=='0' else 14)
        assert all(r[2:4]==r[4:6] for r in history)
        assert all(int(x[2])<int(y[2]) for x,y in zip(history,history[1:]))
        assert history[-2][1:4]==('19 231861 21874' if offset=='0' else '13 141985 13720').split()
        rows=read('couplets'+offset)
        assert len(rows)==2
        for o,d,n,h,v,r,s,status,t in rows:
            assert o==offset and int(n)<=base['EN',d,'E3']
            if status=='complete':assert int(n)==base['EN',d,'E3'] and int(v)==0
            else:print('paired',o,d,status)
    for lang in ('EN','FI'):
        per=read('pieces'+lang)
        assert len(per)==8
        for l,a,p,n,h,k,*_ in per:
            assert l==lang and int(n)==base[l,a,p] and p in ('E2','W3')
            assert int(h)>=int(k)==0
    trans=read('transposition')
    assert len(trans)==72
    for l,a,p,n,h,v,t,r,s in trans:
        assert base[l,a,p]==int(n)
        assert (int(h)>0)==(int(v)>0)==(int(t)>0)
        assert int(v)<lengths[p]
    receipts=['checkpoints','screen','plants','failures','words','lengths','closure','damageI','damageF',
              'reorder','couplets0','couplets1','transposition']
    receipts += [f+l for f in ('erase','wordloss','breaks','linebanks','pieces') for l in ('EN','FI')]
    files=[O/(f+'.tsv') for f in receipts]+[O/(f+'.json') for f in raw+['shared','audit','independent']]
    sizes=[p.stat().st_size for p in files]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(len(files),'receipts, bytes total / largest',sum(sizes),max(sizes))
if __name__=='__main__':main()
