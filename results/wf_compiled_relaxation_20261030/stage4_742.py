from common742 import *
from check742 import physical,witness_extension
from verdict742 import combine
import random

def main():
 clock('stage4_before');start=time.monotonic();summary=read(D/'PILOT_SUMMARY.json');assert summary['pilot_pass'];L=summary['passing_L'];blocks=read(G/'blocks.json')[:2];base=read(G/'plants.json')[:2];rows=[]
 for ci,cell in enumerate(x['id'] for x in read(G/'geometry.json') if x['id'] not in CELLS):
  row={'cell':cell,'plants':[],'K0':[]}
  if time.monotonic()-start<1200:
   for i,b in enumerate(base):
    rng=random.Random(742070000+ci*2+i);bits=[0 if a<3 else rng.randrange(2) for a in range(b['A'])];deck=list(range(83));rng.shuffle(deck);acts=actions({'cell':cell,'A':b['A']});S,_=physical(b['pins']['pt'],bits,acts,deck)
    q={'cell':cell,'A':b['A'],'gap':L,'S':S,'pins':{'pt':b['pins']['pt'],'bits':bits}};audit=witness_extension(q)
    if not audit:raise ValueError('FAILED_CONTROL: fresh legal witness failed')
    row['plants'].append({'seed':742070000+ci*2+i,'independent_both_extension':audit})
   for b in blocks:
    es=[];remaining=1200-(time.monotonic()-start)
    if remaining>=1:
     q={'cell':cell,'A':41,'gap':L,'S':b['S']};es=[call(q,'stage4_'+cell+'_'+b['id'],'cp',min(60,remaining))]
     remaining=1200-(time.monotonic()-start)
     if es[0]['status']=='UNSAT' and remaining>=1:es.append(call(q,'stage4_'+cell+'_'+b['id'],'cnf',min(60,remaining)))
    row['K0'].append({'id':b['id'],'status':combine(es),'encoders':es})
  row['powered']=len(row['plants'])==2 and len(row['K0'])==2 and all(r['status']=='UNSAT' for r in row['K0']);rows.append(row);save(D/'STAGE4.json',{'L':L,'rows':rows,'unpowered':[r['cell'] for r in rows if not r['powered']],'seconds':time.monotonic()-start})
  clock('stage4_'+cell)
 clock('stage4_checkpoint')
if __name__=='__main__':main()
