"""Separate saved-packet parser and arithmetic recount; invokes no census."""
from m83_1067_common import *
definitions(ROOT/'scripts/ac1066_recount.py',{'parse'},globals())
def main():
 clock('stage5_recount_before');calls=[json.loads(v)for v in(G/'CALLS1067.jsonl').read_text().splitlines()];seen=set();totals=collections.defaultdict(lambda:dict(calls=0,roots=0,rejected=0,pairs=0,entries=0));rows=[]
 for c in calls:
  assert c['name']not in seen;seen.add(c['name'])
  for k in ['input','output']:assert sha(c[k]['path'])==c[k]['sha256']
  p=parse(Path(c['input']['path']).read_text());v=read(c['output']['path']);domain={27*x+k for x in p['domains'][0]for k in p['domains'][1]};live=v['survivor_ids']
  assert p['a']==27 and p['domains']==[list(range(27)),list(range(27)),[0],[0]]and p['arm']==0
  assert list(map(len,p['cr']))==SHAPE and p['cr'][0]==p['cr'][1]and all(q==-1 for q in p['q'])
  assert v['status']=='ROOT_CENSUS'and v['words']==729 and len(live)==len(set(live))and set(live)<=domain
  assert v['language_evaluations']==v['naming_branches']==v['key_outputs']==0
  t=totals[c['category']];t['calls']+=1;t['roots']+=729;t['rejected']+=729-len(live);t['pairs']+=len(live);t['entries']+=bool(live)
  rows.append(dict(name=c['name'],roots=729,pairs=len(live)))
 assert len(list((G/'outputs').glob('*.json')))==len(calls)
 for e in read(R/'EYE_CENSUS1067.json')['candidates']:
  for g in[e['real'],e['decoy'],*e['null']['groups']]:
   t=totals[f'census_{e["candidate"]}_{g["kind"]}'];assert(t['calls'],t['roots'],t['rejected'],t['pairs'],t['entries'])==(g['entries'],g['roots_tested'],g['roots_rejected'],g['surviving_pairs'],g['surviving_entries'])
 cal=read(R/'CALIBRATION1067.json');wrong=read(G/'calibration_wrong.json')
 for z in cal['groups']:
  rr=[v for v in wrong if v['candidate']==z['candidate']];assert len(rr)==64 and sum(not v['survivor_ids']for v in rr)==z['wrong_dead']
  assert z['truths_kept']==sum(t['kept']for t in z['truths'])
 write(G/'recount_rows.json',rows);census=[t for k,t in totals.items()if k.startswith('census_')]
 write(R/'RECOUNT1067.json',dict(status='PASS',native_calls=len(calls),roots_tested=sum(t['roots']for t in totals.values()),roots_rejected=sum(t['rejected']for t in totals.values()),surviving_pairs=sum(t['pairs']for t in totals.values()),census_calls=sum(t['calls']for t in census),census_roots=sum(t['roots']for t in census),census_rejected=sum(t['rejected']for t in census),census_surviving_pairs=sum(t['pairs']for t in census),groups=dict(totals),every_output_accounted=True,all_hashes_match=True,independent_saved_packet_parser=True,recomputed_calls=0,language_evaluations=0,naming_branches=0,key_outputs=0,rows=pin(G/'recount_rows.json')))
 clock('stage5_recount_complete',calls=len(calls))
if __name__=='__main__':main()
