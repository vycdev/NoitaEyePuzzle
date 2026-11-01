print('787_GAP2_EXACT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter787 import *
from kernel787 import redraw_kernel
from fractions import Fraction
from itertools import product
def slipkey(q,base,t):
 k=T.LAW.make_key('TWIN_ARC20',base['R_6_3'],t);A=len(k['read']);z=geometry(q,A);X=z['X_local']+[p+41 for p in z['X_local']];sx=sorted(z['X_support']);sy=sorted(z['Y_support']);rng=np.random.Generator(np.random.PCG64(int(T.digest([777000000,'key','TWIN_ARC20',t,83,A])[:16],16)));actions=[]
 for a in range(A):
  P=list(range(83))
  for sup in [sx,sy]:
   v=rng.permutation(sup).tolist()
   for j in range(3):p,r=v[2*j:2*j+2];P[p],P[r]=P[r],P[p]
  actions.append([k['S'][P[p]]for p in range(83)])
 k.update(read=z['bank'],actions=actions,geometry=dict(X=X,support_X=sx,support_Y=sy));return k
def irreg_exact(k):
 A=len(k['read']);C=np.zeros((83,83),np.int64)
 for U in k['actions']:C[np.arange(83),U]+=1
 b=np.zeros(83,np.int64);b[k['read']]=1;v=b.copy();out=[]
 for g in [1,2,3]:
  v=C@v;z=Fraction(int(b@v),A**(g+2));out.append(dict(gap=g,numerator=z.numerator,denominator=z.denominator,value=float(z)))
 return out
def rail_exact(k):
 A=len(k['read']);mod=(len(k['S'])-1)//2;count=[0]*mod
 for c in range(A):
  for d in range(A):count[(c+d)%mod]+=1
 inv=[]
 for U in k['actions']:
  v=[0]*len(k['S'])
  for dst,src in enumerate(U):v[src]=dst
  inv.append(v)
 hits=0
 for a in range(A):
  for b in range(A):
   for z,nz in enumerate(count):
    want=inv[b][inv[a][2*((a+b+z+3)%mod)]]
    if want<2*mod and want%2==0:hits+=nz*count[(want//2-z-3)%mod]
 p=Fraction(hits,A**6);return dict(gap=2,numerator=p.numerator,denominator=p.denominator,value=float(p),ordered_plaintext_six_tuples=A**6)
def run():
 checkpoint('gap2_exact_before');kk=[json.loads(l)for l in(G/'legality/keys/keys.jsonl').open()];out=defaultdict(list);law={};prime=[]
 for N in [11,19,23]:
  A=3;mod=(N-1)//2;X=list(range(0,N-1,2));Y=[p for p in range(N)if p not in X];rng=np.random.default_rng(787060000+N);actions=[];S=[(p+1)%N for p in range(N)]
  for a in range(A):
   P=list(range(N))
   for sup in [X,Y]:
    v=rng.permutation(sup).tolist()
    for j in range(min(3,len(sup)//2)):p,q=v[2*j:2*j+2];P[p],P[q]=P[q],P[p]
   actions.append([S[P[p]]for p in range(N)])
  k=dict(read=X[:A],S=S,actions=actions);exact=rail_exact(k);hits=0
  for a,b,c,d,e,f in product(range(A),repeat=6):hits+=2*((a+b+c+d+3)%mod)==actions[a][actions[b][2*((c+d+e+f+3)%mod)]]
  assert Fraction(hits,A**6)==Fraction(exact['numerator'],exact['denominator']);prime.append(dict(N=N,A=A,six_letter_sequences=A**6,hits=hits,exact=True))
 write(D/'GAP2_PRIME_RAIL.json',dict(controls=prime,all_pass=True))
 for item in kk:
  base=item['keys'];t=item['trial'];A=item['A']
  for a in [f'Q{q}'for q in range(2,7)]+['Q4_WIDE','I_ARC','I_SB3L','R63_SB3L']:
   k=slipkey(int(a[1]),base,t)if a in [f'Q{q}'for q in range(2,7)]else makekey(a,base,t)
   if a=='R63_SB3L':value=rail_exact(k)
   else:value=irreg_exact(k)[1]
   out[a,A].append(dict(trial=t,**value))
   if a.startswith('Q')and (a,A)not in law:
    z=k['geometry'];p=redraw_kernel(k['read'],k['S'],z['support_X'],z['support_Y'],2)[1];law[a,A]=p
  heartbeat()
 z={}
 for (a,A),v in out.items():
  exact=sum((Fraction(r['numerator'],r['denominator'])for r in v),Fraction())/len(v);z[f'{a}/A{A}']=dict(keys=len(v),mean_probability=dict(numerator=exact.numerator,denominator=exact.denominator,value=float(exact)),fixed_key_rows=v,nominal_fresh_matching_prior_gap2=law.get((a,A)))
 write(D/'EXACT_GAP2_KERNEL.json',dict(cells=z,status='LATE_DESCRIPTIVE',no_verdict_weight=True,IRREG_proof='For stationary iid uniform plaintext with FIFO3 and read rotation modulo A, gap2 has independent uniform endpoint reader indices conditional on the two committed letters; exact fixed-key probability b^T C^2 b/A^4. Repeated commits are included. At the key-prior level, the two bank-preserving matching components visited in two steps lie on different sides X and Y; they are independent even when a committed letter repeats, so the rational fresh-redraw gap2 kernel is also exact after averaging the full matching law.',RAIL_proof='Reader rotation is modulo41, not moduloA. Enumerate the two committed letters and the modulo41 convolution of two shared and two incoming iid letters. Inverse-compose U_b^-1 U_a^-1 on the starting even site and read its even-site residue. This sums all A^6 local plaintext assignments exactly.',scope='All exact probabilities are iid word-free, stationary after the initial three letters. Natural-source means from saved784 remain separate empirical comparisons. This does not assert a full natural-language kernel for gaps4..12.'))
 old=read(D/'SHORT_GAP_KERNEL.json');write(G/'superseded/SHORT_GAP_KERNEL_INITIAL.json',old);oldhash=filehash(D/'SHORT_GAP_KERNEL.json')
 for A in [27,30]:
  old['cells'][f'R63_SB3L/A{A}']['correction']='Initial independent-reader moduloA matrix is a counterfactual and is not the RAIL machine. Actual modulo41 exact gap2 is in EXACT_GAP2_KERNEL.'
 old['scope']+=' Exact actual-machine gap2 expressions, including the RAIL modulo41 correction, are in EXACT_GAP2_KERNEL. Initial R63 counterfactual is retained and disclaimed.';write(D/'SHORT_GAP_KERNEL.json',old)
 write(D/'KERNEL_DESCRIPTIVE_CORRECTION.json',dict(status='LATE_DESCRIPTIVE',initial_hash=oldhash,corrected_hash=filehash(D/'SHORT_GAP_KERNEL.json'),wrong_value='R63 moduloA independent-reader proxy was not an actual RAIL probability',correction='exact modulo41 six-letter convolution',verdict_measurements_changed=0,labels_affected=False))
 checkpoint('gap2_exact_complete',cells=len(z))
if __name__=='__main__':run()
