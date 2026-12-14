"""Quick consistency checks for compact results from repo root. No C++ needed."""
from source import *
from scan import inverse
from replay import csv_rows
from anchor import common
from collections import defaultdict

def get(n):
    return json.loads((OUT/(n+'.json')).read_text())

def main():
    arms,lines,d,nxt=roster()
    seq=encode(lines)
    X=physical()[0]
    assert list(map(list,X))==csv_rows()
    Q=get('pairs')
    assert Q['hash']==hashlib.sha256(K.read_bytes()).hexdigest()
    assert Q['arms']==json.loads(json.dumps(arms))
    P=get('primary')
    T=get('local')
    assert len(T)==len(lines)==get('replay')['ids']
    assert sum(sum(row['hist'].values()) for row in T.values())==get('replay')['distinct_starts']
    for i,pat in seq.items():
        w=''.join(pat)
        r=T[str(i)]
        assert sum(r['hist'].values())==sum(len(x)+1-len(w) for x in X)
        assert not r.get('full') and r['best']<len(pat[0])
        p,s=r['first']
        assert pair(w,X[p][s:])[0]==r['best']
    for arm,ps in arms.items():
        p=P[arm]
        assert p['hits']==[] and p['nulls']==[1,1]
        assert len(p['plants'])==24
        assert p['totals']['localProduct']==0
        for n in [0,1]:
            loc={item[n] for item in ps}
            assert p['sides'][n]['unique']==len(loc)
            assert all(len(''.join(seq[i]))>=20 for i in loc)
            offsets=set()
            for i,j,z,h,q,t,token,count in p['plants']:
                a,b=[''.join(seq[v]) for v in (i,j)]
                assert b.count(token)==count and token in a and z!=q
                length=len(X[[z,q][n]])-len((a,b)[n])
                pos=[h,t][n]
                offsets.add('first' if not pos else 'last' if pos==length else 'middle')
            assert len(offsets)==3
        for i,j in ps:
            assert d[i][0]==4 and d[j][0]!=4
            assert ''.join(lines[i][1])!=''.join(lines[j][1])
            a,b=lines[i][0],lines[j][0]
            assert len(common(a,b))>=12
            if arm=='exact':assert ''.join(a)==''.join(b)
            else:assert len(a)==len(b) and sum(x!=y for x,y in zip(a,b))==1
        L=get('links')[arm];C=get('linkcheck')[arm]
        assert L['align']==C['align'] and L['hist']==C['hist'] and len(L['qual'])==C['qual']
        assert sum(L['align'].values())==sum(get('erasure')[arm]['hist'].values())==p['totals']['menu']
        assert sum(L['hist'].values())==sum(v for k,v in L['align'].items() if int(k)>=8)
        assert len(L['qual'])==sum(v for k,v in L['hist'].items() if int(k)>=12)
        assert get('quota')[arm]['minimum']==get('quotacheck')[arm]['bound']
        for n in [1,2]:
            cap=get('capacity')[arm][str(n)]['counts']
            spaced=get('spaced')[arm+str(n)]['counts']
            assert sum(cap.values())==len(ps)*72
            assert cap['1']+cap['2']==spaced['0'] and len(spaced)==1
        b=get('context')[arm]['counts']
        assert b['anchors']==get('split')[arm+'1']['counts']['both']
        e=get('separators')[arm]
        assert b['anchors']==e['unspaced']
        assert b.get('full',0)==sum(y for key,y,_ in e['hist'] if key[3])
        e['hist']=[v[:2] for v in e['hist']]
        assert e==get('sepcheck')[arm]
    A=get('replace');B=get('wildcheck')
    assert all(A[k]==B[k] for k in ['counts','lengths'])
    assert len(set(map(tuple,B['coords'])))==len(get('lexicon')['examples'])
    for i,p,q,ex in A['first'].values():
        r,s,t,z,a,b,u,v=ex
        left=X[r][s:s+p]+X[r][t-q:t]
        right=X[z][a:a+p]+X[z][b-q:b]
        assert r!=z and pair(u+v,left+right)[0]==len(u+v)
    H=get('surrogates')
    for tag in ['N','head','text']:
        y=H[tag]
        assert len(y['draws'])==999
        assert Counter(str(r[1]+r[4]) for r in y['draws'])==y['hist']
        assert (1000-y['hist']['0'])/1000==y['p']
    V=get('versecheck')
    assert V['rows'][0][:2]==[V['summary']['full'],V['summary']['extra']]
    assert len(V['hits'])==sum(n for a in arms for k,n,w in get('separators')[a]['hist'])
    assert V['tails']==[sum(r[k]>=V['rows'][0][k] for r in V['rows'])/1000 for k in [0,1]]
    synth=get('plantall')
    for arm,ps in arms.items():
        trials=synth[arm]
        ch=trials['counts']
        alias=get('aliases')[arm]['counts']
        assert ch['sources']==alias['sources']==len(ps)-P[arm]['totals']['pairsWithEqualSeam']
        assert ch['cases']==ch['positivePackets']==72*ch['sources']
        assert ch.get('positivesameLetters',0)==72*alias['extra']
        assert not ch.get('positiveotherText',0) and not alias['otherText']
        assert not alias['unusedHits'] and not alias['AonlyHits']
        for k in ['positive','broken']:
            assert sum(v for tag,v in trials['hist'].items() if tag.startswith(k))==ch['cases']
            assert sum(int(tag[len(k):])*v for tag,v in trials['hist'].items() if tag.startswith(k))==ch[k+'Hits']
    print('W660 receipts agree:' ,sum(P[a]['totals']['menu'] for a in arms),'placements')
if __name__=='__main__':main()
