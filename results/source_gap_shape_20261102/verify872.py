from common872 import *
from recount872 import recount
from decoder872 import decode
from decoder_k0_872 import decode as decode_k0
from source872 import direct_language,books

def verify_packet(p):
 S,r,H=p['S'],p['row'],p['H'];v,hh=recount(S)
 assert hh==H,'separate maximal-window detector'
 for k,x in v.items():assert r[k]==x,(k,r[k],x)
 special={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
 extras=sum((h['i'],h['j'],h['s'],h['u'],h['n'])not in special for h in hh);assert r['extras']==extras
 bins=v['bins'];nf=v['doubles']==0 and 45<=v['S2']<=95 and bins[0]<=6 and bins[1]>=8 and 327<=v['R']<=399 and 100<=v['J']<=122
 raw=v['passages']>=18 and extras>=13 and v['closures']>=69 and v['noncommuting']>=119 and v['triangle_agreements']>=25 and v['triangle_failures']==0
 assert r['CM5F']==bool(raw and nf and v['largest']<=5 and v['component_sizes'].count(5)>=12)
 assert r['E8']==(sum(v['lag'][:8])/v['S2']if v['S2']else None)
 assert r['W']==2*v['gap_counts'][0]+v['gap_counts'][1]
 if p.get('proof')and'source'in p['proof']:
  q=p['proof'];s,k=q['source'],q['key'];pt=[decode(c,k)if q['machine']=='I_ARC'else decode_k0(c,k)[0]for c in S];assert pt==s['pt']
  b=next(b for b in books()if b['book']==s['book']);assert abs(direct_language(pt,b)-r['language_bpc'])<1e-10
  if s['rho']==1:
   for row in pt:
    for t in range(2,len(row)):assert row[t]!=row[t-2]or s['A']-1 in row[t-2:t+1]
 if p.get('proof')and'abstract'in p['proof']:verify_walk(S,p['proof'])
 return len(v)

def verify_walk(S,p):
 graph=p['graph'];n=83;d=sum(graph[0]);assert all(sum(row)==d for row in graph);assert all(graph[a][b]==graph[b][a]and(a!=b or not graph[a][b])for a in range(n)for b in range(n))
 color={0:0};queue=[0];odd=False
 while queue:
  a=queue.pop()
  for b in range(n):
   if not graph[a][b]:continue
   if b not in color:color[b]=1-color[a];queue.append(b)
   elif color[b]==color[a]:odd=True
 assert len(color)==83 and odd
 abstract=[];cut=[]
 for b in range(9):
  assert S[b][:len(p['heads'][b])]==p['heads'][b];inverse={v:k for k,v in enumerate(p['charts'][b])};row=[inverse[v]for v in S[b][len(p['heads'][b]):]];assert row==p['abstract'][b];abstract.append(row);cut.append(len(p['heads'][b]))
 # Independent union implementation reconstructs only passage quotient identities.
 parent=list(range(1027))
 def root(a):
  while parent[a]!=a:a=parent[a]
  return a
 for g in read(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json')['passage_only']['classes']:
  points=[OFF[x['body']]+x['position']for x in g]
  for x in points[1:]:a,b=root(points[0]),root(x);parent[max(a,b)]=min(a,b)
 active=[OFF[b]+t for b in range(9)for t in range(cut[b],L[b])];rs=sorted({root(a)for a in active});ids={a:rs.index(root(a))for a in active}
 edges=sorted({tuple(sorted((ids[OFF[b]+t],ids[OFF[b]+t+1])))for b in range(9)for t in range(cut[b],L[b]-1)});flags=dict(zip(edges,p['restarts']))
 for b,row in enumerate(abstract):
  for t in range(1,len(row)):
   e=tuple(sorted((ids[OFF[b]+cut[b]+t-1],ids[OFF[b]+cut[b]+t])));assert row[t]!=row[t-1];assert flags[e]or graph[row[t-1]][row[t]]
   if t>1:
    f=tuple(sorted((ids[OFF[b]+cut[b]+t-2],ids[OFF[b]+cut[b]+t-1])));assert flags[e]or flags[f]or row[t]!=row[t-2]
 return True

def close():
 clock('close_recount_before');checked=collections.Counter();corners=collections.Counter();fieldchecks=0
 for stage in ['rehearsal','pilot','main']:
  for kind in ['C','S']:
   folder=G/(stage+'_'+kind)
   if not folder.exists():continue
   seen=collections.Counter()
   for line in(folder/'packets.jsonl').open():
    p=json.loads(line);r=p['row'];balance=r.get('language','parity_'+str(r['trial']%2));tag=(stage,kind,r['arm'],balance);take=seen[tag]<8 or r['CMm5'];seen[tag]+=1
    if take:fieldchecks+=verify_packet(p);checked['/'.join(tag)]+=1;corners[stage+'/'+kind]+=int(r['CMm5'])
   saved=[json.loads(l)for l in(folder/'rows.jsonl').open()]
   from reduce872 import tables
   fresh=tables(saved);assert fresh==read(D/f'{stage.upper()}_{kind}.json')
 write(D/'RECOUNT.json',dict(status='PASS',counts=dict(checked),corners=dict(corners),fieldchecks=fieldchecks,separate_decoder=True,separate_detector=True,uncapped_cycle_traversal=True,all_tables_rebuilt=True));checkpoint('close_recount_complete',packets=sum(checked.values()),fieldchecks=fieldchecks)

if __name__=='__main__':close()
