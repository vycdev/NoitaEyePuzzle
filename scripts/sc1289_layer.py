"""One timed target layer, replaying the identical unit-layer prefix.

Replaying all earlier layers in the same child preserves Glucose learned clauses
and assumption history. No witness is hard-fixed across children. Prefix replay
cost is reported separately and charged to the 900-second child cap.
"""
from sc1289_solver import *

def main():
 ip,op=sys.argv[1:];p=read(ip);target=p['target_depth'];h.LAYERS=tuple([1,2,4,8]+list(range(12,target+1)))
 anchored();P=np.load(p['saved_soft']+'.soft_marginals.npy');Q=np.load(p['saved_soft']+'.soft_names.npy')
 ob=Instrumented(p,op);key=None;rounding={}
 try:
  # Pinned 30-second opening then the exact same cached phase order. A target
  # does not truncate the opening timer; stop_at_depth controls work instead.
  all_layers=h.LAYERS;h.LAYERS=(1,2,4,8,12)
  ob.advance(30);ob.phases(P,Q);h.LAYERS=all_layers
  ob.advance(ob.w.search_cap,P,Q)
  if ob.latest:key=h.replay(p,ob.latest['T'],ob.latest['q'])
  out=dict(status='SAT' if key else ob.status,reason=ob.reason,keys=[key] if key else [],seconds=ob.w.elapsed(),layers=dict(completed_depth=ob.completed,attempted_depth=ob.layers[-1]['depth'] if ob.layers else 0,retractions=len(ob.released)),progress=ob.w.progress_data)
 finally:ob.close()
 write(op,out);print(out['status'],flush=True)
if __name__=='__main__':main()
