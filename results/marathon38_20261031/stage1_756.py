import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common756 import *
from split_attribution752 import decompose
from site752 import relocate,seed

def cluster_split(p):
 e=event_metrics(p['S']);true=acc=tc=ac=0
 for c in range(max(L)):
  gg=[[i for i in g if c<L[i]]for g in node_groups(c)];gg=[g for g in gg if g];u=UF(len(gg));hits=[]
  for a,b in itertools.combinations(range(len(gg)),2):
   i,j=gg[a][0],gg[b][0];lag=c-fork(i,j)
   if 1<=lag<=64 and p['S'][i][c]==p['S'][j][c]:u.join(a,b);hits.append((a,b,p['pt'][i][c]==p['pt'][j][c]))
  big={x for g in u.groups()if len(g)>=3 for x in g}
  for a,b,tie in hits:
   if tie:true+=1;tc+=a in big and b in big
   else:acc+=1;ac+=a in big and b in big
 return dict(cluster_share=e['cluster_share'],true_returns=true,accidental_returns=acc,true_cluster=tc,accidental_cluster=ac)

def main():
 assert load(P/'STAGE0_CHECKPOINT.json')['status']=='PASS';clock('stage1_before');t0=time.monotonic()
 save('STAGE1_FREEZE.json',dict(status='REPORT_ONLY',draws=0,events='Opening-tree classes at each absolute zero-based clock; c<fork merges. One unordered node pair, assigned c-fork to bin.',variance='Across blocks count variance / binomial(n_event_positions, pooled mean probability) variance; first32 aggregate also.',gap_rule='For each BIN SHIFT PERMUTED, both machines w4 require a component median >=70% of median J gap; all contrasts required for a WHY label. Feasibility=realized planted J minus wanted planted J; plaintext=wanted-J difference; detector=observed J minus realized planted J. Additive per block.',cluster='Share of lag1..64 event edges in same-clock components with >=3 opening-tree nodes; two-sided Mann Whitney p<.01 on64/64; true/accidental split printed first.',posthoc=['event unit','cluster statistic','WHY thresholds exposed in task']))
 eye_sites=load(O/'SITES.json')['surviving'];eye=event_metrics(sites=eye_sites);literal_rest=event_metrics(sites=eye_sites,exclude=True);rest=event_metrics(sites=eye_sites,exclude='clades')
 assert eye['bins']==[4,9,13,30,17]and eye['positions']==[50,62,148,514,1152],eye
 assert rest['bins']==[0,3,5,13,9]and rest['positions']==[26,38,100,418,960],rest
 cells=collections.defaultdict(list)
 for p in stream(Q/'generated/main/packets.jsonl'):
  if not p['control']:cells[p['id']].append(dict(trial=p['trial'],**event_metrics(p['S'])))
 out={}
 for arm,v in cells.items():
  arr=np.array([r['bins']for r in v]);n=np.array(v[0]['positions']);prob=arr.mean(axis=0)/n
  z=dict(n=len(v),bins=[dict(quantiles=qs(arr[:,k].tolist()),eye=eye['bins'][k],midrank=float((sum(arr[:,k]<eye['bins'][k])+.5*sum(arr[:,k]==eye['bins'][k]))/len(v)),variance_ratio=float(arr[:,k].var(ddof=1)/(n[k]*prob[k]*(1-prob[k]))))for k in range(5)],E8=qs([r['E8']for r in v if r['E8']is not None]),event_bin_condition=sum(r['bins'][0]<=6 and r['bins'][1]>=6 for r in v))
  x=arr[:,:4].sum(axis=1);pp=x.mean()/n[:4].sum();z['S2_event_variance_ratio']=float(x.var(ddof=1)/(n[:4].sum()*pp*(1-pp)));out[arm]=z
 save('EVENTS.json',dict(status='REPORT_ONLY',eye={k:v for k,v in eye.items()if not k.startswith('cluster')},eye_without_two_triples={k:v for k,v in rest.items()if not k.startswith('cluster')},eye_without_literal_two_pairs={k:v for k,v in literal_rest.items()if not k.startswith('cluster')},raw_eye_bins=[4,11,17,34,17],raw_rates83=[83*x/n for x,n in zip([4,11,17,34,17],[144,144,288,576,1152])],cells=out,eye_first_two_fisher_two_sided=float(fisher_exact([[4,46],[9,53]]).pvalue),limitations='The exact2x2 test treats event units as independent; shared tree and clocks may correlate them. Placement descriptive, historical packets w2.'))
 print('events complete',flush=True)
 jobs=load(Q/'generated/placement/jobs.json');plans={(q['trial'],q['cell_prefix']):q for q in jobs};rr=[]
 for p in stream(Q/'generated/placement/packets.jsonl'):
  prefix=p['id'].rsplit('__',1)[0]+'__';q=plans[p['trial'],prefix];fam=q['plan_record']['family'];w=q['w'];sites=p['sites'];wanted=sites
  if fam in ('BIN','SHIFT'):wanted=relocate(S.getplan(w,'SITES')['sites'],fam,seed('placement',p['trial'],w,fam))
  elif fam=='PERMUTED':
   plan=q.get('plan')or S.getplan(w,'PERMUTED');wanted=sites+[x['site']for x in plan.get('lost',[])]
  elif fam=='SITES':wanted=sites+[x['site']for x in S.getplan(w,'SITES').get('lost',[])]
  es=C.ES+[C.Geo.siteedge(h)for h in sites];wes=C.ES+[C.Geo.siteedge(h)for h in wanted];plain=shape(es);want=shape(wes);dc=decompose(es,edges(p['H']));assert dc['J']==shape(edges(p['H']))['J']
  rr.append(dict(trial=p['trial'],machine=p['machine'],family=fam,w=w,plain_J=plain['J'],wanted_J=want['J'],feas=plain['J']-want['J'],detector=dc['J']-plain['J'],largest=max(plain['sizes'],default=0),**dc))
 by={(r['trial'],r['machine'],r['w'],r['family']):r for r in rr};gaps={};contrib=[]
 for w in (2,4):
  for m in ('K0','R_6_3'):
   for fam in ('BIN','SHIFT','PERMUTED'):
    pairs=[(r,by[r['trial'],m,w,fam])for r in rr if r['machine']==m and r['w']==w and r['family']=='SITES'];ds={f:[a[f]-b[f]for a,b in pairs]for f in ('J','plain_J','wanted_J','feas','detector','represented_classes','split_J_surplus','merged_J_surplus','nontrue_J')}
    for i in range(len(pairs)):assert ds['J'][i]==ds['wanted_J'][i]+ds['feas'][i]+ds['detector'][i]
    md={f:statistics.median(v)for f,v in ds.items()};gaps[f'{m}/w{w}/{fam}']=dict(n=len(pairs),median=md,shares={k:md[k]/md['J']if md['J']else None for k in ('wanted_J','feas','detector')})
    if w==4:contrib.append([md[k]>=.7*md['J']for k in ('wanted_J','detector','feas')])
 labels=['WHY_PLAINTEXT','WHY_DETECTOR','WHY_FEASIBILITY'];label=next((labels[k]for k in range(3)if all(x[k]for x in contrib)),'WHY_MIXED');cor={}
 for w in (2,4):
  for m in ('K0','R_6_3'):
   for fam in ('SITES','BIN','SHIFT','PERMUTED'):
    v=[r for r in rr if (r['w'],r['machine'],r['family'])==(w,m,fam)];rho,p=spearmanr([r['J']for r in v],[r['largest']for r in v]);cor[f'{m}/w{w}/{fam}']=dict(rho=float(rho)if math.isfinite(rho)else None,p=float(p)if math.isfinite(p)else None,n=len(v))
 save('J_GAP.json',dict(status='REPORT_ONLY',label=label,contrasts=gaps,within_cell_spearman=cor,identity='Jtrue=represented+split_surplus-merge_surplus; J=Jtrue+nontrue; J=Jwanted+(Jplain-Jwanted)+(Jdetected-Jplain)',caveat='Additive per-block contributions have medians that need not add. Rejected wanted graph diagnostic only. SITES w4 S2 107..116 above45..95; w2 J gaps4.5..9.5 vsBIN/SHIFT, reversed vsPERMUTED.'))
 with (G/'gap_rows.jsonl').open('w')as f:
  for r in rr:f.write(json.dumps(r,separators=(',',':'))+'\n')
 print('gap complete',flush=True);cr=[]
 for group,path,accept in [('prose',ROOT/'results/repeat_map_delay_tension_20261030/generated/main/packets.jsonl',lambda p:p['id']=='K0'and not p['control']),('R0',O/'generated/main/packets.jsonl',lambda p:p['id']=='R0__K0'and not p['control'])]:
  n=0
  for p in stream(path):
   if not accept(p):continue
   cr.append(dict(group=group,trial=p['trial'],**cluster_split(p)));n+=1
   if n==64:break
  assert n==64
 pp=float(mannwhitneyu([r['cluster_share']for r in cr if r['group']=='prose'],[r['cluster_share']for r in cr if r['group']=='R0'],alternative='two-sided').pvalue)
 save('CLUSTERS.json',dict(status='REPORT_ONLY',label='CLUSTER_POWER_OK'if pp<.01 else'CLUSTER_WEAK',power_p=pp,rows=cr,eye_after_power=eye['cluster_share'],eye_cluster_returns=eye['cluster_returns'],eye_event_returns=eye['returns'],known_plaintext_split_before_eye=True))
 checkpoint('stage1',t0,status='PASS',draws=0,gap_label=label,cluster_label='CLUSTER_POWER_OK'if pp<.01 else'CLUSTER_WEAK')
if __name__=='__main__':main()
