"""Stricter fitted-table integration replay; stop at first tiny failure.

The initial Stage1 converter check fed exact census marginals. This check
feeds the actual fitted tables to the frozen converter. It does not tune it.
"""
from bs1258_controls import *


def main():
    clock('tiny_integration_replay');rows=[]
    for i,(n,a,mode) in enumerate([(6,2,'B'),(7,2,'B'),(8,2,'T'),(6,1,'joint')]):
        seed=1258000200000+i;rng=random.Random(seed);key=keygen(seed,2,n,a)
        pt=[[rng.randrange(a) for _ in range(25)] for _ in range(3)]
        p=dict(n=n,a=a,s=2,q=key['q'],crib=pt,ciphertext=encode(pt,key,n,a),copies=[])
        B=key['B'] if mode=='B' else None;fixed=key['T'] if mode=='T' else [None]*a
        eh,es,valid,tested=census(p,B,fixed)
        H,w,S,meta=fit(p,B,fixed,15,seed,max_iterations=60,warm_iterations=24)
        out=convert(p,H,w,fixed,B=B,beam=512,seconds=15)
        ok=bool(out.get('key')) and out['key'] in valid
        tag='tiny_integration_'+str(n)+'_'+mode
        op=G/'outputs'/(tag+'.npz');np.savez_compressed(op,H=H,w=w,S=S)
        write(G/'inputs'/(tag+'.json'),dict(packet=p,B=B,fixed=fixed,seed=seed))
        write(G/'answers'/(tag+'.json'),dict(key=key,posterior_solutions=len(valid)))
        bests=assignments(H,2)
        detail=[]
        for r in range(n):
            hits=0;touches=0
            for row in pt:
                for t,z in enumerate(row):
                    v=readers(n,a)[z];seen=set()
                    for j in reversed(row[:t]):
                        v=key['T'][j][v];seen.add(v)
                        if v==r:touches+=1
                        v=key['B'][v]
                    hits+=r in seen
            probs=H[r]/H[r].sum();entropy=float(-(probs*np.log(np.maximum(probs,1e-250))).sum()/math.log(n))
            detail.append(dict(row=r,top=int(np.argmax(H[r])),truth=key['B'][r],confidence=float(H[r].max()),
                true_probability=float(H[r,key['B'][r]]),normalized_entropy=entropy,observations_touching=hits,path_touches=touches))
        rec=dict(n=n,a=a,mode=mode,seed=seed,pass_integration=ok,status=out['status'],via=out['via'],
            trials=out['trials'],seconds=out['seconds'],legal_posterior_solutions=len(valid),
            B_top1_correct=int(np.sum(np.argmax(H,axis=1)==key['B'])),B_rows=n,
            B_mean_row_TV=float((.5*abs(H-eh).sum(1)).mean()),
            swap_mean_row_TV=float((.5*abs(S-es).sum(2)).mean()),
            assignments=[dict(score=z[0],base=z[1],correct_rows=sum(x==y for x,y in zip(z[1],key['B'])),
                exact_replay=encode(pt,dict(B=z[1],T=key['T'],q=key['q']),n,a)==p['ciphertext']) for z in bests],
            B_row_anatomy=detail,tables=pin(op),fit=meta)
        rows.append(rec);print('INTEGRATION_REPLAY',n,mode,ok,'B_rows',rec['B_top1_correct'],'/',n,flush=True)
        if not ok:break
    initial=read(R/'INTEGRATION1258.json')
    assert [(x['n'],x['mode'],x['pass_integration']) for x in rows]==[(x['n'],x['mode'],x['pass_integration']) for x in initial['rows']]
    dump('INTEGRATION_REPLAY1258',dict(utc=utc(),all_pass=False,rows=rows,initial_result_reproduced=True,
        stop='First failure ends integration checks. The fourth case is not run. No solver change or new full-size experiment.',
        correction='The earlier exact-census converter check was insufficient to establish fitted-table integration. CONTROLS1258/FREEZE1258 all-pass wording is superseded for eligibility by this failed supplement; historical bytes preserved.'))


if __name__=='__main__':main()
