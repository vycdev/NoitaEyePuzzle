#!/usr/bin/env python3
import itertools,json
from rebuild import packet_rows,Machine,OUT,clock
clock('pair action audit start');sel={}
for q in packet_rows():sel.setdefault((q['id'],q['control'],q['language']),q)
steps=0
for q in sel.values():
 k=q['key'];m=Machine(k);n=len(k['deck']);pi=k.get('pi',list(range(len(k['read']))));allwords=[];allus=[]
 for seq in q['pt']:
  word=list(range(n));h=[len(k['read'])]*k.get('H',0);words=[];us=[]
  for a in seq:
   u=m.action(h,pi[a]);words.append(word[:]);us.append(u);word=[word[u[t]] for t in range(n)]
   if h:h=h[1:]+[pi[a]]
  allwords.append(words);allus.append(us)
 for i,j in itertools.combinations(range(len(q['pt'])),2):
  for t in range(min(len(allwords[i]),len(allwords[j]))-1):
   wi=allwords[i][t];wj=allwords[j][t];inverse=[0]*n
   for s,v in enumerate(wi):inverse[v]=s
   delta=[inverse[v] for v in wj];ui=allus[i][t];uj=allus[j][t];invui=[0]*n
   for s,v in enumerate(ui):invui[v]=s
   calc=[invui[delta[uj[v]]] for v in range(n)]
   ni=allwords[i][t+1];nj=allwords[j][t+1];invnext=[0]*n
   for s,v in enumerate(ni):invnext[v]=s
   assert calc==[invnext[v] for v in nj];steps+=1
out={'packets':len(sel),'paired_state_steps':steps,'action_word_delta_recurrence':'exact'}
(OUT/'PAIR_AUDIT.json').write_text(json.dumps(out,indent=2)+'\n');clock('pair action audit checkpoint');print(out)
