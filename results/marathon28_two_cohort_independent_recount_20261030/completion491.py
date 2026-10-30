"""Post-pilot completion of serialized instrument and semantic prose comparison."""
import copy, datetime, json, pathlib, re, sys
import recount491 as R
import route491 as T
from scipy.stats import beta
D=R.D;G=R.G

def producer_table(out):
 lines=['|Arm|E8|S2|Joint / n [binomial reference95]|Six hits|Verdict|','|---|---:|---:|---|---|---|']
 for a,x in sorted(out.items()):
  j=x['joint_count'];n=x['n'];lo=beta.ppf(.025,j,n-j+1) if j else 0;hi=beta.ppf(.975,j+1,n-j) if j<n else 1
  e='undefined' if x['E8'] is None else f"{x['E8']:.6f}"
  lines.append(f"|{a}|{e}|{x['S2']}|{j}/{n} [{lo:.6f}, {hi:.6f}]|{'/'.join(str(x['floor_hits'][k]) for k in T.FLOORS)}|{x.get('verdict','control')}|")
 return '\n'.join(lines)+'\n'

def compare_prose(out,text):
 # Semantic verification includes displayed rounding, joint interval and all columns.
 expected=producer_table(out); a=expected.splitlines();b=text.splitlines()
 if a!=b:return {'matches':False,'expected_sha256':__import__('hashlib').sha256(expected.encode()).hexdigest(),'observed_sha256':__import__('hashlib').sha256(text.encode()).hexdigest()}
 return {'matches':True}

def control():
 root=G/'completion_controls';root.mkdir(exist_ok=False)
 a=[0,1]+list(range(2,67));b=[0,80]+list(range(2,67));S=[a,b]+[[(t%30+7*i)%83 for t in range(67)] for i in range(7)]
 H=[]
 for i in range(2,9):
  for j in range(i+1,9):
   x,y=S[i],S[j]; arrows=sorted(dict(zip(x,y)).items());H.append(dict(i=i,j=j,start=0,end=67,other_start=0,other_end=67,offset=0,length=67,strength=67-len(arrows),distinct=len(arrows),literal_equalities=sum(u==v for u,v in zip(x,y)),arrows=arrows))
 q=[]
 for trial in range(32):
  for arm in R.ARMS:
   for null in (False,True):
    q.append(dict(trial=trial,id=arm+('_NULL' if null else ''),parent=arm,control=null,language='en' if trial%2==0 else 'fi',S=S,H=H if arm=='HASH8' and not null else []))
 projection=root/'projection.jsonl';T.write(projection,q)
 rows=T.rebuild(projection,root/'empty');out=T.aggregate(rows,32,True)
 assert out['HASH8']['Lmax_ge13']==32 and out['HASH8']['floor_hits']['passages']==32 and out['HASH8_NULL']['floor_hits']['passages']==0
 producer=[dict({k:v for k,v in r.items() if k!='graph'},**r['graph']) for r in rows];T.write(root/'producer.jsonl',producer)
 assert not T.compare_rows(rows,T.read(root/'producer.jsonl'))
 wrong=copy.deepcopy(producer);wrong[0]['S2']+=1;T.write(root/'wrong_rehashed.jsonl',wrong);bad_hash=R.digest(root/'wrong_rehashed.jsonl');assert T.compare_rows(rows,T.read(root/'wrong_rehashed.jsonl'))
 txt=producer_table(out);(root/'producer.md').write_text(txt);assert compare_prose(out,(root/'producer.md').read_text())['matches']
 (root/'wrong_rehashed.md').write_text(txt.replace('HASH8|','HASH9|',1));bad_prose_hash=R.digest(root/'wrong_rehashed.md');assert not compare_prose(out,(root/'wrong_rehashed.md').read_text())['matches']
 summaries={arm:dict(o) for arm,o in out.items()};assert not T.compare_summary(out,summaries)
 summaries['HASH8']['S2']+=1;R.dump(root/'wrong_summary.json',summaries);assert T.compare_summary(out,json.loads((root/'wrong_summary.json').read_text()))
 R.dump(D/'COMPLETION_CONTROLS.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),status='PASS_POST_PILOT',plant_groups=32,packets=len(q),plant_passage_floor=out['HASH8']['floor_hits']['passages'],loss_passage_floor=out['HASH8_NULL']['floor_hits']['passages'],delayed_runs_ge13=out['HASH8']['Lmax_ge13'],wrong_counts_hash=bad_hash,wrong_prose_hash=bad_prose_hash,files={str(p.relative_to(root)):R.digest(p) for p in root.rglob('*') if p.is_file()}))
if __name__=='__main__':control()
