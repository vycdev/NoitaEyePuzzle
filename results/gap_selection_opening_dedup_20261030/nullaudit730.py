import json,collections,itertools,run730 as R,time
start=time.monotonic();out={}
for name,base,file in [('644',R.A,'generated/main/packets.jsonl'),('703',R.B,'generated/main_packets.jsonl')]:
 parents={};n=0
 with open(base/file) as f:
  for line in f:
   p=json.loads(line)
   if not p['id'].endswith('_NULL'):parents[p['trial'],p['id']]=p;continue
   q=parents.pop((p['trial'],p['id'][:-5])); rec=p.get('null_receipt',p.get('receipt')); R.nullcheck(q,p)
   assert rec['proposals']==2048 and len(rec['attempts'])==9 and all(1<=a<=100000 for a in rec['attempts']) and rec['protected_blocks']==len(q['H'])
   assert p['book']==q['book'] and p['language']==q['language']
   def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
   assert [lcp(a,b) for a,b in itertools.combinations(q['S'],2)]==[lcp(a,b) for a,b in itertools.combinations(p['S'],2)]
   n+=1
 out[name]={'nulls':n,'pairwise_opening_lengths':'pass','protected_passage_permutation':'pass','histogram_and_divergence':'pass','no_doubles':'pass in full recount','receipt_proposal_and_cap':'pass'}
R.dump('NULL_AUDIT.json',{'cohorts':out,'seconds':time.monotonic()-start})
