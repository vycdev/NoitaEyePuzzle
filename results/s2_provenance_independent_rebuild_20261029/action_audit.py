#!/usr/bin/env python3
"""Compose action words independently on selected pilot bodies."""
import json
from rebuild import packet_rows,trace,Machine,OUT,clock
clock('action word audit start');selected={}
for q in packet_rows():selected.setdefault((q['id'],q['control'],q['language']),q)
steps=0
for q in selected.values():
 tr=trace(q);k=q['key'];pi=k.get('pi',list(range(len(k['read']))));m=Machine(k);n=len(k['deck'])
 for body,seq in enumerate(q['pt']):
  word=list(range(n));h=[len(k['read'])]*k.get('H',0)
  for t,a in enumerate(seq):
   assert [k['deck'][x] for x in word]==list(tr[body][0][t]);u=m.action(h,pi[a]);word=[word[u[x]] for x in range(n)]
   if h:h=h[1:]+[pi[a]]
   steps+=1
assert len(selected)==24
(OUT/'ACTION_AUDIT.json').write_text(json.dumps({'packets':len(selected),'body_state_steps':steps,'result':'exact'},indent=2)+'\n');clock('action word audit checkpoint');print('action word packets',len(selected),'state steps',steps)
