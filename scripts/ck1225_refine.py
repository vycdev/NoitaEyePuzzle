"""Use the remaining Stage2 allowance only on unresolved exact cardinalities."""
from ck1225_factor import *
def main():
    clock('stage2_final_count_refinement');old=read(R/'FACTOR_COUNTS1225.json');out=[];trials=[]
    for group in old['rows']:
        rr=read(ROOT/group['receipt']['path']);new=[]
        for r in rr:
            if r['admissible_count']is None:
                i=r['i'];p=G/f'inputs/fresh_{group["group"]}_{i}.json';a=read(G/f'answers/fresh_{group["group"]}_{i}.json');mm=[{int(g):h for g,h in m.items()}for m in read(p)['maps']];t=time.monotonic()
                try:
                    got=bounded_factor(mm,a['lens'],8);assert member(a['window_powers'],got);q=G/f'outputs/refined_{group["group"]}_{i}.json';write(q,got);r=r|dict(admissible_count=got['admissible_count'],assignment_bits=got['assignment_bits'],set_receipt=pin(q));status='COMPLETE'
                except (RuntimeError,TimeoutError)as ex:status=repr(ex)
                trials.append(dict(group=group['group'],i=i,result=status,seconds=time.monotonic()-t));clock('refinement_case')
            new.append(r)
        p=G/f'outputs/refined_{group["group"]}.json';write(p,new);nn=[r['admissible_count']for r in new if r['admissible_count']is not None];out.append(group|dict(exact_counts=len(nn),unknown_counts=len(new)-len(nn),count_range=[min(nn),max(nn)]if nn else None,bits_range=[math.log2(min(nn)),math.log2(max(nn))]if nn else None,receipt=pin(p)))
    dump('REFINED_FACTOR_COUNTS1225',dict(utc=utc(),rows=out,trials=trials,budget='8seconds per previously unresolved count, within the45minute Stage2 allowance. No packet or model change.'))
    print('REFINED',[(r['group'],r['exact_counts'])for r in out],flush=True)
if __name__=='__main__':main()
