"""Literal known-prose exclusion certificates for all memoryless gear tables."""
from st1081_common import *
def edge_conflict(pt,ct):
 seen={}
 for bi,(p,c)in enumerate(zip(pt,ct)):
  for t in range(1,len(c)):
   edge=(c[t-1],c[t]);prior=seen.get(edge)
   if prior is not None and prior['source_rank']!=p[t]:
    return dict(kind='same_directed_glyph_edge_requires_two_source_ranks',edge=list(edge),first=prior,second=dict(body=bi,offset=t,source_rank=p[t]),proof='An injective naming maps this repeated glyph edge to the same ordered physical states. Since c(source) is fixed and nonzero, (target-source)/c(source) is one fixed nonzero rank. Two distinct source ranks cannot both produce this edge. This excludes every reset, naming and nonzero step table, including H27 and C82.')
   seen[edge]=dict(body=bi,offset=t,source_rank=p[t])
 return None

def verify(pt,ct,cert):
 assert cert['kind']=='same_directed_glyph_edge_requires_two_source_ranks';a,b=cert['first'],cert['second'];edges=[]
 for pos in [a,b]:
  i,t=pos['body'],pos['offset'];assert t>=1 and pt[i][t]==pos['source_rank'];edges.append(ct[i][t-1:t+1])
 assert edges[0]==edges[1]==cert['edge']and a['source_rank']!=b['source_rank'];return True
