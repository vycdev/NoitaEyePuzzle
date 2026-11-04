"""Frozen power pilot before the tolerance ladder; no Eye access."""
from tol1001_common import *
from tol1001_source import *
from tol1001_search import call
from tol1001_nulls import null904

def main():
 clock('stage2_pilot_before');src=read(R/'SOURCES1001.json');real,_=menus(27);jobs=[];answers=[];certs=[]
 for i,book in enumerate([b for b in src['books']if b['A']==27][:2]):
  rng=random.Random(1001100000+i);idx=rng.randrange(len(real));known=crib(real[idx],27,188);ans,ct=make('M61_A4',27,book['book'],known,1001110000+i)
  supplied,edits=corrupt(known,27,2,1001120000+i);ans.update(entry_index=idx,edits=edits);ap=G/'answers'/f'pilot_{i}.json';write(ap,ans);answers.append(dict(path=str(ap.relative_to(ROOT)),sha256=sha(ap)))
  write(G/'inputs'/f'pilot_{i}.json',dict(ciphertext=ct,crib=supplied))
  wrong=rng.choice([j for j in range(len(real))if j!=idx]);nul,cert=null904(ct,1001130000+i,PAIRS);assert nul is not None,cert;certs.append(cert)
  jobs += [dict(name=f'PILOT_p{i}',ct=ct,crib=supplied,kind='plant',plant=i),dict(name=f'PILOT_w{i}',ct=ct,crib=crib(real[wrong],27,188),kind='wrong',plant=i),dict(name=f'PILOT_n{i}',ct=nul,crib=supplied,kind='null',plant=i)]
 write(R/'PILOT_INPUT_SEAL1001.json',dict(answers=answers,packets=[dict(name=j['name'],sha256=digest([j['ct'],j['crib']]))for j in jobs]));write(R/'PILOT_NULL_CERTIFICATES1001.json',certs)
 results=[]
 for j in jobs:
  s,hs=call(j['name'],'M61_A4',27,j['ct'],j['crib'],e=2,orth=True,cap=60);results.append(dict(kind=j['kind'],plant=j['plant'],**s))
 write(R/'PILOT_OUTPUT_SEAL1001.json',dict(outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in results],sealed_before_grading=True))
 grades=[]
 for i in range(2):
  ans=read(G/'answers'/f'pilot_{i}.json');p=next(s for s in results if s['kind']=='plant'and s['plant']==i);hs=[json.loads(x)for x in(G/'outputs'/(p['name']+'.jsonl')).read_text().splitlines()][:-1];hs.sort(key=lambda h:(h['w'],h['q']))
  n=next(s for s in results if s['kind']=='null'and s['plant']==i)
  grades.append(dict(plant=i,exact=bool(hs)and hs[0]['text']==ans['text'],selected_correct=sum(a==b for x,y in zip(hs[0]['text'],ans['text'])for a,b in zip(x,y))if hs else 0,parent_keyword=ans['w'],plant_capped_keyword=p.get('last_keyword'),null_capped_keyword=n.get('last_keyword'),null_stalled_in_parent_keyword=not n['exhaustive']and n.get('last_keyword')==ans['w']))
 neg=[s for s in results if s['kind']!='plant'];wrong=[s['wall_seconds']for s in neg if s['kind']=='wrong'];passed=all(g['exact']for g in grades)and all(s['status']=='EMPTY'for s in neg)and sum(wrong)/2<2
 write(R/'PILOT1001.json',dict(label='TOL_POWERED'if passed else'TOL_POWERLESS',passed=passed,calls=results,grades=grades,ladder_authorized=passed,rule='both exact; all four negatives exhaustive empty; median of two wrong calls <2s'))
 clock('stage2_pilot_checkpoint',label='TOL_POWERED'if passed else'TOL_POWERLESS',calls=6)
if __name__=='__main__':main()
