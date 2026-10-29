"""Independent integer-order/count verifier; all comparisons pinned before sampling."""
import bisect,math
from engine import F,FIELDS,REF,STRUCT,LITERAL,value
class AuditCounts:
 def __init__(self,rows):
  self.rows=rows;self.values={};self.code={};self.ref={};self.lit={}
  for k in FIELDS:
   vals=sorted({r['metric'][k] for r in rows if r['metric'][k] is not None});lookup={x:i for i,x in enumerate(vals)}
   self.values[k]=vals;self.code[k]=[-1 if r['metric'][k] is None else lookup[r['metric'][k]] for r in rows]
   self.ref[k]=(bisect.bisect_left(vals,REF[k]),bisect.bisect_right(vals,REF[k]))
   if k in LITERAL:self.lit[k]=(bisect.bisect_left(vals,LITERAL[k]),bisect.bisect_right(vals,LITERAL[k]))
  self.hits={k:[bool(r['hits'][k]) and not(k=='closures' and r['closure_status']=='UNKNOWN') for r in rows] for k in STRUCT}
  self.doubles=[r['doubles'] for r in rows];self.onsets=[]
  for r in rows:
   v=r['metric'];corner=v['b'] is not None and v['S2'] is not None and v['b']>=F('110.904') and v['S2']<=66;triple=corner and F(r['values']['C6'])>=F('32.5091324')
   self.onsets.append((corner,triple,triple and v['E8'] is not None and v['E8']<=F('.227')))
 def check(self,idx,endpoints):
  flags={};valid={};literal={}
  for k in FIELDS:
   codes=[self.code[k][i] for i in idx if self.code[k][i]>=0];m=len(codes);valid[k]=m;lo=(m+39)//40;hi=(39*m+39)//40;lt,le=self.ref[k]
   flags[k]=bool(m and sum(x<le for x in codes)>=lo and sum(x<lt for x in codes)<hi);e=endpoints[k]
   if (e['valid'],e['missing'],e['lo_rank'],e['hi_rank'],e['contains'])!=(m,len(idx)-m,lo,hi,flags[k]):raise ValueError('denominator/rank/flag')
   infinity=bool(self.values[k] and self.values[k][-1]==math.inf)
   if e['infinity']!=(sum(x==len(self.values[k])-1 for x in codes) if infinity else 0):raise ValueError('infinity count')
   if m:
    a=value(e['low'],k);b=value(e['high'],k);ai=bisect.bisect_left(self.values[k],a);bi=bisect.bisect_left(self.values[k],b)
    if ai>=len(self.values[k]) or bi>=len(self.values[k]) or self.values[k][ai]!=a or self.values[k][bi]!=b:raise ValueError('unknown endpoint')
    if not (sum(x<ai for x in codes)<lo<=sum(x<=ai for x in codes) and sum(x<bi for x in codes)<hi<=sum(x<=bi for x in codes)):raise ValueError('incorrect endpoint')
   elif e['low'] is not None or e['high'] is not None:raise ValueError('nonempty endpoint')
   if k in LITERAL:
    lt,le=self.lit[k];literal[k]=bool(m and sum(x<le for x in codes)>=lo and sum(x<lt for x in codes)<hi)
  hit={k:sum(self.hits[k][i] for i in idx) for k in STRUCT};doubles=sum(self.doubles[i] for i in idx);floor=(len(idx)+9)//10
  v3=all(flags[k] for k in FIELDS[:8]) and all(v>=floor for v in hit.values()) and doubles==0;v5=v3 and all(flags[k] for k in FIELDS[8:])
  onset=[sum(self.onsets[i][j] for i in idx) for j in range(3)]
  return {'flags':flags,'valid':valid,'hits':hit,'doubles':doubles,'v3':v3,'v5':v5,'literal':literal,'onset':onset}
