"""Small receipts, consistency checks across implementations, input and bulk manifest."""
import math
import json
import sys
import scipy
import numpy as np
from shared import B, TMP, OUT, WORK, ROOT
from interiors import RULES
from compare import SIZES


def read(name):
    return json.loads((OUT/(name+'.json')).read_text())


def manifest():
    items = {}
    def check(file,pin):
        row = B.receipt(TMP/file)
        assert row==pin
        items[file]=row
    check('matched.npy',read('selection')['receipt'])
    retry = 0
    forb = {}
    for mode in RULES:
        for l in B.LANG:
            for m in B.DEPTH:
                rec=read(f'source_{mode}_{l}{m}')
                for role,n in SIZES.items():
                    r=rec['roles'][role]
                    assert r['n']==n and sum(r['interior'])==n
                    retry += r['retries'][1]
                    check(f'{mode}_{l}{m}_{role}.npy',r['receipt'])
            a=read(f'alt_{mode}_{l}')
            retry+=a['retries'][1]
            forb[mode+l]=len(a['forbidden'])
            for k,v in a['receipts'].items():
                check(f'{mode}_{l}_{k}.npy',v)
    assert len(items)==67
    paths=[WORK/p for p in ['W771/w771lib.py','W778/bitspace.py','W778/exact_null.py','W794/matched.py']]
    for name,pin in read('inputs')['files'].items():
        assert pin==B.receipt(ROOT/name)
    extra={str(p.relative_to(ROOT)):B.receipt(p) for p in paths+[TMP/'w758flib.py']}
    return dict(arrays=items,additional=extra,packet_retries=retry,forbidden=forb)


def probability_checks():
    checks={}
    tests=read('eyes')
    assert not tests['nothing']
    for l in B.LANG:
        controls=read('word_'+l)
        for t in controls['usage']['by_edit_start'].values():
            assert t['n']==61497
        for arm in (*RULES,'span','natural'):
            d=read(f'joint_{arm}_{l}')
            assert d['retries'][1]==0
            idx=d['events'].index('forced01edit')
            for m,t in d['depths'].items():
                if arm in RULES:
                    roles=read(f'source_{arm}_{l}{m}')['roles']
                    n=sum(v['n'] for v in roles.values())
                    avg=sum(r['bit']['prob'][1]*r['n'] for r in roles.values())/n
                    se=math.sqrt(sum((r['bit']['se'][1]*r['n'])**2 for r in roles.values()))/n
                else:
                    ref=read(arm+'_'+l)['cells'][m]['bits']
                    avg,se=ref['prob'][1],ref['se'][1]
                actual,err=t['joint'][0],t['joint_se'][0]
                checks[arm+l+m]=(actual-avg)/math.hypot(se,err)
                assert np.allclose(t['joint'],np.sum(t['batch_totals'],axis=0)/d['n'],atol=1e-20)
                assert np.allclose(t['joint'],np.array(t['givenH'])*actual,atol=1e-20)
                assert t['joint'][11]<=t['joint'][4]<=t['joint'][2]<=actual
                if m=='4' and arm in ('inside','freq'):
                    f=read('forced_'+('word' if arm=='inside' else 'freq')+'_'+l)
                    assert f['full']['complete']==f['n'] and f['removed']['complete']==f['n']
                    z=f['normalizers'][arm]
                    for i,k in [(0,6),(2,idx)]:
                        u,v=f['full']['mean'][i]*z,f['full']['se'][i]*z
                        checks['forced'+arm+l+str(i)]=(u-t['joint'][k])/math.hypot(v,t['joint_se'][k])
        limits=read('ceiling_'+l)
        for k,r,sd in zip(limits['keys'],limits['mean'],limits['se']):
            assert r[1]<=r[0] and r[0]<=read('interior_'+l)['rows'][k]['bounds']['word']['bound']+1e-15
            if k.startswith('D.SD'):
                m=k[-1]
                v=read('joint_word_'+l)['depths'][m]
                assert limits['SD'][k]['eff']>=20
                # With no copied rank accidents D.SD requires H and all the edited ranks to differ.
                expected=r[0]-r[1]
                if v['effective'][6]>=20:
                    checks['ceiling'+l+m]=(expected-v['joint'][6])/math.hypot(sd[0],v['joint_se'][6])
    print('largest cross-check',max(checks.items(),key=lambda z:abs(z[1])))
    return checks


def additional_checks():
    checks = {}
    for label in ('study','replicate'):
        paired=read('paired_'+label)
        a=np.array(paired['batches'])
        assert np.allclose(a[:,2]-a[:,3],a[:,4],atol=1e-20)
        assert np.allclose(a.mean(0),paired['mean'],atol=1e-20)
        if label=='study':
            totals=read('joint_inside_EN')['depths']['4']['batch_totals']
            assert np.array_equal(a[:,:3],np.array(totals)[:,[6,15,7]]/25000)
        for i,z in enumerate(paired['checks']):
            checks['paired'+label+str(i)]=z
    ending = read('ending')
    assert ending['peak'] * 246 == ending['denominator'] * 163
    for lang in B.LANG:
        assert read('recheck_'+lang)['identical_except_seconds']==['word_'+lang,'span_'+lang,'eyes']
        replacement=read('replacements_'+lang)['rows']
        assert len(replacement)==7
        words=read('support')[lang]
        for side,_,start,width in B.EDITS:
            r=replacement[str(start)]
            endpoints=words[side//6]['endpoints']
            assert r['word_sequences']>=max(endpoints[str(c)]['pairs'] for c in (start,start+width-1))
            assert math.isclose(sum(t['prob'] for t in r['splits']),endpoints[str(start)]['split'])
            if width==1:
                letter=read('repeat_'+lang)['rows']['word']['letters'][int(start==41)]
                assert r['substring_pairs']==letter['ordered']
                assert math.isclose(r['effective'],letter['effective'])
                assert r['word_sequences']==endpoints[str(start)]['pairs']
        choice = read('choice_'+lang)['results']
        assert choice['n']==2**(choice['letters']-1)
        assert choice['both']/choice['n']==choice['joint']
        assert choice['products']/(choice['n']*math.prod(choice['bases']))==choice['average']
        aware = read('aware_'+lang)
        direct = read('direct_'+lang)
        for i,k in enumerate(['joint','average']):
            checks['support'+lang+k]=(aware['support']['support'][i]-choice[k])/aware['support']['se'][i]
        for rec in aware['results'].values():
            for law in rec.values():
                assert min(law['eff'][1:])>=20
                assert np.allclose(law['given_G_and_H'],np.array(law['mean'][4:])/law['mean'][3])
        target=aware['results']['fixed_base']['protected']
        expected=[choice['average']]+target['mean'][2:5]
        assert np.allclose(expected,direct['reference'])
        counts=np.sum(direct['counts'],axis=0)
        assert np.allclose(direct['estimates'],[counts[0]*direct['factor']/direct['n'],*(counts[1:]/counts[0])])
        for i,z in enumerate(direct['check']):
            checks['direct'+lang+str(i)]=z
        for label in (['natural','inside','strict'] if lang=='EN' else ['natural']):
            rare=read('rare_'+label+'_'+lang)
            assert min(rare['eff'])>=20
            law='natural' if label=='natural' else 'inside'
            ref=read('joint_'+law+'_'+lang)['depths']['4']
            for i,j in enumerate([0 if label=='inside' else 6,6,15,7,10,11]):
                if ref['effective'][j]>=20:
                    diff=rare['mean'][i]-ref['joint'][j]
                    checks['rare'+label+lang+str(i)]=diff/math.hypot(rare['se'][i],ref['joint_se'][j])
        ceiling=read('ceiling_'+lang)
        for m in '234':
            if m!='4':
                mark=read('marked_'+lang)[m]
                assert mark['mean'][4:]==[0,0] and mark['effective'][1]>=20
                i=ceiling['keys'].index('D.SD'+m)
                diff=mark['mean'][0]-ceiling['mean'][i][0]
                checks['marked'+lang+m]=diff/math.hypot(mark['se'][0],ceiling['se'][i][0])
            for deck in ('D.SD','D9.SD'):
                power=5 if deck=='D.SD' else 4
                ratio=ceiling['SD'][deck+m]['ratio']
                if power==5 and m!='4':
                    ratio=mark['ratio']
                adjusted=ending['adjusted_ceilings'][deck+lang+m][0]
                assert math.isclose(adjusted,ratio*(163/246)**power)
            cell=read('boundary_'+lang)['cells'][m]
            assert sum(sum(row[2] for row in h) for h in cell['hist'].values())==cell['n']
    print('largest later cross-check',max(checks.items(),key=lambda z:abs(z[1])))
    assert max(map(abs,checks.values()))<5
    return checks


def primary_summary():
    eye = read('eyes')
    result = {}
    for arm in ('word','span','boundary'):
        rows=[]
        for lang in B.LANG:
            for m,cell in read(arm+'_'+lang)['cells'].items():
                controls=cell['controls']
                assert controls['own']['valid']==controls['nc']['valid']==[500]*6
                p=cell['eye'] if arm=='boundary' else eye['cells'][arm+lang+m]['numerator']
                for j,(num,own,nc) in enumerate(zip(p,controls['own']['flags'],controls['nc']['flags'])):
                    rows.append((lang+m,eye['readers'][j],num,own,nc))
        assert len(rows)==36
        result[arm]=dict(eye=sum(r[2]<=100 for r in rows),own_max=max(r[3] for r in rows),
                         nc_max=max(r[4] for r in rows),
                         qualified=sum(p<=100 and own<=10 and nc>=400 for _,_,p,own,nc in rows))
    assert eye['nothing']==(result['word']['qualified']==36)
    print(result)
    return result


if __name__=='__main__':
    meta = manifest()
    meta.update(primary=primary_summary(),discrepancy=probability_checks(),later=additional_checks(),
                python=sys.version,scipy=scipy.__version__,
                numpy=np.__version__,reproduce='python -B scripts/work/W811/run.py')
    B.dump('verify',meta)
    sizes=[p.stat().st_size for p in OUT.glob('*.json')]
    assert max(sizes)<1024**2 and sum(sizes)<5*1024**2
    print(len(sizes),'receipts',sum(sizes),'bytes, peak',max(sizes))
