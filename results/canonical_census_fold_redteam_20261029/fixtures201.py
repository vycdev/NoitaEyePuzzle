import copy,json,math,subprocess,tempfile,sys
from pathlib import Path
from aggregate201 import aggregate,REF,STRUCT
from independent import rank,lag,marginals
from verifier201 import verify_row,verify_cohort
from export201 import export
R=Path(__file__).parent; G=R/'generated';G.mkdir(exist_ok=True)
assert lag([[1,2,3,4],[1,7,3]])[1][:3]==[1,0,0]
assert marginals([0,0,0,0],[1,1,1,1])==[None]*4
assert marginals([1,1,0,0],[1,1,1,1])[3]==math.inf
assert marginals([0,0,1,0],[1,1,1,1])[3] is None
r=rank([1,2,2,3,None,math.inf],2);assert r['lower_count']==3 and r['upper_count']==4 and r['missing']==1 and r['infinity']==1
base={k:v for k,v in REF.items() if not k.startswith('E8')};base.update(E8=.227,S2=66,C6=32.5091324,D66=0,doubles=0,hits={k:True for k in STRUCT})
rows=[]
for i in range(10):
 x=copy.deepcopy(base);x['marginals']=[0,0,0,0] if i%2==0 else [1,1,1,1];rows.append(x)
a=aggregate(rows,121);assert a['v5'] and a['counts']['current_onset']==10
bad=copy.deepcopy(rows)
for x in bad:x['marginals'][0]=1
assert not aggregate(bad,121)['v5']
changed=copy.deepcopy(rows);changed[0]['C6']=32.5091324-1e-8
assert aggregate(changed,121)['counts']['current_onset']==9
assert aggregate(changed,134)['counts']['old_onset']==10
edge=copy.deepcopy(rows);edge[0]['E8']=(.227+15/66)/2
assert aggregate(edge,134)['counts']['old_onset']==10 and aggregate(edge,121)['counts']['current_onset']==9
p={'H':[{'arrows':[[0,1],[2,3]]}]};got=copy.deepcopy(p['H']); score={'b':1.0,'hits':{'extras':True}}
assert not verify_row(p,got,score,score)
cor=copy.deepcopy(got);cor[0]['arrows'][0][1]=2;assert verify_row(p,cor,score,score)
cor=copy.deepcopy(score);cor['b']+=1;assert verify_row(p,got,cor,score)
cor=copy.deepcopy(a);cor['v5']=False;assert verify_cohort(a,cor)
for name,missing,discrepancy,status in [('ok',[],[],'PASS'),('missing',['input'],[],'INCOMPLETE'),('wrong',[],['bad arrow'],'DISCREPANCY')]:
 out=export(G/('rehearsal_'+name),{'comparison.json':{'rows':1,'verdict':status}},missing,discrepancy);assert out['status']==status
# Exercise real scanner with a long repeated nonidentity permutation.
packet={'id':'fixture','trial':1,'S':[[i%5 for i in range(30)],[10+(i%5) for i in range(30)]]}
proc=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(R/'detect201.cjs')],input=json.dumps(packet)+'\n',text=True,capture_output=True,check=True)
h=json.loads(proc.stdout)['H'];assert any(z['start']==0 and z['other_start']==0 and z['length']==30 for z in h)
print(json.dumps({'result':'PASS','cohort_positive_negative':True,'c6_boundary':True,'corrupt_arrow_score_verdict':True,'pipeline_branches':True,'actual_scanner':True}))
