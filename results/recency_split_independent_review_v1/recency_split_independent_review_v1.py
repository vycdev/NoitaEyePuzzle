import hashlib, itertools, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
SUBJECT=ROOT/'results/recency_split_solver_v1/attempt_03/recency_split_solver_v1.py'
EXPECTED='9d1166ab64c726bf0f00b0a3ec2d55e4ce5ce35ce1235ad0577458cce8c23a58'
sha=lambda b:hashlib.sha256(b).hexdigest()

def words(alphabet, max_length):
    return [tuple(w) for n in range(max_length+1) for w in itertools.product(alphabet, repeat=n)]

def consecutive_returns(body):
    positions={a:[] for a in range(3)}
    for i,a in enumerate(body): positions[a].append(i)
    result=[]
    for a, ps in positions.items():
        for left,right in zip(ps,ps[1:]):
            result.append((a, tuple(body[left+1:right])))
    return result

def physical_event_memory(bodies, mapping):
    """Process each original event; each class/body has its own last-output cell."""
    for body in bodies:
        last={0:None,1:None}
        for label in body:
            cls=mapping[label]
            if last[cls]==label: return False
            last[cls]=label
    return True

def literal_cnf_truth(bodies, mapping):
    """Evaluate the two clauses emitted by attempt_03 for every consecutive return."""
    for body in bodies:
        for a, inside in consecutive_returns(body):
            xa=bool(mapping[a])
            xs=[bool(mapping[b]) for b in sorted(set(inside))]
            clause_one=(not xa) or any(xs)
            clause_two=xa or any(not x for x in xs)
            if not (clause_one and clause_two): return False
    return True

def iff_claim_truth(bodies,mapping):
    """Evaluate attempt_03 result wording x_A iff OR(x_B), solely as a diagnostic."""
    for body in bodies:
        for a,inside in consecutive_returns(body):
            if bool(mapping[a]) != any(bool(mapping[b]) for b in set(inside)):
                return False
    return True

def main():
    start=json.loads((OUT/'recency_split_independent_review_v1_STARTED.json').read_text(encoding='utf-8-sig'))
    sb=SUBJECT.read_bytes(); actual=sha(sb)
    if actual!=start['subject_sha256_pinned'] or actual!=EXPECTED: raise ValueError('attempt_03 source pin mismatch')
    alphabet=(0,1,2); all_words=words(alphabet,3)
    maps=[dict(zip(alphabet,bits)) for bits in itertools.product((0,1),repeat=3)]
    fixtures=list(itertools.product(all_words,repeat=2))
    compared=empty_gap_returns=nonempty_returns=0
    mismatch_examples=[]; iff_counterexample=None
    for bodies in fixtures:
        returns=[r for body in bodies for r in consecutive_returns(body)]
        empty_gap_returns += sum(1 for _,inside in returns if not inside)
        nonempty_returns += sum(1 for _,inside in returns if len(inside)>=1)
        for mapping in maps:
            physical=physical_event_memory(bodies,mapping)
            cnf=literal_cnf_truth(bodies,mapping)
            if physical!=cnf:
                mismatch_examples.append({'bodies':bodies,'mapping':mapping,'physical':physical,'cnf':cnf})
                raise AssertionError(('CNF/event mismatch',mismatch_examples[-1]))
            compared+=1
            if iff_counterexample is None and iff_claim_truth(bodies,mapping)!=cnf:
                iff_counterexample={'bodies':bodies,'mapping':mapping,
                    'physical_event_memory':physical,'emitted_cnf_truth':cnf,
                    'result_text_iff_truth':iff_claim_truth(bodies,mapping),
                    'explanation':'For a multi-event interior, the two class-coverage clauses require at least one interior label in A\'s class and at least one in the opposite class; that is not generally equivalent to x_A iff OR(x_B).'}
    assert len(fixtures)==1600 and compared==12800
    assert empty_gap_returns>0 and nonempty_returns>0
    assert iff_counterexample is not None
    # Explicit boundary checks ensure empty gaps are represented by contradictory units.
    empty=[[0,0],[]]
    map_values=[{0:0,1:0,2:0}, {0:0,1:1,2:0}]
    empty_checks=[]
    for m in map_values:
        empty_checks.append({'mapping':m,'physical':physical_event_memory(empty,m),'cnf':literal_cnf_truth(empty,m)})
        assert empty_checks[-1]['physical'] is empty_checks[-1]['cnf'] is False
    result={'status':'PASS','scope':'synthetic-only; no actual ciphertext, private fixture, raw input, ninth body or natural plaintext',
      'subject_source':{'path':'results/recency_split_solver_v1/attempt_03/recency_split_solver_v1.py','sha256':actual},
      'oracle_source':{'path':'results/recency_split_independent_review_v1/recency_split_independent_review_v1.py','sha256':sha(Path(__file__).read_bytes())},
      'enumeration':{'alphabet':list(alphabet),'word_lengths':[0,1,2,3],'words':len(all_words),'ordered_two_body_fixtures':len(fixtures),
        'binary_mappings_per_fixture':len(maps),'fixture_mapping_comparisons':compared,'eventwise_memory_resets':'class memory independently reset at each body',
        'empty_gap_returns_tested':empty_gap_returns,'nonempty_interior_returns_tested':nonempty_returns},
      'cnf_vs_physical_event_memory':{'verdict':'EXACT_MATCH','mismatches':0,
        'definition':'For each body and each class, processing an event fails iff the last event assigned to that class used the same label; otherwise update that class memory.'},
      'empty_gap_explicit_checks':empty_checks,
      'attempt_03_result_wording_check':{'verdict':'FALSE_IFF_WORDING_COUNTEREXAMPLE_FOUND','counterexample':iff_counterexample},
      'limitations':['This checks the formula and physical event semantics on exhaustive tiny cases; it is not a large-instance solver correctness proof.',
        'It does not assess global node-cap accounting or any Eye/private/ninth input.']}
    with (OUT/'recency_split_independent_review_v1_RESULT.json').open('x',encoding='utf-8',newline='\n') as f: json.dump(result,f,indent=2); f.write('\n')
    completion={'status':'PASS','result_sha256':sha((OUT/'recency_split_independent_review_v1_RESULT.json').read_bytes()),
      'started_sha256':sha((OUT/'recency_split_independent_review_v1_STARTED.json').read_bytes()),'oracle_source_sha256':sha(Path(__file__).read_bytes())}
    with (OUT/'recency_split_independent_review_v1_COMPLETION.json').open('x',encoding='utf-8',newline='\n') as f: json.dump(completion,f,indent=2); f.write('\n')
    print(json.dumps({'status':result['status'],'fixture_mapping_comparisons':compared,
      'empty_gap_returns_tested':empty_gap_returns,'nonempty_returns_tested':nonempty_returns,
      'mismatches':0,'iff_counterexample':iff_counterexample},indent=2))
if __name__=='__main__': main()



