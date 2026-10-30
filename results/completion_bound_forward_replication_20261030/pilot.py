#!/Users/vycdev/eyeloop/venv/bin/python
import collections, json, pathlib, time
from fractions import Fraction as F
from boundary import literal,dp
from machinery import bins,paths,packet,protected,base,endpoint,certify,boundB,tv,count
from validation import run as validate_mutants
from n83 import compact
from writer import conditional_upper
import math

def require(condition,why):
    if not condition: raise ValueError(why)

def checks():
    row=(None,)*3; source=(0,0,1); order,legal=literal(source,row)
    require(len(legal)==1 and len(order)==3,'literal 001')
    mass=sum(paths(source,row,5,True).values(),F(0)); require(mass==F(1,3),'uniform mass')
    require(1-(1-mass)**3==F(19,27),'cap mass')
    faults={}
    def reject(name,test):
        try: test()
        except ValueError as e: faults[name]=str(e)
        else: raise AssertionError('fault escaped '+name)
    reject('ignore_fixed_neighbor',lambda:require(dp((0,1,0),(None,1,0))==2,'whole-row oracle has one completion'))
    # M=2, three residuals: explicit indexed paths have nonuniform word masses.
    weights=paths((0,1,2),(None,)*3,2,False)
    require(len(set(weights.values()))>1,'weighted sensitivity')
    reject('equiprobable_floor_words',lambda:require(len(set(weights.values()))==1,'weighted path oracle yields unequal masses'))
    actual=F(0); marginal=F(1,2)*F(1,2)
    reject('multiply_average',lambda:require(marginal<=actual,'opposing placement success vectors'))
    p=packet((row,),(source,),5,1,True)
    reject('omit_FAIL',lambda:require(sum(v for k,v in p.items() if k!='FAIL')==1,'packet mass deficit'))
    reject('overclaim',lambda:require(F(20,27)<=F(19,27),'literal cap success'))
    # Stage one chooses A/B equally and always succeeds; stage two succeeds 1/4 or 3/4.
    # Uniform conditional lower is 1/4, while marginal stage success is 1/2.
    require(min(F(1,4),F(3,4))==F(1,4) and (F(1,4)+F(3,4))/2==F(1,2),'history conditional')
    return faults

def carrier(spec, save=None):
    start=time.monotonic(); B,_,_=protected(spec)
    laws=[endpoint(spec,ideal) for ideal in (False,True)]
    elapsed=time.monotonic()-start; comparisons=[]; archive={'endpoints':[], 'packets':[]}
    for h in spec['h']:
      for C in spec['C']:
        outputs=[]; lower=[]
        for which in range(2):
          result=collections.defaultdict(F); alpha=F(0)
          grouped=collections.defaultdict(F)
          for P,w in laws[which][h].items(): grouped[base(spec,P,B)]+=w
          for rows,w in grouped.items():
            fl,un=certify(spec,rows,C); alpha+=w*(fl if which==0 else un)
            for source,row in zip(spec['S'],rows):
                orders, legal=literal(source,row); K,D,u,ell,_=count(source,row,spec['M'])
                require((len(legal),len(orders))==(K,D),'literal/DP mismatch')
                uniform=sum(paths(source,row,spec['M'],True).values(),F(0))
                floor=sum(paths(source,row,spec['M'],False).values(),F(0))
                require(u==uniform and ell<=floor,'indexed paths disagree with certificate')
            for k,v in packet(rows,spec['S'],spec['M'],C,which==1).items(): result[k]+=w*v
          require(sum(result.values(),F(0))==1,'packet normalization')
          require(alpha<=1-result['FAIL'],'certificate overclaims')
          outputs.append(result); lower.append(alpha)
        if save is not None:
            archive['packets'].append({'h':h,'C':C,'laws':[[[k if isinstance(k,str) else [list(x) for x in k],str(v)] for k,v in law.items()] for law in outputs]})
        alltv=tv(*outputs); bound=boundB(spec,h,C)
        require(alltv<=bound,'output TV bound')
        successes=[1-x['FAIL'] for x in outputs]
        if all(successes):
            norm=[{k:v/successes[i] for k,v in outputs[i].items() if k!='FAIL'} for i in range(2)]
            conditional=tv(*norm); alpha=min(lower); upper=conditional_upper(successes,alpha,bound)
            require(conditional<=upper,'conditional TV bound')
        else: conditional=None; upper=None
        old=F(1,spec['N']**h)
        for i,row in enumerate(spec['S']):
            m=sum(t>spec['OPEN'][i] and t not in B[i] for t in range(len(row)))
            for n in range(2,m+1): old*=F(spec['M']//n,spec['M'])
        common=min(lower)
        comparisons.append({'h':h,'C':C,'actual_all_output_TV':alltv,'actual_conditional_TV':conditional,'certified_conditional_upper':upper,'certified_common_alpha':common,'certified_floor_alpha':lower[0],'certified_ideal_alpha':lower[1],'exact_floor_success':successes[0],'exact_ideal_success':successes[1],'B':bound,'old_alpha':old,'old_conditional_upper':min(F(1),bound/old) if old else F(1)})
    if save is not None:
        archive['endpoints']=[{'law':i,'h':h,'distribution':[[list(k),str(v)] for k,v in law[h].items()]} for i,law in enumerate(laws) for h in spec['h']]
        save.write_text(json.dumps(archive,sort_keys=True,separators=(',',':'))+'\n')
    return {'name':spec['name'],'endpoint_seconds':elapsed,'elapsed_seconds':time.monotonic()-start,'cells':comparisons}

def main():
    root=pathlib.Path(__file__).parent; spec=json.loads((root/'SPECIFICATIONS.json').read_text()); faults=validate_mutants(root/'generated'/'rehearsal')
    carriers=[]
    # Deliberately distinct non-main, small and deterministic.
    for name,S,O in [('repeated',[[0,0,1],[0,1,0]],[-1,-1]),('boundary',[[0,1,0,2],[0,1,2,0]],[0,0]),('zero',[[0,1,0,1,0],[0,1,0,1,0]],[-1,-1])]:
        x={'name':name,'N':3,'M':7,'S':S,'OPEN':O,'H':[{'i':0,'j':1,'start':2,'other_start':2,'length':1}],'h':[0,1,8],'C':[1,3,8]}
        carriers.append(carrier(x))
    assert any(c['actual_all_output_TV']>0 for x in carriers for c in x['cells'])
    assert any(c['certified_conditional_upper'] is not None and c['certified_conditional_upper']<1 for x in carriers for c in x['cells'])
    out={'faults_rejected':faults,'carriers':carriers}
    (root/'generated'/'pilot.json').write_text(json.dumps(out,indent=2,default=compact)+'\n')
    print(json.dumps({'faults':faults,'carriers':[(c['name'],c['elapsed_seconds']) for c in carriers]}))
if __name__=='__main__': main()
