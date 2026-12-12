"""Fresh disjoint source packets, dense cuts, packet and uniform loss."""
from time import perf_counter
import random
import numpy as np
from sample import SEED,N,L,sample,shuffle,source,save,audit,trie
from profile import H,fit,best,q
from population import prices


def curves(rows):
    costs = np.zeros(136)
    counts = np.zeros(136)
    for row in rows:
        charge = prices(row)
        endpoint = []
        table = ['']
        cost = 0
        for parent,c,bits in trie(row):
            table.append(table[parent]+c)
            cost += bits
            endpoint.extend([cost]*len(table[-1]))
        assert endpoint==charge
        costs[:len(row)] += charge
        counts[:len(row)] += 1
    return costs/counts/np.arange(1,137)


def generate(lang,rng,control):
    book = source(lang)
    avoid = []
    records,all_data = [],[]
    for i in range(1,49):
        sub = {j:s for j,s in book.items() if j%2==i%2}
        rows,offsets = sample(sub,rng,avoid)
        null,tries = shuffle(rows,control)
        audit(rows,null,offsets)
        raw = [book[r][k:k+n] for (r,k,_),n in zip(offsets,L)]
        avoid.extend((r,k,k+n) for (r,k,_),n in zip(offsets,L))
        records.append([offsets,tries])
        all_data.append([curves(x) for x in (rows,null,raw)])
    assert len({(r,k) for r,a,b in avoid for k in range(a,b)})==48*1027
    save(lang+'_disjoint',records)
    return np.array(all_data)


def metrics(mask):
    low = mask.argmax(axis=1)
    high = 100-mask[:,::-1].argmax(axis=1)
    width = np.where(mask.any(axis=1),high-low,0)
    return dict(width=width[0]/20,count=int(sum(width[1:]>=20)),width_q=q(width[1:]/20),
                pair=int((mask[1:,25]&mask[1:,60]).sum()),none=int(sum(~mask[1:].any(axis=1))))


def evaluate(data,n,weights):
    k = sum(n<=64)
    train = data[::2,n[:k]-1]
    held = data[1::2,n[k:]-1]
    y = weights@np.column_stack((train,held))
    variance = (weights@(held**2)-y[:,k:]**2).mean(axis=1)
    tests,unifs,rss,exps = [],[],[],[]
    for i in range(0,len(y),64):
        f = fit(y[i:i+64],n,k)
        tests.append(f['test'])
        err = abs(f['pred'][:,:,k:]-y[i:i+64,None,k:])
        unifs.append((err-err.min(axis=1,keepdims=True)).max(axis=2))
        rss.append(f['train'])
        exps.append(f['b'])
        if i==0:
            loss = np.sqrt(((f['pred'][0,:,None,k:]-held[None,:,:])**2).mean(axis=(1,2)))
    test,unif,train,beta = map(np.vstack,(tests,unifs,rss,exps))
    packet = np.sqrt(test**2+variance[:,None])
    np.testing.assert_allclose(packet[0],loss,atol=1e-12)
    out = {}
    for name,e in [('mean',test),('packet',packet)]:
        out[name] = metrics(e<=e.min(axis=1,keepdims=True)+.05)
    if n[-1]==136:
        out['uniform'] = metrics(unif<=.05)
    for name,loss in [('training',train),('held',test)]:
        idx = best(loss)
        j = idx[0]
        out[name] = dict(h=H[j],b=beta[0,j],test=test[0,j],h_q=q(H[idx[1:]]),
                         edges=[int(sum(idx[1:]==r)) for r in (0,100)],
                         b_edges=[int(sum(beta[np.arange(1,len(idx)),idx[1:]]==r)) for r in (.01,1)])
    out['zero'] = test[0,0]
    out['held_grid'] = test[0]
    return out


if __name__=='__main__':
    start = perf_counter()
    rng = random.Random(SEED+2)
    null = random.Random(SEED+3)
    gen = np.random.default_rng(SEED+2)
    result = {}
    for lang in ['EN','FI']:
        data = generate(lang,rng,null)
        idx = gen.integers(24,size=(1999,24))
        weights = np.vstack(([1]*24,[np.bincount(j,minlength=24) for j in idx]))/24
        gap = weights@(data[1::2,1,64:]-data[1::2,0,64:]).mean(axis=1)
        result[lang] = dict(shuffle_minus_tree=gap[0],gap_q=q(gap[1:]),train=data[::2].mean(axis=0),
                            held=data[1::2].mean(axis=0))
        for arm,name in enumerate(('tree','null','raw')):
            for n in (N,np.arange(16,99),np.arange(16,137)):
                z = evaluate(data[:,arm],n,weights)
                tag = lang+name+str(n[-1])
                result[tag] = z
                print(tag,z['mean']['count'],z['mean']['pair'],z.get('uniform',{}).get('count'),
                      z['packet']['count'],z['training']['h'],z['held']['h'])
    save('dense',result)
    print(perf_counter()-start)
