"""Stage1 tied-posterior, reduced exact-set, and decoder certificate checks."""
from pt1270_solver import *

def main():
    clock('stage1_correctness')
    # Independent finite averaging of one-letter emission masks.
    rng=np.random.default_rng(1270);w=rng.dirichlet(np.ones(3));rs=model.banks(8,3);c=5
    expected=np.zeros((8,8))
    for j in range(3):
        mask=np.ones((8,8));mask[c,:]*=1e-4;mask[:,rs[j]]*=1e-4;mask[c,rs[j]]=1
        expected+=w[j]*mask
    assert np.max(abs(expected-factors(w,c,rs,8)))<1e-14
    # The complete key with partial text must decode all missing letters and
    # satisfy the same nine-body physical and pull checks as a found key.
    rows=[]
    for i in range(2):
        p,a=plant('EN' if i==0 else 'FI',1270000000100+i)
        p['fixed_actions']={str(j):v for j,v in enumerate(a['T'])};p['cap']=30
        tag='stage1_fullkey_'+str(i);out,row=launch(tag,p)
        assert out['status']=='SAT' and out['keys'][0]['plaintext']==a['plaintext']
        rows.append(row)
        Q,cells,groups,clamped=letter_initial(p)
        assert np.max(abs(Q.sum(axis=1)-1))<1e-12
        assert all(np.array_equal(Q[cells[b][t]],Q[cells[c][u]]) for b,t,c,u,n in p['copies'])
        for b,r in enumerate(p['crib']):
            for t,v in enumerate(r):
                if v is not None:assert Q[cells[b][t],v]==1
    # Compare every legal six-card action's partial-text decoder certificate
    # with literal physical re-encryption of every tied possible completion.
    n=6;a=2;key=model.uniform_key(127006,n,a);pt=[[0,1,0,1,1],[0,1,0,0]]
    ct=model.physical(pt,key['T'],key['q'],n,a)
    p=dict(n=n,a=a,ciphertext=ct,fixed_q=key['q'],fixed_actions={'0':list(range(n))},crib=[[0,1,None,None,None],[0,1,None,None]],copies=[[0,2,1,2,1]],cap=30)
    got=[];wanted=[];legal_count=0
    for perm in itertools.permutations(range(n)):
        T=[list(range(n)),list(perm)]
        if not model.legal(T,n,a,2):continue
        legal_count+=1;k=replay(p,T)
        if k:got.append(tuple(perm))
        valid=False
        for xs in itertools.product(range(a),repeat=5):
            text=[[0,1,*xs[:3]],[0,1,*xs[3:]]]
            if text[0][2]!=text[1][2]:continue
            if model.physical(text,T,key['q'],n,a)==ct:valid=True;break
        if valid:wanted.append(tuple(perm))
    assert got==wanted and got
    dump('STAGE1_CHECKS',dict(status='PASS',finite_emission_error=float(np.max(abs(expected-factors(w,c,rs,8)))),fullkey_calls=rows,fullkey_characters=2054,reduced_legal_keys_examined=legal_count,reduced_certificate_sets_equal=True,reduced_certificates=len(got)))
    checkpoint('STAGE1_CHECKS',dict(status='PASS',fullkey='2/2',finite_certificate_sets='equal'))
if __name__=='__main__':main()
