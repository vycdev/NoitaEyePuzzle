"""Finite mathematical oracle and prediction/outcome separation checks."""
from common import *
from itertools import permutations
import copy
from law import forecasts_only,count_only_counterexample
def main():
    initialize();clock('Closeout before finite occupancy oracle and forecast separation audit')
    laws=0;read_pairs=0
    for n in range(2,8):
        for d in permutations(range(n)):
            F=sum(i==x for i,x in enumerate(d))
            equal=sum(d[i]==i for i in range(n))
            unequal=sum(d[j]==i for i in range(n) for j in range(n) if i!=j)
            assert equal==F and unequal==n-F
            read_pairs+=n*n;laws+=1
    tested=0
    for line in (GEN/'attributions.jsonl').open():
        z=json.loads(line);a=forecasts_only(z);b=copy.deepcopy(z)
        b['S2']=-100000;b['E8']=987;b['b']=-1;b['counts']={};b['events']=[]
        for row in b['eligible']:
            row['relation']='CORRUPTED';row['same_read']=not row['same_read'];row['same_context']=not row['same_context']
        assert forecasts_only(b)==a;tested+=1
    assert tested==384
    save('LAW_VALIDATION.json',dict(status='PASS',finite_permutations=laws,ordered_reader_pairs=read_pairs,
         prediction_invariance_to_outcome_mutation=tested,counterexample=count_only_counterexample(),
         qualification='The uniform-reader formula is exact under its specified randomization, not automatically under the legal restricted-bank source/key distribution.'))
    print(json.dumps(dict(status='PASS',finite_permutations=laws,outcome_mutation_packets=tested)),flush=True)
    clock('Closeout finite law oracle checkpoint PASS')
if __name__=='__main__':main()
