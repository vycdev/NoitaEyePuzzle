import sys;sys.dont_write_bytecode=True
"""Menu price on saved synthetic stand-ins, before any Eye value access."""
from lg1013_batch import *
from lg1013_menus import build

def main():
 clock('price_begin');from lg1013_gate import selections
 rows=[];summaries=[];menus=[]
 for c in selections():
  A=c['A'];m=build(A,c['shape']);menus.append(m);entries=[r for r in read(m['path'])['real']if r['eligible']][:16];standin=read(G/f'inputs/ladder_A{A}_r0_p0_plant.json')
  with Batch(A)as batch:
   for i,e in enumerate(entries):
    p=default(standin['ct'],[[ALPH[A].index(x)for x in s]for s in e['prefixes']],A,cap=2,limit=1);p['seed']=1013056000+100*(A==30)+i;hs,s=batch.solve(f'price_A{A}_{i}',p,c['arm']);summaries.append(s);rows.append(dict(A=A,index=i,status=s['status'],keys=s['keys'],wall_seconds=s['wall_seconds'],native_seconds=s['seconds'],cap_seconds=2))
 seal('PRICE_OUTPUT_SEAL1013.json',summaries);write(R/'PRICE1013.json',dict(menus=menus,calls=rows,scope='16prespecified eligible frozen opening entries per alphabet on an earlier synthetic parent.2s exploratory caps; no cap/exhaustion credit transferred to300sowner gates. Request prices retain a300s-per-untested-entry conservative ceiling.'))
 clock('price_complete')
if __name__=='__main__':main()
