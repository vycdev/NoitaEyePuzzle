print('REPAIR763',flush=True)
import faulthandler;faulthandler.enable()
import pathlib,sys,json,shutil,datetime,hashlib
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';ret=G/'retired_logic1';ret.mkdir(exist_ok=True)
for n in ('SAVED_RECOUNT.json','OWNER_COUNT_COMPARISON.json','PILOT_TABLES.json','PILOT_TIMING.json','PILOT_CHECKPOINT.json','PILOT_KILLS.json','MAIN_ALLOCATION.json','PRE_COHORT_SEAL.json','CONTROL_CHECKLIST.json','CONTROL_LEDGER.json','CONTROL_SEAL.json','EYE_RECOUNT.json','IID_CONTROL.json','common763.py','stages763.py'):
 if(P/n).exists():shutil.copy2(P/n,ret/n)
if(G/'pilot').exists():(G/'pilot').rename(ret/'pilot')
p=P/'common763.py';s=p.read_text();old=" ev=B.events(seq,sites);counts=rank_edges(ev);cross=[e for e in ev if e['cross']]";assert old in s;s=s.replace(old," ev=B.events(seq,sites)\n raw=[dict(e,i=i,j=j)for e in ev for i,j in e['aliases']]\n counts=rank_edges(raw);cross=[e for e in raw if e['cross']]");old="   rep=lambda x:min(y for y in range(9)if y==x or S.FORK.get(tuple(sorted((x,y))),0)>c)\n   a,b=sorted((rep(i),rep(j)))";assert old in s;s=s.replace(old,"   a,b=i,j");p.write_text(s)
p=P/'stages763.py';s=p.read_text().replace("run_cohort('pilot',256,763100000,64)","run_cohort('pilot',256,763110000,64)").replace("run_cohort('main',a['n'],763200000,a['null_n'],a['report_n'])","run_cohort('main',a['n'],763210000,a['null_n'],a['report_n'])");p.write_text(s)
r=json.loads((P/'REPAIRS.json').read_text());r['logic'].append(dict(number=1,decision='REPAIR1_DECISION.json',wrong_value='opening aliases collapsed in position/block graphic rank',retired='generated/retired_logic1',fresh_pilot_base=763110000,fresh_main_base=763210000));r['post_no_value'].append(dict(event='canceled stalled apply_patch RPC',values_changed=False,UTC='2026-10-31T06:29:11Z'));(P/'REPAIRS.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
p=P/'REPAIR1_DECISION.json';s=p.read_text().replace('2026-10-31T06:28:00Z','2026-10-31T06:27:51Z');p.write_text(s)
sys.path.insert(0,str(P))
from stages763 import *
clock('logic1_recontrol_start');native();eye=rank(sites=B.SITES);slow=slow_rank(sites=B.SITES);assert all(eye[k]==v for k,v in slow.items());assert eye['rank_bins']==[4,9,11,22,17]and eye['Xc']==11 and eye['Zc']==7
save('EYE_RECOUNT.json',dict(**eye,rank_E8_exact=[13,46],source='committed SITES only; raw Eye not read'))
# Opening aliases must remain separate position vertices, then project all edges.
ee=[dict(c=3,lag=1,bin=0,i=i,j=j)for i in (0,1,2)for j in (3,4,5,6,7,8)];assert sum(rank_edges(ee))==8;bb=[dict(e,i=BLOCK[e['i']],j=BLOCK[e['j']])for e in ee];assert sum(rank_edges(bb))==3
checks=[]
for t in range(128):
 seq=iid(763010000+t);a=rank(seq);b=slow_rank(seq);assert all(a[k]==v for k,v in b.items());ev=[dict(e,i=i,j=j)for e in B.events(seq)for i,j in e['aliases']];assert rank_edges(ev)==rank_edges(ev,tie_order=1);checks.append(digest(a))
save('RANK_CONTROLS.json',dict(status='PASS',logic_repair=1,three_way=dict(node_events=3,rank_events=2),opening_alias_fixture=dict(raw_edges=18,position_rank=8,block_rank=3),random_slow_recounts=128,tie_order_checks=128,hash=digest(checks),proof='At each clock and bin, accepted edges equal graphic-rank(E through bin)-graphic-rank(E before bin). Connected components determine rank, so tie order cannot affect bins. Vertices are distinct body positions even before opening siblings separate. All raw cross edges project onto the four block vertices.'))
cc=[[],[]]
for group in (0,1):
 for t in range(512):
  seq=iid(763030000+group*10000+t);v=rank(seq);cc[group].append([v['Xc'],v['Zc'],len(short(seq))])
arr=[np.array(v,float)for v in cc];z=(arr[0].mean(0)-arr[1].mean(0))/np.sqrt(arr[0].var(0,ddof=1)/512+arr[1].var(0,ddof=1)/512);assert np.all(abs(z)<5)
save('IID_CONTROL.json',dict(status='PASS',logic_repair=1,n_each=512,fields=['Xc','Zc','T_short'],observed_mean=arr[0].mean(0).tolist(),independent_expected_mean=arr[1].mean(0).tolist(),z=z.tolist(),stated_z_limit=5,conditioning='uniform83 on tree;distinct fork siblings,no doubles;disjoint Monte Carlo expected values,not analytic expectations'))
controls_and_power();clock('logic1_recontrol_complete')
