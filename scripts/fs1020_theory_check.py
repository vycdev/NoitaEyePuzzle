"""Independent small exact certificates for OFF and the A27 KEY refutation."""
from fs1020_common import *
from tol1001_physical import physical_key

def main():
    checkpoint('theory_receipt_before');rows=[]
    for A in [27,30]:
        for sign in [1,-1]:
            sites=[p for p in range(83)if all((p+sign*s)%83 in set(range(0,2*A,2))for s in [50,80,63])]
            assert not sites;rows.append(dict(A=A,sign=sign,offsets=[50,80,63],common_reader_sites=sites))
    survivors=[];first_options=0
    for x,k in itertools.product(range(27),repeat=2):
        r,h,m=physical_key('M61_A4',[x,k,0,0],list(range(83)),27);inv={p:a for a,p in enumerate(r)}
        d=[m[c%27]for c in C0]
        for p in range(83):
            if not all(row[p]in inv for row in d):continue
            first_options+=1;after=[[m[inv[row[p]]][v]for v in row]for row in d]
            for q in range(83):
                if q==p or not all(row[q]in inv for row in after):continue
                after2=[[m[inv[row[q]]][v]for v in row]for row in after]
                third=[z for z in range(83)if z!=q and all(row[z]in inv for row in after2[3:])]
                assert not third
                survivors.append(dict(w=[x,k,0,0],first=p,second=q,six_body_third_sites=third))
    assert len(survivors)==5 and first_options==1513
    write(R/'THEORY_CHECK1020.json',dict(status='PASS',OFF=rows,KEY_A27=dict(words=729,first_output_options=first_options,two_output_survivors=survivors,third_output_survivors=0),proof_sha256=sha(R/'PROOFS1020.md')))
    checkpoint('theory_receipt_checkpoint',KEY_two_output_survivors=len(survivors),KEY_third_output_survivors=0)
if __name__=='__main__':main()
