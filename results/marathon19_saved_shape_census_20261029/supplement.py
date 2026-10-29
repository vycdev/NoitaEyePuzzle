#!/usr/bin/env python3
import driver as D,census as C
import collections,datetime,hashlib,itertools,json,math,statistics
O=C.O;G=D.GEN
def embedded(q,H):
 S=q['S'];rows=[];historic=[]
 for p in C.pairs(S):
  i,j,d=p['i'],p['j'],p['d'];end=min(len(S[i]),len(S[j]));start=d+1
  if 0<d<end:
   stop=min(end,d+33);dist=[k for k in range(1,stop-d) if S[i][d+k]==S[j][d+k]];rows.append({'i':i,'j':j,'divergence':d,'start':start,'end':stop,'count':len(dist),'distances':dist})
  if d<end:
   stop=min(end,d+25);historic.append({'i':i,'j':j,'divergence':d,'start':d,'end':stop,'count':sum(S[i][t]==S[j][t] for t in range(d,stop))})
 kept=[x for x in rows if (x['i'],x['j'])!=(0,1)];z=C.scalars(S)
 return {'S2':sum(r['count'] for r in rows) if rows else None,'drop_E1W1':sum(r['count'] for r in kept) if kept else None,'historical25':sum(r['count'] for r in historic),'opportunities25':sum(r['end']-r['start'] for r in historic),'rows':rows,'historical_rows':historic,'opportunities32':sum(r['end']-r['start'] for r in rows),'drop_opportunities32':sum(r['end']-r['start'] for r in kept),'b':z['b'],'C6':z['C6']}
def run():
 D.clock('supplement before detector export');qs=D.all_originals();hs=D.detect_many(qs);objects=[]
 for q,h in zip(qs,hs):objects.append({'identity':{k:q[k] for k in ('stage','id','trial')},'H':h,'values':embedded(q,h)})
 dest=G/'detector_and_embedded_recomputed.jsonl';D.dump(dest,objects);D.write(O/'SUPPLEMENT_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'records':D.hashfile(dest),'chronology':'Recomputed H and embedded-field values sealed after historical score-stream comparison but before historical embedded H/values comparison; four H lengths had been exposed during initial schema inspection.'});D.clock('supplement seal')
 by={(v['identity']['stage'],v['identity']['id'],v['identity']['trial']):v for v in objects};diff=[];n=0
 for s in C.STAGES:
  for line in (C.OLD/(s+'_packets.jsonl')).open():
   q=json.loads(line)
   if q['control']:continue
   key=(s,q['id'],q['trial']);new=by[key]; delta=D.compare({'H':q['H'],'values':q['values']},{'H':new['H'],'values':new['values']});n+=1
   if delta:diff.append({'identity':key,'differences':delta})
 assert n==len(by)==544
 D.write(G/'embedded_comparison.json',{'packets':n,'different_packets':len(diff),'mismatches':diff,'numeric_tolerance':'absolute 1e-10 or relative 1e-11'});print('embedded mismatches',len(diff));D.clock('embedded comparison checkpoint')
if __name__=='__main__':run()
