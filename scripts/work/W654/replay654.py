"""Standard library replay. Run from repository root with no solver imports."""
import json
from hashlib import sha256
from pathlib import Path
from time import process_time

ROOT=Path("results/work")
OUT=ROOT/"W654"
def read(name): return json.loads((OUT/(name+".json")).read_text())

def digest(x):
    return sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def generate(text,key,m):
    """Emit by moving each labelled card independently, recording its path."""
    deck=key['deck']
    sites=key['sites']
    assert sorted(deck)==sorted(m)==list(range(83))
    assert 8<=sum(i!=x for i,x in enumerate(m))<=16
    assert len(set(sites))==len(sites)==27 and sites[26]==0
    assert set(sites)<=set(range(83)) and m.index(82) not in sites
    assert not set(sites)&{(x+1)%83 for x in sites}
    # Where the card in slot s goes next on each kind of step.
    plain=[(s-1)%83 for s in range(83)]
    space=[m.index(t) for t in plain]
    wires=[]
    evidence=[]
    assert len(text)==9
    for row in text:
        assert len(row)==36
        obs=[None]*36
        record=[None]*36
        for origin,g in enumerate(deck):
            pos=origin
            for j,t in enumerate(row):
                assert 0<=t<27
                if pos==sites[t]:
                    assert obs[j] is None
                    obs[j]=g
                    record[j]=[j,t,pos,origin,g]
                pos=(space if t==26 else plain)[pos]
        assert None not in obs
        wires.append(obs)
        evidence.append(record)
    return wires,evidence

def inflate(p,sig):
    if sig is None: return p['glyphs']
    unused=sorted(set(range(83))-{t for row in p['glyphs'] for t in row[:30]})
    a=[t if t<83 else unused[t-83] for t in sig]
    return [row[:30]+a[i*6:i*6+6] for i,row in enumerate(p['glyphs'])]

def recount(grids):
    # Recover the observation partition from scratch. Rebuild SAT event
    # hashes and compare the enlarged and truncated horizon decisions.
    sat={(i,x):(size,h) for i,x,size,t,h in read('sat')['runs']}
    primary=read('primary')['grids']
    omitted=read('omitted')['grids']
    horizons=read('horizons')['grids']
    total=dict(raw=0,pooled=0,wireTrials=0,expandedTrials=0,hits=0,gap=0,text=0,both=0)
    for i,p in enumerate(grids,1):
        a=primary[i-1]
        more=omitted[i-1]
        assert all(not clean and not hits for x,clean,hits,t in more['runs'])
        assert len(a['runs'])+len(more['runs'])==more['moves']
        rows={}
        for panel,row in enumerate(p['crib']):
            for j in range(30,36):
                short=tuple(row[:j]+row[j+1:])
                rows.setdefault((panel,short),[]).append(j)
        events={x:[] for x,size,t in a['runs']}
        for panel,gs,options in a['supports']:
            row=p['crib'][panel]
            short=tuple(row[:gs[0]]+row[gs[0]+1:])
            assert rows.pop((panel,short))==gs
            assert {x for x,g,t in options}=={a['rank']}
            assert all([a['rank'],g,row[g]] in options for g in gs)
            for x,g,t in options:
                assert 30<=g<=35 and 0<=t<=26
                events[x].append([panel,gs[0],g,t])
            texts={short[:g]+(t,)+short[g:] for x,g,t in options}
            gaps={g for x,g,t in options}
            assert len(gaps)==len({g%3 for g in gaps})
            total['raw']+=len(gs)
            total['pooled']+=1
            total['hits']+=len(options)
            total['wireTrials']+=len(a['runs'])*162
            total['expandedTrials']+=more['moves']*162
            total['gap']+=len(gaps)>1
            total['text']+=len(texts)>1
            total['both']+=len(gaps)==len(texts)==1
        assert not rows
        for x,size,t in a['runs']:
            assert len(events[x])==size
            assert sat[i,x]==(size,digest(sorted(events[x])))
        assert horizons[i-1]['full']['36']['clean']==[a['rank']]
    assert total==dict(raw=648,pooled=638,wireTrials=284472,expandedTrials=5021028,
                       hits=966,gap=17,text=59,both=569)
    return total

def main():
    start=process_time()
    grids=json.loads((ROOT/'W640/grids.json').read_text())
    assert digest(grids)=='cb7909ab500c26152dfbc2e6ec2ef9b6a1226ce7548a6d6a2235516d6a6c7c3e'
    scores=json.loads((ROOT/'W572/scores.json').read_text())['rows']
    horizon=json.loads((ROOT/'W572/horizons.json').read_text())['rows']
    moves={}
    for i in range(1,13):
        row=scores[str(i)]
        first=row['offers']
        assert digest(first)==read('primary')['grids'][i-1]['moveHash']
        allmoves={tuple(row['generator'])}
        for entry in horizon[str(i)]['fails']:
            m=row['generator'][:]
            for k,t in entry['delta']: m[k]=t
            allmoves.add(tuple(m))
        moves[i]=first+sorted(allmoves-set(map(tuple,first)))
        assert digest(moves[i])==read('omitted')['grids'][i-1]['moveHash']
    results=[]
    def audit(tag,i,z,preps,x,y,g,h,before,after,sig,left,right,support=None):
        p=grids[i-1]
        text=[row[:] for row in p['crib']]
        for panel,j,t in preps:
            assert j>=30
            text[panel][j]=t
        text[z][30:]=before
        alt=[row[:] for row in text]
        alt[z][30:]=after
        assert before[:g-30]+before[g-29:]==after[:h-30]+after[h-29:]
        if support is not None:
            assert {k for k,j,t in support if j==g}=={x}
            assert [x,g,before[g-30]] in support and [y,h,after[h-30]] in support
        actual,A=generate(text,left,moves[i][x-1])
        other,B=generate(alt,right,moves[i][y-1])
        assert actual==other==inflate(p,sig)
        edits=[[a,j,p['crib'][a][j],t] for a,r in enumerate(text) for j,t in enumerate(r) if t!=p['crib'][a][j]]
        results.append(dict(tag=tag,pair=i,panel=z,preparation=edits,ranks=[x,y],gaps=[g,h],
                        shifted=sum(t!=u for t,u in zip(before,after)),first=A[z][30:],second=B[z][30:],
                        wireDigest=digest(actual)))
    for row in read('primary')['grids']:
        d=row['examples']['text']
        _,z,j,g,_,x=d['index']
        audit('primary',row['pair'],z,[],row['rank'],x,j,g,d['original'],d['restored'],None,
              d['originalKey'],d['otherKey'])
    for tag,a in [('I',read('double')['witness'])]+[(name,d['witness']) for name in ['lock','interval','opposite']
              for d in read(name)['runs'].values() if d['witness']]:
        audit(tag,7,0,[(5,33,1)],a['source'],a['other'],a['trueGap'],a['gap'],a['before'],a['after'],
              a['sig'],a['keyA'],a['keyB'],a['support'])
    item=read('restore')['rows'][-1]
    a=item['witness']
    assert read('alloffers')['support']==a['support']
    audit('N',9,item['panel'],item['preps'],1,2,a['trueGap'],a['gap'],a['before'],a['after'],
          a['sig'],a['keyA'],a['keyB'],a['support'])
    for name in ('prepcross','tworotate2'):
        actual=read('verified_'+name)['rows']
        expected=[r for r in read(name)['rows'] if r[6]]
        assert len(actual)==len(expected)
        for d,row in zip(actual,expected):
            tag,z,x,y,_,_,(_,_,j,g,before,after,sig),*_ = row
            audit(name,2,z,[],x,y,j,g,before,after,sig,d['source'],d['other'],d['support'])
    for name,verify in [('anchoredpaths','anchoredverify'),('singlefresh','singleverify')]:
        z,x,y,*_,(j,g,before,after,sig)=read(name)['rows'][-1]
        d=read(verify)
        audit(name,2,z,[],x,y,j,g,before,after,sig,d['source'],d['other'],d['support'])
    for row in read('audit')['rivals']:
        i,x=row['pair'],int(row['rank'])
        r=read('global')['grids'][i-1]['rivals'][str(x)]
        p=grids[i-1]
        alt=[a[:] for a in p['crib']]
        for panel,j,old,t in r['edits']:
            assert alt[panel][j]==old
            alt[panel][j]=t
        cost=0
        for i0,cutsA,cutsB in row['cuts']:
            for a in cutsA:
                for b in cutsB:
                    assert [t for j,t in enumerate(p['crib'][i0][30:]) if j not in a]==r['shared'][i0]
                    assert [t for j,t in enumerate(alt[i0][30:]) if j not in b]==r['shared'][i0]
            cost+=len(cutsA[0])
        assert cost==r['minimum']
        assert generate(alt,r['key'],moves[i][x-1])[0]==p['glyphs']
        assert generate(p['crib'],row['originalKey'],scores[str(i)]['generator'])[0]==p['glyphs']
    pairs=len(results)+len(read('audit')['rivals'])
    receipt=dict(primary=recount(grids),cpu=process_time()-start,pairs=pairs,readings=pairs*648,columns=['clock','ID','site','origin','glyph'],rows=results)
    (OUT/'replay.json').write_text(json.dumps(receipt,separators=(',',':'))+'\n')
    print(pairs,receipt['readings'],receipt['cpu'])
if __name__=='__main__': main()
