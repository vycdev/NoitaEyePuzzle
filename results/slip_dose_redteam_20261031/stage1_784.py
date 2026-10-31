print('784_STAGE1_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from independent784 import *
import numpy as np
from scipy.stats import binomtest
def placement(xs,x):
    m=float((sum(y<x for y in xs)+.5*sum(y==x for y in xs))/len(xs))
    return {'midrank':m,'two_sided':min(1,2*min(m,1-m)),'le':int(sum(y<=x for y in xs)),'n':len(xs)}
groups=defaultdict(list)
with (OLD/'main/rows.jsonl').open() as f:
    for line in f:
        r=json.loads(line);groups[r['id']].append(r)
eye=[5,9,26,11,12,12,11,18,11,10,7]
out={}
for a,rs in groups.items():
    means=np.mean([r['gap_counts'] for r in rs],axis=0)
    chi=[sum((np.asarray(r['gap_counts'])-means)**2/np.maximum(means,.5)) for r in rs]
    target=float(sum((np.asarray(eye)-means)**2/np.maximum(means,.5)))
    gs=[placement([r['gap_counts'][j] for r in rs],x) for j,x in enumerate(eye)]
    # Exact finite-cohort tail with add-one; Bonferroni over exposed 11 gaps.
    for g,j in zip(gs,range(11)):
        g['lower_tail_add_one']=(1+g['le'])/(len(rs)+1);g['bonferroni11_lower']=min(1,11*g['lower_tail_add_one'])
    corners=[r for r in rs if r['CMm5']]
    out[a]={'n':len(rs),'CMm5':len(corners),'corner_medians':{k:float(np.median([r[k] for r in corners])) if corners else None for k in ['S2','E8','J','M','R','passages','closures','b']},'corner_bins':np.median([r['bins'] for r in corners],axis=0).tolist() if corners else None,'mean_gaps':means.tolist(),'gap_placements':gs,'GAPCHI':{'eye':target,**placement(chi,target)},'Omega':placement([r['Omega'] for r in rs],60/132)}
pairs={}
for b in ['K0_W1L','K0_F1L','R63_SB3L','TWS_SB3L_NULL','TW_SB3L']:
    aa={r['trial']:r for r in groups['TWS_SB3L']};bb={r['trial']:r for r in groups[b]};tt=sorted(aa.keys()&bb.keys())
    pairs[b]={}
    for lang in ['all','en','fi']:
        for e in ['CMm5','LATE4','LATE5']:
            ns=[t for t in tt if lang=='all' or aa[t]['language']==lang]
            w=sum(aa[t][e] and not bb[t][e] for t in ns);l=sum(bb[t][e] and not aa[t][e] for t in ns)
            pairs[b][lang+'/'+e]={'n':len(ns),'wins':w,'losses':l,'p':binomtest(w,w+l,.5,alternative='greater').pvalue if w+l else 1}
# Public geometry-only interpolation: difference-overlap amplitude per gap.
pred={};hist={};tw=out['TW_SB3L']['mean_gaps'];q6=out['TWS_SB3L']['mean_gaps']
def differences(bank):
    return [sum(a//41==b//41 and (b-a)%41==g for a in bank for b in bank) for g in range(2,13)]
base=[p+c for p in range(0,40,2) for c in (0,41)][:30];htw=differences(base);h6=differences(geometry(6,30)['bank'])
for q in range(2,7):
    h=differences(geometry(q,30)['bank']);hist[q]={'27':differences(geometry(q,27)['bank']),'30':h}
    means=[max(.01,tw[j]+(q6[j]-tw[j])*(h[j]-htw[j])/(h6[j]-htw[j])) if h6[j]!=htw[j] else q6[j] for j in range(11)]
    pred[q]={'gap_means':means,'Omega':sum(means[1::2])/sum(means)}
write(D/'SAVED_RECOUNT.json',{'groups':out,'paired':pairs,'Eye_gap2_note':'Gap2 selected after exposure; Bonferroni11 is a conservative within-spectrum correction, conditional on each synthetic prior. Zero is reported as finite tail bound, not population zero.'})
write(D/'PROJECTIONS_FROZEN.json',{'utc':utc(),'method':'Linear geometry-overlap interpolation/extrapolation of measured TW and q6 gap means, per gap. Not a fit to Eye values. Frozen before any fresh draw. Late-kernel projection deferred until kernel schema audit.','bank_difference_histograms':hist,'predictions':pred,'rank_lowest_Omega':sorted(range(2,7),key=lambda q:pred[q]['Omega'])})
checkpoint('stage1_saved',cells=len(out),rows=sum(map(len,groups.values())))
