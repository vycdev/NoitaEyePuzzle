"""Independent saved-input/output census arithmetic; never rerun a call."""
from oc1068_common import *
definitions(ROOT/'scripts/ac1066_recount.py',{'parse'},globals())
def main():
 clock('stage5_recount_before');calls=[json.loads(s) for s in (G/'CALLS1068.jsonl').read_text().splitlines()];seen=set();totals=collections.defaultdict(lambda:dict(calls=0,roots=0,rejected=0,surviving_pairs=0,surviving_entries=0));rows=[]
 for c in calls:
  assert c['name'] not in seen;seen.add(c['name'])
  assert all(sha(c[k]['path'])==c[k]['sha256'] for k in ['input','output'])
  p=parse(Path(c['input']['path']).read_text());v=read(c['output']['path']);domain={27*x+k for x in p['domains'][0] for k in p['domains'][1]};live=v['survivor_ids']
  assert p['n']==83 and p['a']==27 and p['arm']==0 and p['domains'][2:]==[[0],[0]]
  assert list(map(len,p['cr']))==SHAPE and v['status']=='ROOT_CENSUS' and v['words']==len(domain)
  assert len(live)==len(set(live)) and set(live)<=domain
  assert v['language_evaluations']==v['naming_branches']==v['key_outputs']==0
  if c['category']!='fault':
   assert len(domain)==729 and all(q==-1 for q in p['q'])
   assert p['cr']==[p['cr'][6][:n] for n in SHAPE]
  z=totals[c['category']];z['calls']+=1;z['roots']+=len(domain);z['rejected']+=len(domain)-len(live);z['surviving_pairs']+=len(live);z['surviving_entries']+=bool(live)
  rows.append(dict(name=c['name'],roots=len(domain),rejected=len(domain)-len(live),surviving_pairs=len(live)))
 assert len(list((G/'outputs').glob('*.json')))==len(calls)
 cal=read(R/'CALIBRATION1068.json');assert totals['calibration_truth']['calls']==8 and totals['calibration_decoy']['calls']==128 and totals['fault']['calls']==3
 assert cal['wrong_dead']==128-totals['calibration_decoy']['surviving_entries'] and cal['surviving_wrong_pairs']==totals['calibration_decoy']['surviving_pairs']
 for t in cal['truths']:
  c=next(c for c in calls if c['name']==f'cal_truth_{t["case"]}');assert t['kept']==(t['root'] in read(c['output']['path'])['survivor_ids'])
 census=[v for k,v in totals.items() if k.startswith('census_')]
 write(G/'recount_rows.json',rows)
 write(R/'RECOUNT1068.json',dict(status='PASS',native_calls=len(calls),roots_tested=sum(v['roots'] for v in totals.values()),roots_rejected=sum(v['rejected'] for v in totals.values()),surviving_pairs=sum(v['surviving_pairs'] for v in totals.values()),census_calls=sum(v['calls'] for v in census),census_roots=sum(v['roots'] for v in census),census_surviving_pairs=sum(v['surviving_pairs'] for v in census),groups=dict(totals),every_output_accounted=True,all_hashes_match=True,independent_saved_packet_parser=True,recomputed_calls=0,language_evaluations=0,naming_branches=0,key_outputs=0,rows=pin(G/'recount_rows.json')))
 clock('stage5_recount_complete',calls=len(calls))
if __name__=='__main__':main()
