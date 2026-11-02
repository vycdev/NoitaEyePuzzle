from runtime896 import *
clock('forecasts_before');tic=time.monotonic();n=32;base=896010000
sources={arm:[source(arm,base+100000+(0 if arm=='REAL'else 10000)+i,i)for i in range(n)]for arm in ['REAL','NONE']}
write(G/'forecast_sources.json',sources);allrows=[];out={}
with(G/'forecast_packets.jsonl').open('w')as f:
 for i in range(n):
  k=parent(base+i,sources['REAL'][i]['A']);p=packet(sources['REAL'][i],k,'REF',i,'forecast');f.write(canon(p)+'\n');allrows.append(p['row'])
 ref=summary(allrows);floor=.5*ref['events']['LATE5']/n
 for law in IDS:
  clock('forecast_'+law+'_before');t=time.monotonic();rs=[]
  for i in range(n):
   assert time.monotonic()-t<120,'TWO_MINUTE_FORECAST'
   k=expand(sample(law,base+i,sources['REAL'][i]['A']))
   for arm in ['REAL','NONE']:
    p=packet(sources[arm][i],k,law,i,'forecast',arm);rs.append(p['row']);f.write(canon(p)+'\n')
  g=groups(rs);r=g[law+'__REAL'];z=g[law+'__NONE'];late=r['events']['LATE5']/n;reach=r['S2_band']/n>=.1 and r['all_map_zero']/n<=.9 and late>=floor
  out[law]=dict(groups=g,seconds=time.monotonic()-t,reachable=reach,written_forecast=dict(keeps_map=r['all_map_zero']/n<=.9,LATE5_at_least_half_REF=late>=floor,forecast_S2=r['median']['S2'],forecast_RJM=[r['median'][k]for k in ['R','J','M']],forecast_LATE5=r['events']['LATE5'],REF_LATE5=ref['events']['LATE5']),rank_score=late*(413.90+30*28.5)/bits(law,30),first_failing_clause=next((name for name,fail in [('S2_REACH<10%',r['S2_band']/n<.1),('ALL_MAP_ZERO>90%',r['all_map_zero']/n>.9),('LATE5<half_REF',late<floor)]if fail),'PASS'))
  allrows+=rs;write(D/'FORECASTS.json',dict(proposals=out,REF=ref,seconds=time.monotonic()-tic));checkpoint('forecast_'+law+'_complete',seconds=out[law]['seconds'],reachable=reach,LATE5=r['events']['LATE5'])
ranked=sorted(IDS,key=lambda law:(-out[law]['rank_score'],law));eligible=[law for law in ranked if out[law]['reachable']];sel=eligible[:6]if eligible else ranked[:2]
write(D/'SELECTION.json',dict(selected=sel,ranked=ranked,eligible=eligible,report_only=not bool(eligible),forecast_REF_rate=ref['events']['LATE5']/n,discards={law:out[law]['first_failing_clause']if not out[law]['reachable']else'RANK_BELOW_TOP6'for law in IDS if law not in sel}))
write(G/'forecast_rows.json',allrows)
checkpoint('forecasts_complete',seconds=time.monotonic()-tic,selected=sel,eligible=eligible)
