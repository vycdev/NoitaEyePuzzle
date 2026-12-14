"""Cross-check compact proofs and count coverage once per trace and unreduced tap pair."""
import json
from collections import Counter
from pathlib import Path
from shared import *

def read(name):
    return json.loads((OUT/(name+'.json')).read_bytes())

def same(a,b,exclude):
    return {k:v for k,v in a.items() if k not in exclude}=={k:v for k,v in b.items() if k not in exclude}

def proof_stats(a,tags):
    assert len(a)==len(tags)==12 and all(len(w)==8405 for w in a)
    stats=[]
    per=[]
    for tag,w in zip(tags,a):
        counts=Counter()
        for i in range(1681):
            flags=w[5*i:5*i+5]
            assert set(flags)<=set('0123')
            if not i: assert flags[1]=='3'
            for j in range(1,5):
                if not i and j==1:continue
                pair=flags[0]+flags[j]
                counts[pair]+=1
                stats.append(pair=='00')
        assert sum(counts.values())==6723
        per.append(counts)
    return per,stats

def report(stages):
    sizes=Counter()
    for row in zip(*stages.values(),strict=True):
        sizes[''.join(k for (k,v),b in zip(stages.items(),row) if b) or 'none']+=1
    assert sum(sizes.values())==80676
    return sizes

def verify():
    a,b=read('A'),read('B')
    assert same(a,b,['wall_s','cpu_s','cpu_until_joins']) and a['inputs']==files()
    assert a['joins']==2072 and not a['hits']
    assert all(r['nine_full']==r['pair_full']==0 and r['pair_tiers'][1:]==[0,0] for r in a['cells'].values())
    assert sum(sum(x['nine_first'].values()) for x in a['cells'].values())==322704
    for side in ['packet_difference','pair_difference','record']:
        assert len(set(q[side] for q in a['traces'].values()))==12
    charts=read('delays')
    assert len(charts['shapes'])==60 and charts['totals']['packet_pass']==0
    assert charts['passing']=={'D9-M-F2U1-pair-31':[[11,68,37,44]]}
    assert read('randomheads')['denom']==200
    assert all(r['passing']==0 for r in read('exception')['books'].values())
    x,y=read('scatterA'),read('scatterB')
    assert same(x,y,['wall_s','cpu_s','cpu_cpp']) and x['rc']==0
    for lang,r in x['coverage'].items():
        assert r['pairs']==a['books'][lang]['starts']**2 and r['parity_cells']==0
        assert r['done']==r['windows']==a['books'][lang]['words64']
    # Across both chart laws at each language, identify repeated 20-difference queries.
    # This is an alias check only, no additional join.
    traces=eyes()
    keys={}
    for law,X in LAWS.items():
        seen=Counter()
        for tag,Y in traces.items():
            dy=np.array([v-w for v,w in zip(Y[0][:20],Y[6][:20])])
            ca,cb=np.array(COEF).T
            D=np.zeros((len(ca),22),dtype=np.int32)
            for i,z in enumerate(dy):
                D[:,i+2]=(z-ca*D[:,i+1]-cb*D[:,i])%82
            support=sorted(set((v-w)%82 for v in X for w in X))
            good=D[np.isin(D[:,2:],support).all(axis=1),2:]
            assert len(good)==a['cells'][tag+'-'+law]['pair_tiers'][0]
            seen.update(map(bytes,good.astype('u1')))
        keys[law]=dict(all=sum(seen.values()),distinct=len(seen))
    return dict(order=list(traces),queries=keys)

if __name__=='__main__':
    start=limit()
    info=verify()
    tags=info['order']
    hist={}
    flags={}
    for name in ('projectionA','projectionB','prefixC','prefixD'):
        r=read(name)
        assert r['order']==tags
        assert r['child_cpu_s']+r['cpu_s']<1500
        for key in ('27','30','prefix','with_fallback'):
            if key not in r:continue
            hist[name+key],flags[name+key]=proof_stats(r[key],tags)
    for k in 'CD':
        renewal=read('renew'+k)
        prefix=read('prefix'+k)
        tc=renewal['rows'][-1]['cpu_cpp_cumulative'] if renewal['rows'] else 0
        assert prefix['child_cpu_s']+prefix['cpu_s']+tc+renewal['cpu_s']<1500
        hist['renew'+k],flags['renew'+k]=proof_stats(renewal['status'],tags)
    for name in ['projectionA27','projectionB27']:
        assert all(flags[name])
    long={k:flags['projection'+k+'30'] for k in 'AB'}
    pref={k:flags['renew'+k] for k in 'CD'}
    longer={k:flags.get('prefix'+k+'with_fallback',pref[k]) for k in 'CD'}
    info.update(pair_flags=hist,projected=report(long),prefix=report(pref),packet=report({**long,**longer}))
    reuse=read('reuse')
    assert reuse['complete'] and len(reuse['per_pair'])==36
    assert reuse['totals']['original']==36*322704
    assert max(reuse['cpu_children'])+reuse['cpu_s']<1500
    print(info['queries'],info['projected'],info['prefix'],info['packet'])
    save('audit',info,start)
