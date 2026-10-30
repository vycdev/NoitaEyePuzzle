"""Independent arbitrary-precision integer primary predictions; no plants."""
from common504 import *
from fractions import Fraction
import sys
import numpy as np
from machines504 import IDS,key
sys.set_int_max_str_digits(0)

def exact_curve(k,counts,hist,T=8):
    U=np.asarray(k['actions'],int);r=k['read'];N=k['N']
    L=sum(counts);M=L*L-sum(n*n for n in counts);F=sum(hist)
    def B(H):
        left=np.zeros((N,N),dtype=object)
        for n,u in zip(counts,U):left+=n*H[u,:]
        out=np.zeros((N,N),dtype=object)
        for n,u in zip(counts,U):out+=n*left[:,u]-n*n*H[np.ix_(u,u)]
        return out
    def C(H):
        out=np.zeros((N,N),dtype=object)
        for n,u in zip(counts,U):out+=n*H[np.ix_(u,u)]
        return out
    def rc(H):return sum(n*H[x,x] for n,x in zip(counts,r))
    def rb(H):return sum(counts[a]*counts[b]*H[r[a],r[b]] for a in range(len(r)) for b in range(len(r)) if a!=b)
    D=B(np.eye(N,dtype=object));S=hist[1]*D;tail=F-hist[1];out=[]
    for ell in range(1,T+1):
        assert all(x>=0 for x in D.flat) and all(x>=0 for x in S.flat)
        assert sum(D[0])==M**ell
        out.append(Fraction(int(M*rc(S)+tail*(L**ell)*rb(D)),F*(L**ell)*M**(ell+1)))
        D=B(D);S=M*C(S)+hist[ell+1]*(L**ell)*D;tail-=hist[ell+1]
    return out

def main():
    clock('stage1_integer_primary_audit_start',3600)
    laws=read('SOURCE_LAWS.json')['books'];pred=read('PREDICTIONS.json')
    exact=[];summary=[];maxerr=0.
    for name in IDS:
        clock('integer_'+name,3600)
        source_row=next(x for x in pred['rows'] if x['id']==name)
        bs=[]
        for b,stored in zip(laws,source_row['books']):
            z=exact_curve(key(name,len(b['alphabet'])),b['counts'],b['K_histogram'])
            maxerr=max(maxerr,max(abs(float(x)-y) for x,y in zip(z,stored['lag'])))
            bs.append((b['language'],z));exact.append(dict(id=name,book=b['book'],lag=[str(x) for x in z]))
        lang={l:[sum((v[t] for ll,v in bs if ll==l),Fraction(0))/sum(ll==l for ll,v in bs) for t in range(8)] for l in ('en','fi')}
        mixed=[(a+b)/2 for a,b in zip(lang['en'],lang['fi'])]
        early=sum(mixed[:4])/4;late=sum(mixed[4:])/4
        qualifies=early<=Fraction(1,20) and 2*late>=3*early
        assert qualifies==source_row['qualifies']
        summary.append(dict(id=name,early=float(early),late=float(late),ratio=float(late/early),
            early_pass_exact=early<=Fraction(1,20),ratio_pass_exact=2*late>=3*early,
            qualifies_exact=qualifies,
            early_threshold_margin=float(Fraction(1,20)-early),ratio_threshold_margin=float(2*late-3*early),
            integer_fraction_sha256=hashlib.sha256((str(early)+'\n'+str(late)+'\n').encode()).hexdigest()))
        print(json.dumps(summary[-1]),flush=True)
    assert maxerr<1e-12
    bulk=GEN/'EXACT_PRIMARY_RATIONALS.json';bulk.write_text(json.dumps(exact)+'\n')
    save('EXACT_PRIMARY_CERTIFICATE.json',dict(status='PASS',method='Arbitrary-precision integer moment matrices. C numerator weights n_a; B numerator factors two independent integer gathers and subtracts n_a^2 diagonal terms. Exact denominators L and L^2-sum n_a^2. Rational K counts. All gate comparisons on exact Fraction values, no float threshold decisions.',
        arms=12,books=9,exact_book_arm_curves=108,exact_primary_lag_values=864,
        float64_max_error=maxerr,kept_exact=[],rows=summary,rational_bulk_pin=pin(bulk),
        chronology='Independent arithmetic audit written after predictions, before any physical generation; no settings or verdict changed. This is not the unrun Stage2 separate physical encoder control.'))
    clock('stage1_integer_primary_audit_checkpoint',3600)

if __name__=='__main__':main()
