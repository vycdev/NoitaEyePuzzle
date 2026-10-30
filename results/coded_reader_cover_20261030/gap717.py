"""One authorized body read; export counts only, never raw bodies or a raw hash."""
from common717 import *
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
LENGTHS=[98,102,117,101,136,123,118,119,113]
def gaps(S):return {str(g):[sum(s[t]==s[t+g] for t in range(len(s)-g)) for s in S] for g in range(2,13)}
def main():
    clock('stage2_gap_receipt_before')
    save('GAP_RECEIPT_ADDENDUM.json',dict(statistic='Unchanged pooled within-body equal-label gaps2..12, openings retained. Recover integer numerator from committed full-lag rate and exact opportunity1027-9g.',inputs=['results/anomaly_scan_20261025/EYE_FEATURES.json','results/anomaly_scan_20261025/SCHEMA.json'],raw_file_reread=False,first_attempt='Raw JSON opened once; first lookup used display E1 instead of standard east1 and failed before extracting any body or statistic. No second raw read is made. The pre-existing receipt supplies the gap table.',per_body='Not available in pooled committed receipt; no per-body table required for the proof kill.',code=pin(D/'gap717.py')))
    assert gaps([[0,1,0,2,0,1,0]])['2']==[3]
    assert gaps([[0,1,0,2,0,1,0]])['3']==[0]
    assert not (D/'EYE_GAPS.json').exists(),'one-read receipt already exists'
    receipt=load(ROOT/'results/anomaly_scan_20261025/EYE_FEATURES.json');schema=load(ROOT/'results/anomaly_scan_20261025/SCHEMA.json')['names']
    pooled={};rate={}
    for g in range(2,13):
        x=receipt['values'][schema.index('lags:full:'+str(g))];n=1027-9*g;h=round(x*n);assert abs(x*n-h)<1e-9
        pooled[str(g)]=h;rate[str(g)]=dict(count=h,opportunities=n,committed_rate=x)
    save('EYE_GAPS.json',dict(names=NAMES,pooled=pooled,exact_integer_reconstruction=rate,raw_file_open_attempts=1,successful_raw_body_extractions=0,raw_body_or_hash_saved=False,receipt_inputs=[pin(ROOT/'results/anomaly_scan_20261025/SCHEMA.json'),pin(ROOT/'results/anomaly_scan_20261025/EYE_FEATURES.json')],tower_kills={str(ell):[g for g,n in pooled.items() if int(g)<ell and n] for ell in range(2,14)},scope='Proof signature only; no fitted key or other Eye statistic.'))
    clock('stage2_gap_checkpoint')
if __name__=='__main__':main()
