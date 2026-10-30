import json, pathlib, sys, math
import numpy as np
from scipy.stats import beta, binom, multinomial
D=pathlib.Path(__file__).resolve().parent
G=D/'generated'
def cp(k,n):
    if not n:return None
    return [0 if k==0 else float(beta.ppf(.025,k,n-k+1)),1 if k==n else float(beta.ppf(.975,k+1,n-k))]
def test(a,b):
    x=sum(u and not v for u,v in zip(a,b));y=sum(v and not u for u,v in zip(a,b));n=x+y
    return {'lexical_only':x,'character_only':y,'p':float(min(1,2*binom.cdf(min(x,y),n,.5))) if n else 1.0,'difference':float(np.mean(np.array(a,dtype=float)-np.array(b,dtype=float))) if len(a) else None}
def power():
    n=256;out={}
    for tag,p,q in [('alternative',.1,.01),('null',.05,.05)]:
        x=p*(1-q);y=q*(1-p);v=x+y;z=0.
        for d in range(n+1):
            if not d: continue
            conditional=sum(binom.pmf(i,d,x/v) for i in range(d+1) if min(1,2*binom.cdf(min(i,d-i),d,.5))<.05)
            z+=binom.pmf(d,n,v)*conditional
        rng=np.random.default_rng(606001);N=20000;aa=rng.random((N,n))<p;bb=rng.random((N,n))<q;dd=(aa&~bb).sum(axis=1);ee=(bb&~aa).sum(axis=1);nn=dd+ee;pv=np.minimum(1,2*binom.cdf(np.minimum(dd,ee),nn,.5));sim=float((pv<.05).mean());out[tag]={'exact':z,'simulation':sim,'simulation_n':N,'simulation_se':math.sqrt(max(sim*(1-sim),1e-10)/N)}
    assert out['alternative']['exact']>=.8 and out['null']['exact']<=.05
    for x in out.values(): assert abs(x['exact']-x['simulation'])<6*x['simulation_se']+.001
    return out
def table(rows):
    result={}
    for lang in ['en','fi']:
      for law in ['WORD4','PHRASE']:
        rr=[r for r in rows if r['lang']==lang and r['law']==law];valid=[r for r in rr if 'results' in r];out={'draws':len(rr),'failures':len(rr)-len(valid),'failure_reasons':{},'books':{},'arms':{}}
        for r in rr:
            if 'fail' in r:out['failure_reasons'][r['fail']]=out['failure_reasons'].get(r['fail'],0)+1
            bk=str(r['book']);out['books'].setdefault(bk,{'draws':0,'complete':0});out['books'][bk]['draws']+=1;out['books'][bk]['complete']+=int('results' in r)
        for arm in ['lexical','character']:
            z=[r['results'][arm] for r in valid];eligible=[s for s in z if s['eligible']];out['arms'][arm]={'n':len(z),'eligible':len(eligible),'guards':sum(s['guards'] for s in z),'identity64':sum(s['identity64'] for s in z),'readerAvoid13':sum(s['readerAvoid13'] for s in z)}
            for name,fun,denom in [('exact' if law=='WORD4' else 'geometry',lambda s:s.get('exact' if law=='WORD4' else 'geometry',False),z),('run13',lambda s:s.get('Lmax',0)>=13,eligible),('near13',lambda s:s.get('near13',False),eligible)]:
                k=sum(fun(s) for s in denom);out['arms'][arm][name]={'count':k,'n':len(denom),'cp95':cp(k,len(denom))}
            for name in ['Lmax','N4','N8','RF','postLmax']:
                vals=[s[name] for s in eligible if s[name] is not None];out['arms'][arm][name+'_mean']=float(np.mean(vals)) if vals else None
        for ev,func in [('exact' if law=='WORD4' else 'geometry',lambda s:s.get('exact' if law=='WORD4' else 'geometry',False)),('run13',lambda s:s.get('Lmax',0)>=13)]:
            v=[r for r in valid if r['results']['lexical']['eligible'] and r['results']['character']['eligible']];out[ev+'_paired']=test([func(r['results']['lexical']) for r in v],[func(r['results']['character']) for r in v])
        out['lengths']={str(L):sum(r.get('L')==L for r in valid) for L in range(4,13) if any(r.get('L')==L for r in valid)}
        out['mask_equal_coordinates']={str(i):sum(sum(sum(m) for m in r['masks'])==i for r in valid) for i in range(25) if any(sum(sum(m) for m in r['masks'])==i for r in valid)}
        result[lang+'_'+law]=out
    return result
def primary(rows):
    groups=[]
    for lang in ['en','fi']:
        z=[r for r in rows if r['lang']==lang and r['law']=='WORD4' and 'results' in r and r['results']['lexical']['eligible'] and r['results']['character']['eligible']];groups.append(z)
    rr=sum(groups,[]);a=[r['results']['lexical']['exact'] for r in rr];b=[r['results']['character']['exact'] for r in rr];v=test(a,b);rng=np.random.default_rng(606100000);boot=np.zeros(20000);total=len(rr)
    if total:
        for g in groups:
            x=np.array([int(r['results']['lexical']['exact'])-int(r['results']['character']['exact']) for r in g]);
            if len(x):boot+=rng.choice(x,(20000,len(x)),replace=True).sum(axis=1)/total
        v['bootstrap95']=np.quantile(boot,[.025,.975]).tolist()
    else:v['bootstrap95']=None
    v['n']=total;v['verdict']='SOURCE_EFFECT_SUPPORTED' if v['p']<.05 and v['bootstrap95'] and v['bootstrap95'][0]>0 else 'SOURCE_EFFECT_UNRESOLVED';return v
def dump(path,obj):path.write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':
    if sys.argv[1]=='controls':
        empty=table([]);assert empty['en_WORD4']['draws']==0 and empty['fi_PHRASE']['arms']['lexical']['exact']['cp95'] is None
        fail=table([{'lang':'en','law':'WORD4','book':1,'fail':'INFEASIBLE_SOURCE:test'}]);assert fail['en_WORD4']['failures']==1
        dump(G/'empty_table.json',empty);assert json.loads((G/'empty_table.json').read_text())==empty
        p=power();dump(D/'POWER.json',p);dump(D/'FINALIZER_CONTROLS.json',{'empty_rebuild':'pass','empty_table_writer':'pass','failure_finalizer':'pass','serializer':'pass','cp_zero_n256':cp(0,256)[1]});print(json.dumps(p))
    else:
        rows=json.loads((G/(sys.argv[1]+'.json')).read_text());dump(D/(sys.argv[1].upper()+'_TABLES.json'),table(rows));dump(D/(sys.argv[1].upper()+'_PRIMARY.json'),primary(rows))
