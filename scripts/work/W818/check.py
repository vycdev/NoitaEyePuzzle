"""Cross-check compact W818 receipts. Run from the repository root."""
from base import *
from fractions import Fraction
import hashlib

names='''bits calibration conditional count_reverse count_split distribution distribution_cached
examples expanded fast finish forks forward full lengths minimal omit overlap pilot practice
restricted retry reverse rotate single single_tiny slow tracks trade'''.split()

def read(name):
    return json.loads((OUT/(name+'.json')).read_text())

def digest(path):
    b=path.read_bytes()
    return [len(b),hashlib.sha256(b).hexdigest()]

def index(d):
    return {(r['tag'],tuple(r['cell'])):r for r in d}

def check():
    rows=inputs()
    tags=[x[0] for x in controls(rows)]+['eyes']
    assert len(rows)==9 and len(tags)==17
    geom=[]
    for frame in (1,3):
        e,p,s=geometry(frame)
        g=j.components(e)
        assert len(e)==(486 if frame==1 else 414)
        assert len(p)==len(e)+87
        assert sum(x[-1] for x in runs(frame,2))==159
        geom.append(dict(frame=frame,edges=len(e),closure=len(p),late_groups=len(
              {g[v] for v in g if v%N+frame>=33}),paths=c.paths(max(map(len,rows))-frame)))
    d={k:read(k) for k in names}
    packs={k:x['packets'] for k,x in d.items() if isinstance(x,dict) and 'packets' in x and k!='conditional'}
    for k,v in packs.items():
        assert [x['tag'] for x in v]==tags,k
    retries=index(d['retry']['retries'])
    single=index(d['single']['cases'])
    omitted=index(d['omit']['cases'])
    assert set(single)==set(omitted)
    totals=[]
    initial=Counter()
    for i,tag in enumerate(tags):
        packet={k:x[i]['cases'] for k,x in packs.items() if k!='examples'}
        paths=legal=passed=cells=0
        for jx,cell in enumerate(CELLS):
            key=(tag,cell)
            r=packet['count_reverse'][jx]
            if r['status']==-1:
                initial['count_reverse']+=1
                r=retries[key]
            s=packet['count_split'][jx]
            assert r['cell']==s['cell']==list(cell)
            assert r['status']==s['status']==int(s['ways']>0)
            assert r['ways']==s['ways'] and r['legal']==s['legal']
            n=c.paths(max(map(len,rows))-cell[1])
            assert 0<=r['ways']<=r['legal']<=n
            paths+=n;legal+=r['legal'];passed+=r['ways'];cells+=r['status']
            for method in ROUTES:
                alt,one=packet[method][2*jx:2*jx+2]
                assert alt['cell']==one['cell']==list(cell)
                assert alt['period']==2 and one['period']==1 and one['status']==0
                if alt['status']==-1:initial[method+'_'+('eyes' if tag=='eyes' else 'comparison')]+=1
                else:assert alt['status']==r['status']
                if alt['status']==1:assert alt['witness']['odd_failures']
            assert (key in single)==bool(r['status'])
            v=packet['bits'][jx]['counts']
            assert len(v)==86 and max(v)<=r['ways']
            if r['status']:
                assert s['witness'] and r['witness']
                assert v[:-1]==single[key]['counts']
                if omitted[key]['status']==-1:initial['omit']+=1
                else:assert v[:-1]==omitted[key]['counts']
                assert len(single[key]['witnesses'])==sum(bool(x) for x in v[:-1])
            else:assert not any(v)
        assert cells==len(packet['trade'])==len(packet['rotate'])==len(packet['distribution_cached'])
        totals.append(dict(tag=tag,cells=cells,paths=paths,legal=legal,passing=passed))
        assert not packs['examples'][i]['no_map_error'] and not packs['examples'][i]['pass_count']
        for old,new in zip(packet['distribution'],packet['distribution_cached']):
            a,b=old['value'],new['value']
            assert b and b['ways']==sum(b['hist'].values())
            if a:assert a['hist']==b['hist'] and a['extended']==b['extended']
            else:initial['distribution']+=1
        for a,b,m in zip(packet['rotate'],packet['trade'],packet['minimal']):
            assert a['cell']==b['cell']==m['cell']
            assert a['check']['counts']=={p:n[0] for p,n in b['value']['periods'].items()}
            assert sum(a['check']['counts'].values())==sum(b['value']['hist'].values())==sum(m['length_counts'].values())
        for a,b in zip(packet['fast'],packet['lengths']):
            z=b['result']
            assert a['cell']==b['cell'] and z['pos']==a['exception'] and z['min_size']==a['menu']['minimum']
            assert z['ranges'][-1][2]==a['projection']['ways']
        if tag.startswith('heads'):
            assert all(totals[-1][k]==totals[8][k] for k in ['cells','legal','passing'])
    assert totals[8]['passing']==totals[-1]['passing']
    assert totals[-1]['cells']==1 and len(single)==30
    assert sum(x['cells'] for x in totals[:8])==21
    assert len(d['practice']['practice'])==48 and len(d['examples']['one_list'])==12
    assert all(v['truth']['odd_failures'] and v['wrong_failures'] for v in d['practice']['practice'])
    assert sum(v['same'] for v in d['forks']['forks'])==16000
    assert all(v['same']==v['n']==2000 for v in d['forks']['forks'])
    assert d['single_tiny']['tiny']==d['bits']['tiny']
    for x in packs['fast'][-1]['cases']:
        y=next(r for r in d['slow']['cases'] if r['exception']==x['exception'])
        for k in ('menu','period','exception'):assert x[k]==y[k]
        for k in ('mandatory','possible','ways','projections'):assert x['projection'][k]==y['projection'][k]
    target={z['result']['pos']:z['result']['hash'] for z in packs['lengths'][-1]['cases']}
    assert len(d['finish']['results'])==len(d['restricted']['results'])==3
    for a,b in zip(d['finish']['results'],d['restricted']['results']):
        assert a['start']==b['end_exclusive'] and a['pos']==b['pos']
        assert a['end']==32768 and a['hash']==target[a['pos']]
    geo=d['overlap']
    h=packs['distribution_cached'][-1]['cases'][0]['value']
    assert h['hist']==d['expanded']['result']['hist'] and h['extended']==d['expanded']['result']['extended']
    assert geo['union_paths']==h['hist']['1'] and geo['old_paths']==geo['records'][1]['old_ways']
    for record in geo['records']:
        v=single['eyes',(83,1,1)]['counts'][record['pos']]
        assert v==record['ways']==record['contacts']['000']==sum(m['paths'] for m in record['mismatches'])
    assert d['full']['complete'] and d['full']['ways']==h['ways']
    assert d['full']['bars']==packs['count_split'][-1]['cases'][9]['legal']
    assert d['full']['projections']==packs['fast'][-1]['cases'][0]['projection']['projections']
    assert d['full']['emissions']==1027*d['full']['projections']
    assert d['conditional']['target']=='3/2'
    cond=d['conditional']['packets']
    assert len(cond)==124 and len({x[0] for x in cond})==124
    assert sum(x[3]>0 for x in cond)==d['conditional']['any']==20
    assert sum(2*x[3]>=3*x[2] for x in cond)==d['conditional']['ge']==7
    fresh=d['pilot']['trials']+d['calibration']['trials']
    assert [x[0] for x in fresh]==list(range(63))
    assert sum(x[1] for x in fresh)==1 and not any(Fraction(x[2]) for x in fresh)
    assert d['pilot']['target']==d['calibration']['target']==str(Fraction(geo['union_paths'],geom[0]['paths']))
    assert sum(x[-1] for x in d['minimal']['short']['counts'])==sum(packs['trade'][-1]['cases'][0]['value']['hist'].values())
    def work(k,eye):
        return sum(x['cpu'] for x in packs[k] if (x['tag']=='eyes')==eye)+(0 if eye else d[k].get('prep',0))
    def timekey(*ks):
        return sum(d[k]['cpu'] for k in ks)
    # Charge all of single (including its eye case) to comparisons.
    fwcomp=sum(work(k,False) for k in ['forward','count_split','fast'])+timekey(
        'practice','forks','single','single_tiny','tracks')+d['conditional']['forward']+d['pilot']['forward']
    fweye=sum(work(k,True) for k in ['forward','count_split','fast'])+timekey('slow','minimal')-d['minimal']['comparisons']
    revs=['reverse','count_reverse','bits','trade','rotate','distribution','distribution_cached','lengths']
    revcomp=sum(work(k,False) for k in revs)+timekey('retry','omit','pilot','calibration','examples')-d['omit']['cases'][-1]['cpu']+d['conditional']['reverse']+d['minimal']['comparisons']
    reveye=sum(work(k,True) for k in revs)+timekey('restricted','finish','overlap','full')+d['omit']['cases'][-1]['cpu']+d['expanded']['result']['cpu']
    assert max(fweye,reveye)<1800 and max(fwcomp,revcomp)<600
    return dict(packets=totals,geometry=geom,first_incomplete=initial,
                receipt_cpu=dict(forward_eyes=fweye,forward_comparisons=fwcomp,
                                 reverse_eyes=reveye,reverse_comparisons=revcomp))

def fresh():
    # A short independently runnable replay of the actual decision.
    # No archived witness, no writes, and no dependence on timing slices.
    from counts import one
    rows=inputs()
    target=read('count_split')['packets'][-1]
    result=[]
    t=time.process_time()
    for cell,reference in zip(CELLS,target['cases']):
        stop,frame,inv=cell
        b=bar(rows,w.DECKS[stop],frame)
        for route in ['split','reverse']:
            m,path=one(route,rows,cell,b,budget=30)
            assert m['status']>=0 and m['ways']==reference['ways'] and m['legal']==reference['legal']
            if path:assert replay(rows,w.DECKS,cell,path,2)
        for route in ROUTES:
            m,path=c.solve(route,c.body(rows,frame),runs(frame,1),stop,inv,b,budget=30)
            assert m['status']==0 and path is None
        result.append(reference['ways'])
    print('Two lists',result,'one list failed in every cell. CPU',time.process_time()-t)

if __name__=='__main__':
    if sys.argv[1:]==['--fresh']:
        fresh()
        raise SystemExit
    data=check()
    print(data['geometry'],data['first_incomplete'],data['receipt_cpu'])
    print(data['packets'][-1])
    data['files']={k:digest(OUT/(k+'.json')) for k in names}
    data['inputs']={s:digest(Path(s)) for s in (
        'data/derived/messages.json','data/derived/trigrams.csv','results/work/W671/deck.json',
        'results/schedprice_2027_20261128/TIES.json','results/work/W800/calibration_forward.json',
        'data/reference_texts/kalevala_english_pg5186.txt','data/reference_texts/kalevala_finnish_pg7000.txt')}
    save('checked',data)
    sizes=[v[0] for v in data['files'].values()]+[(OUT/'checked.json').stat().st_size]
    print('result files,total,largest',len(sizes),sum(sizes),max(sizes))
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
