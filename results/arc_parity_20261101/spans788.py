print('788_SPANS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter788 import *
def run():
 checkpoint('support_spans_before');path=G/'support_spans.jsonl';stats=defaultdict(list);counts=Counter()
 with path.open('w')as f:
  for stage in ['main','report']:
   for slot in [0,1]:
    for line in(G/stage/f'part{slot}'/'packets.jsonl').open():
     p=json.loads(line)
     if p['control']or p['id'].startswith('K0'):continue
     k=p['key'];z=k.get('geometry');X=sorted(k['read']);Y=[x for x in range(83)if x not in X];pools=[z['support_X'],z['support_Y']]if z else[X,Y];out={}
     for side,pool in zip(['X','Y'],pools):
      v=sorted(pool);gaps=[(v[(i+1)%len(v)]-v[i])%83 or 83 for i in range(len(v))];linear=max(v)-min(v);circular=83-max(gaps);out[side]=dict(sites=len(v),linear_span=linear,shortest_cycle_arc_edges=circular)
      for lang in ['all',p['language']]:
       for field,value in [('linear',linear),('shortest_cycle_arc_edges',circular)]:stats[p['id'],lang,side,field].append(value)
     f.write(canonical(dict(trial=p['trial'],id=p['id'],language=p['language'],A=len(X),spans=out))+'\n');counts[p['id']]+=1
 write(D/'SUPPORT_SPANS.json',dict(path=str(path.relative_to(ROOT)),sha256=filehash(path),bytes=path.stat().st_size,keys_by_cell=dict(counts),summary={'/'.join(k):T.desc(v)for k,v in stats.items()},convention='Both max-minus-min in labelled+1 coordinates and length in edges of the shortest containing arc on C83 are reported. Fixed lowest-coordinate arc supports and scattered supports use the same two conventions.',weight=0));checkpoint('support_spans_complete')
if __name__=='__main__':run()
