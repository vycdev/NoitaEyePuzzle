print('RESUME_CONTROLS763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from stages763 import *
clock('logic1_recontrol_resume');native();eye=rank(sites=B.SITES);sl=slow_rank(sites=B.SITES);assert all(eye[k]==v for k,v in sl.items());assert eye['rank_bins']==[4,11,13,24,17]and eye['Xc']==11 and eye['Zc']==7
prefix=rank_edges(B.events(sites=B.SITES));assert prefix==[4,9,11,22,17]
save('EYE_RECOUNT.json',dict(**eye,rank_E8_exact=[15,52],rank_total=sum(eye['rank_bins']),prefix_collapsed_report_only=dict(bins=prefix,total=sum(prefix),E8=13/46),definition='Literal body-position graph from task, all raw post-fork equal-label pair edges. Opening siblings are separate vertices; projected block graph gets every alias.',source='committed SITES only; raw Eye not read'))
ee=[dict(c=3,lag=1,bin=0,i=i,j=j)for i in (0,1,2)for j in (3,4,5,6,7,8)];assert sum(rank_edges(ee))==8;bb=[dict(e,i=BLOCK[e['i']],j=BLOCK[e['j']])for e in ee];assert sum(rank_edges(bb))==3
checks=[]
for t in range(128):
 seq=iid(763010000+t);a=rank(seq);b=slow_rank(seq);assert all(a[k]==v for k,v in b.items());ev=[dict(e,i=i,j=j)for e in B.events(seq)for i,j in e['aliases']];assert rank_edges(ev)==rank_edges(ev,tie_order=1);checks.append(digest(a))
save('RANK_CONTROLS.json',dict(status='PASS',logic_repair=1,three_way=dict(node_events=3,rank_events=2),opening_alias_fixture=dict(raw_edges=18,position_rank=8,block_rank=3),random_slow_recounts=128,tie_order_checks=128,hash=digest(checks),proof='For each clock and bin, accepted edges equal graphic-rank(E through bin)-graphic-rank(E before bin). Connected components determine rank, hence tie order cannot affect bins. Vertices are separate body positions, even before opening siblings separate. All raw cross edges project onto the four block vertices.'))
cc=[[],[]]
for group in (0,1):
 for t in range(512):
  seq=iid(763030000+group*10000+t);v=rank(seq);cc[group].append([v['Xc'],v['Zc'],len(short(seq))])
arr=[np.array(v,float)for v in cc];z=(arr[0].mean(0)-arr[1].mean(0))/np.sqrt(arr[0].var(0,ddof=1)/512+arr[1].var(0,ddof=1)/512);assert np.all(abs(z)<5)
save('IID_CONTROL.json',dict(status='PASS',logic_repair=1,n_each=512,fields=['Xc','Zc','T_short'],observed_mean=arr[0].mean(0).tolist(),independent_expected_mean=arr[1].mean(0).tolist(),z=z.tolist(),stated_z_limit=5,conditioning='uniform83 on tree;distinct fork siblings,no doubles;independent Monte Carlo expected values,not analytic expectations'))
r=load(P/'REPAIRS.json');r['bookkeeping'].append(dict(event='within logic1 repair, a control incorrectly asserted owner63 after switching to literal position nodes; the two counters agreed on69. Expected fixture corrected to literal graph, with owner63 retained as prefix-collapsed descriptive. No additional algorithm change, no new cohort yet.',receipt='generated/diagnose.log'));save('REPAIRS.json',r)
controls_and_power();clock('logic1_recontrol_complete')
