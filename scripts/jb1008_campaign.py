"""Frozen synthetic error pilots. No Eye imports or reads."""
import sys;sys.dont_write_bytecode=True
from jb1008_search import *
from jb1008_source import make,PAIRS,validate_framing,TREE
from jb1008_nulls import null904

def menus(A):
 if A==27:
  p=LANE3/'results/marathon72_1002_20261104/generated/menu_A27.json';spec=next(x for x in read(ROOT/'results/marathon72_1002_20261104/MENU1002.json')['arms']if x['A']==27);assert sha(p)==spec['menu_sha256'];x=read(p);return x['real'],x['D1']+x['D2']
 idx=read(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json');out=[]
 for k in ['A30_real','A30_decoy']:
  p=ROOT/idx[k]['path'];assert sha(p)==idx[k]['sha256'];out.append([json.loads(x)for x in p.read_text().splitlines()])
 return out

def crib(entry,A,shape=188):return [[ABC[A].index(c)for c in s[:n]]for s,n in zip(entry['prefixes'],SHAPES[shape])]
def corrupt(known,A,e,seed):
 # Mix inherited opening mistakes and private branch mistakes. Each body path
 # has exactly e actual paid errors, without pooling budgets across bodies.
 rng=random.Random(seed);out=[r[:]for r in known];edits=[]
 private=all(len(r)>OPEN[b]for b,r in enumerate(known))
 shared=e if not private else (1 if e==2 or seed%2==0 else 0)
 groups=[[(b,t)for b in range(9)]for t in rng.sample(range(2),shared)]
 for b,row in enumerate(known):
  for t in rng.sample(range(OPEN[b],len(row)),e-shared):groups.append([(b,t)])
 for coords in groups:
  b,t=coords[0];old=known[b][t];assert all(known[c][u]==old for c,u in coords)
  new=rng.choice([a for a in range(A)if cost(old,a,A,True)])
  for c,u in coords:out[c][u]=new
  edits.append(dict(coordinates=coords,old=old,new=new,paid=1))
 assert all(sum(cost(x,y,A,True)for x,y in zip(a,b))==e for a,b in zip(known,out));return out,edits

def stats_of(s):
 rows=[json.loads(x)for x in(G/'outputs'/(s['name']+'.jsonl')).read_text().splitlines()];return [x for x in rows if x.get('keyword_stats')]
def seal(stage,results):write(R/(stage+'_OUTPUT_SEAL1008.json'),dict(sealed_before_answer_read=True,outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in results]))
def grade(stage,jobs,results):
 seal(stage,results);gg=[]
 for i in range(2):
  ans=read(G/'answers'/f'{stage}_{i}.json');s=next(x for x in results if x['kind']=='plant'and x['plant']==i);hs=[json.loads(x)for x in(G/'outputs'/(s['name']+'.jsonl')).read_text().splitlines()if '"q"'in x];hs.sort(key=lambda x:(x['w'],x['q']));actual=ans['text'];known=ans['true_crib'];expected=corrections(actual,next(j['crib']for j in jobs if j['kind']=='plant'and j['plant']==i),27,True)
  gg.append(dict(plant=i,exact=bool(hs)and hs[0]['text']==actual,corrections_exact=bool(hs)and hs[0]['corrections']==expected,keyword=ans['w'],keyword_reached=any(x['w']==ans['w']for x in stats_of(s)),capped_keyword=s['last_keyword'],keys=len(hs),correct=sum(x==y for a,b in zip(hs[0]['text'],actual)for x,y in zip(a,b))if hs else 0))
 neg=[x for x in results if x['kind']!='plant'];passed=all(x['exact']and x['corrections_exact']for x in gg)and all(s['status']=='EMPTY'for s in neg)
 words=sum(s['words']for s in results);root=sum(s['root_pruned']for s in results);checks=sum(s['bound_checks']for s in results);prunes=sum(s['bound_pruned']for s in results)
 item=dict(stage=stage,passed=passed,label='JOINT_OK'if passed else'JOINT_WALL_OR_SLOW',grades=gg,negative_empty=sum(s['status']=='EMPTY'for s in neg),negative_total=len(neg),negative_keys=sum(s['hits']for s in neg),words=words,root_pruned=root,root_pruning_rate=root/words if words else 0,bound_checks=checks,bound_pruned=prunes,bound_pruning_rate=prunes/checks if checks else 0,calls=results)
 write(R/(stage+'_RESULT1008.json'),item);return item

def pilot():
 clock('stage3_pilot_before');ctrl=read(R/'CONTROLS1008.json');assert ctrl['complete_sets']>=12 and ctrl['exact_replays']==20 and ctrl['faults_caught']==3
 src=read(R/'SOURCES1008.json');books=[b for b in src['books']if b['A']==27][:2];real,_=menus(27);rules=dict(A=27,shape=188,e_values=[1,2],cap=60,free_classes=True,plants=2,wrong=2,nulls=2,error_law='exactly e paid errors per body path; e1 plant0 has one random shared opening error and plant1 one random private error on each body; e2 both have one shared plus one private per body; substitutions outside zero-cost classes; same two fresh full-size plants',success='both selected fulltexts and paid/free corrections exact; all four negatives exhaustive EMPTY',selection='lexicographically smallest complete(keyword,naming) emitted at cap; no scoring',engine_sha256=sha(ROOT/'scripts/jb1008_engine.cpp'),binary_sha256=sha(G/'engine'),source_sha256=sha(R/'SOURCES1008.json'),gate_credit=False)
 write(R/'PILOT_RULES1008.json',rules);base=[];certs=[]
 for i,book in enumerate(books):
  rng=random.Random(1008100000+i);idx=rng.randrange(len(real));known=crib(real[idx],27);ans,ct=make('M61_A4',27,book['book'],known,1008110000+i);wrong=rng.choice([j for j in range(len(real))if j!=idx]);nul,cert=null904(ct,1008120000+i,PAIRS);assert nul is not None,cert;certs.append(cert);base.append(dict(plant=i,ans=ans,ct=ct,known=known,wrong=crib(real[wrong],27),null=nul,entry=idx,wrong_entry=wrong))
 write(R/'PILOT_NULL_CERTIFICATES1008.json',certs);allresults=[]
 for e in [1,2]:
  stage=f'PILOT_e{e}';jobs=[];seals=[]
  for x in base:
   i=x['plant'];supplied,edits=corrupt(x['known'],27,e,1008130000+i);ans=dict(x['ans'],true_crib=x['known'],edits=edits,entry=x['entry']);ap=G/'answers'/f'{stage}_{i}.json';write(ap,ans);seals.append(dict(path=str(ap.relative_to(ROOT)),sha256=sha(ap)))
   jobs += [dict(name=f'{stage}_p{i}',kind='plant',plant=i,ct=x['ct'],crib=supplied),dict(name=f'{stage}_w{i}',kind='wrong',plant=i,ct=x['ct'],crib=x['wrong']),dict(name=f'{stage}_n{i}',kind='null',plant=i,ct=x['null'],crib=supplied)]
  write(G/f'{stage}_jobs.json',jobs);write(R/(stage+'_INPUT_SEAL1008.json'),dict(answers=seals,jobs=[dict(name=j['name'],sha256=digest([j['ct'],j['crib']]))for j in jobs]));results=[]
  for j in jobs:
   s,h=call(j['name'],27,j['ct'],j['crib'],e=e,orth=True,cap=60);results.append(dict(kind=j['kind'],plant=j['plant'],**s))
  result=grade(stage,jobs,results);allresults.append(result);clock(f'stage3_e{e}_checkpoint',passed=result['passed'],exact=sum(g['exact']for g in result['grades']),negative_empty=result['negative_empty'],root_pruning_rate=result['root_pruning_rate'])
 cap=read(R/'CAP_PILOT1008.json');resolved=sum(x['kind']=='MASK'and x['old_hits']==0 and x['status']=='EMPTY'for x in cap['calls']);powerless=resolved==0 and not allresults[0]['passed']
 write(R/'PILOT1008.json',dict(label='JOINT_POWERLESS'if powerless else'JOINT_OK'if any(x['passed']for x in allresults)else'NO_JOINT_OK_RUNG',mask_negatives_resolved=resolved,joint_powerless=powerless,rungs=[{k:v for k,v in x.items()if k!='calls'}for x in allresults],passing_e=[e for e,x in zip([1,2],allresults)if x['passed']]))
 clock('stage3_pilot_checkpoint',passing_e=[e for e,x in zip([1,2],allresults)if x['passed']])
if __name__=='__main__':pilot()
