"""Greedy, append-only LZW cannot repeat an adjacent code pair within a reset."""
import hashlib
import itertools
import json
import re
import sys
from datetime import datetime,timezone
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1]
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4']
LENGTHS=[98,102,117,101,136,123,118,119]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):
 with (OUT/n).open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,indent=2);f.write('\n')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def now():return datetime.now(timezone.utc).isoformat()
def encode(text,alphabet):
 table={c:i for i,c in enumerate(alphabet)};nxt=len(table);word='';codes=[]
 for c in text:
  longer=word+c
  if longer in table:word=longer
  else:codes.append(table[word]);table[longer]=nxt;nxt+=1;word=c
 if word:codes.append(table[word])
 return codes
def decode(codes,alphabet):
 table={i:c for i,c in enumerate(alphabet)};nxt=len(table);last=None;text=[]
 for c in codes:
  if c in table:word=table[c]
  elif c==nxt and last is not None:word=last+last[0]
  else:raise ValueError('invalid code')
  text.append(word)
  if last is not None:table[nxt]=last+word[0];nxt+=1
  last=word
 return ''.join(text)
def duplicates(body):
 where={}
 for i,pair in enumerate(zip(body,body[1:])):where.setdefault(pair,[]).append(i)
 return [{'pair':list(pair),'positions':positions} for pair,positions in sorted(where.items()) if len(positions)>1]
def controls():
 save('CONTROLS_STARTED.json',{'utc':now(),'source_sha256':sha(Path(__file__)),
  'hypothesis':'Whenever greedy LZW emits pair A,B it inserts phrase(A)+first(phrase(B)). At any later A,B that longer phrase is already present, contradicting greedy stopping at A. Assumes no clear, deletion, freeze or key change inside a body and one output label per code.',
  'menu':{'exhaustive_strings':[['ab',0,14],['abc',0,9]],'checks':['literal encode/decode roundtrip','no repeated adjacent pairs','fixed injective numeric relabel preserves duplicates','reversal preserves duplicate count'],'noncanonical_example':[0,0,0]},
  'scope':'Generated only; standard binary packing/clear/EOF format not modeled. Index-decodable streams need not be canonical encoder outputs.'})
 save('CONTROLS_EXECUTION.json',{'utc':now()})
 count=0
 for alphabet,limit in [('ab',14),('abc',9)]:
  for n in range(limit+1):
   for letters in itertools.product(alphabet,repeat=n):
    text=''.join(letters);codes=encode(text,alphabet)
    assert decode(codes,alphabet)==text and not duplicates(codes)
    relabeled=[7*c+11 for c in codes]
    assert not duplicates(relabeled) and len(duplicates(codes[::-1]))==len(duplicates(codes))
    count+=1
 noncanonical=[0,0,0];assert decode(noncanonical,'ab')=='aaa'
 assert encode('aaa','ab')==[0,2] and duplicates(noncanonical)
 save('CONTROLS_RESULT.json',{'status':'PASS','source_sha256':sha(Path(__file__)),'exhaustive_roundtrips':count,
  'noncanonical_stream':noncanonical,'decoded':'aaa','canonical_encoding':[0,2],'scope':'Evidence for exact stated encoder property; no Eye access.'})
 print(json.dumps({'status':'PASS','exhaustive_roundtrips':count}))
def actual():
 controls=read(OUT/'CONTROLS_RESULT.json');assert controls['status']=='PASS' and controls['source_sha256']==sha(Path(__file__))
 brief=(ROOT/'scratch/luna_breadth_brief_v3.md').read_text(encoding='utf-8')
 expected=re.findall(r'^SHA256:\s*([a-f0-9]{64})$',brief,re.M);assert len(expected)==1
 save('ACTUAL_STARTED.json',{'utc':now(),'source_sha256':sha(Path(__file__)),'controls_sha256':sha(OUT/'CONTROLS_RESULT.json'),'expected_input_sha256':expected[0],
  'hypothesis':'Each independently considered body is a contiguous subsequence of one greedy LZW code stream; dictionary entries are appended without clear/deletion/freeze, and visible labels have a fixed injective mapping to individual code indices within that body.',
  'menu':{'bodies':NAMES,'lengths':LENGTHS,'directions':['forward','reverse'],'statistic':'All repeated ordered adjacent label pairs with zero-based pair-start positions. Reversal merely reverses pairs and positions.'},
  'decision':'Any repeated pair is a deterministic contradiction for that body, independently of initial dictionary size, initial ordering, labels, plaintext language or starting offset inside that append-only stream. It does not reject noncanonical decoders, resets/clears/frozen tables, context-varying labels, grouped code units or compression generally.',
  'scope':'Repeatedly reused isolated first8 only, no raw/ninth/private access. No statistical novelty claimed.'})
 save('ACTUAL_EXECUTION.json',{'utc':now()})
 path=ROOT/'scratch/luna_first_eight_input_v1.json';assert sha(path)==expected[0]
 rows=read(path)['body_rows'];assert [x[0] for x in rows]==NAMES and [len(x[1]) for x in rows]==LENGTHS
 assert all(type(c) is int and 0<=c<=82 for _,body in rows for c in body)
 results=[]
 for name,body in rows:
  d=duplicates(body);rev=duplicates(body[::-1])
  assert sorted((tuple(x['pair'][::-1]),tuple(sorted(len(body)-2-i for i in x['positions']))) for x in d)==sorted((tuple(x['pair']),tuple(x['positions'])) for x in rev)
  results.append({'body':name,'length':len(body),'repeated_pair_types':len(d),'duplicate_occurrences_after_first':sum(len(x['positions'])-1 for x in d),'forward':d,'reverse':rev,'contradicts_declared_encoder':bool(d)})
 save('ACTUAL_RESULT.json',{'status':'COMPLETE_PENDING_INDEPENDENT_REVIEW','input_sha256':expected[0],'bodies':results,'eye_solution':False})
 print(json.dumps({'status':'COMPLETE','bodies':[{k:r[k] for k in ['body','repeated_pair_types','duplicate_occurrences_after_first','contradicts_declared_encoder']} for r in results]}))
if __name__=='__main__':
 if sys.flags.optimize:raise ValueError('Optimized Python')
 {'controls':controls,'actual':actual}[sys.argv[1]]()
