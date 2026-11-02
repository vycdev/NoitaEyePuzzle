from finnish918 import *
checkpoint('stage4_calibration_before');t=time.monotonic();rows=[]
assert (R/'DESIGN_V31.md').exists() and not (R/'READABILITY_V31_A30.md').exists()
with (G/'calibration31.jsonl').open('w') as out:
 for kind in KINDS[:-1]:
  for i in range(384):
   assert time.monotonic()-t<650,'stage4 calibration machine allocation'
   pt,seed=packet31(kind,i,'C');f=features31(pt);row=dict(kind=kind,index=i,seed=seed,features=f,plaintext_hash=digest(pt));rows.append(row);out.write(canon(dict(**row,plaintext=pt))+'\n')
  print('C31',kind,round(time.monotonic()-t,2),flush=True)
fs=[r['features'] for r in rows];nat=[f for r,f in zip(rows,fs) if r['kind']=='NATURAL'];rep=max(f['repeat_trigram_fraction'] for f in nat)+.05;asc=min(1.,max(f['ascending_pair_fraction'] for f in nat)+.10)
base=np.array([f['score']>=BASE30['ngram_floor'] and f['unigram_cost']+2*f['oov_chars']<=BASE30['word_ceiling'] and f['repeat_trigram_fraction']<=rep and f['ascending_pair_fraction']<=asc for f in fs]);nums=np.array([f['numeric_fraction'] for f in fs]);masks={k:np.array([r['kind']==k for r in rows]) for k in KINDS[:-1]};options=[]
with (G/'grid31.jsonl').open('w') as grid:
 for mode in TAGMODES:
  for ma in TAGALPHAS:
   for wa in ALPHAS if False else [1.,10.,100.]:
    for beta in BETAS:
     vals=np.array([f['llr'][str(wa)]+beta*f['morph_llr'][f'{mode}:{ma}'] for f in fs]);ns=sorted(vals[:384])
     for q in [0.,.005,.01]:
      for margin in [0.,.05,.10,.25]:
       floor=float(ns[int(q*384)])-margin
       for cap in NUMCAPS:
        rr=dict(tag_mode=mode,morph_alpha=ma,word_alpha=wa,beta=beta,quantile=q,margin=margin,order_floor=floor,numeric_cap=cap,repeat_ceiling=rep,ascending_ceiling=asc)
        accepted=base&(nums<=cap)&(vals>=floor);counts={k:int(accepted[masks[k]].sum()) for k in masks};rej=384-counts['NATURAL'];adversaries=sum(v for k,v in counts.items() if k!='NATURAL');r=dict(rule=rr,accepted=counts,natural_rejected=rej,total_adversary_accepted=adversaries);options.append(r);grid.write(canon(r)+'\n')
def tie(r):
 z=r['rule'];return (r['total_adversary_accepted'],r['natural_rejected'],-z['margin'],z['beta'],TAGMODES.index(z['tag_mode']),TAGALPHAS.index(z['morph_alpha']),[1.,10.,100.].index(z['word_alpha']),z['quantile'],-z['numeric_cap'])
eligible=[r for r in options if r['natural_rejected']<=7];chosen=min(eligible,key=tie) if eligible else min(options,key=lambda r:(r['natural_rejected'],tie(r)))
rule=chosen['rule'];assert all(accepts31(f,rule)==bool(base[i] and nums[i]<=rule['numeric_cap'] and score31(f,rule)>=rule['order_floor']) for i,f in enumerate(fs))
cal=dict(selected=chosen,candidates=len(options),eligible_candidates=len(eligible),top20=sorted(eligible or options,key=tie)[:20],source_rows_sha256=sha(G/'calibration31.jsonl'),full_grid_sha256=sha(G/'grid31.jsonl'),design_sha256=sha(R/'DESIGN_V31.md'),numeral_lexicon_entries=len(NUMLEX),numeral_lexicon_sha256=digest(sorted(NUMLEX)),rows_per_class=384,seconds=time.monotonic()-t)
write(R/'CALIBRATION_V31_A30.json',cal)
md='# Frozen Finnish READABILITY_V31_A30 — step918\n\n'+(R/'DESIGN_V31.md').read_text()+'\n## Frozen A30 settings\n\n'+json.dumps(dict(base904=BASE30,selected=chosen,numeral_lexicon_entries=len(NUMLEX),numeral_lexicon_sha256=digest(sorted(NUMLEX))),indent=2,sort_keys=True)+'\n\nNo H or validation scoring preceded this freeze. A27 is unchanged. Full calibration grid is ignored and hash-pinned in CALIBRATION_V31_A30.json.\n'
(R/'READABILITY_V31_A30.md').write_text(md)
files={n:sha(R/n) for n in ['DESIGN_V31.md','finnish918.py','calibrate31_918.py','heldout31_918.py','BOOKS_A30_V31.json','CALIBRATION_V31_A30.json']}
write(R/'READABILITY_V31_A30_FREEZE.json',dict(rule=rule,rule_sha256=sha(R/'READABILITY_V31_A30.md'),files=files,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),H_and_validation_scored=False,A27_rule_sha256=sha(D917/'READABILITY_V3.md')))
charge('stage4_calibration',time.monotonic()-t);checkpoint('stage4_calibration_complete',selected=chosen,candidates=len(options),rule_sha256=sha(R/'READABILITY_V31_A30.md'))
