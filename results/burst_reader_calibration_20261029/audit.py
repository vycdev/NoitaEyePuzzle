"""Post-seal independent recount; does not change the failed power gate."""
from common import *
import math,re
from collections import Counter
import numpy as np
from scipy.stats import mannwhitneyu

def lcp(a,b):
    for t,(x,y) in enumerate(zip(a,b)):
        if x!=y:return t
    return min(len(a),len(b))

def audit():
    clock('delivery before independent audit')
    for q in read('FREEZE.json')['files']:assert pin(ROOT/q['path'])==q
    eye=json.loads((ROOT/'results/reader_window_bursts_20261029/EYE.json').read_text())
    spectra=json.loads((ROOT/'results/reader_window_bursts_20261029/MAIN.json').read_text())['eye_spectrum']
    total=chars=blocks=0;results={}
    for stage,n in [('rehearsal',2),('pilot',32)]:
        for q in read(stage.upper()+'_CLOSED_SEAL.json')['files']:assert pin(ROOT/q['path'])==q
        packets=[json.loads(l) for l in (GEN/(stage+'.jsonl')).read_text().splitlines()]
        scored=[json.loads(l) for l in (GEN/(stage+'_scores.jsonl')).read_text().splitlines()]
        assert len(packets)==len(scored)==8*n
        models=json.loads((GEN/(stage+'_S2_spectra.json')).read_text())
        for row,z in zip(packets,scored):
            assert all(row[k]==z[k] for k in ('index','trial','fold','truth','null','language'))
            bursts=[]
            for p in eye['pairs']:
                mask=''.join('=' if a==b else '!' for a,b in zip(row['S'][p['i']],row['S'][p['j']]))
                assert mask[:p['opening']]=='='*p['opening'] and mask[p['opening']]=='!'
                bursts.extend(m.end()-m.start() for m in re.finditer(r'(?<==)!+(?==)',mask) if m.start()>=p['opening'])
            assert bursts==z['bursts'];hist=np.bincount(bursts,minlength=121)[1:121]
            for r in CANDIDATES:
                p1=spectra[r]['probabilities'];p2=models[str(z['fold'])][r]['probabilities']
                expected1=sum(math.log(p1[min(b,25)-1]) for b in bursts)
                expected2=float(np.dot(hist,np.log(np.asarray(p2))))
                assert expected1==z['S1']['log_composite_likelihood'][r]
                assert abs(expected2-z['S2']['log_composite_likelihood'][r])<1e-10
            total+=1
        # Independently rebuild every out-of-fold spectrum with bincount.
        for fold,m in models.items():
            for truth in CANDIDATES:
                bs=[b for z in scored if z['truth']==truth and not z['null'] and z['fold']!=int(fold) for b in z['bursts']]
                h=np.bincount(bs,minlength=121)[1:121]
                assert h.tolist()==m[truth]['counts']
                assert np.max(np.abs((h+.5)/(h.sum()+60)-np.asarray(m[truth]['probabilities'])))==0
        # Nulls occupy the row immediately after their matched original.
        for a,b in zip(packets[::2],packets[1::2]):
            assert not a['null'] and b['null'] and a['trial']==b['trial'] and a['truth']==b['truth']
            S,T=a['S'],b['S'];P=b['null_receipt']['P'];assert sorted(P)==list(range(83))
            assert [len(s) for s in S]==[98,102,117,101,136,123,118,119,113]
            for i in range(9):
                assert Counter(S[i])==Counter(T[i]);o=[24,24,24,5,9,5,20,20,20][i]
                assert S[i][:o+1]==T[i][:o+1]
                assert all(x!=y for x,y in zip(T[i],T[i][1:]));chars+=len(S[i])
                for j in range(i):assert lcp(S[i],S[j])==lcp(T[i],T[j])
            for h in a['H']:
                for body,start in [(h['i'],h['start']),(h['j'],h['other_start'])]:
                    assert T[body][start:start+h['length']]==[P[v] for v in S[body][start:start+h['length']]]
                blocks+=1
        powers={}
        for score in ('S1','S2'):
            def values(truth):
                return [z[score]['log_composite_likelihood']['LF4']-z[score]['log_composite_likelihood']['LF3'] for z in scored if z['truth']==truth and not z['null']]
            u=float(mannwhitneyu(values('LF4'),values('LF3'),alternative='greater').statistic)
            au=u/n**2;assert au==read(stage.upper()+'.json')['power'][score]['auc_LF4_vs_LF3']
            powers[score]={'Mann_Whitney_U':u,'denominator':n*n,'AUC':au}
        results[stage]=powers
    assert read('VERDICT.json')['verdict']=='TOO_WEAK' and not (GEN/'main.jsonl').exists()
    assert not (OUT/'MAIN_CLOSED_SEAL.json').exists()
    save('AUDIT.json',{'status':'PASS','sealed_packets_recounted':total,'matched_null_histogram_opening_characters':chars,
                      'block_spans_checked':blocks,'all_out_of_fold_spectra_rebuilt':True,'independent_regex_bursts':True,
                      'independent_rank_AUC':results,'main_not_generated':True,'scientific_freeze_unchanged':True})
    clock('delivery independent audit checkpoint')

if __name__=='__main__':audit()
