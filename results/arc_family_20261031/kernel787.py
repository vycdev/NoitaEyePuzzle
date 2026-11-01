print('787_KERNEL_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter787 import *
from fractions import Fraction as F
from itertools import permutations,combinations
def geom(q,A,N=83):
 if N==83:return geometry(q,A)
 n=(N-1)//2;x=[2*r+r//q for r in range(n)if 2*r+r//q<n-1];y=[p for p in range(n)if p not in x];return dict(bank=[p+c for p in x for c in [0,n]][:A],X_local=x,X_support=[p+c for c in [0,n]for p in x[1:4]],Y_support=[p+c for c in [0,n]for p in y[1:4]]+[N-1])
def directed(bank,S):
 z=[]
 for g in range(1,65):
  pairs=[]
  for p in bank:
   at=p
   for _ in range(g):at=S[at]
   pairs.extend([p,b]for b in bank if at==b)
  z.append(len(pairs))
 return z
def redraw_kernel(bank,S,sx,sy,gmax=12):
 # Exact rational, independent fresh matching at each clock. This is a public
 # geometry kernel, not an assertion about fixed per-letter repeated actions.
 N=len(S);v=[F(int(p in bank))for p in range(N)];out=[]
 for g in range(1,gmax+1):
  v=[v[S[p]]for p in range(N)]
  vv=v[:]
  for sup in [sx,sy]:
   s=len(sup);m=min(3,s//2);selected=F(2*m,s);total=sum(v[p]for p in sup)
   for p in sup:vv[p]=(1-selected)*v[p]+selected*(total-v[p])/(s-1)
  v=vv;prob=sum(v[p]for p in bank)/len(bank)**2;out.append(dict(numerator=prob.numerator,denominator=prob.denominator,value=float(prob)))
 return out
def run():
 checkpoint('stage1_kernel_before');out={};primes=[]
 for N in [11,19,23]:
  S=list(range(1,N))+[0];bank=list(range(0,N-1,2))[:min(4,(N-1)//2)];h=directed(bank,S)
  for g in range(1,13):
   brute=sum(int((a+g)%N==b)for a in bank for b in bank);assert brute==h[g-1]
  # Exhaust all one-swap redraws on disjoint supports against the rational matrix.
  sx=bank[:2];sy=[p for p in range(N)if p not in bank][:2];k=redraw_kernel(bank,S,sx,sy,3)
  P=list(range(N));P[sx[0]],P[sx[1]]=P[sx[1]],P[sx[0]];P[sy[0]],P[sy[1]]=P[sy[1]],P[sy[0]];U=[S[P[p]]for p in range(N)]
  for g in range(1,4):assert k[g-1]['value']==directed(bank,U)[g-1]/len(bank)**2
  primes.append(dict(N=N,A=len(bank),all_reader_pairs=True,clocks=12,exact_matrix_vs_explicit=True))
 for A in [27,30]:
  S=[(p+1)%41 if p<41 else 41+(p-41+1)%41 if p<82 else 82 for p in range(83)]
  for q in range(2,7):
   z=geometry(q,A);bank=z['bank'];h=directed(bank,S);exact=redraw_kernel(bank,S,sorted(z['X_support']),sorted(z['Y_support']))
   out[f'Q{q}/A{A}']=dict(bank=bank,directed_overlap=h,unperturbed_probability=[x/A**2 for x in h],independent_redraw_exact=exact,gap2_property='Directed two-step reader overlap, modified by the X/Y matching support; same twin cycles across q.')
  z=geometry(4,A);X=z['X_local']+[p+41 for p in z['X_local']];out[f'Q4_WIDE/A{A}']=dict(bank=z['bank'],directed_overlap=directed(z['bank'],S),independent_redraw_exact=redraw_kernel(z['bank'],S,sorted(X),[p for p in range(83)if p not in X]),gap2_property='Same reader/cycle overlap as Q4; full-side swaps change the two-step transport.')
 # Fixed-key exact iid action/read-index kernel from the 128 unconditional keys.
 # Repeated action letters are included: E[U_a]^g conditional on the key.
 kk=[json.loads(l)for l in(G/'legality/keys/keys.jsonl').open()];aggregate=defaultdict(list)
 for q in kk:
  for a in ['I_ARC','I_SB3L','R63_SB3L']:
   k=makekey(a,q['keys'],q['trial']);A=len(k['read']);M=np.zeros((83,83));bank=np.zeros(83);bank[k['read']]=1
   for U in k['actions']:M[np.arange(83),U]+=1/A
   v=bank.copy();vs=[]
   for g in range(1,13):v=M@v;vs.append(float(bank@v/A**2))
   aggregate[a,A].append(dict(trial=q['trial'],probability=vs,directed_overlap=directed(k['read'],k['S'])))
 for (a,A),v in aggregate.items():out[f'{a}/A{A}']=dict(keys=len(v),iid_action_and_independent_reader_mean_probability=np.mean([r['probability']for r in v],axis=0).tolist(),unperturbed_mean_overlap=np.mean([r['directed_overlap']for r in v],axis=0).tolist(),gap2_property='Independent-bank distance-two occupancy, transported through legal per-letter swaps; I_ARC confines disturbance to first14/13 cycle-order bank/complement sites.'if a!='R63_SB3L'else'Rail reader bank has even spacing, shifted/rotated readers and finite action disturbances; odd 83-wrap paths exist.')
 # Saved source-conditioned means are a separate comparison, never equated to
 # the independent-reader/word-free kernel.
 saved=defaultdict(list)
 for slot in [0,1]:
  for l in(SAVED784/'main'/f'part{slot}'/'rows.jsonl').open():
   r=json.loads(l)
   if r['id']in [f'Q{q}'for q in range(2,7)]+['R63_SB3L']:saved[r['id']].append(r['gap_counts'])
 write(D/'SHORT_GAP_KERNEL.json',dict(cells=out,finite_prime_controls=primes,saved_means={a:np.mean(v,axis=0).tolist()for a,v in saved.items()},scope='Exact directed-overlap and exact rational independent-redraw kernels. Fixed-key iid action/index kernel computed by a transition matrix. Natural-text FIFO histories correlate readers and commits; these public-word-free kernels are not exact predictions of that correlated full machine. Saved means are shown beside them, not used to claim equality.',gap2_one_line='Gap2 is set by two-step reader-bank overlap through the legal swap transport; bank spacing and support matter, not the count of cycles alone.'))
 # Description-space sizes: conditional public geometry, nominal combinatorial
 # choices, not entropy of finite seeded PRNG and not identifiable/recoverable bits.
 def lgfac(n):return math.lgamma(n+1)/math.log(2)
 def matchbits(n):return math.log2(math.comb(n,6)*15)
 bits={}
 for A in [27,30]:
  deck=lgfac(83);indbank=math.log2(83/(83-A)*math.comb(83-A,A));name=lgfac(A)
  for a,x,y,bank,names in [('Q4',14,13,0,0),('Q4_WIDE',36,47,0,0),('I_ARC',14,13,indbank,name),('IRREG',A,83-A,indbank,name)]:
   b=deck+bank+names+A*(matchbits(x)+matchbits(y));bits[f'{a}/A{A}']=dict(deck=deck,bank=bank,names=names,per_letter=matchbits(x)+matchbits(y),total=b,qualification='Nominal factorized legal-key description conditional on the fixed public cycle coordinate; no quotient/gauge/seed entropy claim.')
  bits[f'K0/A{A}']=dict(total_upper=deck+lgfac(83)-lgfac(83-A)+lgfac(83)+A*8*2*math.log2(83),qualification='Explicit conditional upper description: deck83!, ordered reader injection, arbitrary S83!, eight ordered endpoint pairs per letter. RA12 acceptance and source/core priors reduce this; this is not a key-count or entropy estimate.')
 write(D/'DESCRIPTION_BITS.json',dict(bits=bits,label='Description bits only; no recoverable bits removed.'))
 # Freeze heuristic forecasts using only historical receipts and public kernels.
 hist={}
 for a in ['I_SB3L','K0_F1L','K0_FSL','R63_SB3L']:
  old='IRREG_SB3L'if a=='I_SB3L'else a;p=ROOT/f'results/fence_rail_parity_20261031/MAIN_TABLES_{old}_all.json';z=read(p);hist[a]=z
 # Historical wrapper tables use their own schema; retain all projections even
 # if a scalar is absent, with an explicit source instead of invented precision.
 predictions={
 'Q4':dict(gap_means=np.mean(saved['Q4'],axis=0).tolist(),Omega=.426,bins=[4,13,19,30,15],CMm5=.042,LATE5=.28),
 'Q4_WIDE':dict(Omega=.426,bins=[4,12,18,23,15],CMm5=.025,LATE5=.08),
 'I_ARC':dict(Omega=.43,bins=[4,12,19,28,15],CMm5=.025,LATE5=.10),
 'I_SB3L':dict(Omega=.409,bins=[4,11,18,16,15],CMm5=.025,LATE5=.006),
 'R63_SB3L':dict(gap_means=np.mean(saved['R63_SB3L'],axis=0).tolist(),Omega=.05,bins=[3,10,15,19,16],CMm5=.04,LATE5=.032),
 'K0_F1L':dict(Omega=.45,bins=[6,6,8,13,17],CMm5=.01,LATE5=.0005),
 'K0_FSL':dict(Omega=.45,bins=[6,7,8,13,17],CMm5=.013,LATE5=.001)}
 for a in ['Q4_WIDE','I_ARC','I_SB3L','K0_F1L','K0_FSL']:
  base=np.mean(saved['Q4'],axis=0);omega=predictions[a]['Omega'];odd=base[1::2].sum();even=base[::2].sum();base[1::2]*=omega/(1-omega)*even/odd;predictions[a]['gap_means']=base.tolist()
 write(D/'PROJECTIONS_FROZEN.json',dict(utc=utc(),before_pilot_and_main=True,rehearsal_excluded=True,predictions=predictions,method='Declared heuristic point forecasts, Q4/R63 gaps from784 and other gap shapes scaled to declared Omega. No forecast is an exact consequence of the independent-reader kernel.',planning_points=dict(Q4_CMm5=.042,I_SB3L_CMm5=.025,K0_FSL_CMm5=.013,K0_F1L_CMm5=.01,own_null=.0002,I_ARC_CMm5=[.025,.005],I_ARC_LATE5=[.10,.01])))
 checkpoint('stage1_complete',finite_prime_controls=len(primes),description_bits=True,projections_frozen=True,dose_e='cut first per task')
if __name__=='__main__':run()
