"""COLUMNCARD1183 reused exactly; fresh model-specific EN27/FI30 bands."""
from m103_1187_models import *
from m103_1187_source import source_packet
import numpy as np
@lru_cache(None)
def eligible():
 cc,neq=union_geometry(copies=[]);e=[(i,j,t) for i,j,f in TREE for t in range(f+1,49) if cc[i][t]!=cc[j][t]];assert len(e)==1471;return e

def statistic(rows):return sum(rows[i][t]==rows[j][t] for i,j,t in eligible())
def band(v):return dict(n=len(v),min=min(v),max=max(v),mean=float(np.mean(v)),q025=int(np.quantile(v,.025,method='inverted_cdf')),q975=int(np.quantile(v,.975,method='inverted_cdf')))
def uniform_packet(seed):
 r=random.Random(seed);cc,neq=union_geometry();nb=collections.defaultdict(set)
 for x,y in neq:nb[x].add(y);nb[y].add(x)
 for row in cc:
  for x,y in zip(row,row[1:]):nb[x].add(y);nb[y].add(x)
 vals={}
 for row in cc:
  for x in row:
   if x not in vals:vals[x]=r.choice([a for a in range(83) if a not in {vals[y] for y in nb[x] if y in vals}])
 return [[vals[x] for x in row] for row in cc]
def power():
 un=[statistic(uniform_packet(1187601000+i)) for i in range(100)];ub=band(un)
 en=[statistic(source_packet('EN',1187602000+i)[0]) for i in range(100)];eb=band(en)
 historical=dict(English005_995=[59,169],Finnish005_995=[75,174],uniform005_995=[6,39],target=50)
 textblind_reject=not eb['q025']<=50<=eb['q975'];uniform_admit=ub['q025']<=50<=ub['q975']
 out=dict(textblind_rejected=textblind_reject,uniform_like_admitted=uniform_admit,status='POWERED' if textblind_reject and uniform_admit else 'WEAK',current_English=eb,current_uniform83=ub,historical1183=historical,scope='Literal requestedcentral95contains50criterion. Exactuniform-likeoutputmayliebelowEyes50; failureisreported,notrepairedortuned. Bandsremainmodel-specificconditionaldiagnostics.',uniform_samples=un,EN_samples=en)
 write(R/'COLUMN_POWER1187.json',out)
def one(name,out):
 j=DESIGNS.index(name);arms={};samples={};comm={};blockchecks=0
 for lang,base in [('EN',1187620000),('FI',1187630000)]:
  v=[];nv=[]
  for i in range(100):
   seed=base+i;pt,prov=source_packet(lang,seed);key=key_draw(name,seed+1000*j);ct=encode(name,key,pt);null=encode(name,key,pt,True)
   assert physical(name,key,pt)==ct
   def pat(x):
    d={};return [d.setdefault(a,len(d)) for a in x]
   assert all(pat(null[a][s:s+n])==pat(null[b][u:u+n]) for a,s,b,u,n in COPIES);blockchecks+=18
   v.append(statistic(ct));nv.append(statistic(null))
  arms[lang]=band(v);samples[lang]=v;comm[lang]=band(nv);assert v==nv
 b=arms['EN'];passing=b['q025']<=50<=b['q975']
 write(out,dict(name=name,verdict='PASS' if passing else 'COLUMN_LOW' if 50<b['q025'] else 'COLUMN_HIGH',bands=arms,matched_null_bands=comm,interpretation='UNINFORMATIVE_VS_BLOCK_PRESERVING_NULL',samples=samples,matched_null_samples_equal=True,isomorph_block_checks=blockchecks,english_alphabet=27,finnish_alphabet=30,source='1183segmentedforkproseandmask,34copiedcharacters; noKcipherorLMconditioning; trueFinnishdiacriticsretained',scope='Syntheticpriorcompatibilityonly;targetK50exposed,notanindependentprediction'))
if __name__=='__main__':power() if sys.argv[1]=='power' else one(sys.argv[1],sys.argv[2])
