from sensitivity import *

def read(k):return json.loads((out/(k+'.json')).read_text())

def run():
    st=time.perf_counter()
    a=read('primary')
    tests={'primary':a['primary']['p'],'primary-F':a['forced']['p'],
           'noticed':(1+sum(x<=15 for x,y in a['nullPairs']))/1000}
    o=read('orbit')
    for s in ['le','ge']:
        for k,v in zip(['T','F'],o[s]):tests[f'orbit-{s}-{k}']=v/o['n']
    sens=read('sensitivity')
    for tag in ['deep','run','ends','names']:
        for k,v in sens[tag].items():tests[tag+'-'+k]=v['p']
    d=read('direction')
    tests['signs']=d['signs']['le']/512
    for tag in ['trail','fliptrail',*d['solo']]:tests[tag]=d[tag]['p']
    z=read('deletions')
    for k in names:
        for i,s in enumerate(['le','ge']):tests[f'drop-{k}-{s}']=z[k]['tail'][i]/z['n']
    tests['best20']=z['adjusted']
    for tag in ['pool','exact','matched']:
        d=read(tag)
        for k in d['adjusted']:tests[tag+'-'+k]=d[k]['p']
    tests['pinned']=read('weighted')['tail']['p']
    d=read('sync')
    for k in ['sync','interval','paired']:
        for s in ['T','P']:tests[k+'-'+s]=d[k][s]['p']
    d=read('phase')
    for k in d['adjusted']:tests[k]=d[k]['T']['p']
    d=read('parity')
    for k in ['orbit','M']:
        for s in ['B','C']:tests['parity-'+k+s]=d[k][s]['p']
    assert len(tests)==3+4+60+12+19+7+1+3+2+6+7+4
    adjusted=holm(tests)
    # Independent step-down: evaluate all integer thresholds on sorted ties.
    for k,p in tests.items():
        check=min(1,max(v*sum(u>=v for u in tests.values()) for v in tests.values() if v<=p))
        assert check==adjusted[k]
    tab=[(k,tests[k],a) for k,a in adjusted.items()]
    print(len(tab),tab[:15])
    (out/'menu.json').write_text(json.dumps(dict(n=len(tab),rows=tab,seconds=time.perf_counter()-st))+'\n')
if __name__=='__main__':run()
