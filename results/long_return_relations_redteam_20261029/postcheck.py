import json,collections,sys
from census import load,finalize
rows=finalize('results/long_return_relations_redteam_20261029/generated/rows.jsonl',523);pkts=load();ticks=0
for p in pkts:
 if p['id']!='Q4':continue
 k=p['key'];n=len(k['deck']);q=k['quarantine'];S=k['activeS'];assert len(q)==len(set(q))==4 and not set(q)&set(k['read'])
 for a,r in enumerate(k['read']):
  U=list(S);j=S.index(r);U[j],U[q[0]],U[q[1]],U[q[2]],U[q[3]]=q[0],q[1],q[2],q[3],r
  assert U==k['actions'][a]
 for seq,out in zip(p['pt'],p['S']):
  d=k['deck'][:]
  for t,a in enumerate(seq):
   if t>=4:assert [d[z] for z in q]==out[t-4:t]
   assert d[k['read'][a]]==out[t] and (t==0 or out[t]!=out[t-1]);d=[d[z] for z in k['actions'][a]];ticks+=1
h=json.load(open('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/thirteen_run_theory_20261029/CENSUS.json'))
q=next(x for x in h['cohorts'] if x['cohort']=='Q4_148')
for scope,hist in [('lag64','lag64'),('body','full_body')]:
 c=collections.Counter(r['relation'] for r in rows if r['id']=='Q4' and r['scope']==scope)
 assert all(c[name]==value for name,value in q['counts'][hist].items())
theory=json.load(open('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/thirteen_run_theory_20261029/THEORY_CHECKS.json'));assert theory['failures']==0
rs=[r for r in rows if r['id']=='Q4' and r['relation']=='R3'];print(json.dumps({'q4_fifo_ticks':ticks,'historical_aggregate_recount':'PASS','historical_theory_failures':theory['failures'],'q4_r3_support_range':[min(len(r['support']) for r in rs),max(len(r['support']) for r in rs)],'q4_r3_path_range':[min(len(r['transported_right']) for r in rs),max(len(r['transported_right']) for r in rs)],'q4_deck_equal_rows':sum(r['deck_equal'] for r in rows if r['id']=='Q4'),'q4_full_state_equal_rows':sum(r['full_state_equal'] for r in rows if r['id']=='Q4')},indent=2))
