print('770_ANATOMY_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
from common770 import *
def equal_spans(pt,i,j,d):
 lo=max(0,-d);hi=min(len(pt[i]),len(pt[j])-d);out=[];s=None
 for p in range(lo,hi+1):
  yes=p<hi and pt[i][p]==pt[j][p+d]
  if yes and s is None:s=p
  if not yes and s is not None:out.append((s,p));s=None
 return out
def conflict_class(p,q,spans,settle):
 both=[(s,t) for s,t in spans if s<=p<q<t]
 if both:return 'INSIDE' if p>=both[0][0]+settle else 'UNSETTLED'
 left=any(s<=p<t for s,t in spans);right=any(s<=q<t for s,t in spans)
 if left and not right:return 'TAIL'
 if right and not left:return 'HEAD'
 return 'OUTSIDE'
def slow_class(pt,i,j,d,p,q,settle):
 # Reconstruct the maximal equal run containing p directly in the other frame.
 a,b=p+d,q+d
 if pt[i][p]==pt[j][a] and pt[i][q]==pt[j][b] and all(pt[i][x]==pt[j][x+d] for x in range(p,q+1)):
  start=p
  while start>max(0,-d) and pt[i][start-1]==pt[j][start-1+d]:start-=1
  return 'INSIDE' if p>=start+settle else 'UNSETTLED'
 if pt[i][p]==pt[j][a] and pt[i][q]!=pt[j][b]:return 'TAIL'
 if pt[i][p]!=pt[j][a] and pt[i][q]==pt[j][b]:return 'HEAD'
 return 'OUTSIDE'
def anatomy(S,pt,machine,hs=None,verify=False):
 hs=IO.detect(S) if hs is None else hs;settle=0 if machine=='K0' else 3
 classified=[];restart=[];overshoots=[];equal_h=[];unequal=[]
 for h in hs:
  i,j,s,t,d=[h[k] for k in ['i','j','start','end','offset']];sp=equal_spans(pt,i,j,d);bad=sum(pt[i][p]!=pt[j][p+d] for p in range(s,t))
  if bad:unequal.append(h)
  else:equal_h.append(h)
  best=max(sp,key=lambda z:max(0,min(t,z[1])-max(s,z[0])),default=(s,s));ov=max(0,min(t,best[1])-max(s,best[0]))
  overshoots.append(dict(i=i,j=j,offset=d,start=s,end=t,unequal=bad,best_equal_overlap=ov,head=max(0,best[0]-s) if ov else t-s,tail=max(0,t-best[1]) if ov else 0))
 for w in K.merge(hs):
  if len(w['windows'])<2:continue
  i,j,d,s,t=[w[k] for k in ['i','j','offset','start','end']];sp=equal_spans(pt,i,j,d)
  ev=K.events(S[i][s:t],S[j][s+d:t+d],s)
  for e in ev:
   if e['consistent']:continue
   p,q=e['p'],e['q'];cl=conflict_class(p,q,sp,settle)
   if verify:assert cl==slow_class(pt,i,j,d,p,q,settle)
   classified.append(dict(i=i,j=j,offset=d,p=p,q=q,classification=cl))
  for a,b in zip(w['windows'],w['windows'][1:]):
   p,q=b['start']-1,a['end'];assert q<t and p<q
   cl=conflict_class(p,q,sp,settle)
   if verify:assert cl==slow_class(pt,i,j,d,p,q,settle)
   # This boundary witness is the last excluded left position and first right
   # conflict, not a claim that it is the only recurrence conflict at q.
   restart.append(dict(i=i,j=j,offset=d,p=p,q=q,classification=cl,endpoint_pair_is_conflict=any(e['p']==p and e['q']==q and not e['consistent'] for e in ev),holds_unequal=any(pt[i][x]!=pt[j][x+d] for h in [a,b] for x in range(h['start'],h['end']))))
 total=closures(hs);eq=closures(equal_h)
 return dict(conflicts=classified,restarts=restart,overshoots=overshoots,X=len(restart),unequal_windows=len(unequal),windows=len(hs),X_from_unequal=sum(e['holds_unequal'] for e in restart),closures_u=total,closures_equal_only=eq,closures_touching_unequal=(total['value']-eq['value']) if total['value'] is not None and eq['value'] is not None else None)
def summarize(rs):
 out={}
 for m,kind in itertools.product(MACHINES,['H0','nine_body']):
  sub=[r for r in rs if r['machine']==m and r['kind']==kind];ev=[e for r in sub for e in r['conflicts']];re=[e for r in sub for e in r['restarts']];cs=collections.Counter(e['classification'] for e in ev);rc=collections.Counter(e['classification'] for e in re);edge=sum(v for k,v in rc.items() if k not in ['INSIDE','UNSETTLED']);share=edge/len(re) if re else None
  label='RESTART_EDGE' if share is not None and share>=.9 else 'RESTART_INTERIOR' if share is not None and share<.5 else 'RESTART_MIXED'
  oh=[h for r in sub for h in r['overshoots']]
  out[m+'/'+kind]=dict(n=len(sub),conflict_counts={k:cs[k] for k in ['INSIDE','UNSETTLED','TAIL','HEAD','OUTSIDE']},restart_counts={k:rc[k] for k in ['INSIDE','UNSETTLED','TAIL','HEAD','OUTSIDE']},restart_n=len(re),edge_share=share,label=label,boundary_pairs_not_recurrences=sum(not e['endpoint_pair_is_conflict'] for e in re),windows=sum(r['windows'] for r in sub),unequal_windows=sum(r['unequal_windows'] for r in sub),X=sum(r['X'] for r in sub),X_from_unequal=sum(r['X_from_unequal'] for r in sub),closures_u=sum(r['closures_u']['value'] for r in sub if r['closures_u']['value'] is not None),closures_touching_unequal=sum(r['closures_touching_unequal'] for r in sub if r['closures_touching_unequal'] is not None),capped=sum(r['closures_u']['value'] is None for r in sub),overshoot_head=desc([h['head'] for h in oh]),overshoot_tail=desc([h['tail'] for h in oh]),unequal_positions_per_window=desc([h['unequal'] for h in oh]))
 return out
