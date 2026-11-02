"""Post-freeze cause counts and same-H old-rule diagnostic; never tuning."""
from common918 import *
from readability917 import accepts_v3
h=read(R/'HELDOUT_V31_A30.json');r=read(R/'READABILITY_V31_A30_FREEZE.json')['rule'];base=read(D917/'generated/pins/904/CALIBRATION.json')['rules']['30'];causes=collections.Counter(x for row in h['natural_rejection_reasons'].values() for x in row['reasons']);books=collections.Counter(row['book'] for row in h['natural_rejection_reasons'].values());fail=[]
for v in h['validation']:
 if v['retained']:continue
 f=v['features'];reasons=[]
 if f['score']<base['ngram_floor']:reasons.append('ngram')
 if f['unigram_cost']+2*f['oov_chars']>base['word_ceiling']:reasons.append('word_cost')
 if f['repeat_trigram_fraction']>r['repeat_ceiling']:reasons.append('refrain')
 if f['ascending_pair_fraction']>r['ascending_ceiling']:reasons.append('dictionary_order')
 if f['numeric_fraction']>r['numeric_cap']:reasons.append('numerals')
 order=f['llr'][str(r['word_alpha'])]+r['beta']*f['morph_llr'][f"{r['tag_mode']}:{r['morph_alpha']}"]
 if order<r['order_floor']:reasons.append('word_morph_order')
 fail.append(dict(index=v['index'],book=v['book'],original904_A30=v['original904_A30'],reasons=reasons,word_cost=f['unigram_cost']+2*f['oov_chars'],word_ceiling=base['word_ceiling'],order=order,order_floor=r['order_floor']))
old_counts=collections.Counter();old=read(D917/'READABILITY_FREEZE.json')['rules']['30']
with (G/'heldout31.jsonl').open() as inp:
 for line in inp:
  p=json.loads(line);old_counts[p['kind']]+=int(accepts_v3(p['features'],old,30))
z=dict(natural_rejection_term_counts=dict(causes),natural_rejection_book_counts=dict(books),failed_validation=fail,original904_A30_retained=h['original904_A30_retained'],extension_retained=h['extension_retained'],same_fresh_H_under_old917_rule=dict(old_counts),comparison_is_posthoc_diagnostic_only=True,new_H_counts=h['accepted'])
write(R/'CAUSES_V31_A30.json',z);print(canon(z))
