from cg1027_common import *
from cg1027_sources import plant_text
from cg1027_nulls import null

def prepare():
 clock('stage2_prepare')
 assert read(R/'CONTROLS1027.json')['status']=='PASS'
 planned=[]
 for i in range(4):
  p=historical(H981/f'inputs/ladder2_{i}_plant.in');ans=read(H981/f'answers/ladder2_{i}.json');p.update(cap=300,limit=1,dom=[[v]for v in ans['w']]);assert list(map(len,p['cr']))==SHAPE
  name=f'dev{i}';write(G/f'{name}_packet.json',p);planned.append(dict(name=name,kind='development',plant=i))
 menu=read(H13/'generated/EYE_MENU_A27.json');entries=[e for e in menu['real']if e['eligible']]+menu['D1'];assert len(entries)==1534
 for i,book in enumerate(read(R/'RESERVATIONS1027.json')['books'][4:]):
  seed=1027200000+i;text,source=plant_text(book['book'],27,seed);rng=random.Random(seed+100);word=[rng.randrange(27)for _ in range(4)];q=list(range(83));rng.shuffle(q);ct=encrypt(text,word,q);assert sum(map(len,ct))==1027 and all(x!=y for b in ct for x,y in zip(b,b[1:]));assert set(sum(ct,[]))==set(range(83))
  cr=[b[:n]for b,n in zip(text,SHAPE)];ans=dict(text=text,w=word,q=q,source=source);write(G/f'answers/power{i}.json',ans)
  p=default(ct,cr);name=f'power{i}_positive';write(G/f'{name}_packet.json',p);planned.append(dict(name=name,kind='positive',plant=i))
  chosen=random.Random(1027210000+i).sample(range(len(entries)),4)
  for j,index in enumerate(chosen):
   wrong=[[ALPH.index(c)for c in s]for s in entries[index]['prefixes']];assert wrong!=cr and list(map(len,wrong))==SHAPE
   name=f'power{i}_wrong{j}';write(G/f'{name}_packet.json',default(ct,wrong));planned.append(dict(name=name,kind='wrong',plant=i,menu_index=index))
  for j in range(2):
   child,cert=null(ct,1027220000+10*i+j);write(G/f'power{i}_null{j}_certificate.json',cert);name=f'power{i}_null{j}';write(G/f'{name}_packet.json',default(child,cr));planned.append(dict(name=name,kind='null',plant=i,certificate=pin(G/f'power{i}_null{j}_certificate.json')))
 write(R/'PILOT_INPUT_SEAL1027.json',dict(calls=planned,inputs=[pin(G/(r['name']+'_packet.json'))for r in planned],before_solving_and_grading=True,answer_separation='Separate evaluator JSON; procedural single-executor separation, not OS/human blinding'))
 clock('stage2_inputs_sealed',calls=len(planned))

def run():
 seal=read(R/'PILOT_INPUT_SEAL1027.json');out=[]
 for row in seal['calls']:
  clock('stage2_before_call',name=row['name']);p=read(G/(row['name']+'_packet.json'));hs,s=solve(row['name'],p);out.append(dict(**row,summary=s))
  print(row['name'],s['status'],s['nodes'],s['seconds'],s.get('naming_keywords'),s.get('language_evaluations'),flush=True)
 write(R/'PILOT_OUTPUT_SEAL1027.json',dict(rows=out,before_answer_grading=True))
 grades=[]
 for row in out:
  name=row['name'];p=read(G/(name+'_packet.json'));hs=[json.loads(x)for x in (G/'outputs'/(name+'.jsonl')).read_text().splitlines()][:-1]
  good=False;correct=0
  if row['kind'] in ['development','positive']:
   ans=read(H981/f'answers/ladder2_{row["plant"]}.json')if row['kind']=='development'else read(G/f'answers/power{row["plant"]}.json');truth=ans['source']['plaintext']if row['kind']=='development'else ans['text']
   for h in hs:
    dec=decode(p['ct'],h['w'],h['q']);assert dec==h['text'];correct=max(correct,sum(a==b for x,y in zip(dec,truth)for a,b in zip(x,y)));good|=dec==truth
  else:
   assert not hs,'NEGATIVE_WITNESS_STOP'
  grades.append(dict(name=name,kind=row['kind'],plant=row['plant'],correct=correct,exact=good,summary=row['summary']))
 dev=sum(r['exact']for r in grades if r['kind']=='development');power=sum(r['exact']for r in grades if r['kind']=='positive');neg=[r for r in grades if r['kind']in ['wrong','null']];empty=all(r['summary']['exhaustive']and not r['summary']['hits']for r in neg);price=max(r['summary']['wall_seconds']for r in neg)*5*1534/60
 qualify=dev>=3 and power>=1 and empty
 # A long-job draft suffices for a calibrated price beyond40; no submission.
 write(R/'PILOT1027.json',dict(status='QUALIFIES'if qualify else'FAIL_POWER',development_recoveries=dev,baseline992=1,power_recoveries=power,negatives_empty=empty,eye_projected_machine_minutes_max_negative=price,long_job_required=price>=40,grades=grades,conditional_stop=not qualify))
 clock('stage2_complete',development=dev,power=power,qualifies=qualify,projected_menu_minutes=price)
if __name__=='__main__':
 if sys.argv[1]=='prepare':prepare()
 else:run()
