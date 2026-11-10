"""Finite exact checks, 60 keys, and supplied-key native puzzle controls."""
from tq1283_common import *
from tq1283_child import native_input,parse
from tq1283_model import lm_score
import numpy as np
def run():
    clock('stage0_checks_before');rows=[];faults=[]
    for n in (29,37,47,59,71,83):
        for j in range(10):
            key,_=keygen(1283000000+n*100+j,n);rng=random.Random(1283990000+n*100+j);pt=[[rng.randrange(27) for _ in range(nn)] for nn in L]
            ct=encrypt(pt,key,n);p=dict(n=n,a=27,readers=readers(n),ciphertext=ct,crib=[[None]*nn for nn in L],language='en')
            assert decrypt(ct,key,n)==pt and certificate(p,key,pt)
            rows.append(dict(p=n,key_index=j,characters=sum(L),mismatches=0))
            if j<2:
                stem=G/'tmp'/f'check_{n}_{j}';native_input(p,str(stem)+'.in')
                Path(str(stem)+'.warm').write_text(' '.join(map(str,key['q']+sum(key['T'],[]))))
                clock('stage0_known_key_child',solver=True,p=n,key_index=j)
                subprocess.run([str(G/'search'),str(stem)+'.in',str(G/'lm_en.bin'),str(stem)+'.out','0','1283',str(stem)+'.warm'],check=True,timeout=10)
                out=parse(str(stem)+'.out');assert out['plaintext']==pt and out['reader_hits']==1027
                assert abs(out['lm']-lm_score(pt,'en'))<1e-7
            if j==0:
                bad=dict(p);bad['ciphertext']=[r[:] for r in ct];bad['ciphertext'][1][0]=(ct[1][0]+1)%n
                assert not certificate(bad,key,pt);faults.append(dict(p=n,wrong_reset_observation_rejected=True))
    clock('stage0_exhaustive_child',solver=True)
    tiny=json.loads(subprocess.check_output([str(G/'search'),'--selftest'],text=True,timeout=180))
    # Independently enumerate every 7-card permutation for three random soft
    # tables and compare the native legal rounding maxima and name assignment.
    rng=np.random.default_rng(1283);rounding=[];n,a=7,4;rs=readers(n,a)
    for case in range(3):
        Q=rng.random((n,n))+.01;T=rng.random((a,n,n))+.01
        path=G/'tmp'/f'round_{case}.txt';out=path.with_suffix('.warm')
        path.write_text(' '.join(map(str,[n,a,*rs,*Q.ravel(),*T.ravel()])))
        clock('stage0_rounding_child',solver=True,case=case)
        subprocess.run([str(G/'search'),'--round',str(path),str(out)],check=True,timeout=20)
        vals=list(map(int,out.read_text().split()));q=vals[:n];moves=[vals[n+j*n:n+(j+1)*n] for j in range(a)]
        assert legal(dict(q=q,T=moves),n,a)
        allp=list(itertools.permutations(range(n)))
        best=max(sum(math.log(Q[g,r]) for r,g in enumerate(pp)) for pp in allp)
        assert abs(best-sum(math.log(Q[g,r]) for r,g in enumerate(q)))<1e-9
        for j in range(1,a):
            best=max(sum(math.log(T[j,r,v]) for r,v in enumerate(pp)) for pp in allp if defect(pp) in (0,2) and all((pp[r]+1)%n!=rs[j] for r in rs))
            assert abs(best-sum(math.log(T[j,r,v]) for r,v in enumerate(moves[j])))<1e-9
        rounding.append(dict(case=case,name_maximum_equal=True,all_legal_move_maxima_equal=True))
    dump('STAGE0',dict(status='PASS',known_key_rows=rows,characters=60*1027,mismatches=0,native_known_key_controls=12,injected_faults=faults,toy=tiny,legal_rounding=rounding,scope='Reduced toy has 4 letters and one variable action, all legal values, all 7! names, and all 4^3 texts. The other actions are fixed. Decoder consistency is compared with physical full enumeration under zero/one/two supplied letters.'))
    clock('stage0_checks_after');return True
if __name__=='__main__':run()
