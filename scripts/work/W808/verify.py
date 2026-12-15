"""Recalculate follow-up ranks and verify compact receipts against generated records."""
from pathlib import Path
import math
import struct
import csv
import json
import hashlib
import time

OUT=Path('results/work/W808')
TMP=Path('generated/work_W808')
def read(name):
    return json.loads((OUT/(name+'.json')).read_text())

def rows(name):
    with (OUT/(name+'.tsv')).open() as f:
        return list(csv.DictReader(f,delimiter='\t'))

def receipt(file):
    h=hashlib.sha256()
    with file.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):
            h.update(b)
    return dict(sha256=h.hexdigest(),bytes=file.stat().st_size)

lags=[559,541,523,505,487,469]
den=math.prod(lags)
assert den==read('practice')['scale']
def values(v):
    score=[]
    for i in range(0,144,36):
        accum=0
        for j,n in enumerate(lags):
            k=i+6*j
            N,H,G,J,a,b=v[k:k+6]
            assert N==n and 0<=b<=a<=H and 0<=J-b<=H-a and 0<=G-J<=n-H
            accum+=J*den-H*G*(den//n)
        score.append(accum)
    return score

def check(ref,own,fixed,obs):
    dist=sorted(ref)
    assert len(dist)==4999 and len(own)==len(fixed)==500
    r=1+sum(s<=obs for s in dist)
    a,b=[sum(t<dist[49] for t in sample) for sample in [own,fixed]]
    return r,a,b,int(a<=10 and b>=450),dist[49],dist[2499]

def compare(row,res):
    assert [int(row[k]) for k in ('rank','own','fixed','power','cut','median')]==list(res)

def extended(lang,obs,names):
    series={}
    for phase in ('ref','own','fixed'):
        v=[[] for _ in range(40)]
        for cell,*u in struct.iter_unpack('<B144H',(TMP/('ext'+phase+lang+'.counts')).read_bytes()):
            s=values(u)
            v[cell].append(s[2*(cell&1)+int(len(v[cell])%4>=2)] if phase=='ref' else max(s))
        series[phase]=v
    for i,row in enumerate(rows('extended'+lang)):
        assert int(row['k'])==[2,3,4,6,8][i//8] and row['law']==names[i%8]
        result=check(*(v[i] for v in series.values()),obs)
        assert [int(row[k]) for k in ('rank','own','fixed','power','cut01','median')]==list(result)
        assert int(row['cut002'])==sorted(series['ref'][i])[9]

def matched(lang,obs,names):
    series={}
    for phase in ('ref','own','fixed'):
        v=[[[] for _ in names] for _ in range(2)]
        for c,early,i,*u in struct.iter_unpack('<BBB144H',(TMP/('matched'+lang+phase+'.counts')).read_bytes()):
            s=values(u)
            G=sum(u[2:36:6])
            assert all(G==sum(u[k+2:k+36:6]) for k in range(36,144,36))
            assert i==len(v[1][c])%4
            pair=(s[2*(c&1)+int(i>=2)],max(s))
            if G==45:v[1][c].append(pair)
            if early:v[0][c].append(pair)
        series[phase]=v
    for row in rows('matched'+lang):
        c=names.index(row['law'])
        i=int(row['conditioned'])
        if row['reference']=='UNKNOWN':
            assert [len(v[i][c]) for v in series.values()]!=[4999,500,500]
            continue
        a,b,d=[v[i][c] for v in series.values()]
        compare(row,check([x[row['reference']=='max'] for x in a],[x[1] for x in b],[x[1] for x in d],obs))

def affine():
    obj=read('affine')
    refs={}
    for lang in ('EN','FI'):
        data={}
        for phase in ('reference','own','fixed'):
            series=[[] for _ in range(4)]
            for r in (TMP/('aff'+phase+lang+'.tsv')).read_text().splitlines():
                c,rule,ori,x,y,j,ties=map(int,r.split())
                assert 0<=rule<6806 and 0<=j<6806 and x<=y
                series[c].append((x,y))
            data[phase]=series
        for c,row in enumerate([r for r in rows('affine_controls') if r['law'].startswith(lang)]):
            a,b,d=[v[c] for v in data.values()]
            raw,ref=map(sorted,zip(*a))
            assert len(ref)==4999 and len(b)==len(d)==500
            assert ref[49]==int(row['cut']) and ref[2499]==int(row['median'])
            assert [sum(y<ref[49] for x,y in vs) for vs in (b,d)]==[int(row['own']),int(row['fixed'])]
            refs[row['law']]=(raw,ref)
    for tag,rec in obj['data'].items():
        y=rec['best']
        for k,r in refs.items():
            assert rec['lower'][k]==[1+sum(x<=y for x in seq) for seq in r]
        if tag=='eyes':
            assert rec['upper_numerators']==[1+sum(x>=y for x in a) for a in rec['arms']]
        else:assert rec['upper_numerators']==[3,3]
    for row in rows('margin'):
        dist=[]
        for phase in ('ref','own','fixed'):
            v=[]
            for l in (TMP/('margin'+phase+'.tsv')).read_text().splitlines():
                f,x,y,_,_=map(int,l.split())
                if f==int(row['frame']):v.append((x,y))
            dist.append(v)
        raw,ref=map(sorted,zip(*dist[0]))
        assert len(raw)==49999 and len(dist[1])==len(dist[2])==5000
        obs=obj['data']['eyes']['best']
        assert [1+sum(x<=obs for x in d) for d in (raw,ref)]==[int(row['splitRank']),int(row['maxRank'])]
        for field,v,j in [('own',1,500),('fixed440',2,440),('fixed500',2,500),('fixed560',2,560)]:
            assert sum(y<ref[j-1] for x,y in dist[v])==int(row[field])

def positive(lang,names):
    primary={r['law']:r for r in rows('controls')}
    for phase in ('own','fixed'):
        tally=[[0]*7 for _ in names]
        for r in (TMP/('positive'+phase+lang+'.tsv')).read_text().splitlines():
            c,*v=map(int,r.split())
            best=max(v[:4])
            h,a,b,d=v[4:]
            assert (h==1999 or a==20) and (b==1999 or d==20)
            t=tally[c]
            low=best<int(primary[names[c]]['cut'])
            for j,x in enumerate((a<20,d<20,max(a,d)<20,low,max(a,d)<20 and low,h+b,1)):
                t[j]+=x
        for row in rows('positive'+lang):
            if row['phase']!=phase:continue
            v=tally[names.index(row['law'])]
            assert v==[int(row[k]) for k in ('head','body','upper','lower','both','draws')]+[500]
            assert row['lower']==primary[row['law']][phase]

def copies(lang,obs,names):
    series={}
    for phase in ('ref','own','fixed'):
        v=[[] for _ in range(8)]
        for cell,*u in struct.iter_unpack('<B144H',(TMP/('copies'+phase+lang+'.counts')).read_bytes()):
            s=values(u)
            v[cell].append(s[2*(cell&1)+int(len(v[cell])%4>=2)] if phase=='ref' else max(s))
        series[phase]=v
    for i,row in enumerate(rows('copies'+lang)):
        assert row['law']==names[i]
        compare(row,check(*(v[i] for v in series.values()),obs))

def rare(obs,names):
    def cases(tags):
        v=[]
        limit=min(read('natural'+tag)['proposals'] for tag in tags)
        for t,tag in enumerate(tags):
            counts=[0]*4
            exact=[0]*4
            for j,c,*u in struct.iter_unpack('<IB144H',(TMP/('natural'+tag+'.counts')).read_bytes()):
                s=values(u)
                g=sum(u[2:36:6])
                assert 42<=g<=48
                counts[c]+=1
                exact[c]+=g==45
                if j<limit:v.append((2*j+t,c,g,s[2*(c&1)],max(s)))
            assert counts==read('natural'+tag)['band'] and exact==read('natural'+tag)['exact']
        return sorted(v)
    signed=cases(['A','B'])
    fixed=cases(['fixed'])
    for row in rows('natural'):
        c=names.index(row['law'])-4
        a,b=[[r for r in v if r[1]==c and (r[2]==45 or row['exact']=='0')] for v in (signed,fixed)]
        assert [len(a),len(b)]==[int(row['available']),int(row['fixed_available'])]
        if len(a)<999:
            assert row['rank']=='UNKNOWN'
            continue
        j=3 if row['compare']=='split' else 4
        ref=sorted(x[j] for x in a[:999])
        assert int(row['rank'])==1+sum(x<=obs for x in ref)
        assert [int(row[k]) for k in ('cut','median')]==[ref[9],ref[499]]
        for x,k in [(a[999:1499],'own'),(b[:500],'fixed')]:
            if len(x)==500:assert int(row[k])==sum(t[4]<ref[9] for t in x)
            else:assert row[k]=='UNKNOWN'

def wide():
    obj=read('wide')
    assert obj['den']==math.lcm(*(811-9*d for d in range(2,25,2)))
    target=obj['data']['eyes']
    assert target['maximum']==max(map(sum,target['parts']))
    assert target['upper']==[1+sum(x>=target['maximum'] for x in vs) for vs in target['arms']]
    dist={}
    for lang in ('EN','FI'):
        names=[r['law'] for r in rows('controls') if r['law'].startswith(lang)]
        for phase in ('ref','own','fixed'):
            series=[[] for _ in range(40)]
            with (TMP/('wide'+phase+lang+'.tsv')).open() as f:
                for line in f:
                    c,x,y,a,b,d=map(int,line.split())
                    assert a+b+d==x and x<=y
                    series[c].append(x if phase=='ref' else y)
            for i,v in enumerate(series):
                dist.setdefault(((2,3,4,6,8)[i//8],names[i%8]),[]).append(v)
    for r in rows('wide'):
        a,b,c=dist[int(r['k']),r['law']]
        z=check(a,b,c,target['maximum'])
        assert list(z)==[int(r[k]) for k in ('rank','own','fixed','power','cut01','median')]
        assert sorted(a)[9]==int(r['cut002'])

def fresh(lang):
    meta=read('fresh_target'+lang)
    windows=meta['windows']
    assert meta==read('fresh_targetEN')
    names=[r['law'] for r in rows('controls') if r['law'].startswith(lang)]
    checks=rows('fresh'+lang)
    assert len(checks)==64
    data={}
    for phase in ('ref','own','fixed'):
        values=[[[] for _ in windows] for _ in range(16)]
        with (TMP/('fresh'+phase+lang+'.tsv')).open() as f:
            for line in f:
                cell,*v=map(int,line.split())
                for arr,x in zip(values[cell],v):arr.append(x)
        data[phase]=values
    for row in checks:
        j=windows.index([int(row['start']),int(row['limit'])])
        c=(int(row['k'])-3)*8+names.index(row['law'])
        obs=max(meta['scores'][j])
        a,b,d=[v[c][j] for v in data.values()]
        a.sort()
        assert len(a)==19999 and len(b)==len(d)==2000
        assert int(row['rank'])==1+sum(x<=obs for x in a)
        assert [int(row[k]) for k in ('cut','median')]==[a[199],a[9999]]
        x,y=[sum(z<a[199] for z in group) for group in (b,d)]
        assert [x,y,int(x<=40 and y>=1800)]==[int(row[k]) for k in ('own','fixed','power')]

def crosscheck(manifest):
    for lang in ('EN','FI'):
        for phase in ('reference','own','fixed'):
            name=phase+lang
            for label,info in [(name+'.bin',read('draws'+lang)[phase]),(name+'.counts',read('practice')['info'][name]),
                          ('aff'+name+'.tsv',read('affine'+lang)[phase])]:
                assert all(manifest[label][k]==info[k] for k in ('sha256','bytes'))
        for phase in ('ref','own','fixed'):
            for tag,suffix in [('extended','.counts'),('copies','.counts'),('matched','.counts'),('wide','.tsv'),('fresh','.tsv')]:
                base=('ext' if tag=='extended' else tag)
                name=base+(lang+phase if base=='matched' else phase+lang)
                assert all(manifest[name+suffix][k]==read(tag+lang)[phase][k] for k in ('sha256','bytes'))
        for phase in ('own','fixed'):
            assert all(manifest['positive'+phase+lang+'.tsv'][k]==read('positive'+lang)[phase][k] for k in ('sha256','bytes'))
    for tag in ('A','B','fixed'):
        assert all(manifest['natural'+tag+'.counts'][k]==read('natural'+tag)[k] for k in ('sha256','bytes'))
    for tag,obj in {**read('eyes')['data'],**read('batch')['data']}.items():
        assert all(manifest[tag+'.nulls'][k]==obj[k] for k in ('sha256','bytes'))

def main():
    tic=time.monotonic()
    obs=max(read('eyes')['data']['eyes']['scores'])
    for lang in ['EN','FI']:
        names=[r['law'] for r in rows('controls') if r['law'].startswith(lang)]
        extended(lang,obs,names)
        matched(lang,obs,names)
        positive(lang,names)
        copies(lang,obs,names)
        fresh(lang)
        if lang=="EN":rare(obs,names)
    wide()
    affine()
    manifest={p.name:receipt(p) for p in TMP.iterdir() if p.suffix in {'.counts','.bin','.tsv','.trace','.nulls'} and p.is_file()}
    crosscheck(manifest)
    print(len(manifest),sum(r['bytes'] for r in manifest.values()))
    obj=dict(seconds=round(time.monotonic()-tic,3),bulk=manifest)
    (OUT/'verified.json').write_text(json.dumps(obj,separators=(',',':'))+'\n')
    sizes=[p.stat().st_size for p in OUT.iterdir()]
    print(len(sizes),max(sizes),sum(sizes),obj['seconds'])
    assert max(sizes)<1<<20 and sum(sizes)<5<<20

if __name__=='__main__':main()
