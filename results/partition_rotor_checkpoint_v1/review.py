"""Compare independent complete-partition censuses and the saved optimality certificate."""
from fractions import Fraction as F
import hashlib
import itertools
import json
from pathlib import Path

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(name):return json.loads((ROOT/name).read_bytes())
def save(name,obj):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2);f.write('\n')


def main():
    save('REVIEW_STARTED.json',{'source_sha256':sha(Path(__file__)),
        'scope':'Saved artifact/source audit only; no Eye snapshot, private fixture or public corpus.'})
    rbase='results/recency_complement_root_v1/actual/'
    pbase='results/recency_complement_actual_v1/attempt_05/'
    r=read(rbase+'result.json');p=read(pbase+'result.json')
    rs=read(rbase+'STARTED.json');ps=read(pbase+'STARTED.json')
    re=read(rbase+'EXECUTION_STARTED.json');pe=read(pbase+'EXECUTION_STARTED.json')
    rc=read(rbase+'COMPLETION.json');pr=read(pbase+'RECEIPT.json')
    for record in (rs['source'],rs['control'],rc['result']):assert sha(ROOT/record['path'])==record['sha256']
    assert rs['source']==r['source']==re['source']
    assert sha(ROOT/ps['source'])==ps['source_sha256']==pe['source_sha256']==pr['source_sha256']
    assert sha(ROOT/(pbase+'STARTED.json'))==pe['start_sha256']==pr['started_sha256']
    assert sha(ROOT/(pbase+'EXECUTION_STARTED.json'))==pr['execution_started_sha256']
    assert sha(ROOT/(pbase+'result.json'))==pr['result_sha256']
    for key in ('synthetic_control_source','synthetic_control_result','synthetic_control_receipt'):
        assert sha(ROOT/ps[key])==ps[key+'_sha256']
    assert r['status']==p['status']=='COMPLETE'
    assert r['input_sha256']==p['input_sha256']==ps['expected_input_sha256']==rs['expected_input_sha256']
    assert r['body_names']==p['body_names'] and r['body_lengths']==p['body_lengths']
    assert r['tested']==p['candidate_count']==95367
    assert r['verdict_stream_sha256']==p['candidate_stream_sha256']
    assert r['original_counts']==p['original_legal_counts_by_size']=={'1':3,'2':10,'3':77}
    assert r['eligible_counts']==p['eligible_full_pool_counts_by_size']=={'1':2,'2':7,'3':52}
    assert r['forced_equality']['components']==p['forced_equality_components']
    assert r['forced_equality']['returns']==p['return_event_count']==419
    root_merges=sorted((x['body_index'],x['left'],x['right'],x['label'],x['interior_labels']) for x in r['forced_equality']['merges'])
    producer_merges=sorted((x['body_index'],x['left'],x['right'],x['repeated_label'],x['interior_distinct_labels']) for x in p['forced_equality_merge_witnesses'])
    assert root_merges==producer_merges and len(root_merges)==5
    assert len(r['forced_equality']['components'])==78
    digest=hashlib.sha256();lower=[4]*83;eligible=[]
    for k in (1,2,3):
        ordinary={tuple(x) for x in r['original_legal_pools'][str(k)]}
        full={tuple(x) for x in r['eligible_pools'][str(k)]}
        assert full<=ordinary
        eligible.extend(sorted(full))
        for s in full:
            for a in s:lower[a]=min(lower[a],k)
        for s in itertools.combinations(range(83),k):digest.update(bytes([k,*s,int(s in ordinary),int(s in full)]))
    assert digest.hexdigest()==r['verdict_stream_sha256']
    assert lower==r['L']
    total=sum((F(1,x) for x in lower),F())
    assert str(total)==r['reciprocal_sum']=='307/12'
    assert r['observed_class_upper_bound']==25
    cert=read('results/recency_complement_packing_v1/RESULT.json')
    assert cert['pool_order']==[list(s) for s in eligible]
    assert cert['catalog']['sha256']==sha(ROOT/(rbase+'result.json'))
    dual=list(map(F,cert['dual']));assert len(dual)==83 and all(x>=0 for x in dual)
    assert sum(dual,F())==15
    for s in eligible:assert sum((dual[a] for a in s),F())>=4-len(s)
    used=set();weight=0
    for s in cert['packing_witness']:
        assert tuple(s) in eligible and not used.intersection(s)
        used.update(s);weight+=4-len(s)
    assert weight==15 and (83+weight)//4==cert['observed_class_upper_bound']==24
    peer=read('results/recency_complement_certificate_review_v1/attempt_02/AUDIT_RESULT.json')
    assert peer['lp']['exact_integer_W']==15 and peer['bound']['result']==24
    for record in peer['input_pins'].values():assert sha(ROOT/record['path'])==record['sha256']
    decoder=read('results/decoder_gate_review_v1/review.json')
    for path,expected in decoder['sources_hashed'].items():assert sha(ROOT/path)==expected
    assert decoder['v2_source_pin_matches_result']
    result={'status':'PASS_INDEPENDENT_VERDICTS_CLOSURE_AND_OPTIMALITY_CERTIFICATE',
        'candidate_verdicts':95367,'candidate_digest':digest.hexdigest(),
        'eligible_counts':r['eligible_counts'],'eligible_candidates':61,
        'correct_minimum_L_histogram':r['L_histogram'],'correct_reciprocal_sum':str(total),
        'minimum_L_bound':25,'exact_packing_W':15,'certified_observed_class_upper_bound':24,
        'closure_components':78,'closure_merges':5,'closure_improved_on_ABA':False,
        'full_partition_attainability':False,'plaintext_or_key':False,'all_nine_solution':False,
        'scope':'Uniform depth-one fixed disjoint homophone pools, independent body resets, no hidden emissions/internal resets/opcodes. Reused first eight bodies,83 observed labels,914 events; markers omitted.',
        'provenance':['Producer attempt05 maximum-L aggregation is mathematically invalid and withdrawn. Its complete candidate verdict digest, counts and equality closure match the independent literal scanner. Correct minimum-L aggregation is reconstructed from the root saved full family, not from an unavailable producer candidate-list output.',
            'Producer initial top-level complement source snapshot is missing. Attempts02..05 have retained exact sources; only05 completed the accepted candidate census. The root scanner pins its executed source and control before input access.',
            'Decoder evaluator v1 omitted adjacent equal labels and compared clauses against themselves; its plant did not reset as claimed. V2 includes empty gaps and uses a physical projection oracle; a separate memory-simulator review supplies29484 finite synthetic comparisons.',
            'The rotor all-zero example did not disprove phase-graph coloring. The corrected T27 order3 two-body example produces a triangle for K2; original files and correction retained.'],
        'next':'Develop discoverable coordinated partition moves before recency-constrained text recovery. A constant one-pool key with legal single-label moves can be trapped. Standard ciphertext-side rotor recovery requires its own calibrated inference method.'}
    save('REVIEW_RESULT.json',result)
    save('REVIEW_COMPLETION.json',{'status':'PASS','result_sha256':sha(OUT/'REVIEW_RESULT.json')})
    print(json.dumps({'status':result['status'],'class_bound':24,'candidate_verdicts':95367}))


if __name__=='__main__':main()
