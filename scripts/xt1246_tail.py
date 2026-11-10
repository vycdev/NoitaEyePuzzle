"""Development anatomy and one exact two-output lookahead decoder change."""
from xt1246_campaign import *
def anatomy():
 clock('stage5_anatomy');pilot=load(R/'PILOT1246.json');rows=[]
 for row in pilot['rows']:
  rows.append({k:row.get(k)for k in ('label','law','status','max_cells','partial_positions','partial_assigned','partial_correct','partial_first_wrong','selected_seconds','correct')})
 s3=partition('S3');firsts={};diff=[]
 for name in ('D','U'):
  d=partition(name)
  for row in d.groups():
   old=collections.defaultdict(list)
   for b,t in row:old[s3.find((b,t))].append((b,t))
   if len(old)>1:
    points=[min(v,key=lambda c:(c[1],c[0]))for v in old.values()];times=sorted(t for b,t in points);diff.append(dict(law=name,class_representative=row[0],distinct_S3_classes=len(old),first_occurrences=points,earliest_activation_clock=times[1]))
  firsts[name]=dict(earliest=min(x['earliest_activation_clock']for x in diff if x['law']==name),before20=sum(x['earliest_activation_clock']<20 for x in diff if x['law']==name),before49=sum(x['earliest_activation_clock']<49 for x in diff if x['law']==name))
 dump('ANATOMY1246',dict(utc=utc(),pilot=rows,extra_tie_first_possible_effect=firsts,extra_class_constraints=diff,interpretation='Second distinct original source-class occurrence is the earliest synchronous clock at which its new equality can couple chronological paths; asynchronous schedules can reach it sooner/later in total depth. Copied-word transport requires both entry states. This is a structural lower bound, not runtime activation telemetry.',one_change='Add exact two-output candidate support at every chronological frontier, to constrain wrong near-prefix choices before late copied-word transports activate. No objective/source/budget change.'))
def build():
 clock('stage5_build');assert (R/'ANATOMY1246.json').exists();s=(ROOT/'scripts/xt1246_chrono.cpp').read_text();old=' return r;\n}\nbool advance(State&s,int b,int z)'
 new=''' // Task1246 one change: exact next-output support for each candidate.
 // The second letter remains existential. Equal source classes reuse z;
 // naming injectivity must hold for the two observed glyphs.
 if(s.pos[b]+1<len[b]){
  int k2=cl[b][s.pos[b]+1],g2=ct[b][s.pos[b]+1];Bits keep=0,d=r;
  while(d){int z=first(d);d&=d-1;int x=s.p[b][site[z]];
   for(int w=0;w<Z;w++){
    if((s.val[k2]<Z&&w!=s.val[k2])||(k2==k&&w!=z))continue;
    int y=s.p[b][act[z][site[w]]];
    if((s.dom[g2]&(Bits(1)<<y))&&((g==g2)==(x==y))){keep|=Bits(1)<<z;break;}
   }
  }r=keep;
 }
 return r;
}
bool advance(State&s,int b,int z)'''
 assert s.count(old)==1;s=s.replace(old,new);q=ROOT/'scripts/xt1246_lookahead.cpp';q.write_text(s);subprocess.run(['clang++','-O3','-std=c++17',str(q),'-o',str(G/'lookahead')],check=True,env=os.environ.copy())
 checks=[]
 for i in range(28):
  a=load(G/'evaluator'/f'known_D_{i}.json');label=f'lookahead_control_{i}';ip=G/'inputs'/(label+'.txt');export(ip,a,'D',0,'chrono',20,key=a['key'],firstsat=True);e=dict(label=label,engine='chrono',binary='lookahead',law='D',input=str(ip.relative_to(ROOT)),cap=20);o=batch([e])[0];r=parse(ROOT/o['output']['path'],'chrono','D');grid,nc=schema('D');assert r['status']=='SAT'and[[r['class_values'][c]for c in row]for row in grid]==a['plain'];checks.append(dict(case=i,exact=True,output=o['output']))
 for i in range(4):
  a=load(G/'evaluator'/f'known_D_{i}.json');a['ct'][0][0]=next(c for c in range(83)if c not in {a['key'][s]for s in model()['sites']});label=f'lookahead_fault_{i}';ip=G/'inputs'/(label+'.txt');export(ip,a,'D',0,'chrono',20,key=a['key'],firstsat=True);e=dict(label=label,engine='chrono',binary='lookahead',law='D',input=str(ip.relative_to(ROOT)),cap=20);o=batch([e])[0];assert o['status']=='UNSAT';checks.append(dict(fault=i,rejected=True,output=o['output']))
 dump('LOOKAHEAD_CONTROLS1246',dict(utc=utc(),source=pin(q),binary=pin(G/'lookahead'),checks=checks,known28=28,fault4=4,change='One existential next-letter test in letters(); lossless pruning only. Every surviving full key/text still independently replayed.'))
def freeze():
 clock('stage5_freeze');dump('TAIL_FREEZE1246',dict(utc=utc(),one_change='Exacttwooutputletter-supportlookaheadversusunchangedchrono; sametiesD, bilingualobjective, rendering, sourceprior,600scap, matchednulls andowner/strictgrading.',anatomy=pin(R/'ANATOMY1246.json'),controls=pin(R/'LOOKAHEAD_CONTROLS1246.json'),seeds_base=1246006000000,rungs=['OT12','R'],plants=4,nulls=2,arms=['baseline','lookahead'],source='Uintersectiondevelopmentprior; pairedtrueDties; non-Eye genericsourcevalidity only. UonEyeexcluded.',deadline=(START+datetime.timedelta(hours=3,minutes=35)).isoformat(),seal='Seal/pushentire12callrungbeforeanswers; no later rungthresholdtuning. No actualkeyfitwithoutfreshmatchedroutegate.',order='OT12thenR; fourplantpairsENENFIFIthen2nullpairs; onlylaunchfull600s+20sfittingdeadline.'))
 checkpoint('EXTRATIES1246 stage5 freeze one exact two-output lookahead change')
def run():
 f=load(R/'TAIL_FREEZE1246.json');deadline=datetime.datetime.fromisoformat(f['deadline']);allrows=[]
 for rungname,rung in [('OT12',12),('R',0)]:
  truths=[plant('U',1246006000000+(100000 if rung==0 else 0)+i,lang,book_index=i%2)for i,lang in enumerate(('EN','EN','FI','FI'))]
  for j,i in enumerate((0,2)):
   t=dict(truths[i]);t['ct'],cert=shuffle(t['ct'],1246006900000+(100000 if rung==0 else 0)+j,'shuffle');t['null_certificate']=cert;truths.append(t)
  planned=[]
  for i,t in enumerate(truths):
   for arm in ('baseline','lookahead'):
    e=make(f'tail_{rungname}_{i}_{arm}',t['seed'],t['language'],'D','chrono',rung,truth=t,null=i>=4);e['arm']=arm;e['binary']='chrono'if arm=='baseline'else'lookahead';planned.append(e)
  rows=[];unrun=[]
  for start in range(0,len(planned),2):
   if datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(seconds=620)>deadline:unrun=[{k:e[k]for k in ('label','arm','null','rung')}for e in planned[start:]];break
   rows+=batch(planned[start:start+2]);dump('TAIL_PROGRESS1246',dict(utc=utc(),rows=allrows+rows,answers_unopened=True))
  dump(f'TAIL_{rungname}_SEAL1246',dict(utc=utc(),rows=rows,unrun=unrun));checkpoint(f'EXTRATIES1246 seal stage5 {rungname} paired outputs before grading')
  gg=[]
  for e in rows:g=grade(e);g['arm']=e['arm'];gg.append(g)
  arms=[]
  for arm in ('baseline','lookahead'):
   pp=[g for g in gg if g['arm']==arm and not g['null']];nn=[g for g in gg if g['arm']==arm and g['null']];arms.append(dict(arm=arm,plants=len(pp),nulls=len(nn),owner=sum(g['owner']for g in pp),strict=sum(g['strict']for g in pp),exact=sum(g['exact']for g in pp),readable_nulls=sum(g['readable']for g in nn),powered=len(pp)==4 and sum(g['owner']for g in pp)>=3 and len(nn)==2 and not any(g['readable']for g in nn)))
  dump(f'TAIL_{rungname}_GRADES1246',dict(utc=utc(),rows=gg,arms=arms,unrun=unrun));checkpoint(f'EXTRATIES1246 grade sealed stage5 {rungname} paired outputs');allrows+=rows
  if any(a['powered']for a in arms):dump('TAIL_POWERED1246',dict(utc=utc(),rung=rungname,arms=arms));return
if __name__=='__main__':globals()[__import__('sys').argv[1]]()
