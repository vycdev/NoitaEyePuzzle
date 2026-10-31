print('771_CAPACITY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from kernel771 import *
from scipy.optimize import linprog,minimize
def run(machines=None):
 clock('stage2_before'if machines is None else'late_capacity_low_before');data=load(P/'KERNEL_TABLES.json')['groups']
 if(P/'KERNEL_LOW.json').exists():data.update(load(P/'KERNEL_LOW.json')['groups'])
 lib=C.CDLL(str(G/'capacity771.dylib'));lib.capacity771.argtypes=[C.c_void_p]*5;lib.capacity771.restype=C.c_double
 out={};patterns={};alltransitive={}
 for m in(machines or['K0','R_6_3','K0_LOW','TWIN41']):
  key='766/K0_LOW/W1'if m=='K0_LOW'else'763/'+m+'/ALL'if m!='TWIN41'else'766/TWIN41/W2'
  if key not in data:out[m]=dict(status='LATE_DESCRIPTIVE',reason='No saved-key kernel available in the prescribed streams');continue
  rates=data[key]['pooled'];rr=np.array([rates['tied'][d]['rate']if rates['tied'][d]['rate']is not None else 1/83 for d in BKT]);uu=np.array([rates['unequal'][d]['rate']if rates['unequal'][d]['rate']is not None else 1/83 for d in BKT])
  columns={}
  def oracle(w):
   w=np.array(w,dtype=np.float64);v=np.zeros(6);bits=C.c_uint64();score=lib.capacity771(rr.ctypes.data,uu.ctypes.data,w.ctypes.data,v.ctypes.data,C.byref(bits));columns[bits.value]=v;return score,v,bits.value
  def dual(x):return 6*x[0]-8*x[1]+36*oracle([-x[0],x[1],0,1,0,0])[0]
  opt=minimize(dual,[1,1],method='Nelder-Mead',bounds=[(0,None),(0,None)],options={'maxiter':300,'xatol':1e-7,'fatol':1e-7})
  upper=dual(opt.x)
  # Exact Bellman separation yields a valid Lagrange upper bound even if the
  # numerical dual minimizer is not tight. LP over discovered paths is feasible.
  for w in [[0,0,0,1,0,0],[0,0,0,0,-1,0],[0,0,0,0,0,-1]]:oracle(w)
  target=np.array([4,11,17,34],float)/36;tol=2/36
  for z in range(128):
   gen=np.random.default_rng(771010000+z);oracle([*gen.normal(size=4),-.1,0])
  vv=np.array(list(columns.values()));bb=list(columns)
  lp=linprog(-vv[:,3],A_ub=np.array([vv[:,0],-vv[:,1]]),b_ub=[6/36,-8/36],A_eq=np.ones((1,len(vv))),b_eq=[1],bounds=(0,None),method='highs',options={'threads':1})
  # Full target matching and minimal planned equal/differing sites among this
  # exact-DP-supported relaxation. Unattained is scoped to the column family.
  A=np.r_[vv[:,:4].T,-vv[:,:4].T];b=np.r_[target+tol,-target+tol];minimal={}
  for f in[4,5]:
   certified=False;lower=None
   for iteration in range(128):
    vv=np.array(list(columns.values()));A=np.r_[vv[:,:4].T,-vv[:,:4].T]
    fit=linprog(vv[:,f],A_ub=A,b_ub=b,A_eq=np.ones((1,len(vv))),b_eq=[1],bounds=(0,None),method='highs',options={'threads':1})
    if not fit.success:break
    lam=fit.ineqlin.marginals;nu=fit.eqlin.marginals[0];weights=np.zeros(6);weights[:4]=lam[:4]-lam[4:];weights[f]=-1;score,features,bit=oracle(weights);reduced=-score-nu;lower=float(b@lam-score)
    if reduced>=-1e-8:certified=True;break
   minimal['ties'if f==4 else'differences']=dict(status='EXACT_DP_LP_RELAXATION_OPTIMUM'if certified else'FEASIBLE'if fit.success else'UNATTAINED_IN_COLUMN_FAMILY',value=36*float(fit.fun)+(36 if f==5 else 0)if fit.success else None,certified_lower_bound=36*lower+(36 if f==5 else 0)if lower is not None else None,pricing_iterations=iteration+1,expected_bins=(36*(fit.x@vv[:,:4])).tolist()if fit.success else None,scope='Fractional independent-pair relaxation; excludes transitivity and integer allocation. Exact Bellman pricing certifies the lower bound, not a full hidden-text optimum.')
  # A transitive public-tree pattern: two disjoint public triples, at most22
  # equal sites and a single untied separator. No actual Eye identities/offsets.
  feasible=[]
  for k,t,h in itertools.product([3,6],[16,22],[1,4]):
   pt=[[i*1000+x for x in range(n)]for i,n in enumerate(L)]
   # Shared public prefixes and first fork inequalities.
   for i,j,f in sorted(S.TREE,key=lambda z:z[2],reverse=True):
    for x in range(f):pt[j][x]=pt[i][x]
   for group in ([[0,1,2]]if k==3 else[[0,1,2],[6,7,8]]):
    f=max(S.FORK[min(i,j),max(i,j)]for i,j in itertools.combinations(group,2));at=f+h+1
    for x in range(t):
     for i in group:pt[i][at+x]=90000+at+x
   pp=prediction(pt,rates);feasible.append(dict(k=k,t=t,h=h,**pp))
  # General transitive public-tree partition patterns, separate from TILE's
  # post-hoc confinement. At each clock preserve every unsplit public node;
  # distinguish each newly split node for h clocks, then merge compatible
  # components. Periodic public-node separators prevent a24-letter equal run.
  general=[]
  for h,period,phase in [(h,p,z)for h in range(9)for p in[20,22,23,24]for z in range(p)]:
   pt=[[None]*n for n in L]
   for t in range(max(L)):
    active=[i for i,n in enumerate(L)if t<n];groups=[{i}for i in active]
    def merge_where(test):
     nonlocal groups
     changed=True
     while changed:
      changed=False
      for ai in range(len(groups)):
       for bi in range(ai+1,len(groups)):
        if test(groups[ai],groups[bi]):groups[ai]|=groups[bi];groups.pop(bi);changed=True;break
       if changed:break
    merge_where(lambda a,b:any(t<S.FORK[min(i,j),max(i,j)]for i in a for j in b))
    if(t+phase)%period:
     merge_where(lambda a,b:all(t>S.FORK[min(i,j),max(i,j)]+h for i in a for j in b))
    for z,g in enumerate(groups):
     for i in g:pt[i][t]=1000*t+z
   valid=True
   for i,j,f in S.TREE:
    if pt[i][:f]!=pt[j][:f]or pt[i][f]==pt[j][f]:valid=False;break
    run=0
    for t in range(f+1,min(L[i],L[j])):
     run=run+1 if pt[i][t]==pt[j][t]else 0
     if run>=24:valid=False;break
   if valid:general.append(dict(h=h,period=period,phase=phase,**prediction(pt,rates)))
  feasible+=general
  eligible=[p for p in feasible if p['bins'][0]<=6 and p['bins'][1]>=8]
  best=max(eligible,key=lambda p:p['bins'][3])if eligible else None
  sd=math.sqrt(best['variance'][3])if best else None
  empirical_sd=load(P/'HOLDOUT.json').get('residual_SD',{}).get(m,[None]*5)[3]
  out[m]=dict(status='DONE',dual_upper_bin4=upper,dual_multipliers=opt.x.tolist(),dual_optimizer_success=bool(opt.success),relaxed_expected_bin4=36*-float(lp.fun)if lp.success else None,relaxation='Convex mixture of exact Bellman paths independently at each of36 pairs; ignores transitivity. Lagrange result is a certified arithmetic upper bound under fitted point r(d).',minimal_target=minimal,transitive_patterns=feasible,best_transitive=best,within2SD=bool(best and best['bins'][3]+2*max(sd,empirical_sd or 0)>=32),assumed_SD=sd,empirical_holdout_SD=empirical_sd,columns=len(columns),node_positions_by_bin=[50,62,148,514,1152],raw_opportunities=[144,144,288,576,1152],variance_scope='Sum p(1-p), no reader correlation, alongside empirical Stage1 heldout bin residual SD. Fitted-kernel uncertainty separately in exact rate intervals; neither SD nor expectation is a deterministic cipher bound.')
  alltransitive[m]=out[m].pop('transitive_patterns');out[m]['transitive_patterns_tested']=len(alltransitive[m]);out[m]['transitive_family']='Public triples plus every h0..8, separator period20/22/23/24 and every phase, with the public tree and mandatory forks preserved.'
  patterns[m]=[dict(bits=b,features=v.tolist())for b,v in columns.items()]
 if machines is not None:
  old=load(P/'CAPACITY.json');old['machines'].update(out);save('CAPACITY.json',old);save('CAPACITY_LOW.json',dict(status='LATE_DESCRIPTIVE',machines=out,source_framing='Saved766 K0_LOW W1; not pooled with W2 or fed into source choice, main power or labels.'));save('capacity_low_paths.json',patterns,G);save('capacity_low_transitive.json',alltransitive,G);clock('late_capacity_low_checkpoint');return
 a,b=out['K0'],out['R_6_3'];reach=lambda x:bool(x.get('best_transitive')and x['best_transitive']['bins'][3]>=32)
 label='CAP_BOTH'if reach(a)and reach(b)else'CAP_SPLIT'if reach(a)!=reach(b)and not(b if reach(a)else a).get('within2SD')else'CAP_NEITHER'
 save('CAPACITY.json',dict(status='DONE',role='DESCRIPTIVE',weight=0,label=label,machines=out,assumptions=['letter-independence in r(d)','random next letters on actual source histories','no reader correlation across positions'],scope='CAP labels use explicit transitive public-tree partition and public-triple patterns. The independent DP is an upper relaxation, not proof of transitive feasibility.',hidden_text={m:('Low-d same-clock stretches can reach the late-bin expectation; they need not be copied quotations.'if reach(out[m])else'The tested transitive patterns lack enough low-d late ties; arbitrary hidden text remains open.')for m in ['K0','R_6_3']}));save('capacity_paths.json',patterns,G);save('capacity_transitive.json',alltransitive,G);checkpoint(2,status='DONE',label=label)
