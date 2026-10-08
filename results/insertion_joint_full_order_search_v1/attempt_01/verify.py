import json,pathlib
p=pathlib.Path(__file__).resolve().parent
rows=[json.loads(s) for s in (p/'TRIALS.jsonl').read_text().splitlines()]
out=[]
for ci in range(4):
 case=json.loads((p/f'case_{ci:02}.json').read_text()); rr=[x for x in rows if x['case']==ci]
 scored=[]
 for row in rr:
  q=row['result']; deck=q['deck']; k=q['k']; trace=[]; ok=True
  for body in case['bodies']:
   d=deck[:]; ranks=[]
   for c in body:
    r=d.index(c); ranks.append(r); d.pop(r); d.insert(k,c)
   e=deck[:]
   for c,r in zip(body,ranks):
    z=e.pop(r);e.insert(k,z)
    if z!=c:ok=False
   trace += ranks
  supp=len(set(trace)); assert supp==q['best_support']; assert ok and q['literal_replay']
  recovery=None
  if case['kind']=='positive':
   recovery=(deck==case['deck'] or deck==case['deck'][::-1]) and (k==case['k'] or k==82-case['k'])
  scored.append({'restart':row['restart'],'support':supp,'fit':supp<=case['m'],'literal_reencode':ok,'planted_deck_or_mirror':recovery,'k':k,'seconds':row['elapsed_seconds']})
 best=min(scored,key=lambda x:x['support'])
 out.append({'case':ci,'kind':case['kind'],'m':case['m'],'coverage':case['coverage'],'body_coverage':case['body_coverage'],'restarts':scored,'best_support':best['support'],'best_fit':best['fit'],'planted_recovery':best['planted_deck_or_mirror']})
(p/'VERIFICATION.json').write_text(json.dumps({'status':'PASS','method':'Independent Python position-list replay and rank histogram; replay each saved candidate rank trace back to ciphertext','cases':out},indent=2)+'\n')
print(json.dumps([{'case':x['case'],'kind':x['kind'],'m':x['m'],'supports':[r['support'] for r in x['restarts']],'fit':x['best_fit'],'planted_recovery':x['planted_recovery']} for x in out]))
