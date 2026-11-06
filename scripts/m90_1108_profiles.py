"""Exact necessary origin-envelope curves, with an explicit optimization order."""
from m90_1108_common import *
N=83;FULL=(1<<N)-1

def match(dom,certificate=False):
 owner=[-1]*len(dom);choices=[-1]*len(dom)
 def visit(g,seen):
  bits=dom[g]
  while bits:
   v=bits&-bits;bits-=v;s=v.bit_length()-1
   if s in seen:continue
   seen.add(s)
   if owner[s]<0 or visit(owner[s],seen):owner[s]=g;choices[g]=s;return True
  return False
 for g in sorted(range(len(dom)),key=lambda g:dom[g].bit_count()):
  seen=set()
  if not visit(g,seen):
   gs=sorted({g}|{owner[s]for s in seen if owner[s]>=0});union=0
   for h in gs:union|=dom[h]
   assert union.bit_count()<len(gs)
   return dict(status='EMPTY',glyphs=gs,sites=[s for s in range(len(dom))if union>>s&1],deficiency=len(gs)-union.bit_count())
 return dict(status='OPEN',matching=choices)if certificate else dict(status='OPEN')

def orders(profile,length):
 out=[]
 for t in range(length):
  if profile=='arc':p=[(t+x)%83 for x in range(83)]
  else:
   p=list(range(83));random.Random(171711080000+t).shuffle(p)
   if t==0:p=list(range(27))+[s for s in p if s>=27]
  out.append(p)
 return out

def feasible(packet,curves,order):
 masks=[]
 for t,w in enumerate(curves):masks.append(sum(1<<s for s in order[t][:w]))
 dom=[FULL]*83
 for row in packet:
  for t,g in enumerate(row):dom[g]&=masks[t]
 return match(dom,True)

def curve(packet,profile):
 T=max(map(len,packet));order=orders(profile,T);w=[];minimal=[]
 for t in range(T):
  lo=w[-1]if w else 27;hi=83
  while lo<hi:
   mid=(lo+hi)//2;trial=w+[mid]*(T-t)
   # Future positions are maximally loose; only the current prefix is constrained.
   trial=w+[mid]+[83]*(T-t-1)
   if feasible(packet,trial,order)['status']=='OPEN':hi=mid
   else:lo=mid+1
  w.append(lo)
  if lo>(w[-2]if t else 27):
   bad=feasible(packet,w[:-1]+[lo-1]+[83]*(T-t-1),order);assert bad['status']=='EMPTY'
   minimal.append(dict(clock=t,width=lo,previous_width_fails=bad))
 final=feasible(packet,w,order);assert final['status']=='OPEN'
 # Exact smallest integer linear-growth member is a second unambiguous summary.
 rates=[]
 for v in range(57):
  ww=[min(83,27+v*t)for t in range(T)]
  if feasible(packet,ww,order)['status']=='OPEN':rates.append(v);break
 v=rates[0];last=feasible(packet,[min(83,27+(v-1)*t)for t in range(T)],order)if v else None
 assert v==0 or last['status']=='EMPTY'
 return dict(profile=profile,widths=w,change_points=[[t,x]for t,x in enumerate(w)if t==0 or x!=w[t-1]],lexicographic_minimality_certificates=minimal,final_matching=final['matching'],minimum_integer_linear_rate=v,linear_curve=[min(83,27+v*t)for t in range(T)],preceding_linear_rate_certificate=last)

def freeze():
 clock('stage1_profile_freeze_before')
 write(R/'EARLY_MIX_PROFILE_FREEZE1108.json',dict(new_id=1717,profiles=['arc','public_random'],arc_order='t,t+1,... modulo83',random_order='Random(171711080000+t).shuffle(range83); at0put0..26first,thenremaining shuffledsites',width_domain='nondecreasing integer27..83',objective='Lexicographically smallest full136-clock width vector admitting marginal origin intersection plus injective naming. Future widths83during each binary minimization. Also smallest v in0..56forw(t)=min(83,27+v*t). This supplies a defined optimum; no universal pointwise-smallest curve is asserted.',input_permission='Stage1explicitwhole-Eye early-mix calculation, using only the already sealed1107ciphertextpacket afterthisfreezeis pushed. No freshrawdataread, sourceinference, familycall, namingselection, or textdecode. Atlas extraction itself uses historiccertificatebundlesonly.',parent=read(ROOT/'results/deckfamily_1107_20261106/EYE_INPUT_SEAL1107.json')['parent'],strictnulls=read(ROOT/'results/deckfamily_1107_20261106/EYE_INPUT_SEAL1107.json')['nulls'],plants='Fourfreshsyntheticrankplants1108100000..3, independentlyreset full83deck with two fullpermutationactions; no prose,book orgatecredit.',implementation=pin(Path(__file__))))
 checkpoint('stage1 freeze origin spread profiles before sealed packet access')

if __name__=='__main__':freeze()
