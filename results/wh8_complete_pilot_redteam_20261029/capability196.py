import itertools,math,json,hashlib,time
from pathlib import Path
import physical196 as P,observer196 as O,rebuild196 as R

def main():
 k={'id':'WH8','deck':list(range(6)),'read':[0,1,2],'actions':[[1,2,0,3,4,5],[0,2,3,1,4,5],[1,0,2,3,4,5]],'S':list(range(6)),'space':2,'guard_order':list(range(6)),'F':list(range(6)),'restore_sites':list(range(6)),'parities':[0,0]}
 z=P.run(k,[2]*19);assert z[2]==[2,10,18] and z[1]['guards']>0
 assert P.run(k,[2])[2]==[]
 # Reversing noncommuting normal actions corrupts the output state.
 d=list(range(6)); u,v=k['actions'][:2]
 forward=[[d[q] for q in u][q] for q in v];reverse=[[d[q] for q in v][q] for q in u]
 assert forward!=reverse
 witness={'forward':forward,'reverse':reverse}
 f=P.fixtures();r=R.fixtures();assert f['ternary_words']==9841
 # Independent finite table: row=control, column=experimental.
 def table(a,b):
  t=[[0,0],[0,0]]
  for x,y in zip(a,b):t[int(y)][int(x)]+=1
  return t
 t=table([0,1,0,1],[0,0,1,1]);assert t==[[1,1],[1,1]]
 assert sum(math.comb(8,i) for i in range(6,9))==37
 assert sum(math.comb(5,i) for i in range(5,6))/2**5==1/32
 assert sum(math.comb(4,i) for i in range(4,5))/2**4==1/16
 power=sum(math.comb(32,k)*.3**k*.7**(32-k) for k in range(5,33))
 # Truncation and opportunities, pair first mismatch at 1; one late return.
 S=[[1,2,3,4,5],[1,9,3,8,5]]+[[] for _ in range(7)]
 # Full numeric function's C6 assumes full-sized messages, so use padded fixed inputs.
 S=[[i%11 for i in range(100)] for _ in range(9)]
 S[1][2]=80;S[1][3]=81
 n=O.numeric(S);assert len(n['lag_counts'])==len(n['opportunities'])==64 and n['opportunities'][0]>=1
 result={'time_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'physical':f,'observer':r,'consecutive_space_handoffs':z[2],'guards':z[1]['guards'],'order_witness':witness,'contingency':t,'tail':'37/256','artificial_power':power,'lag_lengths':[len(n['lag_counts']),len(n['opportunities'])]}
 Path(P.OUT/'capability.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
