from common886 import *
from rebuild886 import encrypt,fold,neutral
from sampler886 import encrypt as native_encrypt
from decoder886 import decode
checkpoint('stage1_comparison_before');tic=time.monotonic();old=ROOT/'results/alphabet_guard_doors_20261102/generated/mainB';counts=collections.Counter();folds=collections.Counter();chars=0
for slot in [0,1]:
 path=old/f'part{slot}/sources.jsonl';logread(path,'saved parent comparison')
 for q in lines(path):
  if q['index']>=128:break
  assert fold(q['parent']['pt'],q['parent']['language'])==q['folded']['pt']
  folds[q['text'],q['parent']['language']]+=1
 path=old/f'part{slot}/packets.jsonl';logread(path,'saved key/cipher comparison')
 for p in lines(path):
  if p['index']>=128:break
  if p['control']:continue
  k=p['key'];c,g=encrypt(neutral(k),p['pt'],k['d'],'W',k['spare']);assert c==p['S'],(p['id'],p['index'])
  native,guards=native_encrypt(k,p['pt']);assert native==c and guards==[p['guards'],p['selected_guards']]
  for s,b in zip(c,p['pt']):assert decode(s,k)[0]==b
  counts[p['id']]+=1;chars+=1027
write(D/'BYTE_COMPARISON.json',dict(passed=True,keys_by_cell=dict(counts),folds_by_text_language={str(k):v for k,v in folds.items()},characters=chars,defect_882=False,notes=['Initial prose assumed symbol serialization order; source defines EN A-Z+space and FI A-Z+ÄÖÅ+space. Resolved before comparison; no 882 defect.','881 native cycle helper stops at eight bodies; step886 observer uses all-nine uncapped cycle enumeration, matching 882 fullcycles activation.'],seconds=time.monotonic()-tic))
checkpoint('stage1_complete',keys=sum(counts.values()),characters=chars,seconds=time.monotonic()-tic)
