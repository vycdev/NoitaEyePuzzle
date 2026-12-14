"""Reconcile staged receipts and check the headline counts without printing cribs."""
from common import *
from collections import Counter
from free import reach
from widen import all_data


def get(stem):
    return json.loads((OUT/(stem+'.json')).read_text())


def main():
    before=time.process_time()
    wires,meta=inputs()
    primary=get('primary')
    assert primary['inputs']==meta
    rows=primary['cells']
    info=dict()
    audit=get('audit')['cells']
    assert len(rows)==len(audit)==160
    signatures=set()
    stages=[Counter(),Counter()]
    pairs=Counter()
    for st,r,q in zip(settings(),rows,audit):
        assert label(st)==r['cell']==q['cell']
        traces=tuple(packet(st,w[st.start:st.start+t],True) for w,t in zip(wires,(24,20)))
        signatures.add((st.lang,traces))
        assert not r.get('unknown') and not r['nodes']
        assert r['shared']==(2 if st.start==1 else 0)
        for k,rec in enumerate(r['local']):
            assert sum(rec['stages'])==len(source(st.lang)[1])
            assert sum(rec['first_collision'])==rec['stages'][0]
            stages[k].update(dict(enumerate(rec['stages'])))
        assert q['post_prefix']==r['joins']==r['tiers'][0]['tested']<=2000000
        assert r['tiers'][0]['outcomes'][1]==sum(q['rejections'].values())==q['passed_names']
        assert all(t['outcomes'][4]==0 for t in r['tiers'])
        pairs.update(q['rejections'])
    assert len(signatures)==160
    info['primary']=dict(cells=len(rows),local=[list(v.values()) for v in stages],
                         cartesian=sum(r['cartesian'] for r in audit),
                         joins=sum(r['joins'] for r in rows),max_joins=max(r['joins'] for r in rows),
                         contradictions=pairs)
    assert pairs==Counter(two=3818,independent=154)
    free=get('free')['cells']
    assert len(free)==64
    assert all(r['tiers'][0][-1] and not any(t[-1] for t in r['tiers'][1:3]) for r in free)
    assert max(r['tiers'][-1][0] for r in free)==30
    info['free']=[sum(r['tiers'][j][-1] for r in free) for j in range(3)]
    ctrl=get('null')
    assert len(ctrl['packets'])==200 and sum(ctrl['packets'][0]['vector'])==2
    assert sum(any(r['vector']) for r in ctrl['packets'][1:])==185
    info['max30_null']=ctrl['rank']
    wide=get('widen')['cells']
    actual=[]
    for st,r in zip(settings(),wide):
        assert label(st)==r['cell']
        if st.sel!='key':continue
        row=r['free']
        assert not row['pairs']
        best=row['best_at_least40'].copy()
        for j,h in enumerate(best):
            if h:continue
            # The main scan stores only maxima >=40. Finish the smaller ones.
            text=all_data(st.lang)[j%2]
            w=wires[j//2]
            p=packet(st,w[st.start:st.start+64],True)._replace(A=1)
            idx=array.array('i',range(len(text)))
            tops=[reach(p,text+bytes(63),idx,mode) for mode in (0,1)]
            assert tops[0]==tops[1]
            best[j]=max(max(tops[0][:-63]),max(min(z,63-i) for i,z in enumerate(tops[0][-63:])))
            assert best[j]<40
        actual.append([label(st),best])
    info['wide_maxima']=actual
    assert len(get('complete')['cells'])==4 and len(get('extend')['cells'])==3
    assert all(not any(r['local']) for r in get('spacing')['cells'])
    assert all(v['at']==[24+v['direction'][0],20+v['direction'][1]] and v['code'] in (0,1)
               for r in get('extend')['cells'] for v in r['extensions'])
    losses=get('loss')['cells']
    assert all(r['tests']<=2000000 and r['tests']==sum(r['joint'].values()) for r in losses)
    info['loss_by_language']={l:min(r['bound'] for r in losses if l in r['cell']) for l in W.LANGS}
    assert info['loss_by_language']==dict(EN27=11,FI30=12)
    recon=get('reconcile')
    assert sum(recon['total'].values())==sum(pairs.values())
    info['split']=recon['total']
    shared=get('shared')['cells']
    assert len(shared)==info['split']['sum_pass']==545
    fixed={r['index']:r for r in get('cuts')['cells']}
    assert set(fixed)=={i for i,r in enumerate(shared) if r['status']!='replayed'}
    info['same_histogram']=Counter(fixed.get(i,r)['status'] for i,r in enumerate(shared))
    assert info['same_histogram']==Counter(replayed=492,excluded=53)
    affine=get('affine')['cells']
    assert len(affine)==704 and all(r['local']==[0,0] and not r['e4_windows'] for r in affine)
    info['affine_e1']=sum(r['e1_windows'] for r in affine)
    edits=get('edits')['cells']
    assert all(r['local'][0]==0 for r in edits)
    info['edit_e4']=[sum(r[k][1] for r in edits) for k in ('local','offsets')]
    for name in ('period','patterns'):
        cells=get(name)['cells']
        assert all(sum(r['counts'])==r['candidates']<=2000000 and not r['counts'][2] for r in cells)
        info[name]=dict(cells=len(cells),tested=sum(r['candidates'] for r in cells),
                        cycles=sum(r['counts'][1] for r in cells))
    hard=get('triples')
    assert hard['triples']==sum(len(r['hard']) for r in hard['cells'])==56
    assert {q['word'] for q in hard['cells']}=={'KORTITRIIMUJA','KIRJOKANSI'}
    info['keyword_triples']=hard['triples']
    oracle=get('finite')
    assert oracle['cases']==oracle['initial_rejections']+oracle['excluded']+oracle['replayed']
    assert oracle['true']==oracle['replayed']
    assert oracle['gaps']==95853
    rot=get('rotate')['cells']
    assert all(r['joins']<=2000000 and r['nodes']<=5000000 for r in rot)
    assert sum(len(r['survivors']) for r in rot)==1
    null=get('rotation_null')
    assert all(r['code']==1 for r in null['extension'])
    ns=null['nulls']
    assert len(ns)==39 and max(r['most_joins'] for r in ns)<=2000000
    low=sum(bool(r['confirmed']) for r in ns)
    extra=get('rotation_proof')['extra']
    assert len(extra)==sum(r['unknown'] for r in ns)
    outstanding=Counter(r['packet'] for r in extra if r['left'])
    high=sum(bool(r['confirmed'] or outstanding[r['packet']]) for r in ns)
    info['rotation_null']=dict(low=low,high=high,distribution=Counter(r['confirmed'] for r in ns),
                               unknown=sum(outstanding.values()))
    print({k:v for k,v in info.items() if k!='wide_maxima'})
    save('check.json',dict(cpu=time.process_time()-before,**info))


if __name__=='__main__':main()
