"""Faults carried through saved native witness interpretation, no new search."""
from wm1021_common import *
from wm1021_designs import *
from wm1021_controls import reduced,physical_decode
def parse(path,c):
    z=iter(Path(path).read_text().split());N=int(next(z));A=int(next(z));B=int(next(z))
    head=8 if c=='tolerant'else 7 if c=='relation'else 6
    for _ in range(head):next(z)
    for _ in range(4):
        n=int(next(z))
        for _ in range(n):next(z)
    for _ in range(N):next(z)
    ct=[]
    for _ in range(B):
        n=int(next(z));k=int(next(z));ct.append([int(next(z))for _ in range(n)])
        for _ in range(k):next(z)
    assert not list(z);return ct
def main():
    clock('stage1_native_fault_recount_before');actions,_=reduced();result=[]
    specs=menu()[:10]+menu()[-2:]
    for consumer in ['tolerant','relation','LDS','ANNEAL']:
        caught={}
        for i,spec in enumerate(specs):
            op=G/'outputs'/f'FINITE_{consumer}_{i:02}.jsonl';ct=parse(G/'inputs'/f'FINITE_{consumer}_{i:02}.in',consumer)
            hs=[h for h in map(json.loads,op.read_text().splitlines())if 'q'in h and not h.get('type')=='summary']
            for h in hs:
                w=h.get('w',h.get('keyword'));text=physical_decode(w,h['q'],ct,actions)
                correct=[invert(r,spec)for r in text]
                badspecs={'wrong_design':menu()[0]if spec['id']!='REV'else next(s for s in menu()if s['id']=='COL3_forward'),
                          'wrong_parameter':next(s for s in menu()if s['id']=='COL5_forward')}
                for name,bad in badspecs.items():
                    wrong=[invert(r,bad)for r in text]
                    if wrong!=correct:caught.setdefault(name,dict(case=i,native_output_sha256=sha(op),key_sha256=digest([w,h['q']]),
                        expected_original_sha256=digest(correct),mutant_original_sha256=digest(wrong)))
                if text!=correct:caught.setdefault('not_inverted',dict(case=i,native_output_sha256=sha(op),key_sha256=digest([w,h['q']]),
                    expected_original_sha256=digest(correct),mutant_original_sha256=digest(text)))
            if len(caught)==3:break
        assert len(caught)==3,(consumer,caught)
        result.append(dict(consumer=consumer,faults=caught))
    write(R/'NATIVE_FAULTS1021.json',dict(passed=True,checks=12,rows=result,
        scope='Each fault changes actual saved native complete-witness original text relative to independent physical positions-of-cards decode plus correct inverse. B2 external-boundary15th check remains in CONTROLS1021.'))
    clock('stage1_native_fault_recount_checkpoint',checks=12)
if __name__=='__main__':main()
