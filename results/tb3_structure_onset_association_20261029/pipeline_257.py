"""Frozen step 257 export, verification and exact language-stratified analysis."""
import collections, hashlib, json, math
from fractions import Fraction
from pathlib import Path
from exact_tests_257 import test,holm
from precheck_257 import exact
from physical_257 import FLOORS

FIELDS=tuple(FLOORS)
SCALARS=('b','C6','S2')

def rational(s):return Fraction(s)
def onset(b,c,s,e):return b>=Fraction('110.904') and s<=66 and c>=Fraction('32.5091324') and s>0 and 1000*e<=227*s

def make_row(q,s):
    assert q['id']==s['id']=='TB3' and q['trial']==s['trial'] and q['language']==s['language'] and q['book']==s['book']
    b,c,n,e,lag=exact(q['S']); assert b==Fraction(*s['b_fraction']) and c==Fraction(*s['C6_fraction'])
    assert n==s['S2'] and lag==s['lag_counts']
    assert onset(b,c,n,e)==s['onset']
    for key,floor in FLOORS.items():
        hit=s[key]>=floor and not(key=='closures' and s['closure_status']=='UNKNOWN') and not(key=='triangle_agreements' and s['triangle_failures']>0)
        assert type(s['hits'][key]) is bool and hit==s['hits'][key]
    return {'trial':q['trial'],'language':q['language'],'book':q['book']['id'],'source_trial':q['source_trial'],'key_trial':q['key_trial'],'b':str(b),'C6':str(c),'S2':n,'early':e,'onset':onset(b,c,n,e),'E8_only':n>0 and 1000*e<=227*n,'hits':s['hits'],'closure_status':s['closure_status'],'triangle_failures':s['triangle_failures']}

def validate(rows,expected):
    if len(rows)!=len(expected):raise ValueError('missing or extra row')
    if len({r['trial'] for r in rows})!=len(rows):raise ValueError('duplicate trial')
    if {r['trial'] for r in rows}!={r['trial'] for r in expected}:raise ValueError('wrong trial set')
    a={r['trial']:r for r in rows}; b={r['trial']:r for r in expected}
    for k in b:
        if a[k]!=b[k]:raise ValueError('record discrepancy '+str(k))
    for r in rows:
        if r['language'] not in ('en','fi') or set(r['hits'])!=set(FIELDS) or any(type(v) is not bool for v in r['hits'].values()):raise ValueError('invalid row')
        if r['onset']!=onset(rational(r['b']),rational(r['C6']),r['S2'],r['early']):raise ValueError('wrong onset')
    return True

def jsonrows(path):
    with open(path) as f:return [json.loads(x) for x in f if x.strip()]
def export(rows,path):
    with open(path,'w') as f:
        for row in rows:f.write(json.dumps(row,sort_keys=True,separators=(',',':'))+'\n')
def check_file(path,expected):return validate(jsonrows(path),expected)

def fraction_repr(f):return {'numerator':f.numerator,'denominator':f.denominator,'decimal':float(f)}
def describe(values):
    if not values:return {'n':0}
    v=sorted(values);n=len(v)
    return {'n':n,'min':str(v[0]),'median':str((v[(n-1)//2]+v[n//2])/2),'max':str(v[-1])}

def summary(rows):
    strata={lang:[r for r in rows if r['language']==lang] for lang in ('en','fi')}
    if any(not a for a in strata.values()):raise ValueError('missing stratum')
    groups={'en':strata['en'],'fi':strata['fi'],'pooled':rows};tables={};intersection={};unknown={};e8={};descs={}
    for name,a in groups.items():
        tables[name]={}
        for k in FIELDS:
            cell=[[sum(r['onset']==o and r['hits'][k]==h for r in a) for h in (True,False)] for o in (True,False)]
            on=cell[0][0]+cell[0][1]; off=cell[1][0]+cell[1][1]
            difference=Fraction(cell[0][0],on)-Fraction(cell[1][0],off) if on and off else None
            tables[name][k]={'onset_hit_miss':cell[0],'nononset_hit_miss':cell[1],'risk_difference':str(difference) if difference is not None else None}
        intersection[name]={str(o).lower():sum(r['onset']==o and all(r['hits'].values()) for r in a) for o in (True,False)}
        unknown[name]={str(o).lower():{'closures_unknown':sum(r['onset']==o and r['closure_status']=='UNKNOWN' for r in a),'triangle_veto':sum(r['onset']==o and r['triangle_failures']>0 for r in a)} for o in (True,False)}
        e8[name]={'E8_only':sum(r['E8_only'] for r in a),'onset':sum(r['onset'] for r in a),'n':len(a)}
        descs[name]={k:{str(o).lower():describe([rational(r[k]) for r in a if r['onset']==o]) for o in (True,False)} for k in SCALARS}
    tests={};pvalues=[]
    for k in FIELDS+SCALARS:
        inputs=[]
        for lang in ('en','fi'):
            a=strata[lang];inputs.append(([r['hits'][k] if k in FIELDS else rational(r[k]) for r in a],[r['onset'] for r in a]))
        res=test(inputs,binary=k in FIELDS);p=Fraction(res['numerator'],res['denominator']);res['p_reduced']=fraction_repr(p);tests[k]=res;pvalues.append(p)
    adjusted, decisions=holm(pvalues)
    for k,p,d in zip(FIELDS+SCALARS,adjusted,decisions):tests[k]['holm_adjusted']=fraction_repr(p);tests[k]['reject_at_0.01']=d
    return {'tables':tables,'all_hit_intersection':intersection,'unknown_and_veto':unknown,'E8_sensitivity':e8,'scalar_distributions':descs,'tests':tests}

def finalize(path,expected,out):
    try:
        data=jsonrows(path);validate(data,expected);result=summary(data)
        Path(out).write_text(json.dumps({'status':'PASS','result':result},indent=2,sort_keys=True)+'\n')
        return 'PASS'
    except Exception as exc:
        Path(out).write_text(json.dumps({'status':'DISCREPANCY','exception':type(exc).__name__,'reason':str(exc)},indent=2,sort_keys=True)+'\n')
        return 'DISCREPANCY'
