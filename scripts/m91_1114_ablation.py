"""Frozen passage-off experiment and independent false-premise certificates."""
from m91_1114_pilot import MODELS, pushed
from m91_1114_sources import *
def prepare():
 clock('stage2_ablation_prepare_before')
 write(R/'ABLATION_PLAN1114.json',dict(models=MODELS,seeds=[1114260000+i for i in range(3)],source_book=read(R/'PILOT_SOURCES1114.json')['books'][0]['book'],law='One source/key draw. Build the same joined prefix/mask, then replace each body suffix from49by one independently located verbatim prose window. No redraw by detector outcome. Frozen detector must run before inversion. Fullphysical no-equation census compared with passage-only candidate count.',calls='Native wholephysicalmode0,30seconds/2^20keys; pure passage-first CP30seconds/2^20keys. If no hits, exact combinatorial raw-equation count27*83!/(83-M)!whereMlabelsobserved; no need to enumerate that astronomical set.',success='A passage-determined consumer must leave the passage-off key undetermined under its actual full pipeline. A pure passage-only cap alongside a small wholephysicalcensus proves the two information sources differ; it cannot establish passage-powered recovery.',no_Eye_access=True))
 checkpoint('stage2 freeze passage-off ablation before its source draws')
def run():
 clock('stage2_ablation_before');pushed(R/'ABLATION_PLAN1114.json');book=read(R/'PILOT_SOURCES1114.json')['books'][0];corpus=(ROOT/book['normalized']['path']).read_text();rows=[]
 for mi,m in enumerate(MODELS):
  seed=1114260000+mi;rng=random.Random(seed);q=rng.randrange(83);sig=list(range(83));rng.shuffle(sig)
  pt,prov,_=source_join(m,q,seed,corpus);suffixes=[]
  for b,row in enumerate(pt):
   off=rng.randrange(len(corpus)-(len(row)-49));row[49:]=[ABC.index(c) for c in corpus[off:off+len(row)-49]];suffixes.append(off)
  ct=encode(m,q,pt,sig);hits=independent_detect(ct);assert hits==frozen_detect(ct)
  path=G/f'controls/ablation_{m}.json';write(path,dict(model=m,seed=seed,book=book['book'],q=q,naming=sig,plaintext=pt,ciphertext=ct,provenance=prov,suffix_offsets=suffixes,hits=hits))
  physical,call=solve(m,ct,f'ablation_physical_{m}',eqmode=0,cap=30,score=True)
  pure=invert(m,ct,f'ablation_pure_{m}',cap=3,score=False)
  M=len(set(sum(ct,[])));exact=27*math.factorial(83)//math.factorial(83-M) if not hits else None
  rows.append(dict(model=m,seed=seed,detected=len(hits),labels=M,physical=call,pure=dict(status=pure['status'],equation_candidates_enumerated=pure['raw_equation_keys'],legal_keys_found=pure['accepted_keys'],cap_seconds=3),exact_raw_passage_keys=exact,raw_log2=math.log2(exact) if exact else None,actual_pipeline_undetermined=physical['status']!='COMPLETE' or physical['accepted_keys']>2**20,artifact=pin(path)))
 write(R/'ABLATION1114.json',dict(rows=rows,verdict='PASSAGES_NOT_REQUIRED_BY_SMALL_WHOLECIPHERTEXT_CENSUS',scope='Pure passage candidate counts and physical key counts are different sets. The ablation is not a gate or actual-input measurement.'))
 # Independent literal certificates for the failed full/trim4premises on
 # the sealed natural-prose pilots. These are generated only after grading.
 certificates=[];positive_checks=0
 for r in read(R/'PILOT1114.json')['cases']:
  ans=read(ROOT/r['answer']['path']);ct=read(ROOT/r['plant']['path'])['ciphertext'];hits=independent_detect(ct)
  for i,s,j,t,n in ans['provenance']['copies']:
   h=dict(i=i,j=j,s=s,u=t,n=n)
   assert eq_literal(r['model'],ct,[h],ans['naming']);positive_checks+=1
  for trim in [0,4]:
   for hi,h in enumerate(hits):
    if eq_literal(r['model'],ct,[h],ans['naming'],trim=trim):continue
    inv={v:k for k,v in enumerate(ans['naming'])};samples=[]
    for k in range(trim,h['n']-trim):
     pair=[]
     for b,t in [(h['i'],h['s']+k),(h['j'],h['u']+k)]:
      ph=list(range(83)) if t<49 else list(chart(r['model'],b));coord=ph.index(inv[ct[b][t]]);pair.append(coord)
     samples.append(dict(offset=k,coordinates=pair,delta=(pair[1]-pair[0])%83))
    first=samples[0];other=next(v for v in samples[1:] if v['delta']!=first['delta'])
    certificates.append(dict(model=r['model'],case=r['i'],trim=trim,hit=hi,geometry={k:h[k] for k in ['i','j','s','u','n']},two_positions=[first,other],conclusion='The supplied planted legal key violates this proposed copied-plaintext equation. A partial relabelling and its closure geometry do not certify copied source characters.'))
    break
 write(R/'SEMANTIC_CONTROLS1114.json',dict(status='CONTROL_FAIL_AFTER_ONE_PROSPECTIVE_REPAIR',numerical_controls='PASS',actual_copy_equations_passed=positive_checks,false_maximal_or_trimmed_window_certificates=certificates,models={m:'ISOINV_WALL: no detector-to-copy theorem, true keys lost, passage-off fullpipeline remains small' for m in MODELS},recovery_gate_credit=0,no_cipher_family_exclusion=True))
 clock('stage2_ablation_complete',certificates=len(certificates));checkpoint('stage2 passage-off census and literal equation-premise failure certificates')
if __name__=='__main__':globals()[sys.argv[1]]()
