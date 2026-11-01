print('786_VOCAB_CHECK_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,re
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from v2context786 import *
clock('vocab_independent_before');b=read(G/'books.jsonl');raw={x['book']:x for x in b['books']};checked=[]
for V,bs in b['word_books'].items():
 for x in bs:
  words=[m.group(0).strip().casefold() for m in re.finditer(r'[^ ]+ *',raw[x['book']]['text'])];freq=collections.Counter(words);first={}
  for i,w in enumerate(words):first.setdefault(w,i)
  vocab=sorted(freq,key=lambda w:(-freq[w],first[w]))[:int(V)];lookup={w:i for i,w in enumerate(vocab)};kept=[w for w in words if w in lookup];units=[lookup[w] for w in kept];assert vocab==x['vocab'];assert [ord(c)-256 for c in x['text']]==units;assert x['total_words']==len(words) and x['retained']==len(kept);letters=sum(len(w) for w in kept);scale=(2*letters+len(kept))//(2*len(kept));assert scale==x['token_scale'];assert x['mean_letters']==letters/len(kept);assert x['counts']==[freq[w] for w in vocab];checked.append(dict(book=x['book'],V=int(V),scale=scale,retained=len(kept),unit_hash=digest(units)));beat()
save('INDEPENDENT_VOCABULARY_CHECK.json',dict(passed=True,rows=checked,algorithm='Separate Python casefold/frequency/first-occurrence ranking/filter and exact positive half-up scale from letter sums; directly compare every retained unit.',clock=clock('vocab_independent_after')))
