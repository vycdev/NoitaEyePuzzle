import pathlib,sys,json
from run586 import P,G,jobs,gen,rows,audit,save
out=pathlib.Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
for stage,base,n in [('pilot',586000000,8),('main',586100000,16)]:
 target=out/(stage+'.jsonl');gen(jobs(base,n),target);qs=rows(target);rs,chars=audit(qs)
 assert qs==rows(G/(stage+'.jsonl')) and rs==json.loads((G/(stage+'_scores.json')).read_text())
 save(out/(stage+'_score.json'),rs)
 print(stage,len(qs),chars,'identical')
