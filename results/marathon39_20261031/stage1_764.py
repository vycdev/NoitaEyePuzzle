print('764_STAGE1',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common764 import *
def main():
 t=time.monotonic();clock('stage1_before');eye=load(ROOT/'results/cross_body_surface_20261031/EYE_CROSS.json');em=surfmetrics(eye);factor=em['u']/eye['p2']
 eu={k:dict(C=v['C'],Op=v['Op'],E=v['E'],Eu=v['E']*factor,r=v['C']/(v['E']*factor))for k,v in eye['M']['primary'].items()}
 save('EYE_DESCRIPTIVE.json',dict(status='EXPOSED_POSTHOC_DESCRIPTIVE_NEVER_A_TEST',p2=eye['p2'],Eu_over_E=factor,b=eye['b'],**em,primaries=eu,d1_C=sum(eye['M']['C'][:5]),d2_C=sum(eye['M']['C'][5:10]),within_body_total=sum(load(ROOT/'results/coded_reader_cover_20261030/EYE_GAPS.json')['pooled'].values()),frozen_composite=eye['evaluation']['composite'],raw_Eye_reads=0,posthoc=['Lc','lag32 split','u','E8 window','all proposed laws','all exposed map/sites/bin/S2 numbers']))
 rows=[]
 for z in stream(ROOT/'results/cross_body_surface_20261031/generated/surface_rows.jsonl'):
  if (z['stream']=='PROSE'and z['arm']in ('K0','K0_LOW','R_6_3'))or(z['stream']=='MAP'and z['arm']in ('K0','R_6_3','IRREG_R6_3')):
   rows.append(dict(z,**surfmetrics(z)))
 assert len(rows)==9216
 groups={};med=lambda s,a,l:statistics.median(r['Lc']for r in rows if r['stream']==s and r['arm']==a and(l=='all'or r['language']==l))
 for s,a in sorted({(r['stream'],r['arm'])for r in rows}):
  for lang in ('all','en','fi'):
   v=[r for r in rows if r['stream']==s and r['arm']==a and(lang=='all'or r['language']==lang)];out=dict(n=len(v))
   for field,target in [('Lc',em['Lc']),('d2_over_d1',em['d2_over_d1'])]:
    vv=[r[field]for r in v if r[field]is not None];out[field]=dict(**desc(vv),Eye_midrank=mid(vv,target))
   out['r_lag']=[dict(**desc([r['r_lag'][k]for r in v]),Eye_midrank=mid([r['r_lag'][k]for r in v],em['r_lag'][k]))for k in range(5)]
   out['rho']={f:V.corr([r['Lc']for r in v],[r[f]for r in v])for f in ('b','S2','within')};groups[s+'/'+a+'/'+lang]=out
 gap=med('PROSE','K0','all')-med('PROSE','R_6_3','all');mgap=med('MAP','K0','all')-med('MAP','R_6_3','all');cut=abs(gap)/2
 sg=dict(prose_gap=gap,map_gap=mgap,half_gap=cut,source_differences={a:abs(med('PROSE',a,'all')-med('MAP',a,'all'))for a in ('K0','R_6_3')},language_differences={s+'/'+a:abs(med(s,a,'en')-med(s,a,'fi'))for s,a in sorted({(r['stream'],r['arm'])for r in rows})})
 sg['source_light']=gap!=0 and gap*mgap>0 and all(x<=cut for x in list(sg['source_differences'].values())+list(sg['language_differences'].values()))
 power={};rng=np.random.default_rng(764010000)
 for arm in ('K0_LOW','R_6_3'):
  v=[r for r in rows if r['stream']=='PROSE'and r['arm']==arm][:256];sd=float(np.std([r['Lc']for r in v],ddof=1));deltas={}
  for f in (.05,.10,.15):
   dv=[]
   for r in v:
    z=copy.deepcopy(r);aa=np.array(z['M']['C']).reshape(7,5);count=f*float(aa[1:5,3].sum());k=int(count)+int(rng.random()<count-int(count));aa[1:5,3]+=rng.multinomial(k,[.25]*4);z['M']['C']=aa.ravel().tolist();dv.append(surfmetrics(z)['Lc']-r['Lc'])
   deltas[str(f)]=dict(mean_shift=statistics.mean(dv),median_shift=statistics.median(dv),shift_over_block_SD=statistics.mean(dv)/sd,allocation='uniform among four760 aggregated distance cells in lag33-64; stochastic integer rounding; statistic fixture only')
  power[arm]=dict(n=256,block_SD=sd,shifts=deltas)
 weak=any(z['shifts']['0.1']['shift_over_block_SD']<.5 for z in power.values());allg=[z['Lc']for k,z in groups.items()if k.endswith('/all')]
 label='LC_WEAK'if weak else'LC_HIGH_ALL'if all(em['Lc']>z['central95'][1]for z in allg)else'LC_ORDINARY'if all(z['central95'][0]<=em['Lc']<=z['central95'][1]for z in allg)else'LC_MIXED'
 save('STAGE1_TABLES.json',dict(status='DESCRIPTIVE',groups=groups,source_gate=sg,power=power,label=label,Eye_Lc=em['Lc'],rows=len(rows),source_gate_wording='Both K0/R6 prose-map differences and every EN/FI shift <= half pooled prose K0-R6 gap, nonzero same-sign gaps. This descriptive gate selects no law.'))
 # Fixed pooled twentieth-quantile strata; show support, never extrapolate beyond it.
 strat={}
 for variable,target in [('b',eye['b']),('within',132)]:
  cuts=np.unique(np.quantile([r[variable]for r in rows],np.arange(1,20)/20));bucket=int(np.searchsorted(cuts,target,side='right'));bounds=[float(cuts[bucket-1])if bucket else None,float(cuts[bucket])if bucket<len(cuts)else None];strat[variable]=dict(Eye=target,cuts=cuts.tolist(),Eye_bucket=bucket,bounds=bounds,groups={})
  for s,a in sorted({(r['stream'],r['arm'])for r in rows}):
   allv=[r for r in rows if r['stream']==s and r['arm']==a];v=[r for r in allv if np.searchsorted(cuts,r[variable],side='right')==bucket];support=[min(r[variable]for r in allv),max(r[variable]for r in allv)];inside=support[0]<=target<=support[1];z=dict(n=len(v),support=support,Eye_in_support=inside,overlap_gap=max(support[0]-target,target-support[1],0),stats={})
   for metric,et in [('Lc',em['Lc']),('T_near',eye['M']['primary']['T_near']['A']),('T_late',eye['M']['primary']['T_late']['A'])]:
    vals=[r['Lc']if metric=='Lc'else r['M']['primary'][metric]['A']for r in v];z['stats'][metric]=dict(**desc(vals),Eye_midrank=mid(vals,et)if inside else None)
   strat[variable]['groups'][s+'/'+a]=z
 save('MATCHED_STRATA.json',dict(status='DESCRIPTIVE',rule='pooled twentieth quantiles, same cuts for all six streams; only observed support; targets b110.904109589 and within132',variables=strat))
 # Exact no-double iid Markov tree expectation. Transition eigenvalue rho=-1/82.
 rho=-1/82;H=load(ROOT/'results/eye_return_ties_20261030/SITES.json')['all_implied_windows'];keep=~np.isin(V.KEY,V.mask_keys(H));reconstructed_ops=np.bincount(V.B[keep],minlength=35);ops=np.array(eye['M']['Op']);mask_discrepancy=(reconstructed_ops-ops).tolist()
 heights=V.R[:,7]+V.R[:,8]-2*V.R[:,9]+2;pr=1/83+82/83*np.power(rho,heights.astype(float));ECraw=np.bincount(V.B,weights=pr,minlength=35);bounds=[]
 for cell,op in enumerate(ops):
  pp=np.sort(pr[V.B==cell]);bounds.append([float(pp[:op].sum()),float(pp[len(pp)-op:].sum())])
 EC=ops/83 # displayed float: exact algebra and mask-identity bounds are retained below
 post=[(i,c)for i,n in enumerate(L)for c in range(OPEN[i],n)];assert len(post)==876
 acc=0.
 for k,(i,c)in enumerate(post):
  for j,d in post[k+1:]:
   f=V.fork(i,j)if i!=j else 100000
   h=abs(c-d)if i==j or min(c,d)<f else c+d-2*f+2
   acc+=rho**h
 Eu=1/83+82/83*2*acc/(876*875);EE=ops*Eu
 formula=dict(E_u=Eu,chance=1/83,relative_u_bias=83*Eu-1,EC=EC.tolist(),E_Eu=EE.tolist(),bias_by_cell=(EE-EC).tolist(),EC_exact_mask_identity_bounds=bounds,raw_EC=ECraw.tolist(),mask_reconstruction_op_difference=mask_discrepancy,exact_M_limitation='Four allowed Eye receipts expose only cell totals, not identities of all direct masked node pairs. SITES maximal implied windows have a different union. Exact EC is sum over retained pair probabilities; tight identity-free bounds above agree to display precision. No unlisted Eye map receipt is opened.',Op=ops.tolist(),rho=rho,formula='P(equal at graph distance h)=1/83+(82/83)(-1/82)^h. Different branches h=t+u-2f+2; same lineage h=abs(t-u). E[u]=mean over ordered distinct post-opening position pairs. E[E_u(cell)]=Op(cell)*E[u]. Fixed published mask, no double conditioned Markov tree.')
 rng=np.random.default_rng(764010100);iid=[]
 for k in range(256):
  sq=[[-1]*n for n in L]
  for c,gs in V.GROUPS.items():
   for g in gs:
    prev=sq[g[0]][c-1]if c else -1;x=int(rng.integers(82 if c else 83));x+=int(c>0 and x>=prev)
    for i in g:sq[i][c]=x
  z=V.surface(sq,H);m=surfmetrics(z);iid.append(dict(C=z['raw']['C'],Eu=(ops*m['u']).tolist(),u=m['u']))
 a=np.array([z['C']for z in iid]);b=np.array([z['Eu']for z in iid]);save('IID_EXPECTATION.json',dict(status='DESCRIPTIVE',formula=formula,simulation=dict(n=256,C_scope='raw unmasked cells; fixed Eye opportunity counts used for Eu only',mean_C=a.mean(0).tolist(),C_mean_SE=(a.std(0,ddof=1)/16).tolist(),mean_Eu=b.mean(0).tolist(),Eu_mean_SE=(b.std(0,ddof=1)/16).tolist(),mean_u=statistics.mean(z['u']for z in iid)),remaining_bias='Diagonal self-count is removed exactly, but serial no-double dependence depresses E[u]; tree covariance and heterogeneous cipher/source populations remain. Cell opportunities and same-block denominator create correlated ratios. u is no universal chance correction.',iid_tree_objects_are_not_cipher_draws=True))
 checkpoint('stage1',t,status='DONE',label=label,rows=len(rows),Eye_Lc=em['Lc'])
if __name__=='__main__':main()
