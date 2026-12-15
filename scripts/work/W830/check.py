"""Run after the saved decisions. Check all product counts, packet and route coverage."""
import hashlib
import json
from pathlib import Path
import sys
from itertools import product

OUT=Path(__file__).resolve().parents[3]/'results/work/W830'
RECEIPTS=set()
def load(name):
    RECEIPTS.add(name+'.json')
    return json.loads((OUT/(name+'.json')).read_text())

def digest(v):
    return hashlib.sha256(v).hexdigest()

def validate():
    arms=[f'{arm}{i}' for arm in ('labels','head') for i in range(8)]
    tiers=[(24,20),(40,40),(64,64)]
    inputs=load('inputs')
    names=set(inputs['menu'])
    assert len(names)==12
    sizes={a:b['starts'] for a,b in inputs['books'].items()}
    assert sizes=={'27':145983,'30':71536}
    cells={a+'/'+m+'/c'+str(f) for a,m,f in product(sizes,names,[1,3])}
    sub={k for k in cells if '.12' in k}
    times={}
    def add(kind,target,r,cpu):
        row=times.setdefault(kind,[[0.,0.],[0.,0.]])
        row[int(target)][r]+=cpu

    main=load('screen')
    spacing=load('spacing32')
    spaces=load('space')
    assert set(main)==set(spacing['packets'])==set(spaces['packets'])==set(arms+['matched','full'])
    total=0
    for tag in main:
        full=tag=='full'
        target=tag not in arms
        panel=main[tag]
        mask=spacing['packets'][tag]
        assert set(panel['cells'])==set(mask['cells'])==cells
        for r in range(2):
            add('main',target,r,panel['cpu'][r])
            add('spacing',target,r,mask['cpu'][r])
        add('space',target,0,spaces['packets'][tag]['cpu'])
        length=0
        for k,(local,joins,tried,work) in panel['cells'].items():
            n=sizes[k[:2]] if full else 1000
            length+=2*n
            if full: total+=n*n
            for j,(best,count,hit,hist) in enumerate(local):
                assert sum(hist)==n and len(hist)==best+1 and hist[-1]==count
                assert best<(22 if not j else 21)
                assert [z[:2] for z in hit]==[[t[j],sum(hist[t[j]:])] for t in tiers if best>=t[j]]
                assert work[0][j][:2]==work[1][j][:2]
            assert tried==0 and len(joins)==3
            for x in joins: assert x==[[n*n,0,0,0],0,0,0]
            assert mask['cells'][k][0]<32
        assert spaces['packets'][tag]['counts']['starts']==length
    assert total==634282454040
    assert sum(spacing[a]['masks']*24 for a in sizes)==116134919224386840
    practice=load('practice')
    assert len(practice['full']['value'])==48
    for row in practice['forks']['value']:
        assert row['by4']==row['classes']['equal']==2000-row['hist']['41']
    strong=load('strong')
    seen=set()
    for prefix,modes in [('power',['pilot','fast','controls','full']),('word',['pilot','controls','full'])]:
        for mode in modes:
            packets=arms if mode=='controls' else ['full' if mode=='full' else 'matched']
            expected={tag+'/'+cell for tag in packets for cell in sub}
            lookup={}
            for r in ([0] if prefix=='power' and mode=='pilot' else [0,1]):
                data=load(f'{prefix}_{mode}_{r}')
                assert data['practice']['positive']==648
                assert set(data['cells'])==expected
                for name,pair in data['cells'].items():
                    assert len(pair)==1+bool(pair[0][1])
                    key=[x[:4] for x in pair]
                    assert lookup.setdefault(name,key)==key
                    for n,yes,p,sha,counts,cpu in pair:
                        add(prefix,mode!='controls',r,cpu)
                        assert n==(sizes[name.split('/')[1]] if mode=='full' else 1000)
                        assert p=={'D9':19,'D':11,'D1':41}[name.split('/')[2].split('.')[0]]
                        if not yes: assert sha==digest(bytes(n))
                    if pair[0][1]:
                        assert prefix=='word' and mode=='full'
                        seen.add(name)
                        receipt=strong['cells'][name]
                        assert receipt[0]==pair[0][3] and len(receipt[1])==pair[0][1]
                        assert all(x[0]==0 for x in receipt[1])
    assert seen==set(strong['cells'])
    for r in range(2): add('strong',True,r,strong['cpu'][r])
    for K in (74,64):
        cases=load(f'pins_test64_{K}_01')
        assert set(cases)=={'matched/'+k for k in cells}
        for v in cases.values():
            for r,(_,cpu) in enumerate(v[0][3]): add('pin_pilot',True,r,cpu)
    if 'partial' not in sys.argv:
        for mode in ('controls','matched','full'):
            cases=load(f'pins_{mode}_64_01')
            assert set(cases)=={tag+'/'+k for k in cells for tag in (arms if mode=='controls' else [mode])}
            for k,entry in cases.items():
                target=mode!='controls'
                for n,h,sha,records in entry:
                    if not h: assert sha==digest(bytes(n))
                    for r,(_,cpu) in enumerate(records): add('pins64',target,r,cpu)
                assert entry[0][0]==(sizes[k.split('/')[1]] if mode=='full' else 1000)
                assert (len(entry)>1)==bool(entry[0][1])
                if len(entry)==3: assert entry[2][0]<=2_000_000
    for mode in ('only','any_only'):
        p=load(mode)['packets']
        assert set(p)==set(main)
        for tag,v in p.items():
            # Charge all combined interpreter time to both routes.
            for r in range(2): add(mode,tag not in arms,r,v['cpu'])
            if mode=='only':
                assert set(v['cells'])==cells
                assert v['totals']['free0']+v['totals']['free1']==spaces['packets'][tag]['counts']['filter']
            assert not v['totals'].get('joint')
            for n,row in v['cells'].items():
                assert not row.get('separate')
                assert row.get('tested',0)==row['free0']*row['free1']<=2_000_000
    fronts=load('frontier')['packets']
    assert len(fronts)==36
    for tag in main:
        for mode in ('word','any'):
            box=fronts[tag+'/'+mode]
            for r in range(2): add('frontier',tag not in arms,r,box['cpu'][r])
            assert set(box['cells'])==cells
            live={k for k,v in box['cells'].items() if v[1]==64}
            if mode=='word':
                assert not live
            else:
                assert live==set(load('any_only')['packets'][tag]['cells'])
    assert max(x[1] for x in fronts['full/word']['cells'].values())==61
    var=load('variable')['packets']
    for tag in main:
        assert set(var[tag])=={n for n in cells if '.12+' in n}
        for name,rows in var[tag].items():
            assert len(rows)==1
            n,h,sha,stats=rows[0]
            assert n==(sizes[name[:2]] if tag=='full' else 1000)
            assert not h and sha==digest(bytes(n)) and stats[0][0]==stats[1][0]
            for r in range(2): add('variable',tag not in arms,r,stats[r][1])
    for m in ['controls','matched','full']:
        edits=load('edit_'+m)
        assert set(edits)==set(arms if m=='controls' else [m])
        for tag,rec in edits.items():
            assert set(rec['cells'])==cells
            for r in range(2): add('edit',tag not in arms,r,rec['cpu'][r])
            for name,tries in rec['cells'].items():
                assert len(tries)==main[tag]['cells'][name][0][0][0]+1
                for cut,(c,L,k,x,y) in enumerate(tries):
                    assert cut==c and k<L==24
                    assert x[1]==55 and y[1]==(54 if '.12' in name else 49)
    for r in range(2): add('edit_sizing',True,r,15.)
    for r in range(2):
        add('certificate',True,r,load('certificate')['cpu']+load('review')['cpu'])
        add('setup_retry',False,r,1.0)
        add('setup_retry',True,r,1.0)
    cert=load('certificate')
    assert set(cert['at61'])=={k for k,v in fronts['full/word']['cells'].items() if v[1]==61}
    assert load('review')['slot_checks']==48*83*3*2
    assert set(cert['reader_sets'])==cells
    for a,b in cert['reader_sets'].values():
        assert not set(a['62'])&set(b['62']) and not set(a['64'])&set(b['64'])
    stages=['time_all','extra_all']
    if 'partial' not in sys.argv:
        stages+=['controls_D9','full_D9','controls_D']
        if 'beforeD' not in sys.argv: stages.append('full_D')
    for stage in stages:
        nine=load('nine_'+stage)
        for tag,v in nine.items():
            for r in range(2): add('nine',tag not in arms,r,v['cpu'][r])
            if not stage.endswith('all'):
                stop=stage.split('_')[1]
                assert set(v['cells'])=={n[3:] for n in cells if n.startswith('30/'+stop+'.')}
                for name,row in v['cells'].items():
                    assert row[0][0]==(71536 if tag=='full' else 1000)
                    assert row[0][3][0][0][0]==row[0][3][1][0][0]
                    if not row[0][1]:
                        assert row[0][2]==digest(bytes(row[0][0]))
                    else:
                        assert row[1][0]=='components'
                        if row[1][1]:
                            assert len(row)>=3 and row[2][1]==0 or (len(row)==4 and row[-1][1]==0)
        if stage.startswith('controls_'):
            assert set(nine)==set(main)-{'full'}
            assert all(nine['head'+str(j)]['cells']==nine['matched']['cells'] for j in range(8))
    for name,value in times.items():print(name,value)
    for label in ('aliases','compare_cache','compare_both','editcheck','pincheck',
                  'pin_extra_check','strongcheck','wordcheck'):
        assert load(label)
    sizes=[p.stat().st_size for p in (OUT/name for name in RECEIPTS)]
    assert max(sizes)<1<<20 and sum(sizes)<5<<20
    print('Receipt sizes',len(sizes),max(sizes),sum(sizes))
    for i,cap in enumerate((600,1800)):
        totals=[sum(x[i][r] for x in times.values()) for r in range(2)]
        print(('comparisons','eyes')[i],totals)
        assert max(totals)<cap
    print('Checked pair coverage',total)

if __name__=='__main__': validate()
