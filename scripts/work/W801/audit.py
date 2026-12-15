"""Recompute full literal predictions and X4 from the two leading entries of each group."""
from model import *
import math

def load(key):
    return json.loads((OUT/(key+'.json')).read_text())

@lru_cache(None)
def leaders(si,d,book):
    result = []
    for q in tables(si)[d]:
        first = {}
        second = {}
        for x in q:
            ch = book[x]
            if ch not in first:first[ch]=x
            elif ch not in second:second[ch]=x
        result.append({ch:(x,second.get(ch,x)) for ch,x in first.items()})
    return result

def generate(lead,text):
    last = {}
    z = []
    for options,x in zip(lead,text):
        a,b = options[x]
        last[x] = b if last.get(x)==a else a
        z.append(last[x])
    return z

def literal():
    result = {}
    ref = load('literal')['data']
    for name,cells in it.groupby(cases(),lambda v:v[0]):
        st = result[name] = Counter()
        for _,cell,B,msgs,rows in cells:
            si,f,r,d = cell
            item = ref[name][label(cell)]
            assert item['trace']==sha(b''.join(map(bytes,rows)))
            for lang in range(2):
                counts = Counter()
                for (i,chart,key),book in books().items():
                    if lang!=i:continue
                    lead = leaders(si,d,book)
                    for z in rows:
                        predicted = generate(lead,[book[y] for y in z])
                        assert len(predicted)==len(z)
                        first = next((t for t,y in enumerate(predicted) if y!=z[t]),len(z))
                        counts[str(first)]+=1
                        st['panels']+=1
                        st['symbols']+=len(z)
                        st['complete']+=int(first==len(z))
                assert counts==item['literal'][str(lang)]['hist']
        assert not st['complete']
    return result

def fork():
    ref = load('controls')['forks']
    both = sources()
    st = Counter()
    for lang,(alpha,txt) in enumerate(both):
        variants = [v for k,v in books().items() if k[0]==lang]
        for k in range(1,5):
            arm = rng(f'fork/{lang}/{k}')
            h = {r:Counter() for r in READ}
            for j in range(2000):
                si,f,r,d = settings[j%36]
                book = variants[(j//36+j%36)%27]
                lead = leaders(si,d,book)
                off = arm.randrange(len(txt)-63)
                left = txt[off:off+64]
                edit = ''.join(arm.choice(alpha.replace(c,'')) for c in left[20:20+k])
                right = left[:20]+edit+left[20+k:]
                B = frames.decks()[stops[si][0]] if j==0 else w.decks()[stops[si][0]]
                z,w2 = [encode(B,f,r,generate(lead,v),[b.C0[0],66,5][:f])[f:] for v in (left,right)]
                streak = 0
                first = 40
                for t in range(20,64):
                    streak = streak+1 if z[t]==w2[t] else 0
                    if streak==4:
                        first = t-23
                        break
                h[r][str(first)]+=1
                st['pairs']+=1
            for r in h:assert h[r]==ref[f'{lang}/{k}'][r]['hist']
    return st

def verify():
    cover = load('cover')['data']
    assert len(cover)==17
    stats = Counter()
    for name,cells in cover.items():
        assert len(cells)==36 and all(v['support']==n for v in cells.values())
        for x in cells.values():
            assert not any(v['pass_cover'] for v in x['decisions'].values())
            stats['original_cells']+=len(x['decisions'])
    labels,weights,pack,complete,shared = [load(k)['data'] for k in ('labels','weights','packing','complete','shared')]
    for name in labels:
        for kind,cells in labels[name].items():
            for key,rec in cells.items():
                strong = weights[name][kind][key]
                assert strong['permanent']>37
                lower = max(rec['lower'],strong['optional'])
                assert lower>30
                if lower<=37:
                    passed = pack[name][kind][key]['pass_bound']
                    assert passed is not None
                    if passed:
                        r = complete[name][kind][key]
                        if r['cover']:
                            assert r['replayed'] in (1009,1027)
                            stats['reuse_'+kind]+=1
                            if kind=='cells':
                                alias = shared[name+'/'+key]
                                src = alias.get('alias',name+'/'+key)
                                assert not alias['cover'] and not load('proof')['data'][src]['cover']
                                assert not shared[src]['primary'].get('cap') and not shared[src]['checker'].get('cap')
    support = load('support')['data']
    for name,cells in support.items():
        assert set(cells)==set(cover[name])
        for key,row in cells.items():
            h = 136 if '-c1-' in key else 134
            assert not row['cap'] and row['pass1']==row['pass2']==0
            assert row['total']==math.comb(h+12,12)
            if name=='eyes':stats['irregular']+=row['total']
    phase = load('phase')
    assert not phase['residual'] and len(phase['cells'])==408
    for name,(m,edges,peak,incident,residual) in phase['cells'].items():
        assert m==84*(4096+int('/82-' in name)) and not residual and peak<45
        stats['schedules']+=m
    triple = load('three')['data']
    two = load('two')['data']
    for name,r in triple.items():
        assert all(t['lower']>37 for t in r.values())
        assert two[name]['example']['events']==200
    return stats

if __name__=='__main__':
    t = time.process_time()
    info = dict(literal=literal(),fork=fork(),checks=verify())
    info['cpu'] = time.process_time()-t
    save('audit',info)
    print(info)
