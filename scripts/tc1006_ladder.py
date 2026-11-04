"""Fresh A4 tolerance ladder, with capped-truth 300-second report calls."""
import sys;sys.dont_write_bytecode=True
from tc1006_campaign import *
def main():
 clock('stage4_ladder_before');pp=read(R/'PILOT1006.json');assert pp['passing_e'];src=read(R/'SOURCES1006.json');cells=[]
 rule=dict(alphabets=[27,30],shapes=[188,151],e_values=pp['passing_e'],order='188 first for gate eligibility, then151; e ascending within alphabet',plants_per_cell=4,wrong_per_plant=1,nulls_per_cell=2,cap=60,report_cap=300,success='at least3/4 selected exact complete texts with exact corrections in60s; all wrong/null calls exhaust empty; 300s truth reports never supply60s credit',selection='lexicographic complete(keyword,naming) among emitted witnesses; no score',fresh_keys_and_windows=True,stage_deadline_seconds=7200,reserve_gate_eye_close_seconds=4800)
 write(R/'LADDER_RULES1006.json',rule)
 for shape in [188,151]:
  for A in [27,30]:
   books=[b for b in src['books']if b['A']==A][2:4];real,_=menus(A)
   for e in pp['passing_e']:
    tag=f'LAD_A{A}_L{shape}_e{e}';clock('stage4_cell_before',A=A,shape=shape,e=e)
    if elapsed()+600>7200:
     cells.append(dict(A=A,shape=shape,e=e,label='NOT_RUN_TIME_LIMIT',blocker='frozen ladder7200s cutoff reserves gate/Eye/close within200machine minutes'));continue
    jobs=[];answers=[];certs=[]
    for i in range(4):
     seed=1006200000+A*10000+shape*10+e*100+i;rng=random.Random(seed);idx=rng.randrange(len(real));known=crib(real[idx],A,shape);ans,ct=make('M61_A4',A,books[i%2]['book'],known,seed+1000);supplied,edits=corrupt(known,A,e,seed+2000);ans.update(edits=edits,true_crib=known);ap=G/'answers'/f'{tag}_{i}.json';write(ap,ans);answers.append(dict(path=str(ap.relative_to(ROOT)),sha256=sha(ap)));wrong=rng.choice([j for j in range(len(real))if j!=idx])
     jobs += [dict(name=f'{tag}_p{i}',kind='plant',plant=i,ct=ct,crib=supplied),dict(name=f'{tag}_w{i}',kind='wrong',plant=i,ct=ct,crib=crib(real[wrong],A,shape))]
     if i<2:
      nul,cert=null904(ct,seed+3000,PAIRS);assert nul is not None,cert;certs.append(cert);jobs.append(dict(name=f'{tag}_n{i}',kind='null',plant=i,ct=nul,crib=supplied))
    write(G/f'{tag}_jobs.json',jobs);write(R/(tag+'_INPUT_SEAL.json'),dict(answers=answers,jobs=[dict(name=j['name'],sha256=digest([j['ct'],j['crib']]))for j in jobs],null_certificates=certs));rows=[];reports=[]
    for j in jobs:
     s,h=call(j['name'],A,j['ct'],j['crib'],e=e,orth=True,cap=60);rows.append(dict(kind=j['kind'],plant=j['plant'],**s))
    # Seal the whole60s cell before reading any answer. Reports use identical
    # ciphertext/crib and fixed settings, with only the predeclared longer cap.
    seal(tag,rows)
    for j,s in zip(jobs,rows):
     if j['kind']=='plant'and not s['exhaustive']:
      if elapsed()+300+300<7200:
       z,h=call(j['name']+'_report300',A,j['ct'],j['crib'],e=e,orth=True,cap=300);reports.append(dict(plant=j['plant'],**z))
      else:reports.append(dict(plant=j['plant'],status='NOT_RUN_TIME_LIMIT',blocker='frozen7200s ladder stage cutoff'))
    seal(tag+'_REPORT',reports) if reports and all('output_sha256'in z for z in reports)else None
    grades=[]
    for i in range(4):
     ans=read(G/'answers'/f'{tag}_{i}.json');s=next(s for s in rows if s['kind']=='plant'and s['plant']==i);j=next(j for j in jobs if j['kind']=='plant'and j['plant']==i)
     hs=sorted([json.loads(x)for x in(G/'outputs'/(s['name']+'.jsonl')).read_text().splitlines()if '"q"'in x],key=lambda h:(h['w'],h['q']));ex=bool(hs)and hs[0]['text']==ans['text'];cc=bool(hs)and hs[0]['corrections']==corrections(ans['text'],j['crib'],A,True)
     rr=next((x for x in reports if x['plant']==i),None);rh=sorted([json.loads(x)for x in(G/'outputs'/(rr['name']+'.jsonl')).read_text().splitlines()if '"q"'in x],key=lambda h:(h['w'],h['q']))if rr and 'name'in rr else []
     grades.append(dict(plant=i,exact60=ex,corrections_exact60=cc,status60=s['status'],keys60=len(hs),exact300=bool(rh)and rh[0]['text']==ans['text'] if rr else None,status300=rr['status']if rr else None))
    neg=[s for s in rows if s['kind']!='plant'];passing=sum(g['exact60']and g['corrections_exact60']for g in grades)>=3 and all(s['status']=='EMPTY'for s in neg)
    cell=dict(A=A,shape=shape,e=e,label='TOL_OK'if passing else'TOL_WALL_OR_SLOW',passed=passing,grades=grades,negative_empty=sum(s['status']=='EMPTY'for s in neg),negative_total=len(neg),negative_keys=sum(s['hits']for s in neg),calls=rows,reports=reports);cells.append(cell);write(R/'LADDER1006.json',dict(cells=cells));clock('stage4_cell_checkpoint',A=A,shape=shape,e=e,passed=passing,exact60=sum(g['exact60']for g in grades))
 ls={str(A):{str(e):min([c['shape']for c in cells if c['A']==A and c['e']==e and c.get('passed')],default=None)for e in [1,2]}for A in [27,30]};write(R/'LADDER1006.json',dict(cells=cells,Lstar=ls,unrun_e='Pilot-failing e values are not tested or labeled a length wall.'))
 clock('stage4_ladder_checkpoint',Lstar=ls)
if __name__=='__main__':main()
