"""Supplemental post-closure operation trace for every positive span."""
import json
import audit
b=audit.b; details=[]
for w in audit.ws:
 q=audit.lookup[w['trial'],w['arm']];i,j=w['pair'];x=audit.cache[w['trial'],w['arm'],i];y=audit.cache[w['trial'],w['arm'],j]
 states=[]
 for t in range(w['start'],w['start']+w['length']):
  xx,yy=x[t],y[t];same_state=(xx['h']==yy['h'] and xx['prev']==yy['prev'] and (q['id']!='TB3' or xx['chart']==yy['chart']))
  assert same_state==w['through'][t-w['start']]['full_state_equal']
  states.append({'position':t,'fifo_equal':xx['h']==yy['h'],'previous':[xx['prev'],yy['prev']],'guard_operations':[xx['op'],yy['op']],'chart_equal':xx['chart']==yy['chart'],'full_state_equal':same_state,'plaintext_equal':q['pt'][i][t]==q['pt'][j][t]})
 details.append({'trial':w['trial'],'arm':w['arm'],'pair':w['pair'],'start':w['start'],'length':w['length'],'states':states})
b.write_jsonl(b.GEN/'state_detail_postseal.jsonl',details);print('traces',len(details))
