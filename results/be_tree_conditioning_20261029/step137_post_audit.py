"""Post-seal seed-ordered independent audit and detailed source accounting."""
import step137 as m
from collections import Counter,defaultdict
m.checkpoint('seed ordered audit before')
q=m.rows(m.GEN/'main_packets.jsonl');s=m.rows(m.GEN/'main_scores.jsonl');trip=sorted([(q[k:k+3],s[k:k+3]) for k in range(0,len(q),3)],key=lambda x:x[0][0]['trial'])
for (base,orig,rep),scores in trip[:32]:
 p=[x[:] for x in base['pt']]
 for e in orig['proposals'][0]['edits']:
  for i in e['members']:p[i][e['at']:e['at']+3]=e['tokens']
 assert p==orig['proposals'][0]['pt'];r,cols=m.repair(base['pt'],p);assert r==rep['pt'] and cols==rep['columns']
 for a,b in zip((base,orig,rep),scores):m.independent(a,b)
counts=Counter();first=defaultdict(Counter);accepted=defaultdict(Counter);books=Counter()
for (base,orig,rep),_ in trip:
 books[str(base['book']['id'])]+=1;raw=orig['proposals'][0]['pt'];cols=rep['columns']
 counts['rollback_columns']+=len(cols);counts['rollback_changed_characters']+=sum(raw[i][t]!=base['pt'][i][t] for i in range(9) for t in cols)
 for label,pt in [('rejection',orig['pt']),('repair',rep['pt'])]:
  counts[label+'_changed_characters_vs_baseline']+=sum(a!=b for x,y in zip(base['pt'],pt) for a,b in zip(x,y))
  for e in orig['baseline_events'] or []:
   counts[label+'_baseline_copy_events_total']+=1;counts[label+'_baseline_copy_events_intact']+=pt[e['body']][e['at']:e['at']+len(e['tokens'])]==e['tokens']
 for e in orig['proposals'][0]['edits']:first[str(e['fork'])][str(e['members'])]+=1
 for e in orig['edits']:accepted[str(e['fork'])][str(e['members'])]+=1
m.write('POST_AUDIT.json',{'status':'PASS','seed_ordered_trials':[x[0][0]['trial'] for x in trip[:32]],'repaired_column_reconstructions':32,'independent_decodes_and_scalar_return_rescores':96,'source_counts':dict(counts),'first_children_by_fork':{k:dict(v) for k,v in first.items()},'accepted_children_by_fork':{k:dict(v) for k,v in accepted.items()},'books':dict(books),'note':'baseline copy event intact means the complete event token sequence survives in the final plaintext; edited intervals reported separately in RESULTS'})
m.checkpoint('seed ordered audit complete')
