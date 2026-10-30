"""Run post-stop synthetic diagnostics; never accesses saved inputs."""
import json, subprocess, time, pathlib, hashlib
import tiny_physical as tiny
import audit_route as route
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations
P=pathlib.Path(__file__).parent

def fixture():
    for bank in combinations(range(5),3):
      for s in permutations(range(5)):
       opts=[[p for p in tiny.SWAPS if bank[a] not in [tiny.action(s,p)[r] for r in bank]] for a in range(3)]
       if all(opts):
        ps=tuple(x[0] for x in opts)
        return [('used',tiny.encrypt(bank,s,ps,[[0,1,2,0],[0,2,1,1]])),('unused',tiny.encrypt(bank,s,ps,[[0,0,0],[0,0]])),('empty',[[0,0]])]

def native(ct):
    inp='5 '+str(len(ct))+'\n'+''.join(str(len(r))+' '+' '.join(map(str,r))+'\n' for r in ct)
    p=subprocess.run([str(P/'generated/incremental_census')],input=inp,text=True,capture_output=True,check=True)
    got={}
    for line in p.stdout.splitlines():
        row=json.loads(line);t=tuple(row['class']);counts=Counter({tuple(x[:3]):x[3] for x in row['coefficients']})
        assert t not in got;got[t]=counts
        flat=row['text'];bodies=[];j=0
        for c in ct:bodies.append(flat[j:j+len(c)]);j+=len(c)
        assert tiny.encrypt(row['bank'],row['shuffle'],row['pairs'],bodies)==ct
        assert tiny.rename(bodies)==t
    return got,p.stderr.strip()

def require_error(fn):
    try:fn()
    except ValueError:return
    raise AssertionError('expected semantic rejection')

def main():
    start=time.monotonic();results=[]
    for name,ct in fixture():
        ref,n=tiny.oracle(ct);got,stats=native(ct)
        assert ref==got
        results.append({'fixture':name,'classes':len(ref),'legal_keys_visited':n,'keys_in_fibre':sum(sum(v.values()) for v in ref.values()),'native':stats})
    # 100 symbols make exactly two edits exactly 98%; all three names are
    # anchored so global permutation cannot improve the alignment.
    truth=tuple([0,1,2]*33+[0]);near=list(truth);near[10]=(near[10]+1)%3;near[11]=(near[11]+1)%3;near=route.canonical(near)
    far=list(near);far[12]=(far[12]+1)%3;far=route.canonical(far)
    assert route.distance(truth,near)==2 and route.distance(truth,far)==3
    weights=lambda s:Fraction(1)
    tie={truth:{(0,0,0):1},near:{(0,0,0):1},far:{(0,0,0):1}}
    reduced=route.reduce_classes(tie,lambda x:1,weights);g=route.grade(reduced,truth)
    assert g['width']==3 and g['truth_top_tie'] and g['material']
    g98=route.grade(route.reduce_classes({truth:tie[truth],near:tie[near]},lambda x:1,weights),truth)
    assert not g98['material']
    strict=route.grade(route.reduce_classes({truth:tie[truth],near:tie[near]},lambda x:2 if x==near else 1,weights),truth)
    assert strict['strict_miss'] and not strict['tie_miss']
    lextruth=max(truth,near);lex=route.grade(route.reduce_classes({truth:tie[truth],near:tie[near]},lambda x:1,weights),lextruth)
    assert lex['tie_miss'] and not lex['strict_miss']
    assert route.grade({},truth)['empty']
    zero=route.reduce_classes({truth:tie[truth],near:tie[near]},lambda x:int(x==truth),weights)
    assert zero[near][2]==0 and len(zero)==2
    assert route.distance(tuple([0,1,2]*20),tuple([1,2,0]*20))==0
    # Separate body relabelings can never masquerade as one global relabeling.
    assert route.distance(tuple([0,1,2]*20+[0,1,2]*20),tuple([0,1,2]*20+[1,2,0]*20))>0
    baseline={'a':{truth:{(0,0,0):1},near:{(0,0,0):1}},'b':{far:{(0,0,0):1}}}
    mutations=[{'a':{truth:{(0,0,0):1}},'b':baseline['b']},{'a':{truth:{(0,0,0):2},near:{(0,0,0):1}},'b':baseline['b']},{'b':baseline['a'],'a':baseline['b']}]
    for x in mutations:require_error(lambda:route.compare(baseline,x))
    coeff={(0,1,1):2};mass=route.keymass(coeff)
    manufactured={'classes':[{'plaintext':[0,1,2,0], 'coefficients':{'11':2},'class_mass':str(mass)}]}
    assert route.historical_adapter(manufactured)=={(0,1,2,0):coeff}
    broken=json.loads(json.dumps(manufactured));broken['classes'][0]['class_mass']='1';require_error(lambda:route.historical_adapter(broken))
    report=route.report(g);assert 'width=3' in report and 'material=True' in report
    # Detect report change by comparing regenerated numerical prose with its
    # independently specified expected string, rather than trusting a hash.
    expected=f"width=3; correct={g['correct']}; strict_miss=False; tie_miss={g['tie_miss']}; truth_top_tie=True; material=True"
    assert report==expected and report.replace('width=3','width=2')!=expected
    print(json.dumps({'status':'PASS_DIAGNOSTIC_ONLY','elapsed_seconds':time.monotonic()-start,'fixtures':results,'checks':['literal oracle complete class/coefficient counts','physical witnesses','global naming','strict versus lexical misses','98 percent boundary','zero-source class','empty fibre','class omission','coefficient mutation','identity swap','manufactured catalogue schema','report mutation'],'prior':'N7 exact Fraction; N5 synthetic mass 1; source likelihood shared in real route'},indent=2))
if __name__=='__main__':main()
