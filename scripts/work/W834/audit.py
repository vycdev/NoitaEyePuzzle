"""Cross-check compact W834 receipts, dominant conclusions, caps and size limits."""
from collections import Counter
import json
from hashlib import sha256
from pathlib import Path
import math
from replay import run as replay

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'results/work/W834'
GEN=ROOT/'generated/work_W834'
FILES="""tiny practice corners main literal counts slots_controls slots_eyes slots_compare
retry_controls retry_eyes retry_compare same_controls same_eyes same_compare
lengths_controls lengths_eyes periods joined departures
cards_controls cards_eyes cards_eyeslong cards_compare cards_comparelong
classes_controls classes_eyes classes_compare border_controls border_eyes
books_controls books_eyes books_compare panels_controls panels_eyes panels_compare
four_eyes four_compare sparse_controls sparse_eyes sparse_compare finish_sparse
origins_controls origins_eyes origins_retry origins_compare sharing_controls
sharing_eyes sharing_compare finish_compare finish_eyes""".split()
TEMP="""in/deck.json in/messages.json in/trigrams.csv in/kalevala_english_pg5186.txt
in/kalevala_finnish_pg7000.txt difference.hpp graph834.hpp sums strong weighted short word book""".split()


def meta(p):
    data=p.read_bytes()
    return dict(bytes=len(data),sha256=sha256(data).hexdigest())


def check_caps(data):
    if isinstance(data,dict):
        if 'splits' in data:
            z=data['splits']
            assert 0<= (max(z) if isinstance(z,list) else z) <= 2000000
        if data.get('status')=='no' and 'replay' in data:
            assert data['replay']==data['nodes']
        for z in data.values():
            check_caps(z)
    elif isinstance(data,list):
        for z in data:
            check_caps(z)


def main():
    assert __debug__
    data={name:json.loads((OUT/(name+'.json')).read_text()) for name in FILES}
    check_caps(data)
    totals=replay()
    main=data['main']
    assert len(main['split'])==36 and len(main['eyes'])==12
    assert len(main['comparisons'])==219
    expected={'eyes':(12,105,13,12),'R':(99,624,52,81),'B':(120,822,64,110)}
    for tag,counts in expected.items():
        picks={k:Counter(v) for k,v in main['totals'].items() if k.startswith(tag)}
        total=sum(picks.values(),Counter())
        assert len(picks)==(1 if tag=='eyes' else 8)
        assert total['literals']==len(picks)*768 and total['panels']==0
        assert tuple(total[k] for k in ('pass','word_yes','fixed_yes','clock_yes'))==counts
        assert total['pass']*11==total['word_yes']+total['word_edge']
        assert total['pass']==total['clock_yes']+total['clock_edge']
        assert total['pass']*8==total['fixed_yes']+total['fixed_edge']+total['fixed_cycle']
    cases={z['cid']:z for z in main['eyes']}
    literal=Counter(len(text) for tag,cid,l in data['literal'] for word,e,seq,c in l for text in seq)
    assert [literal[k] for k in range(8)]==[5136,1122,420,157,56,13,7,1]
    assert sum(literal.values())==6912==totals['prefixes']
    controls=sum((Counter(z) for z in data['tiny']['rows'].values()),Counter())
    assert sum(controls.values())-controls['split']==125936
    assert (controls['yes'],controls['edge'],controls['cycle'])==(58448,15069,52419)
    for name in ('practice','corners'):
        assert len(data[name]['rows'])==48
    rows=data['practice']['rows']
    assert sum(bool(z['literal']) for z in rows)==24
    assert all(len(z['tests'])==3 and all(t['status']=='yes' for t in z['tests']) for z in rows)
    for z in data['corners']['rows']:
        assert z['good']['status']=='yes' and z['bad']['status']=='cycle' and z['bad']['empty']==0
    counts=data['counts']['eyes']
    periods=data['periods']['eyes']
    allowed=0
    minbits=math.inf
    for cid,row in cases.items():
        key=str(cid)
        z=periods[key]
        table=counts[key]
        for n in range(1,z['T']+1):
            if n<=12:
                assigned=table[str(n)]
                assert assigned['count']==sum(table[str(k)]['primitive'] for k in range(1,n+1) if n%k==0)
                assert (assigned['primitive']>0)==(n not in z['bad'])
                if n>1:
                    assert (row['tests'][str(n)]['status']=='yes')==(assigned['count']>0)
                    allowed+=assigned['count']>0
            if n not in z['bad']:
                assert z['decisions'][str(n)][0]=='yes'
        minbits=min(minbits,min(math.log2(s['multiplicity']) for s in table.values() if s['count']))
        assert table['clock']['count']>0 and row['tests']['clock']['status']=='yes'
    assert minbits>2637 and allowed==105
    assert sum(len(v['bad']) for v in periods.values())==totals['-1']==58
    assert sum(len(v['decisions']) for v in periods.values())==1550
    for r in data['joined']['results'].values():
        assert r['status'] in ('no','edge')
    fixed=Counter()
    for tag,i,n,z in data['slots_eyes']['rows']:
        if isinstance(n,str):
            assert (z['status']=='no')==(cases[i]['tests'][n]['status']=='yes')
            fixed[z['status']]+=1
        elif n<=13:
            assert z['status']=='edge'
    assert fixed['no']==totals['fixed']==13
    same={(cid,n,e):z for _,cid,n,e,z in data['same_eyes']['rows']}
    splits=Counter()
    for (cid,n,e),z in same.items():
        splits[cid,n]+=z.get('splits',0)
    for cid,n,e,z in data['lengths_eyes']['rows']:
        assert same[cid,n,e]['status']=='cap'
        same[cid,n,e]=z
        splits[cid,n]+=z.get('splits',0)
    assert max(splits.values())<=2000000
    assert len(same)==1968
    first_unknown=[min(n for (i,n,sign),z in same.items() if sign==e and z['status']=='cap') for e in (1,-1)]
    assert first_unknown[0]>=49 and first_unknown[1]>=60
    assert all(z['status'] in ('prior','no','edge','cap') for z in same.values())
    for _,cid,n,z in data['cards_eyes']['rows']:
        assert z['status'] in ('no','edge')
        assert z.get('proved',0)*30==counts[str(cid)][str(n)]['count']
    for name in ('books','sparse'):
        assert all(z['status'] in ('no','edge','empty') for _,cid,n,z in data[name+'_eyes']['rows'])
    short_k=[]
    decisions={(i,l,k):z['status'] for _,i,l,k,z in data['classes_eyes']['details']}
    for _,i,summary in data['classes_eyes']['summary']:
        for name,(lo,hi) in summary.items():
            if name=='clock':
                continue
            if lo is None:
                assert cases[i]['tests'][name]['status']=='edge'
                continue
            assert lo==hi and decisions[i,name,lo]=='yes'
            for k in range(1,lo):
                assert (k==int(name) or decisions.get((i,'clock',k)) in ('no','edge') or
                        decisions.get((i,name,k)) in ('no','edge'))
            short_k.append(lo)
    assert len(short_k)==105 and min(short_k)==30
    revised={(i,l,mask):z for i,l,mask,z in data['four_eyes']['retries']}
    maxima=Counter()
    for tag,i,l,z in data['panels_eyes']['rows']:
        maximum=z['best']
        for mask in z['caps']:
            outcome=revised[i,l,mask]['status']
            assert outcome in ('yes','no')
            if outcome=='yes':
                maximum=max(maximum,bin(mask).count('1'))
        maxima[maximum]+=1
    assert maxima=={0:239,1:143,2:111,3:35}
    f=data['four_eyes']['counts']
    assert f['edge']+f['no']==48*11*126
    retry={(i,l):z for i,l,z in data['origins_retry']['rows']}
    offsets=Counter()
    for _,i,l,z in data['origins_eyes']['rows']:
        z=retry.get((i,l),z)
        assert z['status'] in ('edge','no')
        offsets.update(z.get('work',{}))
        offsets['within']+=z.get('within',0)
    assert sum(offsets[k] for k in ('early','multi','proof','within'))==48*sum(n**3 for n in range(2,13))
    sharing={}
    for mode in ('eyes','compare'):
        by={(tag,cid,n):z for tag,cid,n,z in data['sharing_'+mode]['rows']}
        for t,i,n,k,z in data['finish_'+mode]['rows']:
            old=by[t,i,n]
            idx=['word','tables'].index(k)
            assert old['status'][idx] in ('cap','skipped')
            old['status'][idx]=z['status']
            old['splits']+=z['splits']
            assert old['splits']<=2000000
        sharing[mode]=[Counter(v['status'][j] for v in by.values()) for j in range(3)]
        if mode=='eyes':
            assert Counter(n for (_,_,n),v in by.items() if v['status'][0]=='yes')=={11:4,12:18}
            assert [(r['yes'],r['no']+r['edge']+r['panel'],r['cap']) for r in sharing[mode]]==[
                (22,506,0),(0,514,14),(67,461,0)]
    timed={n:round(v['wall'],4) for n,v in data.items() if isinstance(v,dict) and 'wall' in v}
    cpu={n:round(v['cpu'],4) for n,v in data.items() if isinstance(v,dict) and 'cpu' in v}
    for limit,receipts in [(240,'slots_eyes retry_eyes'),(480,'same_eyes lengths_eyes'),
                           (1000,'cards_eyes cards_eyeslong'),(450,'classes_eyes border_eyes'),
                           (450,'panels_eyes four_eyes'),(440,'sharing_eyes finish_eyes')]:
        assert sum(cpu[n] for n in receipts.split())<=limit
    receipts={n:meta(OUT/(n+'.json')) for n in FILES}
    generated={n:meta(GEN/n) for n in TEMP}
    manifest=dict(files=receipts,generated=generated,elapsed_seconds=timed,cpu_seconds=cpu,
                  independent_replay=totals,panels=maxima,origins=offsets,sharing=sharing,
                  regenerate='See notes/work/WORK_W834.md, What was run')
    path=OUT/'manifest.json'
    path.write_text(json.dumps(manifest,sort_keys=True,indent=1)+'\n')
    sizes=[path.stat().st_size]+[x['bytes'] for x in receipts.values()]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print('Checks passed.',totals,sharing)
    print('Files, total bytes, maximum',len(sizes),sum(sizes),max(sizes))


if __name__=='__main__':
    main()
