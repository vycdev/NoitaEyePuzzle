"""Small independent receipt audit. Does not launch any experiment."""
import json
from pathlib import Path
from collections import Counter
import hashlib

DIR=Path('results/work/W819')
def read(name):return json.loads((DIR/(name+'.json')).read_bytes())
def histogram(h):return Counter({int(k):v for k,v in h.items()})

def run():
    for name,digest in read('inputs')['inputs'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest
    data=read('main')
    eye=data['eye']
    assert [v for v,h in eye['settings']]==[0]*4
    x,h=eye['printed']
    assert x==len({(p,q,b-a) for p,a,q,b,n,r in h})==12 and len(h)==18
    replay=read('replay')
    for lang in ('EN','FI'):
        for law in ('NC50','NC100'):
            g=lang+'-'+law
            v=read(g)
            assert len(v)==500
            assert all(t==i%4 and len(o)==4 and min(o)>=0 and max(o)<=44 and
                       s[t]>=sum(k>=20 for k in o) for i,(t,r,o,s,a,b) in enumerate(v))
            detected=Counter(sum(k>=20 for k in o) for t,r,o,s,a,b in v)
            assert detected==histogram(data['groups'][g]['detected'])
            power=detected[3]+detected[4]
            assert power==data['groups'][g]['power']==replay[g]['pass_power']>=400
            for j,part in enumerate(data['groups'][g]['settings']):
                assert part['passed'] is None and part['n']==125
                assert part['power']==sum(sum(k>=20 for k in row[2])>=3 for row in v[j::4])
            assert replay[g]['visible']=={'0':500}
            controls=[sum(any(x>=3 for x in z[j]) for z in v) for j in (4,5)]
            assert controls==data['groups'][g]['controls'] and max(controls)<=10
            assert all(max(s)==s[t] and s.count(max(s))==1 for t,r,o,s,a,b in v)
            for tag,count in [('short',500),('cap',1000)]:
                rows=read(tag+'-'+g)
                assert len(rows)==count
                for j,stats in enumerate(read(tag)[g]):
                    pos=0
                    for row in rows:
                        t=row[0]
                        scores=row[3+2*j]
                        pos+=row[j+1]>=3 and scores[t]>=13 and scores[t]>max(scores[:t]+scores[t+1:])
                    assert stats['power']==pos
                    assert stats['none']==sum(max(row[-1])>=13 for row in rows)
                    assert stats['foreign']==sum(max(row[4+2*j])>=13 for row in rows)
            r=read('scarcity')[g]
            for i,h in enumerate(r['hist']):
                assert sum(h.values())==4999
                assert r['lower_numerators'][i]==1+sum(n for v,n in h.items() if int(v)<=2)
    assert data['power'] and data['verdict']=='NOTHING'
    for tag in ('head','stream'):
        v=read(tag)
        assert len(v)==1999 and all(len(z)==4 for z in v)
        tail=2000-sum(all(y<0 for y in row) for row in v)
        assert tail==eye['null'][tag]['tail']==replay[tag]
        assert eye['null'][tag]['p']==tail/2000
        delay=read('delay-'+tag)
        assert sum(delay['hist'].values())==8194*999
        assert delay['tail']==1+sum(v>=2 for v,w,n in delay['wins'])
    assert read('limit0')['records']==read('limit1')['records']
    assert read('limit0')['best']==read('limit1')['best']==[39,36]
    broad=read('broad')['groups']
    assert len(broad)==48 and sum(z['total'] for z in broad)==131088
    assert sum(z['legal'] for z in broad)==65544
    assert all(z['legal']==(z['total'] if z['mode'][2]==82 else 0) for z in broad)
    rel=read('relax')['groups']
    assert [v['sha256'] for v in rel]==[v['sha256'] for v in broad if v['legal']]
    cases=read('candidates')['data']
    assert len(cases)==256 and sum(len(r[-1]) for r in cases)==2044
    scores=read('offsets')
    assert scores['groups']==24
    for j in range(2):
        counter=Counter()
        pairing=Counter()
        for row in rel:
            counter.update(row['disjoint'][j*3+2])
        for _,_,o in cases:
            if j:o=[x for x in o if min(x[1],x[3])>=50 and (not x[4] or 11<=x[4]<=34)]
            pairing[len({(p,q,b-a) for p,a,q,b,z in o})]+=1
        pairing[0]+=65544-len(cases)
        assert pairing==histogram(scores['panels'][j]['diagonals'][1])
        assert counter==scores['panels'][j]['pairing'][1]
    for mode in ('82W','82I','83W','83I'):
        assert read('geometry')[mode]['1'][1]['either']['count']==0
    compiled=read('compiled')['settings']
    assert len(compiled)==256
    for (mode,delay,opts),(m,d,a,b) in zip(cases,compiled):
        assert (mode,delay)==(m,d)
        narrow=[v for v in opts if min(v[1],v[3])>=50 and (not v[4] or 11<=v[4]<=34)]
        for r,pool in ((a,opts),(b,narrow)):
            freq=Counter((p,q,y-x) for p,x,q,y,z in pool)
            assert r['single']==len(pool) and r['diags']==len(freq)
            assert r['tried']==(len(pool)**2-sum(n*n for n in freq.values()))//2
            assert not r['distinct']
            for n,key in [(2,'pair_example'),(3,'triple_example')]:
                sample=r[key]
                if sample:
                    assert all(v in pool for v in sample)
                    assert len({(p,q,y-x) for p,x,q,y,z in sample})==n
    review=read('review')
    assert sum(r[3]['tried'] for r in compiled)==review['pairs']==2059
    assert sum(r[3]['triangles'] for r in compiled)==review['triples']==9114
    assert sum(r[3]['single']>0 for r in compiled)==review['packets']==33
    assert not any(r[3]['triple_example'] for r in compiled)
    tr=[r for r in compiled if r[2]['triple_example']]
    assert sum(r[2]['pairs']>0 for r in compiled)+len(tr)==review['unrestricted_examples']==71
    inter=read('intersection')
    assert inter['groups']==24 and inter['counts'][1:]==[{'0':65544}]*2
    assert inter['counts'][0]=={'0':65162,'1':379,'2':3}
    overlap=read('overlap')
    assert overlap['controls']==96 and overlap['late']['joint_triples'] is None
    for subset in ('full','late'):
        for name in ('pairs','joint_pairs','triples','joint_triples'):
            rec=overlap[subset][name]
            if rec is None:continue
            cost,_,placements=rec
            cells={(u,i+t) for p,x,q,y,z in placements for u,i in [(p,x),(q,y)] for t in range(44)}
            assert cost==88*len(placements)-len(cells)>0
    period=read('period')
    assert [(m,d) for m,d,_ in period['records']]==[(m,d) for m,d,_,_ in tr]
    assert [min(r['minima'][i] for m,d,r in period['records']) for i in range(2)]==[37,16]
    assert all(read('books')[lang]['hits']==0 for lang in ('EN','FI'))
    boundary=read('boundary')
    assert (boundary['controls'],boundary['settings'],boundary['groups'])==(32,65544,24)
    alias=read('aliases')
    assert alias['settings']=={'36':len(boundary['36']),'39':len(boundary['39']),'44':len(tr)}
    for w in ('39','36'):
        for r in boundary[w]:
            assert not r['hits'] and not r['coincidences']
            assert len({p for a in r['choices'] for p in (a[0],a[2])})==8
    assert alias['placements']==alias['cells']==alias['labelled']=={'36':1,'39':1,'44':9}
    assert len(alias['pairs'])==3 and all(not r['affected'] and r['same_cells'] for r in alias['pairs'])
    sizes=[p.stat().st_size for p in DIR.iterdir() if p.suffix=='.json']
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print('Checks passed. Files, maximum and total bytes:',len(sizes),max(sizes),sum(sizes))

if __name__=='__main__':run()
