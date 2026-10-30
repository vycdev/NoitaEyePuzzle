from common745 import *

def run():
 clock('original_donor_control_before');rows=list(stream(G/'source_audit_final.jsonl'));bases={r['trial']:r for r in rows if r['law']=='BASELINE'};checked=0;retained=0
 for r in rows:
  if r['law']=='BASELINE':continue
  b=bases[r['trial']];a=r['plan']['dials'];sites={tuple(s) for s in r['plan']['retained_sites']};m=collections.defaultdict(list)
  for i,s in enumerate(r['pt']):
   for t in range(OPEN[i]+1,len(s)):
    tag=r['provenance'][i][t];assert not tag.startswith('inherited-clock:')
    if (i,t) in sites:
     assert s[t]==b['pt'][i][t];expected=str(b['book']['id'])+':'+str(b['book']['start']+t)
     if tag.startswith('independent-substitution:'):expected=f'independent-substitution:{i}:{t}'
     for e in b['baseline_events']:
      if e['body']==i and e['at']<=t<e['at']+len(e['tokens']):expected=str(b['book']['id'])+':'+str(e['source']+t-e['at'])
     for e in b['edits']:
      if i in e['members'] and e['at']<=t<e['at']+len(e['tokens']):expected=str(b['book']['id'])+':'+str(e['start']+t-e['at'])
     assert tag==expected,(r['law'],i,t,tag,expected);retained+=1
    m[tag].append((i,t,s[t]))
  repeated=0
  for v in m.values():
   assert len({z[2] for z in v})==1
   if len(v)>1:assert len(v)<=a['degree'] and len({z[0] for z in v})==len(v);repeated+=len(v)
  assert repeated==r['plan']['repeated_positions'] and repeated<=a['budget'];checked+=1
 # Real alias mutation: one public donor at two inherited clocks loses its equality when retagged by clock.
 fixture=[dict(body=1,clock=40,donor='1400:205219'),dict(body=2,clock=70,donor='1400:205219')]
 good=sum(n for n in collections.Counter(z['donor'] for z in fixture).values() if n>1)
 def faulty_consumer(v):return sum(n for n in collections.Counter('clock:'+str(z['clock']) for z in v).values() if n>1)
 bad=faulty_consumer(fixture);assert good==2 and bad==0
 save('SOURCE_DONOR_AUDIT_REPAIRED.json',dict(status='PASS',sources=checked,retained_sites_independently_reconstructed=retained,all_original_coordinate_budgets_and_degrees_pass=True,faulty_clock_alias_consumer=dict(wrong=bad,right=good,caught=True),preserved_original_failures=load(P/'DONOR_ALIAS_AUDIT.json')['failures'],root_scope='Unedited shared master uses original public start+t; independent substitutions unique; last motif event and latest TB3 edit override. Protected prefix positions exempt, as required by fixed openings.'))
 clock('original_donor_control_checkpoint')
if __name__=='__main__':run()
