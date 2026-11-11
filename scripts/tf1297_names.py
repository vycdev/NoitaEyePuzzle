"""Fixed phase likelihood for synthetic reset-deck naming, TCFIRST1297.

Backward independent-card likelihoods are surrogates: shared deterministic
letter moves make different card paths dependent. Only replay certifies keys.
"""
from tf1297_run import *

def tree(packet,window=48):
    nodes=[];seen={};roots=[]
    for b,(ct,crib) in enumerate(zip(packet['ciphertext'],packet['crib'])):
        parent=None
        for t,y in enumerate(ct[:window]):
            path=tuple(ct[:t+1])
            if path not in seen:
                ix=len(nodes);seen[path]=ix
                nodes.append(dict(y=y,t=t,known=crib[t],children=[]))
                if parent is None:roots.append(ix)
                else:nodes[parent]['children'].append(ix)
            else:
                ix=seen[path]
                if crib[t] is not None:
                    assert nodes[ix]['known'] in (None,crib[t]);nodes[ix]['known']=crib[t]
            parent=ix
    return nodes,roots

def estimate(packet):
    n=packet['n'];rs=np.asarray(packet['readers']);nodes,roots=tree(packet)
    freq=np.exp(np.load(G/f'lm_{packet["language"]}.npz')['lp1'])
    weights=np.zeros(n);weights[rs]=freq
    all_likelihood=[]
    for node in reversed(nodes):
        if node['known'] is None:
            em=weights;rate=4/n*(1-freq[0])
        else:
            em=np.zeros(n);em[rs[node['known']]]=1
            rate=0 if node['known']==0 else 4/n
        # Row g holds the likelihood given g's current physical position.
        z=np.maximum(np.tile(1-em,(n,1)),1e-8)
        z[node['y']]=np.maximum(em,1e-8)
        for child in node['children']:
            v=all_likelihood[len(nodes)-1-child]
            transported=(1-rate)*np.roll(v,1,axis=1)+rate*v.mean(axis=1,keepdims=True)
            z*=transported
            z/=np.maximum(z.max(axis=1,keepdims=True),1e-250)
        z/=np.maximum(z.max(axis=1,keepdims=True),1e-250)
        all_likelihood.append(z)
    like=np.ones((n,n))
    for root in roots:
        like*=all_likelihood[len(nodes)-1-root]
        like/=np.maximum(like.max(axis=1,keepdims=True),1e-250)
    raw=like/like.sum(axis=1,keepdims=True)
    posterior=np.maximum(like,1e-250)
    for _ in range(100):
        posterior/=np.maximum(posterior.sum(axis=1,keepdims=True),1e-250)
        posterior/=np.maximum(posterior.sum(axis=0,keepdims=True),1e-250)
    rows,cols=linear_sum_assignment(-np.log(np.maximum(posterior,1e-250)))
    position=cols.tolist();q=inverse(position)
    ranks=np.argsort(-posterior,axis=1,kind='stable')
    return dict(q=q,position=position,ranked_positions=ranks.tolist(),posterior=posterior.tolist(),independent_posterior=raw.tolist(),nodes=len(nodes),window=48)

def metrics(est,q):
    true=np.array(inverse(q));pos=np.array(est['position']);n=len(q)
    offset=(pos-true+n//2)%n-n//2
    top=np.array(est['ranked_positions'])[:,:3]
    return dict(exact=int(np.sum(pos==true)),top3=int(np.sum(np.any(top==true[:,None],axis=1))),mean_abs_offset=float(np.abs(offset).mean()),median_abs_offset=float(np.median(np.abs(offset))),signed_offsets=offset.tolist())

def packet_for(pt,key,n,lang,fraction):
    return dict(n=n,a=27,language=lang,readers=readers(n),ciphertext=encrypt(pt,key,n),crib=[[x if t<int(fraction*len(rr)) else None for t,x in enumerate(rr)] for rr in pt])

def w8_key(seed,n):
    rng=random.Random(seed);rs=readers(n);rows=[list(range(n))];tries=[]
    for a in range(1,27):
        attempt=0
        while True:
            attempt+=1;sites=rng.sample(range(n),8);images=sites[:]
            while True:
                rng.shuffle(images)
                if all(x!=y for x,y in zip(sites,images)):break
            row=list(range(n))
            for x,y in zip(sites,images):row[x]=y
            if all((row[r]+1)%n!=rs[a] for r in rs):break
        rows.append(row);tries.append(attempt)
    q=rng.sample(range(n),n);return dict(q=q,T=rows),tries

def position_shuffle(p,seed):
    # Shuffle observations on the complete opening tree, including its reset.
    # Single-node swaps preserve the tree's glyph counts and no-double edges.
    nodes,roots=tree(p,window=1000);adj=[set() for _ in nodes]
    for i,node in enumerate(nodes):
        for j in node['children']:adj[i].add(j);adj[j].add(i)
        # Distinct sibling emissions preserve the prescribed opening forks.
        for j in node['children']:
            adj[j].update(k for k in node['children'] if k!=j)
    y=[node['y'] for node in nodes];rng=random.Random(seed);accepted=0
    for _ in range(20*len(nodes)):
        i,j=rng.sample(range(len(nodes)),2)
        if i in adj[j] or y[i]==y[j]:continue
        if any(y[k]==y[j] for k in adj[i]) or any(y[k]==y[i] for k in adj[j]):continue
        y[i],y[j]=y[j],y[i];accepted+=1
    bypath={};out=[]
    for row in p['ciphertext']:
        rr=[]
        for t,v in enumerate(row):
            path=tuple(row[:t+1])
            if path not in bypath:bypath[path]=len(bypath)
            rr.append(y[bypath[path]])
        out.append(rr)
    assert len(bypath)==918
    assert all(x!=y for rr in out for x,y in zip(rr,rr[1:]))
    return dict(p,ciphertext=out),accepted

def chance(rows,seed):
    rng=np.random.default_rng(seed);ex=[];tp=[]
    cached=[read(ROOT/row['estimate']['path']) for row in rows]
    for _ in range(2047):
        exact=top=0
        for row,est in zip(rows,cached):
            n=row['p'];z=rng.permutation(n)
            exact+=int(np.sum(z==est['position']))
            top+=int(np.sum(np.any(np.array(est['ranked_positions'])[:,:3]==z[:,None],axis=1)))
        ex.append(exact);tp.append(top)
    observed=sum(r['exact'] for r in rows);top=sum(r['top3'] for r in rows)
    return dict(exact_total=observed,top3_total=top,permutation_draws=2047,exact_upper_p=(1+sum(x>=observed for x in ex))/2048,top3_upper_p=(1+sum(x>=top for x in tp))/2048,expected_exact_per_plant=1,expected_top3_per_plant=3,exact_total_95_interval=np.quantile(ex,[.025,.975]).tolist(),top3_total_95_interval=np.quantile(tp,[.025,.975]).tolist())

def stage1():
    assert read(R/'STAGE0.json')['status']=='PASS';clock('stage1_before',solver=True)
    dump('ESTIMATOR_FREEZE',dict(frozen_utc=utc(),code=pin(ROOT/'scripts/tf1297_names.py'),protocol=pin(R/'PROTOCOL.json'),no_development_tuning=True,fractions=[0,.25,.5],gate='Same fixed estimator; medians exact>=20 and top3>=26 in both languages at0or25%, and control exact/top3 upper-tail permutation p>.01.'))
    rows=[]
    for li,lang in enumerate(('en','fi')):
        books=[b for b in read(OLD/'SOURCES.json')['books'] if b['language']==lang and b['role']=='plant']
        for case in range(10):
            clock('stage1_case',language=lang,case=case)
            seed=1297002000000+1000*li+case;b=books[case%2]
            assert pin(ROOT/b['body']['path'])==b['body']
            pt,draws=source((ROOT/b['body']['path']).read_text(),seed)
            for arm in ('L1249','C0nd','SHUFFLE','W8'):
                law='C0nd' if arm=='C0nd' else 'L1249'
                key,tries=w8_key(seed+10**13,29) if arm=='W8' else keygen(seed+10**13,29,law=law)
                # C0nd's actual free move is M=T+1. M is uniform conditioned
                # on no-double; it is applied directly, with no advance step.
                p=packet_for(pt,key,29,lang,0)
                assert decrypt(p['ciphertext'],key,29)==pt
                assert all(x!=y for rr in p['ciphertext'] for x,y in zip(rr,rr[1:]))
                if arm=='C0nd':
                    moves=[[(v+1)%29 for v in t] for t in key['T']];ct=[]
                    for text in pt:
                        deck=key['q'][:];rr=[]
                        for a in text:rr.append(deck[readers(29)[a]]);deck=[deck[x] for x in moves[a]]
                        ct.append(rr)
                    assert ct==p['ciphertext']
                if arm=='SHUFFLE':p,accepted=position_shuffle(p,seed+500000)
                tag=f'{arm}_{lang}_{case}'
                write(G/'inputs'/(tag+'.json'),p)
                write(G/'answers'/(tag+'.json'),dict(q=key['q'],seed=seed,book=b['id'],draw_offsets=draws))
                for frac in (0,.25,.5):
                    pp=dict(p,crib=[[x if t<int(frac*len(rr)) else None for t,x in enumerate(rr)] for rr in pt])
                    est=estimate(pp);ep=G/'names'/(tag+f'_{int(100*frac)}.json');write(ep,est)
                    met=metrics(est,key['q'])
                    rows.append(dict(language=lang,case=case,arm=arm,fraction=frac,p=29,**met,estimate=pin(ep)))
            # Durable case checkpoint, even if interrupted by a time limit.
            dump('NAMES_ROWS',dict(rows=rows))
            print(lang,case,'done',flush=True)
        for case in range(4):
            seed=1297003000000+1000*li+case;b=books[case%2]
            pt,draws=source((ROOT/b['body']['path']).read_text(),seed);key,_=keygen(seed+10**13,83)
            pp=packet_for(pt,key,83,lang,0)
            assert decrypt(pp['ciphertext'],key,83)==pt
            write(G/'inputs'/f'scaling83_{lang}_{case}.json',pp)
            write(G/'answers'/f'scaling83_{lang}_{case}.json',dict(q=key['q'],seed=seed,book=b['id']))
            est=estimate(pp);ep=G/'names'/f'scaling83_{lang}_{case}.json';write(ep,est)
            rows.append(dict(language=lang,case=case,arm='L1249',fraction=0,p=83,**metrics(est,key['q']),estimate=pin(ep)))
    dump('NAMES_ROWS',dict(rows=rows))
    summary=[]
    for p in (29,83):
        for lang in ('en','fi'):
            for arm in ('L1249','C0nd','SHUFFLE','W8'):
                for frac in (0,.25,.5):
                    rr=[r for r in rows if (r['p'],r['language'],r['arm'],r['fraction'])==(p,lang,arm,frac)]
                    if not rr:continue
                    summary.append(dict(p=p,language=lang,arm=arm,fraction=frac,cases=len(rr),median_exact=float(np.median([r['exact'] for r in rr])),exact_range=[min(r['exact'] for r in rr),max(r['exact'] for r in rr)],median_top3=float(np.median([r['top3'] for r in rr])),median_mean_abs_offset=float(np.median([r['mean_abs_offset'] for r in rr])),chance=chance(rr,129712000+len(summary)) if arm in ('C0nd','SHUFFLE') else None))
    gate=[]
    for frac in (0,.25):
        primary=[r for r in summary if r['p']==29 and r['arm']=='L1249' and r['fraction']==frac]
        controls=[r for r in summary if r['p']==29 and r['arm'] in ('C0nd','SHUFFLE') and r['fraction']==frac]
        gate.append(dict(fraction=frac,accuracy=all(r['median_exact']>=20 and r['median_top3']>=26 for r in primary),controls_at_chance=all(min(r['chance']['exact_upper_p'],r['chance']['top3_upper_p'])>.01 for r in controls)))
    passed=any(r['accuracy'] and r['controls_at_chance'] for r in gate)
    dump('STAGE1',dict(status='PASS' if passed else 'FAIL_GATE',rows=summary,gate=gate,estimated_ladder_authorized=passed,next='estimated_and_oracle' if passed else 'oracle_only'))
    clock('stage1_after',gate=passed);print(json.dumps(dict(gate=gate,primary=[r for r in summary if r['arm']=='L1249'])),flush=True)

if __name__=='__main__':stage1()
