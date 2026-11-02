from machine891 import *
clock('proposals_forecasts_before');allstart=time.monotonic();n=32;base=891020000
keybatch(n,base,'forecast_keys');sources={}
for cell in ['REAL','SUM_F']:
 sources[cell]=[real_source(cell,base+100000+(0 if cell=='REAL'else 10000)+i,i)for i in range(n)]
write(G/'forecast_sources.json',sources)
rows=[];out={}
with(G/'forecast_packets.jsonl').open('w')as pf:
 for law in ['M1','M2','M3','M4']:
  clock('forecast_'+law+'_before');tic=time.monotonic();rr=[]
  for i in range(n):
   assert time.monotonic()-tic<120,'forecast two-minute cap'
   for m in ['I_ARC','K_N1']:
    k=key(base+i,27 if i%2==0 else 30,m)
    for cell in ['REAL','SUM_F']:
     p=machine_packet(sources[cell][i],k,m,law,i,'forecast');p['row']['cell']=law+'__'+m+'__'+cell;rr.append(p['row']);pf.write(canon(p)+'\n')
  secs=time.monotonic()-tic;g={c:summary([r for r in rr if r['cell']==c])for c in sorted({r['cell']for r in rr})};reach=any(v['S2_band']>=.1*n and v['events']['LATE5']>0 for c,v in g.items()if c.endswith('SUM_F'))
  score=max(v['events']['LATE5']/n for c,v in g.items()if c.endswith('SUM_F'))/max(secs,.001)
  out[law]=dict(groups=g,seconds=secs,reachable=reach,reach_times_cheapness=score);rows+=rr;write(D/'FORECAST.json',out);checkpoint('forecast_'+law+'_complete',seconds=secs,reachable=reach)
eligible=sorted([k for k in out if out[k]['reachable']],key=lambda k:(-out[k]['reach_times_cheapness'],k));selected=['T1','T7']+eligible[:2]
if not eligible:selected+=sorted(out,key=lambda k:(-out[k]['reach_times_cheapness'],k))[:1]
write(D/'SELECTION.json',dict(selected=selected,machine_reachable=eligible,machine_report_only=not bool(eligible),text_forecasts={'T1':dict(deep=[1,12,22,50,3],S2=[65,80]),'T7':dict(deep=[1,13,20,58,4],S2=[70,85])},rule='PROPOSALS.md',all_Eye_choices_exposed=True))
with(D/'PROPOSALS.md').open('a')as f:
 f.write('\n## Pre-census machine forecasts\n\n|Cell|n|S2 median|bins|source MAPW|LATE5|S2 in45..95|\n|---|---:|---:|---|---:|---:|---:|\n')
 for law,z in out.items():
  for c,g in z['groups'].items():f.write(f"|{c}|{g['n']}|{g['median']['S2']}|{g['bins']}|{g['events']['MAPW']}|{g['events']['LATE5']}|{g['S2_band']}|\n")
 f.write('\nSelected: '+', '.join(selected)+'. The machine forecasts are optimistic supplied-plan reach estimates; the actual machine-side source is site-free, with independent filler. No forecast packet enters a pilot or screen. Unselected machines stop after forecast.\n')
write(G/'forecast_rows.json',rows);checkpoint('proposals_complete',seconds=time.monotonic()-allstart,selected=selected)
