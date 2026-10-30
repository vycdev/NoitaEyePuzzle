"""Frozen production finalizer; fixtures invoke this same writer and renderer."""
from common698 import *
import math
from scipy.stats import beta
from markdown_it import MarkdownIt
ARMS=('DP24','K0','R_6_3','DP24_NULL')
PRIMARY=('X','Q')
STRATA=tuple((lang,j5) for j5 in (False,True) for lang in ('all','en','fi'))
def interval(k,n):
    return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.] if n else [None,None]
def rate(k,n):return dict(hits=k,n=n,rate=k/n if n else None,ci95=interval(k,n))
def value(row,stat,calibration=False):
    if row.get('FAIL'):return None
    if stat=='X':return row['x']['upper' if calibration else 'lower']
    if stat=='Q':
        if not row['x']['exact']:return 2.0 if calibration else 0.0
        return row['q']['restricted']['value']
    return row['q']['unrestricted']['value']
def quantile(v,q=.99):
    v=sorted(v);return v[max(0,math.ceil(q*len(v))-1)] if v else None
def distribution(values):
    v=sorted(x for x in values if x is not None)
    return dict(n=len(v),min=v[0] if v else None,median=quantile(v,.5),p90=quantile(v,.9),max=v[-1] if v else None)
def select(rows,arm,lang,j5):return [r for r in rows if r['id']==arm and (lang=='all' or r['language']==lang) and (not j5 or r.get('J5') is True)]
def evaluate(rows):
    result={}
    for stat in ('X','Q','Q_unrestricted'):
        thresholds={}
        for test_fold in (0,1):
            train=[value(r,stat,True) for r in rows if r['fold']!=test_fold and r['id'] in ('K0','R_6_3') and not r.get('FAIL')]
            thresholds[str(test_fold)]=quantile(train)
        rates={};folds={};dist={}
        for arm in ARMS:
            for lang,j5 in STRATA:
                key=f'{arm}/{lang}/'+('J5' if j5 else 'all');rs=select(rows,arm,lang,j5);hits=[]
                for r in rs:
                    t=thresholds[str(r['fold'])];v=value(r,stat)
                    hit=(r.get('FAIL',False) and arm!='DP24') or (v is not None and t is not None and v>t+1e-12)
                    hits.append((r['fold'],bool(hit)))
                rates[key]=rate(sum(h for _,h in hits),len(hits))
                for f in (0,1):folds[key+f'/fold{f}']=rate(sum(h for fold,h in hits if fold==f),sum(fold==f for fold,h in hits))
                dist[key]=distribution([value(r,stat) for r in rs])
        result[stat]=dict(thresholds=thresholds,rates=rates,fold_rates=folds,distributions=dist)
    return result
def decide(scores,failed=False,lemma=True,power=True):
    if failed:return 'FAILED_CONTROL'
    if not lemma:return 'LEMMA_FAILS'
    if not power:return 'STATISTIC_WEAK'
    for stat in PRIMARY:
        rates=scores[stat]['rates']
        false_ok=all(rates[f'{arm}/{lang}/'+('J5' if j5 else 'all')]['n']>0 and rates[f'{arm}/{lang}/'+('J5' if j5 else 'all')]['rate']<=.03 for arm in ARMS[1:] for lang,j5 in STRATA)
        strong=all(rates[f'DP24/{lang}/'+('J5' if j5 else 'all')]['n']>0 and rates[f'DP24/{lang}/'+('J5' if j5 else 'all')]['rate']>=.80 and rates[f'DP24/{lang}/'+('J5' if j5 else 'all')]['ci95'][0]>=.65 for lang,j5 in STRATA)
        if false_ok and strong:return 'BLOCK_TEST_POWERED'
    for stat in PRIMARY:
        rates=scores[stat]['rates'];dp=rates['DP24/all/all']
        false_ok=all(rates[f'{arm}/{lang}/'+('J5' if j5 else 'all')]['n']>0 and rates[f'{arm}/{lang}/'+('J5' if j5 else 'all')]['rate']<=.03 for arm in ARMS[1:] for lang,j5 in STRATA)
        if false_ok and dp['n'] and dp['ci95'][0]>=.30:return 'BLOCK_TEST_PARTIAL'
    return 'STATISTIC_WEAK'
def finalize(rows,out,*,failed=False,lemma=True,power=True,metadata=None):
    out=pathlib.Path(out);out.mkdir(parents=True,exist_ok=True)
    rows=sorted(rows,key=lambda r:(r['block'],ARMS.index(r['id'])))
    scores=evaluate(rows);verdict=decide(scores,failed,lemma,power)
    diagnostics={}
    for arm in ARMS:
        rs=[r for r in rows if r['id']==arm];ok=[r for r in rs if not r.get('FAIL')]
        diagnostics[arm]=dict(groups=len(rs),failed=len(rs)-len(ok),J5=sum(r.get('J5',False) is True for r in rs),x_exact=sum(r['x']['exact'] for r in ok),x_gap=distribution([r['x']['upper']-r['x']['lower'] for r in ok]),report32_exact=sum(r.get('x32',{}).get('exact',False) for r in ok),Q_ARI=distribution([r.get('ari_q') for r in ok]),X_ARI=distribution([r.get('ari_x') for r in ok]),selected_only_true=rate(sum(r.get('only_true') is True for r in ok),sum(r.get('only_true') is not None for r in ok)),unrestricted_minus_restricted=distribution([r['q']['unrestricted']['value']-r['q']['restricted']['value'] for r in ok]))
    report=dict(verdict=verdict,power_gate=power,metadata=metadata or {},diagnostics=diagnostics,statistics=scores,rows_sha256=digest(rows),frozen_row_order=ARMS)
    save(out/'REPORT.json',report)
    md=['# Letter-class block test',f'\n**{verdict}**. Synthetic data only. No unknown readable text was sought or produced.','\nX counts aligned positions, summed once per selected detected passage; overlapping positions count separately. X intervals are certified. Q is a fixed-budget searched maximum in bits, not a global optimum. Uncertified X sets have Q decisions conservatively set to zero and calibration to two.','\n|Statistic|Held-out fold 0 threshold|Held-out fold 1 threshold|','|---|---:|---:|']
    for stat in scores:md.append(f"|{stat}|{scores[stat]['thresholds']['0']}|{scores[stat]['thresholds']['1']}|")
    md+=['\n|Statistic / arm / language / stratum|Detected / total|Rate|Exact 95% interval|','|---|---:|---:|---|']
    for stat in scores:
        for arm in ARMS:
            for lang,j5 in STRATA:
                key=f'{arm}/{lang}/'+('J5' if j5 else 'all');v=scores[stat]['rates'][key]
                md.append(f"|{stat}/{key}|{v['hits']}/{v['n']}|{v['rate']}|{v['ci95']}|")
    text='\n'.join(md)+'\n';(out/'REPORT.md').write_text(text);(out/'REPORT.html').write_text(MarkdownIt('commonmark').enable('table').render(text))
    return report
if __name__=='__main__':
    import sys
    rows=json.loads(pathlib.Path(sys.argv[1]).read_text());finalize(rows,sys.argv[2],power=not (P/'POWER_GATE.json').exists() or json.loads((P/'POWER_GATE.json').read_text())['pass'])
