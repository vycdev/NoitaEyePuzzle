from common878 import *
import decision878 as DEC,ancestry878 as AS,census878 as CS
from counter878 import shape,tie_bins_independent,decorate
from controls878 import addjoint,audit
from pipeline878 import recount_packet
from study878 import flags

def run():
 clock('validation_before');start=time.monotonic();counts=collections.Counter();tables=read(D/'CENSUS.json');props={k:[v['rejection']['proposals'],v['rejection']['rejected']]for k,v in tables.items()};source_rows=[]
 for ident in tables:
  rows=list(DEC.stream(G/'census'/(ident+'.rows.jsonl')));source_rows+=rows;lookup={(r['index'],r['setting']):r for r in rows}
  for s in DEC.stream(G/'census'/(ident+'.sources.jsonl')):
   if s['index']>=16:continue
   samples=[(s,ident)]
   if ident!='PROSE':samples.append((AS.structural_null(s,s['trial']),ident+'_NULL'))
   for sample,keyname in samples:
    row=lookup[s['index'],keyname];wins=CS.literal_windows(sample['pt'],True);sh=shape(wins)
    assert all(sh[k]==row[k]for k in sh),(ident,s['index'],sh,row)
    assert tie_bins_independent(sample['pt'])==row['tie_bins'];counts['source_'+keyname]+=1
 rebuilt=DEC.source_stats(source_rows,props);assert canon(rebuilt)==canon(tables),'source table rebuild'
 chosen={f:DEC.select([r for r in source_rows if r['half']=='selection'],f)for f in ['C1','G3L']};assert chosen==read(D/'SELECTION.json')
 for stage in ['pilot','anatomy','laws']:
  if not(G/stage/'rows.jsonl').exists():continue
  for name in ['packets.jsonl','null_packets.jsonl']:
   path=G/stage/name
   if not path.exists():continue
   for p in DEC.stream(path):
    if p['row']['index']<16 or p['row']['CMm5']:
     recount_packet(p);r=dict(p['row']);q=addjoint(dict(row=r));assert q['row']['JOINT51']==p['row']['JOINT51'];counts[stage+'_'+p['row']['cell']]+=1
  rows=list(DEC.stream(G/stage/'rows.jsonl'))
  if stage=='laws':rows+=list(DEC.stream(G/'anatomy/rows.jsonl'))
  z=DEC.reduce(rows,dict(complete=True,powered=stage!='pilot',reachable=True,faults=[]),flags(),read(D/'PLANS.json')['cells']);assert canon(z)==canon(read(D/(stage.upper()+'.json'))),'machine table rebuild '+stage
 write(D/'VALIDATION.json',dict(status='PASS',counts=dict(counts),source_tables_rebuilt=True,selections_rebuilt=True,machine_tables_rebuilt=True,seconds=time.monotonic()-start,independence='Separately written prior occurrence detector, BFS and oriented-cycle observer and inverse-location decoder copied from875; same author/published metric definitions, no blind human independence.'))
 checkpoint('validation_complete',seconds=time.monotonic()-start,counts=dict(counts))
if __name__=='__main__':run()
