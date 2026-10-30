"""Real checks and deliberately defective implementations used by the pilot."""
import collections, itertools, json, pathlib
from fractions import Fraction as F
from boundary import literal
from machinery import paths,packet
from writer import write,conditional_upper

def check_equal(observed,truth,reason):
    if observed!=truth: raise ValueError(reason)
def check_normalized(distribution):
    if sum(distribution.values(),F(0))!=1: raise ValueError('packet law lacks probability mass')
def check_lower(bound,truth):
    if bound>truth: raise ValueError('claimed lower exceeds exact success')
def run(directory):
    rejected={}
    def expect(name,fn):
        try: fn()
        except ValueError as e: rejected[name]=str(e)
        else: raise AssertionError('mutation survived: '+name)
    source=(0,0,1); row=(0,None,None)
    orders,legal=literal(source,row)
    # Mutant checks adjacency only when both positions are free.
    bad=[]
    for seq in orders:
        it=iter(seq); word=tuple(next(it) if v is None else v for v in row)
        if all(word[i]!=word[i+1] for i in range(len(word)-1) if row[i] is None and row[i+1] is None): bad.append(word)
    expect('ignore_fixed_neighbor',lambda:check_equal(set(bad),set(legal),'literal scan rejects fixed-neighbor adjacency'))
    words=paths((0,1,2),(None,)*3,4,False)
    mutant={word:F(1,len(words)) for word in words}
    expect('equiprobable_floor_words',lambda:check_equal(mutant,words,'indexed floor paths yield unequal word weights'))
    vectors=[(F(1),F(0)),(F(0),F(1))]
    actual=sum((a*b for a,b in vectors),F(0))/2
    mutant=(sum(a for a,b in vectors)/2)*(sum(b for a,b in vectors)/2)
    expect('multiply_average',lambda:check_lower(mutant,actual))
    p=packet(((None,None,None),),((0,0,1),),5,1,True)
    expect('omit_FAIL',lambda:check_normalized({k:v for k,v in p.items() if k!='FAIL'}))
    expect('overclaimed_lower',lambda:check_lower(F(20,27),F(19,27)))
    # Two histories are equiprobable. Stage two's conditional success is 1/4 or 3/4.
    # Stage one succeeds only on history A: P(both)=1/8, not marginal 1/4.
    assert F(1,2)*F(1,4)==F(1,8) < F(1,2)*F(1,2)
    assert F(1,4) <= F(1,4)  # every successful history (A) meets this lower
    assert (1-(1-F(1,3))**3)==F(19,27)
    # Exercise the same final JSON writer for empty, zero, undefined and an injected failure.
    report={'verdict':'FAILED_CONTROL','injected_failure':'overclaimed_lower','empty':[],'zero':'0','undefined':None,'rational':str(F(19,27)),'mutations':rejected}
    assert conditional_upper([F(0),F(1)],F(0),F(1,2)) is None
    assert conditional_upper([F(1,2),F(1,2)],F(0),F(1,2))==1
    report['message']='Injected overclaimed lower rejected; zero success means undefined conditional TV.'
    write(directory,report)
    return rejected
if __name__=='__main__': print(json.dumps(run(pathlib.Path(__file__).parent/'generated'/'rehearsal'),indent=2))
