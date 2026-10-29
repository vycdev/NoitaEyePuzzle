"""Separate ciphertext graph sealing and truth grading; fixed trial bootstrap."""
import sys,json,pathlib,hashlib,random,collections,math
from spec_detector import graph
P=pathlib.Path('results/tc_repeat_crib_precision_20261029'); G=P/'generated'
stage,mode=sys.argv[1:]
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
if mode=='seal':
 records=[]
 with (G/(stage+'_packets.jsonl')).open() as f:
  for line in f:
   d=json.loads(line); h=[(x['i'],x['j'],x['start'],x['other_start'],x['length'],tuple(map(tuple,x['arrows']))) for x in d['H']]
   g=graph(list(map(len,d['S'])),h)
   records.append({'id':d['id'],'level':d['level'],'trial':d['trial'],'language':d['language'],'windows':h,'graph':g})
 dump(G/(stage+'_graphs.json'),records)
 dump(P/(stage.upper()+'_SEAL.json'),{'graph_sha256':digest(G/(stage+'_graphs.json')),'count':len(records),'packet_sha256':digest(G/(stage+'_packets.jsonl'))})
elif mode=='grade':
 seal=json.loads((P/(stage.upper()+'_SEAL.json')).read_text()); assert digest(G/(stage+'_graphs.json'))==seal['graph_sha256']
 gs=json.loads((G/(stage+'_graphs.json')).read_text()); rows=[]
 with (G/(stage+'_packets.jsonl')).open() as f:
  for graphrow,line in zip(gs,f):
   d=json.loads(line); assert (d['trial'],d['id'],d['level'])==(graphrow['trial'],graphrow['id'],graphrow['level'])
   g=graphrow['graph']; pt=d['pt']; row={k:graphrow[k] for k in ('trial','id','level','language')}
   for k in ('direct','closure','same_body'):
    pairs=g[k]; row[k]=[sum(pt[a[0]][a[1]]==pt[b[0]][b[1]] for a,b in pairs),len(pairs)]
   bins=collections.defaultdict(lambda:[0,0])
   for comp in g['components']:
    if len(comp)<2:continue
    bins[str(len(comp))][1]+=1; bins[str(len(comp))][0]+=len({pt[i][j] for i,j in comp})==1
   row['bins']=dict(bins);row['rank']=g['rank'];row['constrained']=sum(len(c) for c in g['components'] if len(c)>1)
   row['guard']=sum(x['guards'] for x in d['trace']);row['roundtrip']=d['roundtrip_characters'];row['doubles']=d['doubles']
   rows.append(row)
 dump(P/(stage.upper()+'_ROWS.json'),rows)
else: raise ValueError(mode)
