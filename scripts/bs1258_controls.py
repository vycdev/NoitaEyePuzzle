"""Physical checks, finite posterior census, and old-plant soft checks."""
from bs1258_soft import *
from bs1258_replay import replay


def score(p,key,S,H,unknown):
    hit,_=probes(p['crib'],key,p['n'],p['a']);rows=[]
    for a in unknown:
        for r in sorted(hit[a]):
            if key['T'][a][r]!=r:
                rows.append(dict(letter=a,row=r,truth=key['T'][a][r],top=int(np.argmax(S[a,r])),confidence=float(S[a,r].max())))
    good=sum(r['truth']==r['top'] for r in rows)
    return dict(moved_rows=len(rows),moved_correct=good,moved_top1=good/max(1,len(rows)),
                B_correct=int(np.sum(np.argmax(H,axis=1)==np.array(key['B']))),B_rows=p['n'],
                B_top1=float(np.mean(np.argmax(H,axis=1)==np.array(key['B']))),rows=rows)


def census(p,B,fixed):
    n=p['n'];a=p['a'];allowed=[swaprow(n,c) for c in choices(n)]
    bases=[B] if B is not None else itertools.permutations(range(n))
    domains=[[row] if row is not None else allowed for row in fixed]
    H=np.zeros((n,n));S=np.zeros((a,n,n));valid=[];tested=0
    for base in bases:
        for ts in itertools.product(*domains):
            tested+=1;k=dict(B=list(base),T=list(ts),q=p['q'])
            if encode(p['crib'],k,n,a)!=p['ciphertext']:continue
            valid.append(k);H[np.arange(n),base]+=1
            for j,row in enumerate(ts):S[j,np.arange(n),row]+=1
    assert valid
    return H/len(valid),S/len(valid),valid,tested


def run():
    clock('stage1_roundtrips');rows=[];faults=[]
    for i in range(10):
        p,a=plant('EN' if i%2==0 else 'FI',1258000100000+i,2);k=a['key']
        assert replay(p,k);H=np.eye(83)[k['B']];w=np.zeros((27,len(choices(83))))
        r=convert(p,H,w,k['T'],B=k['B'],seconds=10)
        assert r.get('key') and replay(p,r['key'])
        rows.append(dict(seed=a['seed'],characters=1027,seconds=r['seconds']))
        if i<2:
            bad=json.loads(json.dumps(p));b,t=(0,0) if i==0 else (3,60)
            bad['ciphertext'][b][t]=(bad['ciphertext'][b][t]+1)%83
            r=convert(bad,H,w,k['T'],B=k['B'],seconds=10)
            assert not r.get('key') and r['status']=='UNSAT'
            try:replay(bad,k)
            except AssertionError:pass
            else:raise AssertionError('FAULT_ACCEPTED')
            faults.append(dict(body=b,t=t,rejected=True))
    dump('ROUNDTRIPS1258',dict(utc=utc(),all_pass=True,cases=10,characters=10270,rows=rows,faults=faults))
    clock('stage1_tiny');rows=[]
    # B supplied / swaps supplied / jointly unknown, including6,7,8cards.
    for i,(n,a,mode) in enumerate([(6,2,'B'),(7,2,'B'),(8,2,'T'),(6,1,'joint')]):
        seed=1258000200000+i;rng=random.Random(seed);key=keygen(seed,2,n,a)
        pt=[[rng.randrange(a) for _ in range(25)] for _ in range(3)]
        p=dict(n=n,a=a,s=2,q=key['q'],crib=pt,ciphertext=encode(pt,key,n,a),copies=[])
        B=key['B'] if mode=='B' else None;fixed=key['T'] if mode=='T' else [None]*a
        exactH,exactS,valid,tested=census(p,B,fixed)
        H,w,S,meta=fit(p,B,fixed,15,seed,max_iterations=60,warm_iterations=24)
        # Converter is checked on the exact census tables, independently of
        # the uncalibrated surrogate's measured posterior error.
        exactw=np.zeros_like(w)
        for j in range(a):
            for k in valid:
                ss=tuple(r for r,v in enumerate(k['T'][j]) if r!=v)
                exactw[j,choices(n).index(ss)]+=1/len(valid)
        out=convert(p,exactH,exactw,fixed,B=B,beam=512,seconds=15)
        assert out.get('key') and out['key'] in valid,(i,mode,len(valid),out)
        # Best and second-best Hungarian scores checked against all n! scores.
        scores=sorted((sum(math.log(max(float(H[r,v]),1e-250)) for r,v in enumerate(base)) for base in itertools.permutations(range(n))),reverse=True)
        got=assignments(H,2)
        assert np.allclose([z[0] for z in got],scores[:2],atol=1e-8)
        rows.append(dict(n=n,a=a,mode=mode,tested=tested,legal_solutions=len(valid),
            B_mean_row_TV=float((.5*abs(H-exactH).sum(1)).mean()),
            swap_mean_row_TV=float((.5*abs(S-exactS).sum(2)).mean()),
            converter_exact_set_member=True,assignment_best_two_equal_bruteforce=True,fit=meta))
        print('TINY',n,mode,'keys',len(valid),'BTV',rows[-1]['B_mean_row_TV'],'STV',rows[-1]['swap_mean_row_TV'],flush=True)
    dump('TINY1258',dict(utc=utc(),all_pass=True,rows=rows,scope='Exact uniform legal-key posterior; surrogate error reported without posterior-calibration claim. Converter receives exact census marginals; optimization scores checked exhaustively.'))
    clock('stage1_old_plants');rows=[]
    for lang in ('EN','FI'):
        ip=ROOT/f'generated/sc1255/inputs/ladder_{lang}_k8.json'
        ap=ROOT/f'generated/sc1255/answers/ladder_{lang}.json'
        assert ip.exists() and ap.exists(),'Old1255 public synthetic fixture absent; reconstruct with frozen1255source if needed'
        d=read(ip);p=d['packet'];H,w,S,meta=fit(p,d['B'],d['fixed'],150,1258,max_iterations=180,warm_iterations=60)
        out=G/'outputs'/('old_'+lang+'.npz');np.savez_compressed(out,H=H,w=w,S=S)
        write(G/'outputs'/('old_'+lang+'.json'),meta)
        rows.append(dict(language=lang,input=pin(ip),answer=pin(ap),output=pin(out),fit=meta))
        print('OLD_SEALED',lang,meta['iterations'],meta['selected_phase'],flush=True)
    dump('SEAL_OLD1258',dict(utc=utc(),rows=rows,old_development_not_blind=True))
    for row in rows:
        d=read(ROOT/row['input']['path']);key=read(ROOT/row['answer']['path'])['key'];z=np.load(ROOT/row['output']['path'])
        row['score']=score(d['packet'],key,z['S'],z['H'],[j for j,r in enumerate(d['fixed']) if r is None])
        print('OLD_GRADE',row['language'],row['score']['moved_correct'],row['score']['moved_rows'],flush=True)
    passed=all(r['score']['moved_top1']>=.9 for r in rows)
    dump('OLD1258',dict(utc=utc(),rows=rows,all_pass=passed,rule='Each old B-supplied s2 k8plant must reach>=90%moved-row top1; analogous1254signal, distinct legal sparse family.'))
    dump('CONTROLS1258',dict(utc=utc(),roundtrips=10,faults=2,tiny=4,old_plants=len(rows),all_pass=passed))
    clock('stage1_complete');checkpoint('Stage1 physical posterior and old-plant checks')
    return passed


if __name__=='__main__':run()
