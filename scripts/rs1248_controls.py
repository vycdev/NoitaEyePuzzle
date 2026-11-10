"""Reproduce supplementary hand counters, complete tiny costs and witnesses."""
from rs1248_common import *
def run():
    clock('supplementary_controls_before')
    rows=[]
    for kind in ('constant','period7'):
        ct=[[0 if kind=='constant' else t%7 for t in range(n)] for n in L]
        m=metrics(ct,True)
        for k in range(1,41):
            assert m['pooled_gap'][k-1]==(m['pooled_exposure'][k-1] if kind=='constant' or k%7==0 else 0)
            assert m['first'][k-1]==(m['pooled_exposure'][k-1] if k==(1 if kind=='constant' else 7) else 0)
        rows.append(dict(fixture=kind,pass_=True))
    v=metrics([[0]*n for n in L])['chi2'];assert math.isclose(v,918*82,abs_tol=1e-8)
    assert sum(int(m.sum()) for m in MASK)==918
    assert sum(int(m[1:].sum()) for m in MASK)==917
    dump('COUNTER_FIXTURES',dict(fixtures=rows,emissions=918,adjacent_exposure=917,chi_square_constant=v,pass_=True,
         qualification='Counter instruments, not legal source-framed packets. Initial hand expectation guessed918-9=909 adjacent opportunities and used exact floating equality for chi-square. The trie has918 nodes and917 edges because body starts were already deduplicated; floating equality changed to1e-8. No production counter or cohort changed. Added during main, before Eye placement.'))
    rows=[];perms=0
    for n in range(3,8):
        for a in range(1,n):
            readers=list(range(a));allowed=dest=0
            for u in itertools.permutations(range(n)):
                perms+=1;allowed+=all(u[r]!=0 for r in readers);dest+=(u[n-1]==0)
            assert allowed==(n-a)*math.factorial(n-1) and dest==math.factorial(n-1)
            rows.append(dict(n=n,a=a,row_allowed=allowed,row_total=math.factorial(n),destination_allowed=dest,pass_=True))
    dump('COST_ORACLE',dict(rows=rows,permutations_checked=perms,pass_=True,scope='Complete tiny row domains verify the analytic no-double and fixed-destination fractions; added before Eye placement.'))
    rows=[]
    for q in (40,82):
        us=[]
        for a in range(A):
            u=list(range(N));u[q],u[READERS[a]]=u[READERS[a]],u[q];us.append(u)
        u=list(range(N));u[0]=q;u[q]=3;u[3]=0;us[1]=u
        assert all(us[a][q]==READERS[a] for a in range(A))
        assert all(us[a][r]!=READERS[a] for a in range(A) for r in READERS)
        out=encode([[0,1,0]],list(range(N)),us)
        assert out==[[0,3,0]] and out==physical([[0,1,0]],list(range(N)),us)
        rows.append(dict(destination=q,text=[0,1,0],output=out[0],all_pair_no_doubles=True,every_read_card_goes_to_destination=True,
                         return_at_gap2=True,exceptional_U1_rows={'0':q,str(q):3,'3':0},other_actions='Swap r_a and q; fix all other sites.'))
    dump('FIXED_DESTINATION_COUNTEREXAMPLE',dict(rows=rows,meaning='Sending every read card to one outside-bank destination does not imply stay-away beyond one move. Known-key synthetic forward witnesses, not Eye fits.'))
    clock('supplementary_controls_complete',tiny_permutations=perms)
if __name__=='__main__':run()
