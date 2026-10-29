"""Cohort summaries; all intervals except onset counts are empirical endpoints."""
import math,statistics
from scipy.stats import beta
SCALAR_TARGET={'flatness':155.4469328140214,'b':110.9041095890411,'bc':92.26900584795321,'T_b':7116.508650519031,'T_bc':6863.093117408906,'EW_b':.08782557042401293}
MARGINAL_TARGET={'early_share':.06060606060606061,'late_share':.5151515151515151,'slope':.010473108393564188,'ratio':.4958886780518659}
STRUCT=('passages','extras','max_offsets','closures','noncommuting','triangle_agreements')
def distribution(values,target=None,lower=False):
    a=sorted(v for v in values if v is not None);n=len(a)
    if not n:return {'n':0,'missing':len(values),'median':None,'endpoints':None,'contains':None}
    lo=a[max(0,math.ceil(.025*n)-1)];hi=a[math.ceil(.975*n)-1]
    return {'n':n,'missing':len(values)-n,'median':a[(n-1)//2] if lower else statistics.median(a),'endpoints':[lo,hi],'contains':lo<=target<=hi if target is not None else None}
def interval(k,n):return [0 if k==0 else float(beta.ppf(.025,k,n-k+1)),1 if k==n else float(beta.ppf(.975,k+1,n-k))]
def cell(rows):
    n=len(rows);assert n
    onset=sum(r['onset'] for r in rows);scalars={k:distribution([r[k] for r in rows],v,True) for k,v in SCALAR_TARGET.items()}
    structure={}
    for k in STRUCT:
        lower=sum(r['hits'][k] is True for r in rows);upper=sum(r['hits'][k] is not False for r in rows);need=math.ceil(n*.1)
        structure[k]={'lower':lower,'upper':upper,'required':need,'pass':True if lower>=need else False if upper<need else None}
    doubles=sum(r['doubles'] for r in rows);scalar_pass=all(x['contains'] for x in scalars.values());structure_pass=all(x['pass'] is True for x in structure.values());card=scalar_pass and structure_pass and not doubles
    s2=distribution([r['S2'] for r in rows],66);e8=distribution([r['E8'] for r in rows],.227);e8exact=distribution([r['E8'] for r in rows],15/66)
    marginal={k:distribution([r['marginals'][k] for r in rows],v) for k,v in MARGINAL_TARGET.items()}
    return {'n':n,'onsets':onset,'onset_interval':interval(onset,n),'scalars':scalars,'structure':structure,'doubles':doubles,'unknown':sum(r['closure_status']=='UNKNOWN' for r in rows),'S2':s2,'E8':e8,'E8_exact':e8exact,'C6':distribution([r['C6'] for r in rows],32.5091324),'copy_fraction':distribution([r['copy_fraction'] for r in rows]),'marginals':marginal,'card':card,'v3':card and bool(s2['contains']) and bool(e8exact['contains']),'v5':card and bool(s2['contains']) and bool(e8['contains']) and all(x['contains'] for x in marginal.values()),'vetoes':sum(any(x is False for x in r['hits'].values()) for r in rows)}
def report(rows):
    groups={}
    for r in rows:groups.setdefault(r['id']+('-control' if r['control'] else ''),[]).append(r)
    assert len(groups)==12 and all(len(a)==32 for a in groups.values())
    out={}
    for k,v in groups.items():
        out[k]=cell(v);out[k]['languages']={lang:cell([r for r in v if r['language']==lang]) for lang in ('en','fi')}
    by={(r['trial'],r['id']):r for r in rows if not r['control']};pairs={}
    for alt,ref in [('DP2-S0','TB3-S0'),('GX-S0','TB3-S0'),('DP2-S1','TB3-S1'),('GX-S1','TB3-S1'),('TB3-S1','TB3-S0'),('DP2-S1','DP2-S0'),('GX-S1','GX-S0')]:
        counts=[0,0,0,0]
        for t in sorted({x[0] for x in by}):
            a=bool(by[t,ref]['onset']);b=bool(by[t,alt]['onset']);counts[(1 if a else 0)+(2 if b else 0)]+=1
        pairs[alt+'_vs_'+ref]=counts
    return {'cells':out,'paired':pairs}
