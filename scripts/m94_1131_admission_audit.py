"""Reduced exact constructor audit and admission replay before Eye freeze."""
from m94_1131_language import *
from m94_1131_stage1 import corpus_paths

def main():
 clock('admission_requalification_before');model='SINGLETON_CLOCK';n=5;A=2;rows=[];tested=0;positive=negative=0
 # All128base strings and all32natural-domain surrogate bridge words, for
 # every mechanical key. The encoder comparison is independent literal code.
 for k in range(4):
  for base in itertools.product(range(A),repeat=7):
   expected=set();actual=set()
   for bridge in itertools.product(range(A),repeat=5):
    other=base[:2]+bridge
    ct=literal2(model,[k,2,1],[list(base),list(other)],n,A,49)
    if [a==b for a,b in zip(*ct)]==[True]*2+[False]*4+[True]:expected.add(bridge)
    # Model-specific exact constructor with empty relevant state. It tests
    # every candidate; it does not assume the target source letters differ.
    ref=[step(model,k,initial(model,k,n,A),a,t,n,A)[0] for t,a in enumerate(base)]
    trial=[step(model,k,initial(model,k,n,A),a,t,n,A)[0] for t,a in enumerate(other)]
    if [a==b for a,b in zip(ref,trial)]==[True]*2+[False]*4+[True]:actual.add(bridge)
    tested+=1
   assert actual==expected
   positive+=bool(actual);negative+=not bool(actual);rows.append(dict(k=k,base=list(base),witnesses=len(actual),all32bridges_exhausted=True))
 # Literal reduced F check, all binary source words at six clocks.
 unary=[]
 for m in ['CLOCK_TRIADS','FREQ_CLOCK','SQRT_CLOCK','RUN_CYCLE']:
  for k in range(4):
   banks=[set() for _ in range(6)]
   for word in itertools.product(range(A),repeat=6):
    out=literal2(m,[k,1,0],[list(word)],n,A,49)[0]
    for t,y in enumerate(out):banks[t].add(y)
   assert not any(banks[t]&banks[t+1] for t in range(5));unary.append(dict(model=m,k=k,all64words=True,F=False))
 write(G/'outputs/reduced_constructor_audit.json',dict(rows=rows,unary=unary))
 # Requalify admission after the reduced check, before ANY Eye import. No
 # proposal/seed/source settings are changed and no pilot outcome is rerun.
 old=read(R/'PROPOSALS1131.json');row=next(x for x in old['rows'] if x['id']==model);replays=[]
 for case,p in enumerate(corpus_paths()):
  corpus=p.read_text().strip()[:25000];oldcase=row['cases'][case];saved=read(ROOT/oldcase['artifact']['path']);key=saved['key'];pt,prov,ct=mask_construct(model,key[0],saved['seed'],corpus);assert pt==saved['plaintext'] and ct==saved['ciphertext'] and json.loads(json.dumps(prov))==saved['provenance'];assert literal2(model,key,pt)==ct
  ms,_=measures(ct,COPIES);assert ms==saved['metrics'];assert all(invariant_checks(ms).values());assert ms['doubles']==0 and ms['pearson']<=180 and ms['max_count']<=35
  replays.append(dict(case=case,unchanged=True,all_checks_pass=True))
 write(R/'ADMISSION_REQUALIFICATION1131.json',dict(status='PASS',before_FREEZE1131_and_Eye=True,ordering_disclosure='Initial stage1 full-size constructor screens preceded a reduced constructor-specific exhaustive audit; stage2 had checked the reduced consumer only. This process gap is corrected by this reduced-first requalification and exact replay before Eye authorization. No original stage1/pilot receipt is regraded or erased.',reduced=dict(model=model,n=5,A=2,mechanical_keys=4,all128bases=128,all32bridges=32,candidate_pairs=tested,nonempty_base_cases=positive,empty_base_cases=negative,all_sets_equal=True,details=pin(G/'outputs/reduced_constructor_audit.json')),unary_reduced=dict(cases=16,all64source_words_per_case=True,negative_F_agrees=True),admission_replay=replays,existing_power=pin(R/'POWER1131.json'),no_setting_change=True,Eye_imports=0))
 clock('admission_requalification_complete',candidate_pairs=tested);checkpoint('requalify exact mask constructor reduced-first before Eye freeze')
if __name__=='__main__':main()
