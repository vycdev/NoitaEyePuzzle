import json,pathlib,collections,datetime,hashlib
from anatomy637 import OUT,G,packets,inverse,scan,scan2,allruns,stamp
from consumer637 import write_report
stamp('validation_start')
rows=json.loads((G/'intervals.json').read_text()); traces=json.loads((G/'traces.json').read_text()); count=0;eq=0
for study in ['597','598']:
 for p in packets(study):
  p['_study']=study;assert allruns(p,minimum=1)==allruns(p,scan2,minimum=1);count+=1
  for r in traces:
   if (r['study'],r['trial'],r['family'])!=(study,p['trial'],p['id']):continue
   a,b=r['indices'];x=inverse(p['key'],p['pt'][a]);y=inverse(p['key'],p['pt'][b]);assert [t['output'] for t in x]==p['S'][a] and [t['output'] for t in y]==p['S'][b]
   for t in r['ticks']:
    i=t['position'];u=x[i];v=y[i];position={label:site for site,label in enumerate(u['deck'])}; relative=[position[label] for label in v['deck']];condition=relative[v['effective']]==u['effective'];assert condition==t['equality_equation']==(u['output']==v['output']);assert relative==t['relative_deck'];assert t['full_state_equal']==all(u[k]==v[k] for k in ['deck','queue','history','last']);assert t['queue_history_equal']==(u['queue']==v['queue'] and u['history']==v['history']);assert t['decks_equal']==(u['deck']==v['deck']);eq+=1
   for t in r['after_run']:
    u=x[t['position']];v=y[t['position']];assert t['decks_equal']==(u['deck']==v['deck']);assert t['queue_history_equal']==(u['queue']==v['queue'] and u['history']==v['history']);assert t['full_state_equal']==all(u[k]==v[k] for k in ['deck','queue','history','last'])
assert count==832 and len(rows)==len(traces)==2
assert any((r['study'],r['trial'],r['pair'],r['start'],r['end'])==('598',598100202,['E4','E5'],24,37) for r in rows)
assert any((r['study'],r['trial'],r['pair'],r['start'],r['end'])==('597',597100003,['E1','W1'],28,38) for r in rows)
a=write_report(G/'consumer_a',G/'traces.json');b=write_report(G/'consumer_b',G/'traces.json');assert a==b and a['intervals']==rows;assert (G/'consumer_a/report.md').read_bytes()==(G/'consumer_b/report.md').read_bytes()
for study in ['597','598']:assert json.loads((G/('regenerate_complete_8_'+study)/'receipt.json').read_text())['status']=='PASS'
result={'status':'PASS','carriers_scanner_compared':count,'qualifying_witnesses_inverse_replayed':len(traces),'adjacent_and_run_tick_predicates':eq,'all_post_run_state_predicates':'PASS','historical_crosschecks':'PASS after interval-list write','consumer_rebuild':'canonical JSON and markdown equal','seed_regeneration':'8 balanced blocks per study, canonical packets and summaries equal'}
(OUT/'VALIDATION.json').write_text(json.dumps(result,indent=2)+'\n');stamp('validation_end');print(json.dumps(result))
