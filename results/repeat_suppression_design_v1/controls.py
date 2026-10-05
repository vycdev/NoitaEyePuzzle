"""Synthetic controls for the order-free target-support bound of rank deletion."""
import hashlib, json, random
from pathlib import Path
HERE=Path(__file__).resolve().parent
N=83

def emit(order, previous, digit):
    candidates=[x for x in order if x!=previous]
    if not 0<=digit<len(candidates):raise ValueError('digit outside deleted alphabet')
    return candidates[digit]

def decode_digit(order, previous, current):
    if previous==current:raise ValueError('repeat forbidden')
    candidates=[x for x in order if x!=previous]
    return candidates.index(current)

def run():
    rng=random.Random(20261005)
    order=list(range(N));rng.shuffle(order);pos={x:i for i,x in enumerate(order)}
    # Contiguous low book: every event rank is one of 0..26.
    k=27;A=set(range(k));seed=order[-1];plain_digits=[rng.randrange(k) for _ in range(2000)]
    outputs=[];prev=seed
    for d in plain_digits:
        current=emit(order,prev,d);outputs.append(current);prev=current
    recovered=[];prev=seed
    for current in outputs:
        recovered.append(decode_digit(order,prev,current));prev=current
    if recovered!=plain_digits:raise AssertionError('positive transducer did not round-trip')
    target_positions={pos[x] for x in outputs}
    if not target_positions<=set(range(k+1)):raise AssertionError('contiguous prefix support lemma failed')
    if len(set(outputs))>k+1:raise AssertionError('contiguous target-count ceiling failed')
    # Arbitrary fixed rank set of size k: targets lie in A union (A+1).
    A2=set(rng.sample(range(N-1),k));seed2=order[0];digits=[rng.choice(tuple(A2)) for _ in range(2000)]
    out2=[];prev=seed2
    for d in digits:prev=emit(order,prev,d);out2.append(prev)
    allowed=A2|{a+1 for a in A2}
    positions2={pos[x] for x in out2}
    if not positions2<=allowed:raise AssertionError('general rank-book support lemma failed')
    if len(set(out2))>len(allowed):raise AssertionError('general target count ceiling failed')
    # Negative: a repeat-free cycle visits 82 distinct targets, impossible for any
    # static order and any fixed rank book of size <=41, since |A union (A+1)|<=2k.
    neg=[i%N for i in range(N*3+1)]
    if any(a==b for a,b in zip(neg,neg[1:])):raise AssertionError('negative control is not repeat-free')
    target_neg=set(neg[1:])
    if len(target_neg)!=N:raise AssertionError('negative target coverage malformed')
    for book_size in (27,41):
        if len(target_neg)<=2*book_size:raise AssertionError('negative should violate bound')
    return {'status':'PASS','scope':'synthetic only','seed':20261005,'positive':{'events':len(outputs),'rankbook':'0..26','roundtrip':True,'observed_target_count':len(set(outputs)),'bound':28},'arbitrary_rankbook_positive':{'events':len(out2),'rankbook_size':k,'allowed_position_count':len(allowed),'observed_target_count':len(set(out2)),'contained':True},'negative':{'events':len(neg),'adjacent_equal':False,'distinct_targets':len(target_neg),'violates_general_size27_bound':len(target_neg)>2*k,'violates_general_size41_bound':len(target_neg)>2*41}}
if __name__=='__main__':
    result=run();(HERE/'synthetic_result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(result,indent=2))
