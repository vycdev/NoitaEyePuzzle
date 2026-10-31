print('784_TABLES_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter784 import *
from decision784 import *
import math,decimal
def readrows(stage):
    return [json.loads(l) for slot in [0,1] for l in (G/stage/f'part{slot}'/'rows.jsonl').open()]
def exact_tail(w,l):
    d=w+l
    if not d:return '1'
    num=sum(math.comb(d,k) for k in range(w,d+1))
    with decimal.localcontext() as c:c.prec=35;return str(decimal.Decimal(num)/(decimal.Decimal(2)**d))
def build(stage,writeout=True):
    rs=readrows(stage);counts=dict(Counter(r['id'] for r in rs));validate(rs,counts,stage)
    z={'stage':stage,'input_counts':counts,'groups':{},'comparisons':{},'common_block_band':{},'primitives':primitive(rs)}
    for a in sorted(counts):
        for lang in ['all','en','fi']:
            rr=[r for r in rs if r['id']==a and (lang=='all' or r['language']==lang)]
            if not rr:continue
            g=RED.summary(rr);mat=np.asarray([r['gap_counts'] for r in rr]);mean=mat.mean(axis=0)
            chi=((mat-mean)**2/np.maximum(mean,.5)).sum(axis=1);eye=np.asarray([5,9,26,11,12,12,11,18,11,10,7]);eye_chi=float(((eye-mean)**2/np.maximum(mean,.5)).sum())
            g['GAPCHI']={'Eye_value':eye_chi,'one_sided_upper':float(np.mean(chi>=eye_chi)),'midrank':mid(list(chi),eye_chi),'mean_gap_counts':mean.tolist(),'distribution':T.desc(list(map(float,chi)))}
            g['gap_eye_midrank']=[mid(list(mat[:,j]),int(eye[j])) for j in range(11)]
            g['CMm5_corner_full']=[{k:r[k] for k in ['trial','language','bins','S2','E8','J','M','R','largest','n5','gap_counts','Omega','class_histogram','LATE4','LATE5','passages','closures','closures_m']} for r in rr if r['CMm5']]
            rem=rr;chain={}
            for key,fn in [('largest<=5_and_MF',lambda r:r['largest']<=5 and r['MF']),('S2',lambda r:r['gates']['S2_band']),('bin1',lambda r:r['gates']['bin1']),('bin2',lambda r:r['gates']['bin2']),('R',lambda r:r['gates']['R_band']),('J',lambda r:r['gates']['J_band'])]:
                before=len(rem);rem=[r for r in rem if fn(r)];chain[key]={'before':before,'after':len(rem),'exact95':interval(len(rem),before)}
            g['chain_largest_MF']=chain
            z['groups'][a+'/'+lang]=g
    pairs=[(a,b) for a in QS for b in REFS+[a+'_NULL'] if a in counts and b in counts]
    pairs += [(a,b) for a,b in zip(QS,QS[1:]) if a in counts and b in counts]
    if 'Q6_FORMS' in counts:pairs.append(('Q6_FORMS','K0_FORMS'))
    for a,b in pairs:
        for lang in ['all','en','fi']:
            zz={}
            for ep in EPS:
                p=paired(rs,a,b,ep,lang);p['p_exact_decimal']=exact_tail(p['wins'],p['losses']);zz[ep]=p
            z['comparisons'][a+':'+b+'/'+lang]=zz
    for a in QS:
        if a not in counts or a+'_NULL' not in counts:continue
        aa={r['trial']:r for r in rs if r['id']==a};bb={r['trial']:r for r in rs if r['id']==a+'_NULL'};out={}
        for x in [False,True]:
            for y in [False,True]:
                sub=[r for t in aa.keys()&bb.keys() if aa[t]['gates']['S2_band']==x and bb[t]['gates']['S2_band']==y for r in [aa[t],bb[t]]]
                out[str(int(x))+str(int(y))]={'n':len(sub)//2,'CMm5':paired(sub,a,a+'_NULL','CMm5')}
        z['common_block_band'][a]=out
    if writeout:
        p=G/'tables'/(stage+'_tables.json');write(p,z);write(D/(stage.upper()+'_TABLES.json'),{'path':str(p.relative_to(ROOT)),'sha256':filehash(p),'bytes':p.stat().st_size,'input_counts':counts})
        compact={'input_counts':counts,'groups':{a:{'n':g['n'],'medians':{f:g['scalar'][f]['median'] for f in ['S2','E8','Omega','R','J','M','largest','b']},'raw_bins':[s['median'] for s in g['raw_bins']],'events':{f:g['events'][f] for f in ['CMm','CMm5','CM5F','LATE4','LATE5']},'Omega_place':g['Omega_two_sided_placement'],'GAPCHI_upper':g['GAPCHI']['one_sided_upper']} for a,g in z['groups'].items() if a.endswith('/all')},'primitives':z['primitives']}
        write(D/(stage.upper()+'_COMPACT_TABLES.json'),compact);write(D/(stage.upper()+'_PAIRED.json'),z['comparisons'])
    return z
if __name__=='__main__':build(sys.argv[1]);checkpoint(sys.argv[1]+'_tables')
