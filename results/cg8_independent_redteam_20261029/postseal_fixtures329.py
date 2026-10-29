#!/usr/bin/env python3
"""Supplemental serialized physical-path checks; run after the main result seal."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));import runner329 as R,measure329 as M
R.clock('post-seal physical fixtures start')
def fixture(name):
 n=83;read=list(range(4));s=list(range(n))
 for x in read:s[x],s[x+4]=s[x+4],s[x]
 active=s.copy();active[0],active[4]=active[4],active[0];acts=[s,s,s,active];k={'id':'CG8','deck':list(range(n)),'read':read,'actions':acts}
 pt=[[t%3 for t in range(length)] for length in M.SIZES]
 if name in ('exact13','exact17'):
  d,gap,length=(24,1,13) if name=='exact13' else (0,70,17)
  for t in range(d,len(pt[1])):
   equal=d+1+gap<=t<d+1+gap+length
   pt[1][t]=t%3 if equal else (t%3+1)%3
 elif name in ('mask','broken_mask'):
  for t in list(range(24,28))+list(range(32,36)):pt[1][t]=(pt[0][t]+1)%3
  if name=='broken_mask':pt[1][42]=(pt[0][42]+1)%3
 def encode(seq):
  D=list(range(n));out=[]
  for a in seq:out.append(D[read[a]]);D=[D[p] for p in acts[a]]
  return out
 return {'id':'CG8','trial':329000200+['exact13','exact17','mask','broken_mask'].index(name),'pt':pt,'S':[encode(x) for x in pt],'key':k,'H':[]}
def process(name,tag):
 q=fixture(name);packet=R.G/('supplement_'+name+'_'+tag+'.json');packet.write_text(json.dumps(q,separators=(',',':'))+'\n');q=json.loads(packet.read_text());tr,guards,universal=M.physical(q);s=M.score(q);w=M.run_states(q,tr,s['runs']);rep={'score':s,'states':w,'guards':guards,'universal':universal};p=R.G/('supplement_'+name+'_'+tag+'_report.json');p.write_text(json.dumps(rep,separators=(',',':'))+'\n');return packet,p,rep
out={}
for name in ['exact13','exact17','mask','broken_mask']:
 p,r,a=process(name,'first');p2,r2,b=process(name,'clean');assert p.read_bytes()==p2.read_bytes() and r.read_bytes()==r2.read_bytes()
 if name in ('exact13','exact17'):
  pair=[v for v in a['score']['runs'] if (v['i'],v['j'])==(0,1)];expected=13 if name=='exact13' else 17;assert len(pair)==1 and pair[0]['length']==expected
  if name=='exact17':assert pair[0]['start']>64
 else:assert a['score']['mask']==(name=='mask')
 out[name]={'packet_bytes_match':True,'report_bytes_match':True,'mask':a['score']['mask'],'pair_runs':[v for v in a['score']['runs'] if (v['i'],v['j'])==(0,1)]}
R.write(R.P/'POSTSEAL_FIXTURES.json',out);R.clock('post-seal physical fixtures checkpoint');print(json.dumps(out))
