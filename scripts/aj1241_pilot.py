"""Frozen budget-scaling pilot; evaluator answers are read only after output seals."""
from aj1241_runtime import *
from aj1241_setup import normalize

def paragraph_trees(book):
 raw=(ROOT/book['body']['path']).read_text();pool={}
 for m in re.finditer(r'\n[ \t]*\n[ \t\n]*',raw):
  text=normalize(raw[m.end():m.end()+200])[:12]
  if len(text)==12:pool.setdefault(text,dict(book=book['book'],offset=m.end(),kind='paragraph'))
 by2=collections.defaultdict(list);by5=collections.defaultdict(list);by9=collections.defaultdict(list)
 for s in sorted(pool):by2[s[:2]].append(s);by5[s[:5]].append(s);by9[s[:9]].append(s)
 out=[]
 for p9,ce in sorted(by9.items()):
  for c,e in itertools.permutations(ce,2):
   if c[9]==e[9]:continue
   bb=[s for s in by5[p9[:5]]if s[5]!=c[5]]
   for b in bb:
    for d in bb:
     if d[5]in(c[5],b[5]):continue
     for a in by2[p9[:2]]:
      if a[2]==c[2]:continue
      texts=[a,a,a,b,c,d,e,e,e]
      if all(texts[x][:min(12,f)]==texts[y][:min(12,f)] and (f>=12 or texts[x][f]!=texts[y][f])for(x,y),f in geometry().items()):
       out.append(dict(letters=texts,provenance=[pool[t]for t in texts]))
       if len(out)>=256:return out,len(pool)
 return out,len(pool)

def freeze():
 clock('pilot_freeze');pushed('RESERVATIONS1241');pushed('CONTROLS1241');prepare_lm();trees=[]
 for b in read(R/'SOURCES1241.json')['books']:
  if b['role']!='development':continue
  pool,n=paragraph_trees(b);assert pool,('NO_NATURAL_TREE',b['book'],n);write(G/'books'/(hashlib.sha256(b['book'].encode()).hexdigest()[:12]+'.trees.json'),pool);trees.append(dict(book=b['book'],trees=len(pool),paragraphs=n))
 dump('PILOT_FREEZE1241',dict(utc=utc(),model='LATE_S3_KLEIN0_ENDING1',engine=pin(R/'BUILD1241.json'),controls=pin(R/'CONTROLS1241.json'),language=pin(R/'LANGUAGE1241.json'),source=pin(R/'SOURCES1241.json'),seeds=[1241001000000,1241001000001,1241001000100],languages=['EN','FI','EN'],pilot_book_index=0,tail_book_index=1,trees=trees,rungs=['R','OT12'],budgets=[300,1200,3600],workers=2,stage_cap_seconds=6600,ordering='300 OT12 plants then R plants then both nulls;1200 then3600 sameorder, skip only independently solved SAT plants (their grade remains sealed). Start only calls with full cap+20s fittingstage; time-limited calls remain explicitly unrun. Nulls never skipped for a SAT.',answer_rule='Seal each budget group before grade; all earlier outputs immutable. Eligibility frozen here before anyplants.',owner_rule='>=1007/1027 surface characters; legal full model source/naming and exact independent1027cell reencryption certify every remainingdifference. Strict globalxyzKlein count separate. Nulls A27v3 unchanged.',eligibility='R if at least1/2ownerqualified at B<=3600 and the other plant deepestdepth increases strictly over lower budgets (or both solve). Else OT12 only2/2ownerqualified atsameB>300 and fewer than2/2at300. Complete matchednull atselectedB requiredand0readable.',Eye_calls='Onlyinsidea submittedfrozenjob afteritsown4plant2nullgate>=3/4and0readablenulls. No Eye input openedbythispilot.',code=[pin(ROOT/'scripts'/p)for p in ['aj1241_pilot.py','aj1241_runtime.py','aj1241_model.py','aj1241_solver.cpp']]))
 checkpoint('stage1 freeze scaling settings and eligibility before plants')

def make_case(label,seed,lang,role='development',book_index=0,null=False):
 b=[b for b in read(R/'SOURCES1241.json')['books']if b['language']==lang and b['role']==role][book_index]
 pp,n=paragraph_trees(b);assert pp,('NO_NATURAL_TREE',b['book'],n)
 op=random.Random(str(seed)+':opening').choice(pp);a=plant(seed,lang,role,book_index=book_index,opening=op['letters']);a['opening_provenance']=op
 ct=encode(a['sigma'],a['latent']);cert=None
 if null:ct,cert=shuffle(ct,seed)
 ap=G/'evaluator'/(label+'.json');ip=G/'inputs'/(label+'.json');write(ap,a);write(ip,dict(ct=ct,language=lang,OT12=[row[:12]for row in a['latent']]))
 return dict(label=label,seed=seed,language=lang,kind='null'if null else'plant',answer=pin(ap),input=pin(ip),null_certificate=cert,book=b['book'])

def execute(cases,budgets,stage,seconds):
 start=dt.datetime.now(dt.timezone.utc);limit=min(start+dt.timedelta(seconds=seconds),END-dt.timedelta(minutes=25));allrows=[];completed={};prior={};unrun=[]
 for budget in budgets:
  for rung,indices in [('OT12',[0,1]),('R',[0,1]),('OT12',[2]),('R',[2])]:
   group=[cases[j]for j in indices if not completed.get((cases[j]['label'],rung))]
   if not group:continue
   if dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=budget+20)>limit:
    unrun.extend(dict(case=c['label'],rung=rung,budget=budget,status='UNRUN_TIME_LIMIT')for c in group);continue
   entries=[]
   for c in group:
    ip=read(ROOT/c['input']['path']);entries.append(dict(ct=ip['ct'],language=c['language'],prefix=ip['OT12']if rung=='OT12'else None,label=f'{stage}_{c["label"]}_{rung}_{budget}'))
   rr=batch(entries,budget);pack=[]
   for c,r in zip(group,rr):
    op=G/'outputs'/f'{stage}_{c["label"]}_{rung}_{budget}.json';write(op,r);item=dict(c,rung=rung,budget=budget,output=pin(op));allrows.append(item);pack.append(item)
   dump(stage+'_PROGRESS1241',dict(utc=utc(),outputs=allrows,unrun=unrun,limit=limit.isoformat()));print('SEALED_GROUP',rung,budget,[r['status']for r in rr],flush=True)
  dump(stage+f'_SEAL_{budget}_1241',dict(utc=utc(),outputs=allrows.copy(),unrun=unrun.copy(),answer_reveal_after_push=True));checkpoint(f'{stage} seal outputs through{budget}s before grading')
  rows=[grade(c)for c in allrows]
  for r in rows:
   if r['kind']=='plant'and r['owner_success']:completed[r['case'],r['rung']]=True
  dump(stage+'_GRADES1241',dict(utc=utc(),rows=rows,unrun=unrun));checkpoint(f'{stage} grade sealed scaling through{budget}s')
 return allrows,rows,unrun

def route(rows):
 # A successful lower-budget solve carries forward only for the paired pilot
 # eligibility comparison, never to the later independent job gate.
 def at(rung,b):
  out={}
  for r in rows:
   if r['rung']==rung and r['budget']<=b and r['kind']=='plant':out[r['case']]=r
  return list(out.values())
 for rung in ('R','OT12'):
  for b in (300,1200,3600):
   pp=at(rung,b);nn=[r for r in rows if r['rung']==rung and r['budget']==b and r['kind']=='null']
   if len(pp)!=2 or not nn or any(r['readable']for r in nn):continue
   good=sum(r['owner_success']for r in pp)
   if rung=='R':
    growth=all(r['owner_success']or any(q['rung']==rung and q['case']==r['case']and q['budget']<b and q['max_depth']<r['max_depth']for q in rows)for r in pp)
    if good>=1 and growth:return dict(route=rung,budget=b)
   elif b>300 and good==2 and sum(r['owner_success']for r in at(rung,300))<2:return dict(route=rung,budget=b)
 return dict(route=None,budget=None,reason='No rung meets frozen owner-success, budget-growth and matched-null eligibility.')

def main():
 pushed('PILOT_FREEZE1241');clock('stage1_pilot_start');readability_prepare();cases=[make_case('pilotEN',1241001000000,'EN'),make_case('pilotFI',1241001000001,'FI'),make_case('pilotNULL',1241001000100,'EN',null=True)];write(G/'pilot_cases.json',cases)
 outputs,rows,unrun=execute(cases,[300,1200,3600],'PILOT',6600);chosen=route(rows);dump('PILOT1241',dict(utc=utc(),rows=rows,unrun=unrun,chosen=chosen,elapsed=clock('stage1_complete')));checkpoint('stage1 scaling complete route eligibility checkpoint');print('CHOSEN',chosen,flush=True)
if __name__=='__main__':globals()[sys.argv[1]]()
