"""Frozen step784 row adapter, exact comparisons, and first-match finalizer."""
from common784 import *
from collections import Counter,defaultdict
import numpy as np
from scipy.stats import beta,binom
from functools import lru_cache
QS=['Q6','Q5','Q4','Q3','Q2'];REFS=['K0_F1L','R63_SB3L']
EPS=['CMm5','CMm','CM','CM5F','RUN5','LATE4','LATE5']
ALABELS=['FAILED_CONTROL','INCOMPLETE','REBUILD_FAULT','INSTRUMENT_WEAK','UNPOWERED','Q6_FADES','Q6_BEATS','Q6_HOLDS']
BLABELS=['FAILED_CONTROL','INCOMPLETE','INSTRUMENT_WEAK','UNPOWERED','DIAL_CANDIDATE','DIAL_KEEPS','DIAL_TRADE','DIAL_NO_OMEGA','DIAL_MIXED']
@lru_cache(None)
def tail(w,l):return float(binom.sf(w-1,w+l,.5)) if w+l else 1.
def interval(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.] if n else None
def event(v):
    v=list(v);k=int(sum(v));n=len(v)
    return dict(k=k,n=n,rate=k/n if n else None,exact95=interval(k,n))
def mid(xs,x):return (sum(v<x for v in xs)+.5*sum(v==x for v in xs))/len(xs) if xs else None
def place(xs,x):
    m=mid(xs,x);return 2*min(m,1-m) if m is not None else None
def paired(rows,a,b,e,lang='all'):
    aa={r['trial']:r for r in rows if r['id']==a and (lang=='all' or r['language']==lang)}
    bb={r['trial']:r for r in rows if r['id']==b and (lang=='all' or r['language']==lang)}
    ts=sorted(aa.keys()&bb.keys());c=[0]*4
    for t in ts:
        x,y=aa[t],bb[t]
        assert all(x[k]==y[k] for k in ['trial','index','book','language','stage']),'pairing across trials'
        if x.get('text_kind')==y.get('text_kind'):assert x['source_hash']==y['source_hash'],'unpaired source'
        if b==a+'_NULL':assert y['parent_hash']==x['packet_hash'],'null matched to another q'
        c[2*bool(x[e])+bool(y[e])]+=1
    return dict(n=len(ts),cells=c,wins=c[2],losses=c[1],p=tail(c[2],c[1]),p_reverse=tail(c[1],c[2]),discordant95=interval(c[2],c[1]+c[2]))
def state():
    p=D/'CONTROL_LEDGER.json';assert filehash(p)==(D/'CONTROL_LEDGER.sha256').read_text().strip();return read(p)
def seal(s):write(D/'CONTROL_LEDGER.json',s);(D/'CONTROL_LEDGER.sha256').write_text(filehash(D/'CONTROL_LEDGER.json')+'\n')
def decisions(z,s):
    bad=not s['controls_done'] or s['failed_control'] or s['logic_repairs']>2 or s['no_value_repairs']>4 or s['formatting_repairs']>3
    def A():
        if bad:return 'FAILED_CONTROL'
        if not s['complete']:return 'INCOMPLETE'
        if s['rebuild_fault']:return 'REBUILD_FAULT'
        if not s['instrument']:return 'INSTRUMENT_WEAK'
        if not s['power_A']:return 'UNPOWERED'
        q=z['dials'].get('Q6')
        if q is None:return 'INCOMPLETE'
        if q['K0']>=.01 or q['null']>=.01 or q['LATE5_R63']>=.01:return 'Q6_FADES'
        if max(q['K0'],q['R63'],q['null'])<.01:return 'Q6_BEATS'
        return 'Q6_HOLDS'
    def B():
        if bad:return 'FAILED_CONTROL'
        if not s['complete']:return 'INCOMPLETE'
        if not s['instrument']:return 'INSTRUMENT_WEAK'
        if not s['power_B']:return 'UNPOWERED'
        qs=[v for q,v in z['dials'].items() if s['built'].get(q,False)]
        for q in qs:
            if max(q['K0'],q['R63'],q['null'])<.002 and q['late_corner_share']>=.25 and q['J_inside'] and q['M_inside'] and abs(q['E8']-.227)<=.10 and q['Omega_all']>.02 and (q['corners']<16 or q['Omega_corners']>.02):return 'DIAL_CANDIDATE'
        for q in qs:
            if max(q['K0'],q['null'],q['LATE5_R63'])<.002 and q['Omega_all']>.02:return 'DIAL_KEEPS'
        good=[q for q in qs if q['Omega_all']>.02]
        if good and all(q['LATE5_R63']>=.002 for q in good):return 'DIAL_TRADE'
        if not good:return 'DIAL_NO_OMEGA'
        return 'DIAL_MIXED'
    return {'A':A(),'B':B()}
def primitive(rows):
    z={'dials':{}}
    for a in QS:
        rs=[r for r in rows if r['id']==a]
        if not rs:continue
        cc=[r for r in rs if r['CMm5']]
        def inside(k,t):return bool(cc) and np.quantile([r[k] for r in cc],.025)<=t<=np.quantile([r[k] for r in cc],.975)
        z['dials'][a]={'K0':paired(rows,a,'K0_F1L','CMm5')['p'],'R63':paired(rows,a,'R63_SB3L','CMm5')['p'],'null':paired(rows,a,a+'_NULL','CMm5')['p'],'LATE5_R63':paired(rows,a,'R63_SB3L','LATE5')['p'],'late_corner_share':sum(r['LATE4'] for r in cc)/len(cc) if cc else 0,'J_inside':bool(inside('J',111)),'M_inside':bool(inside('M',12)),'E8':float(np.median([r['E8'] for r in rs if r['E8'] is not None])),'Omega_all':place([r['Omega'] for r in rs if r['Omega'] is not None],60/132),'Omega_corners':place([r['Omega'] for r in cc if r['Omega'] is not None],60/132) if cc else None,'corners':len(cc)}
    return z
def validate(rows,counts,stage,adapter=True):
    assert dict(Counter(r['id'] for r in rows))==counts,'row counts first'
    assert len({(r['trial'],r['id']) for r in rows})==len(rows),'duplicate row'
    by={(r['trial'],r['id']):r for r in rows}
    for r in rows:
        assert r['stage']==stage,'pilot pooled into main'
        if stage!='fixture':assert r['trial']>=784000000,'780 rows pooled into main'
        assert r['M']==r['merged_windows'],'legacy graph rank read as M'
        assert r['n5']==r['component_sizes'].count(5),'n5 by class size at most five'
        assert r['S2']==sum(r['lag'][:32]) and r['bins']==[sum(r['lag'][a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]],'LATE5 event bins'
        assert r['gates']['S2_band']==(45<=r['S2']<=95),'S2 band exclusive'
        assert r['Omega']==sum(r['gap_counts'][1::2])/sum(r['gap_counts']),'Omega parity or off-by-one'
        assert r['gap_counts']==r['gaps64'][:11]
        assert r['gaps_total64']==sum(r['gaps64'])
        assert r['R']==sum(r['component_sizes']) and r['J']==len(r['component_sizes'])
        assert r['largest']==max(r['component_sizes'],default=0)
        b=r['bins'];nf=r['doubles']==0 and 45<=r['S2']<=95 and b[0]<=6 and b[1]>=8 and 327<=r['R']<=399 and 100<=r['J']<=122
        mf=r['M']>=12 and r['closures_m']>=7 and r['noncommuting']>=119 and r['triangle_agreements']>=25 and r['triangle_failures']==0
        assert r['MF']==mf and r['CMm']==(mf and nf) and r['CMm5']==(mf and nf and r['largest']<=5),'merged card'
        assert r['LATE5']==(45<=r['S2']<=95 and b[0]<=6 and b[1]>=8 and b[2]<=24 and b[3]>=28 and b[4]<=24),'LATE5 must read raw bins'
        assert r['LATE4']==(b[3]>=28 and b[2]<=24)
        assert r['role_seal']==digest([r['trial'],r['id'],stage,r['packet_hash']])
        if r['id'].endswith('_NULL'):
            p=by[r['trial'],r['id'][:-5]];assert p['packet_hash']==r['parent_hash'],'null q/parent mismatch'
        q=r.get('slip_q')
        if r['id'].startswith('Q'):
            assert q in range(2,7) and q==int(r['id'][1]),'q varying by alphabet or outside menu'
        if stage!='fixture' and r['id']=='K0_F1L':assert r['settling']==0 and r['text_kind']=='F1L','BACK given to K0'
        if stage!='fixture' and r['id'] in QS+REFS+['K0_W1','R63_W2']+[q+'_NULL' for q in QS]:
            arm=r['id'].removesuffix('_NULL');kind='SB3L' if arm in QS or arm=='R63_SB3L' else 'F1L' if arm=='K0_F1L' else 'W1' if arm=='K0_W1' else 'W2'
            if (D/'PLAN_EXPECTATIONS.json').exists():assert r['plan_hash']==read(D/'PLAN_EXPECTATIONS.json')[kind]['hash'],'far sites or wrong source plan'
    prim=[a for a in QS+REFS if a in counts]
    sets=[{r['trial'] for r in rows if r['id']==a} for a in prim]
    assert not sets or all(x==sets[0] for x in sets),'dropped trial kept in one cell'
    return True
def finalizer(rows,counts,stage):
    validate(rows,counts,stage);return decisions(primitive(rows),state())
def renderer(z,labels):return canonical({'labels':labels,'primitives':z})+'\n'
