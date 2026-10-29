"""Post-seal expansion of previously sealed packet totals into four lag bins."""
import itertools,json,math,hashlib
from pathlib import Path
from full import groups
R=Path(__file__).resolve().parent;G=R/'generated';b=json.load(open(G/'fit.json'))['coefficients'];preds={r['id']:r for r in map(json.loads,open(G/'predictions.jsonl'))};rows=[]
for q in groups():
 pb=[0.]*4;ob=[0]*4;count=0
 for a,c in itertools.combinations(range(9),2):
  x,y=q['pt'][a],q['pt'][c];d=next((i for i in range(min(len(x),len(y))) if x[i]!=y[i]),None)
  if d is None or d==0 or d+1>=min(len(x),len(y)):continue
  for t in range(d+1,min(d+33,len(x),len(y))):
   l=t-d;k=0 if l<=4 else 1 if l<=8 else 2 if l<=16 else 3
   if x[t]!=y[t]:p=1/(1+math.exp(-b[0]))
   else:
    prior=[v for v in range(d,t) if x[v]!=y[v]];gap=t-prior[-1];z=b[2]-math.exp(b[3])*(len(prior)-1)+b[4]*math.log1p(gap)+b[5]*math.log(l);floor=1/(1+math.exp(-b[1]));p=floor+(1-floor)/(1+math.exp(-z))
   pb[k]+=p;ob[k]+=q['ct'][a][t]==q['ct'][c][t];count+=1
 s=sum(pb);n=sum(ob);r=preds[q['id']]['prediction'];assert abs(s-r['S2'])<1e-10 and abs(sum(pb[:2])-r['early_mass'])<1e-10
 rows.append({'id':q['id'],'split':q['split'],'cell':q['cell'],'observed':{'S2':n,'E8':sum(ob[:2])/n if n else None,'bins':ob,'opportunities':count},'predicted':{'S2':s,'E8':sum(pb[:2])/s if s else None,'bins':pb,'opportunities':count}})
p=G/'derived_bins.json';p.write_text(json.dumps(rows,sort_keys=True)+'\n');(R/'DERIVED_SEAL.json').write_text(json.dumps({'qualification':'post-freeze expansion of sealed totals; independent scalar recomputation; historical numerical exposure preceded this expansion','file':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'rows':len(rows)},indent=2)+'\n')
