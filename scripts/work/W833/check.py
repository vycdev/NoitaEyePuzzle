"""Check W833 receipts without running research. Write per-frame index and file inventory."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import sys

OUT=Path('results/work/W833')
S=Path('scripts/work/W833')
assert __debug__
names=['eyes','comparisons','controls','single_check','phase_check','hole_check','delay_check',
       'forks','extra_check','uniform','all_edits','boundary','shape_check','shapes','short','superseded','all_tiny','regression','spaces']
names += [part+'_'+suffix for part in ('single','phase','hole','delay','extra')
          for suffix in ('eyes','comparisons')]
D={f:json.loads((OUT/(f+'.json')).read_bytes()) for f in names}
def digest(path):
    raw=Path(path).read_bytes()
    return dict(sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))

def verify(kind):
    main=D[kind]
    assert main['literal_distinct']==32
    assert main['inputs']==D['eyes']['inputs']
    inputs=main['inputs']
    for path in ['data/derived/messages.json','data/derived/trigrams.csv','results/work/W671/deck.json',
                 './data/reference_texts/kalevala_english_pg5186.txt','./data/reference_texts/kalevala_finnish_pg7000.txt',
                 'scripts/work/W721/w721lib.py','scripts/work/W709/w709lib.py']:
        assert digest(path)['sha256']==inputs[path]
    follow=[D[p+'_'+kind] for p in ('single','phase','hole','delay','extra')]
    assert not follow[-1]['capped']
    tags={'eyes'} if kind=='eyes' else {k+str(j) for k in ('heads','labels') for j in range(8)}
    t=[0.,0.]
    # Include the original, unchecked minimum calculation as well.
    old=D['superseded'][kind]
    assert all(t['minimum']>37 for cells in follow[2]['trials'].values() for t in cells.values())
    diff=[(tag,key) for tag,cells in old['trials'].items() for key,value in cells.items()
          if value!=follow[2]['trials'][tag][key]]
    print(kind,'corrected minimum changes',diff)
    for run in [main,old]+follow:
        assert set(run['trials'])==tags
        total=run['child_s']+run.get('timing',run)['cpu_s']
        native=[sum(c) for c in zip(*[v for k,v in run.items() if k.endswith('_cpu_s')])]
        for j in (0,1): t[j]+=total-native[1-j]
    print(kind,'upper CPU seconds per route',t)
    assert max(t)<(1800 if kind=='eyes' else 600)
    alone=Counter()
    for tag in sorted(tags):
        v=main['trials'][tag]
        assert v['distinct']==len(v['cells'])==36 and not v['complete']
        assert sum(v['legal_prefix'].values())==10368
        for other in follow: assert set(other['trials'][tag])==set(v['cells'])
        for key,cell in v['cells'].items():
            if kind=='eyes':
                assert cell['odd']==5
                for l in (27,30,37):
                    hist=cell[str(l)]
                    assert not hist['feasible'] and not hist['rows']
                    assert sum(hist['hist'])==847224 and hist['first']==l+1
                    assert len(hist['hist'])+l==hist['last']
            else:
                assert all(not q[0] and not q[1] for q in cell[:3])
            single,phase,hole,delay,extra=(run['trials'][tag][key] for run in follow)
            assert not single['hits'] and min(map(int,single['sizes']))>=31
            assert phase<9 and sum(hole['holes'])==847224 and hole['minimum']>37
            assert delay['survive']==0 and delay['last']<delay['h']
            assert extra==[0,0,0]
            alone.update(rows=sum(single['sizes'].values()),pairs=single['pairs'],
                         checked=delay['checked'],directions=42*1681*81)
    print(kind,alone)
    return t

def index():
    targets=D['eyes']['trials']['eyes']
    with (OUT/'literal.csv').open() as f: rows=list(csv.DictReader(f))
    assert Counter(str(x['legal_prefix']) for x in rows)==targets['legal_prefix']
    assert len({tuple(x[k] for k in ('cell','word','law','panel')) for x in rows})==10368
    assert all(x['bad_value'] and x['first_bad_c'] for x in rows)
    with (OUT/'index.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('cell pairs last27 last30 last37 E3_rows37 E3_independent_pairs phase_max min_alphabet last_delay_checked'.split())
        for key,v in targets['cells'].items():
            s,p,h,d=[D[t+'_eyes']['trials']['eyes'][key] for t in ('single','phase','hole','delay')]
            w.writerow([key,v['pairs'],v['27']['last'],v['30']['last'],v['37']['last'],
                        sum(s['sizes'].values()),s['pairs'],p,h['minimum'],d['last']])

def controls():
    assert len(D['regression']['cases'])==12
    assert all(c['minima']==[37,38] for c in D['regression']['cases'])
    small=D['all_tiny']
    for name in ('minimum','before_endpoints','raised_to','key_counts'):
        assert D['spaces']['six'][name]==small[name]
    assert sum(D['spaces']['ten']['minimum'])==10**10
    assert sum(D['spaces']['ten']['key_counts'])==10**10*2880*10**6
    assert sum(small['minimum'])==6**10
    assert sum(small['key_counts'])==6**10*288*6**6
    cases=D['controls']['practice']
    assert len(cases)==48 and all(x['trial']['37']['feasible'] for x in cases)
    boundary=D['boundary']['cases']
    assert len(boundary)==60 and all(x['original']['fit'] and not x['changed']['fit'] for x in boundary)
    assert all(x['original']['sizes'].keys()=={'37'} and x['changed']['sizes'].keys()=={'37'} for x in boundary)
    assert sum(D['phase_check']['plants'])==24*9
    for lang in ('EN','FI'):
        for k in '1234':
            sample=D['controls']['edits'][lang][k]['all']
            assert sample['n']==2000
            sweep=D['all_edits']['trials'][lang+k]['cases']
            for tag,item in sweep.items():
                expected=D['forks']['stats'][lang][k][tag]
                assert item['ranks_gone']==expected['vanish']
                assert item['total']==expected['total']==sum(map(sum,item['hist']))
                assert item['printed40']==item['ranks_gone']-item['hidden40']+item['transient40']
                assert item['quick']==sum(sum(hist[1:5]) for hist in item['hist'])
            assert sweep['SD']['transient40']==0
            assert D['uniform']['stats'][lang][k]['n']==2000
        both=[]
        for shape in ('E1','E4'):
            rows=D['shapes']['stats'][lang+shape]['counts']
            assert len(rows)==576
            for row in rows:
                assert all(0<=row[i+4]<=row[i]*(26 if lang=='EN' else 29)**(4 if shape=='E1' else 1)
                           for i in range(4))
            both.append({i for i,row in enumerate(rows) if sum(row[4:])})
        print(lang,'both shape indices',sorted(set.intersection(*both)))
    assert D['short']['practice']==[['NOITA','FIS']]

if __name__=='__main__':
    times={kind:verify(kind) for kind in ('eyes','comparisons')}
    index()
    controls()
    paths=[OUT/(n+'.json') for n in names]+[OUT/'index.csv',OUT/'literal.csv']
    sources=sorted(p for p in S.iterdir() if p.suffix in ('.py','.cpp','.hpp'))
    reused=[S.parent/n for n in ('W709/w709lib.py','W720/w720lib.py','W721/w721lib.py',
                                 'W733/shared.py','W733/controls.py','W735/w735lib.py')]
    inventory={str(path):digest(path) for path in paths+sources+reused}
    target=OUT/'manifest.json'
    target.write_text(json.dumps(dict(files=inventory,upper_cpu_s=times),indent=1)+'\n')
    sizes=[p.stat().st_size for p in paths+[target]]
    assert max(sizes)<1<<20 and sum(sizes)<5<<20
    print(len(sizes),'receipts, bytes',sum(sizes),'largest',max(sizes))
