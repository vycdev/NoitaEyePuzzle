from finnish918 import *
checkpoint('stage4_heldout_before');t=time.monotonic();freeze=read(R/'READABILITY_V31_A30_FREEZE.json');assert sha(R/'READABILITY_V31_A30.md')==freeze['rule_sha256']
for name,h in freeze['files'].items():assert sha(R/name)==h
for name,h in read(R/'GATE_FREEZE.json')['files'].items():assert sha(ROOT/name)==h
assert sha(D917/'READABILITY_V3.md')=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
install_hbooks();rule=freeze['rule'];counts={};feature_summary={};reject_reasons={};books=collections.Counter()
with (G/'heldout31.jsonl').open('w') as out:
 for kind in KINDS:
  rr=[]
  for i in range(512):
   pt,seed=packet31(kind,i,'H');f=features31(pt);accepted=accepts31(f,rule);row=dict(kind=kind,index=i,seed=seed,features=f,accepted=accepted,plaintext_hash=digest(pt));out.write(canon(dict(**row,plaintext=pt))+'\n');rr.append(row)
   if kind=='NATURAL' and not accepted:
    reasons=[]
    if f['score']<BASE30['ngram_floor']:reasons.append('ngram')
    if f['unigram_cost']+2*f['oov_chars']>BASE30['word_ceiling']:reasons.append('word_cost')
    if f['repeat_trigram_fraction']>rule['repeat_ceiling']:reasons.append('refrain')
    if f['ascending_pair_fraction']>rule['ascending_ceiling']:reasons.append('dictionary_order')
    if f['numeric_fraction']>rule['numeric_cap']:reasons.append('numerals')
    if score31(f,rule)<rule['order_floor']:reasons.append('word_morph_order')
    reject_reasons[str(i)]=dict(book=HBOOKS[i%2],reasons=reasons)
  counts[kind]=sum(r['accepted'] for r in rr);feature_summary[kind]={k:dict(min=float(min(v)),median=float(np.median(v)),max=float(max(v))) for k,v in dict(order=[score31(r['features'],rule) for r in rr],numeric_fraction=[r['features']['numeric_fraction'] for r in rr]).items()};print('H31',kind,counts[kind],round(time.monotonic()-t,2),flush=True)
# 904 has only32 original A30 records; complete a fixed64-A30 extension.
from native918 import ENC
check=load('physical918_validation31',S/'checker898.py');old={r['index']:r for r in read(D917/'generated/pins/904/PRUNE_CONTROLS.json')['rows'] if r['A']==30};validation=[]
for i in range(64):
 bid=SETS[30]['P'][(i//2)%2];seed=904300000+i;p=natural(30,bid,seed);pt=p['plaintext'];k=ENC.key(random.Random(seed+1000),30);cipher=ENC.encode(pt,**k)
 if i in old:assert bid==old[i]['book'] and digest(cipher)==old[i]['ciphertext_hash'] and k==old[i]['true_key']
 assert check.physical(pt,k)==cipher and check.physical(cipher,k,True)==pt
 f=features31(pt);validation.append(dict(index=i,original904_A30=i in old,book=bid,seed=seed,ciphertext_hash=digest(cipher),retained=accepts31(f,rule),features=f))
retained=sum(r['retained'] for r in validation);fail=[]
if 512-counts['NATURAL']>10:fail.append('NATURAL')
if counts['NONE']!=0:fail.append('NONE')
for k in ['WORD_SALAD','DICTIONARY','REFRAIN','NUMBERS']:
 if counts[k]>1:fail.append(k)
if retained<63:fail.append('VALIDATION')
label='A30_RULE_FAILS' if fail else 'A30_RULE_READY'
result=dict(label=label,accepted=counts,natural_rejected=512-counts['NATURAL'],rows_per_class=512,failing_classes=fail,validation_retained=retained,validation_count=64,original904_A30_count=len(old),original904_A30_retained=sum(r['retained'] for r in validation if r['original904_A30']),extension_retained=sum(r['retained'] for r in validation if not r['original904_A30']),validation=validation,feature_summary=feature_summary,natural_rejection_reasons=reject_reasons,rule_sha256=freeze['rule_sha256'],source_rows_sha256=sha(G/'heldout31.jsonl'),seconds=time.monotonic()-t,A27_unchanged=True,limitations='Only two new H books by one author, overlapping source windows;32 of64 A30 validation plants are a declared extension because904 contained only32 A30 plants; operational finite controls, not a universal semantic classifier.')
write(R/'HELDOUT_V31_A30.json',result)
prior=sum(json.loads(x)['seconds'] for x in (R/'MACHINE.jsonl').read_text().splitlines() if json.loads(x)['stage'].startswith('stage4'))
assert prior+time.monotonic()-t<=900,'15 machine minute Finnish cap'
charge('stage4_heldout_validation',time.monotonic()-t);checkpoint('stage4_complete',label=label,counts=counts,natural_rejected=result['natural_rejected'],validation_retained=retained)
