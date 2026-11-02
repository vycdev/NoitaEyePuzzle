from common878 import *
import sites878 as Sites,ancestry878 as AS,decision878 as DEC
from census878_run import source
from controls878 import addjoint,audit,reach
from pipeline878 import Bridge,key,packet,null_packet,recount_packet

def selected_source():
 return {f:next(s for s in AS.SETTINGS if s['id']==x['setting'])for f,x in read(D/'SELECTION.json').items()}
def flags():
 tables=read(D/'CENSUS.json');return {f:tables[x['setting']]for f,x in read(D/'SELECTION.json').items()}

def run(stage):
 clock(stage+'_before');start=time.monotonic();
 if stage=='pilot':
  import importlib,controls878
  while not (D/'PLANS_READY.json').exists():
   assert time.monotonic()-start<600,'pre-pilot plan refresh deadline'
   time.sleep(5)
  importlib.reload(Sites);controls878.run()
 folder=G/stage;folder.mkdir(exist_ok=True);rows=[];proposals=collections.Counter();rejected=collections.Counter();checked=0;times=collections.Counter()
 assert read(D/'CONTROLS.json')['status']=='PASS'
 if stage!='pilot':assert read(D/'POWER.json')['pass'],'UNPOWERED'
 spec=selected_source();n=128 if stage=='pilot'else 1024;b=Bridge(stage)
 census_start=next(datetime.datetime.fromisoformat(json.loads(line)['utc'])for line in(D/'CLOCK.jsonl').read_text().splitlines()if json.loads(line)['stage']=='census_before') if stage=='pilot' else None
 try:
  with(folder/'rows.jsonl').open('w')as rf,(folder/'packets.jsonl').open('w')as pf:
   for index in range(n):
    assert time.monotonic()-start<({'pilot':2400,'anatomy':1800,'laws':2700}[stage]),stage+' time limit'
    if stage=='pilot':assert(datetime.datetime.now(datetime.timezone.utc)-census_start).total_seconds()<2400,'census plus pilot40minute limit'
    trial={'pilot':878400000,'anatomy':878500000,'laws':878600000}[stage]+index;ss={}
    if stage in ['pilot','anatomy']:
     for cell in Sites.CELLS:
      if stage=='anatomy'and index>=512 and cell!='REAL':continue
      t=time.monotonic();ss[cell]=Sites.generate(cell,trial,index);times['site_sources']+=time.monotonic()-t
    if stage in ['pilot','laws']:
     for law,sp in spec.items():
      t=time.monotonic();s,attempt=source(sp,trial*1000,index);ss[law]=s;proposals[law]+=attempt;rejected[law]+=attempt-1;times['AS_sources']+=time.monotonic()-t
    for m in ['I_ARC','K0P']:
     if stage=='anatomy'and m!='I_ARC':continue
     t=time.monotonic();k=key(b,trial,next(iter(ss.values()))['A'],m);times['keys']+=time.monotonic()-t
     for law,s in ss.items():
      if m=='K0P'and law in Sites.CELLS:continue
      t=time.monotonic();p=addjoint(packet(s,k,law,m,trial,index,stage))
      if law in Sites.CELLS:p['row']['anatomy']=s['anatomy']
      audit(p)
      if index<16 or p['row']['CMm5']:recount_packet(p);checked+=1
      pf.write(canon(p)+'\n');rf.write(canon(p['row'])+'\n');rows.append(p['row']);times['packet']+=time.monotonic()-t
      if stage=='pilot'and law in spec:
       nn=addjoint(null_packet(p,trial));audit(nn)
       if index<16 or nn['row']['CMm5']:recount_packet(nn);checked+=1
       pf.write(canon(nn)+'\n');rf.write(canon(nn['row'])+'\n');rows.append(nn['row'])
    if(index+1)%32==0:pf.flush();rf.flush();clock(stage+'_progress',index=index+1,seconds=time.monotonic()-start)
  if stage=='laws':
   winners={l:max(['I_ARC','K0P'],key=lambda m:(sum(r['CMm5']for r in rows if r['cell']==l+'__'+m),sum(r['LATE5']for r in rows if r['cell']==l+'__'+m),m))for l in spec}
   write(D/'NULL_SELECTION.json',dict(winners=winners,rule='CMm5, then LATE5, then lexical machine, before null draws'))
   with(folder/'null_packets.jsonl').open('w')as pf,(folder/'rows.jsonl').open('a')as rf:
    for p in DEC.stream(folder/'packets.jsonl'):
     r=p['row']
     if r['index']>=512 or r['machine']!=winners[r['law']]:continue
     assert time.monotonic()-start<2700,'laws45minute limit'
     nn=addjoint(null_packet(p,r['trial']));audit(nn)
     if r['index']<16 or nn['row']['CMm5']:recount_packet(nn);checked+=1
     pf.write(canon(nn)+'\n');rf.write(canon(nn['row'])+'\n');rows.append(nn['row'])
  want={}
  if stage in ['pilot','anatomy']:want.update({c+'__I_ARC':128 if stage=='pilot'else 1024 if c=='REAL'else 512 for c in Sites.CELLS})
  if stage in ['pilot','laws']:
   want.update({l+'__'+m:n for l in spec for m in ['I_ARC','K0P']})
   if stage=='pilot':want.update({l+'__'+m+'_NULL':n for l in spec for m in ['I_ARC','K0P']})
   else:want.update({l+'__'+m+'_NULL':512 for l,m in winners.items()})
  assert dict(collections.Counter(r['cell']for r in rows))==want
  allrows=rows+(list(DEC.stream(G/'anatomy/rows.jsonl'))if stage=='laws'else[])
  state=dict(complete=True,powered=stage!='pilot',reachable=True,faults=[])
  z=DEC.reduce(allrows,state,flags(),read(D/'PLANS.json')['cells']);write(D/(stage.upper()+'.json'),z);(D/(stage.upper()+'.md')).write_text(DEC.render(z))
  if stage=='anatomy':
   old=list(DEC.stream(ROOT/'results/source_returns_20261102/generated/anatomy/rows.jsonl'));old=[r for r in old if r['cell']=='REAL__I_ARC'];new=[r for r in rows if r['cell']=='REAL__I_ARC'];tests={f:DEC.fisher(new,old,f,'two-sided')for f in ['CMm5','LATE5']};write(D/'REAL_ANCHOR_CHECK.json',dict(p=tests,pass_=all(v>.002 for v in tests.values())));assert all(v>.002 for v in tests.values()),'REAL differs from875; investigate'
  write(D/(stage.upper()+'_RUN.json'),dict(seconds=time.monotonic()-start,rows=len(rows),recounts=checked,timings=dict(times),proposals=dict(proposals),rejected=dict(rejected),prices={l:-math.log2(1-rejected[l]/proposals[l])for l in proposals}))
  checkpoint(stage+'_complete',seconds=time.monotonic()-start,rows=len(rows),label=z['label'],anatomy=z['anatomy']['label'])
  return rows
 finally:b.close()
if __name__=='__main__':run(sys.argv[1])
