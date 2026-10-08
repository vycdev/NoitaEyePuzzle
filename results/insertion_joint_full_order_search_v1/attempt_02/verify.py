import json,pathlib
p=pathlib.Path(__file__).resolve().parent
rows=[json.loads(s) for s in (p/'TRIALS.jsonl').read_text().splitlines()]
summary=[]
for ci in range(4):
 case=json.loads((p/f'truth_case_{ci:02}.json').read_text());rr=[x for x in rows if x['case']==ci];checks=[]
 assert sum(case['body_lengths'])==914
 for row in rr:
  q=row['result'];deck=q['deck'];k=q['k'];hist=[0]*83;allr=[];reencrypt=True;eventn=0
  for body in case['bodies']:
   d=deck[:];ranks=[]
   for c in body:
    r=d.index(c);ranks.append(r);hist[r]+=1;d.pop(r);d.insert(k,c);eventn+=1
   e=deck[:]
   for c,r in zip(body,ranks):
    z=e[r]
    if z!=c:reencrypt=False
    e.pop(r);e.insert(k,z)
   allr.extend(ranks)
  counts=sorted(hist,reverse=True);overflow=eventn-sum(counts[:case['m']]);support=sum(v>0 for v in hist);score=overflow+.01*support
  assert eventn==914 and len(allr)==914
  assert hist==q['histogram'] and overflow==q['overflow_events'] and support==q['support']
  assert abs(score-q['objective'])<1e-8
  assert reencrypt and q['literal_replay']
  recovered=None
  if case['kind']=='positive':recovered=(deck==case['deck'] or deck==case['deck'][::-1]) and (k==case['k'] or k==82-case['k'])
  checks.append({'restart':row['restart'],'events':eventn,'support':support,'overflow_events':overflow,'objective':score,'fit':support<=case['m'],'literal_reencode':reencrypt,'planted_deck_or_mirror':recovered,'seconds':row['elapsed_seconds']})
 best=min(checks,key=lambda z:z['objective'])
 summary.append({'case':ci,'kind':case['kind'],'m':case['m'],'coverage':case['coverage'],'per_body_coverage':case['body_coverage'],'total_events':case['total_events'],'restarts':checks,'best':best})
(p/'VERIFICATION.json').write_text(json.dumps({'status':'PASS','independent_method':'Python position-list replay, 914 event extraction per candidate, literal rank-trace reencryption, independent histogram/top-m overflow and objective recomputation','cases':summary},indent=2)+'\n')
print(json.dumps([{'case':s['case'],'kind':s['kind'],'m':s['m'],'coverage':s['coverage'],'support':[c['support'] for c in s['restarts']],'overflow':[c['overflow_events'] for c in s['restarts']],'best_fit':s['best']['fit'],'deck_recovery':s['best']['planted_deck_or_mirror']} for s in summary]))
