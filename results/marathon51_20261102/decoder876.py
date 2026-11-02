"""Separately written tracker inverse, using ranks rather than candidate banks."""
def decode(row,key):
 A=key['A'];ranks=[{c:i for i,c in enumerate(table)}for table in key['tables']]
 result=[];last=None
 for t,c in enumerate(row):
  phase=t&3;rank=ranks[phase][c]
  if last is not None:
   if c==last:raise ValueError('forbidden repeated output')
   rank-=int(ranks[phase][last]<rank)
  if not 0<=rank<A:raise ValueError('outside active bank')
  result.append((rank-key['shifts'][t//32][phase])%A);last=c
 return result
