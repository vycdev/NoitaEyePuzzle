print('776_THEORY_SUPPLEMENT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common776 import *
clock('late_theory_supplement_before');old=load(P/'THEORY_SEAL.json');pro=load(P/'PROTOCOL.json');out={}
for m in PRIMARY:
 p=old['machines'][m]['pair_return']['median'];cases=[]
 for mask,S in zip(pro['masks'],[[24,32],[20]]):
  probs=[]
  for t in range(mask['fork'],mask['end']+1):
   if t==mask['fork']:r=0.
   elif t in S:r=1/83
   elif m=='R_6_3'and any(t-3<=s<t for s in S):r=0.
   else:r=p**sum(s<t-(3 if m=='R_6_3'else 0)for s in S)
   probs.append(r)
  product=math.prod(r if e=='='else 1-r for r,e in zip(probs,mask['mask']));segments=[]
  for run in mask['runs']:
   sl=range(run['start']-mask['fork'],run['end']-mask['fork']+1);v=math.prod(probs[j]if mask['mask'][j]=='='else 1-probs[j]for j in sl);segments.append(dict(**run,proxy_probability=v))
  cases.append(dict(S=S,per_clock_return=probs,segments=segments,proxy_product=product))
 out[m]=cases
save('THEORY_LATE_SUPPLEMENT.json',dict(status='LATE_DESCRIPTIVE',why_late='The initially sealed homogeneous segment table did not distinguish deterministic fork emissions or count committed edits in later segments. This corrected explicit sparse-S proxy is added after instrument/pilot draws and has zero verdict weight; original seal remains untouched.',machines=out,caveat='p^d after multiple edits is a proxy, not a theorem or measured mask rate; no flat arithmetic enters primary likelihood.'))
# Exact nine-book normalized data pins; no plaintext corpus dumps are committed.
books=load(G/'books.json');save('BOOK_PINS.json',[dict(book=b['book'],language=b['language'],alphabet=b['alphabet'],characters=len(b['text']),normalized_sha256=hashlib.sha256(b['text'].encode()).hexdigest())for b in books])
# Explicit source-model interpretation, frozen in the native file before the first cohort.
save('SOURCE_LAW.json',dict(status='FROZEN_BEFORE_PILOT_BY_CODE',contiguous_common_base=True,conditional='Empirical book order3 counts on the right body previous three letters, conditioned to differ from the left letter; when that empirical unequal event has zero mass, uniform smoothing over the other A-1 letters.',right_context='actual already edited right history',draw_coupling='one base text per key/draw/mask; allS share base; independently seeded alternatives perS',warning='This is the stated finite book-derived prior; no semantic or grammatical near-copy model is established.'))
clock('late_theory_supplement_checkpoint')
