from common875 import *
from law875 import generate
from source_census875 import source
from protocol875 import RW,RD,VARIANTS
from pipeline875 import Bridge,key,packet,null_packet,recount_packet
from stage1_875 import stream
import decision875 as DEC
import sites875 as Sites
def run(stage):
 clock(stage+'_before');start=time.monotonic();folder=G/stage;folder.mkdir();bridge=Bridge(stage);rows=[];proposals=collections.Counter();rejections=collections.Counter();checked=0;timings=collections.Counter()
 choices=read(D/'REVISION_SELECTION.json');specs={l:next(s for s in RW+RD if s['id']==x) for l,x in choices.items()}
 if stage!='pilot':assert read(D/'POWER.json')['pass'],'UNPOWERED; no main permitted'
 assert read(D/'CONTROLS.json')['status']=='PASS'
 n=128 if stage=='pilot' else 1024
 try:
  with (folder/'packets.jsonl').open('w') as pf,(folder/'rows.jsonl').open('w') as rf:
   for index in range(n):
    assert time.monotonic()-start<(1800 if stage=='pilot' else 2700),stage+' stage time limit'
    trial={'pilot':875400000,'anatomy':875500000,'laws':875500000}[stage]+index
    ss={}
    if stage in ['pilot','anatomy']:
     for v in VARIANTS:
      if stage=='anatomy' and index>=512 and v!='REAL':continue
      t0=time.monotonic();ss[v]=Sites.generate(v,trial,index);timings['source_'+v]+=time.monotonic()-t0;proposals[v]+=ss[v]['attempts'];rejections[v]+=ss[v]['attempts']-1
    if stage in ['pilot','laws']:
     for l,spec in specs.items():
      t0=time.monotonic();s,attempt=source(spec,trial*1000,index);timings['source_'+l]+=time.monotonic()-t0;s.update(law=l,setting=spec['id']);ss[l]=s;proposals[l]+=attempt;rejections[l]+=attempt-1
    for machine in ['I_ARC','K0P']:
     A=next(iter(ss.values()))['A'];t0=time.monotonic();k=key(bridge,trial,A,machine);timings['keys']+=time.monotonic()-t0
     for law,s in ss.items():
      if stage=='anatomy' and machine=='K0P' and 'K0P '+law in read(D/'POWER.json')['drop_cells']:continue
      t0=time.monotonic()
      p=packet(s,k,law,machine,trial,index,stage)
      if law in VARIANTS:p['row']['anatomy']=s['anatomy']
      faults=DEC.audit(p,dict(s,law=law));assert not faults,faults
      if index<16 or p['row']['CMm5']:recount_packet(p);checked+=1
      pf.write(canon(p)+'\n');rf.write(canon(p['row'])+'\n');rows.append(p['row'])
      timings['packet_'+law+'__'+machine]+=time.monotonic()-t0
      if stage=='pilot' and law in ['RW','RD']:
       t0=time.monotonic()
       nn=null_packet(p,trial);assert not DEC.audit(nn)
       if index<16 or nn['row']['CMm5']:recount_packet(nn);checked+=1
       pf.write(canon(nn)+'\n');rf.write(canon(nn['row'])+'\n');rows.append(nn['row'])
       timings['null_'+law+'__'+machine]+=time.monotonic()-t0
    if (index+1)%32==0:pf.flush();rf.flush();clock(stage+'_progress',index=index+1,seconds=time.monotonic()-start)
  if stage=='laws':
   winners={l:max(['I_ARC','K0P'],key=lambda m:(sum(r['CMm5'] for r in rows if r['cell']==l+'__'+m),sum(r['LATE5'] for r in rows if r['cell']==l+'__'+m),m)) for l in ['RW','RD']}
   write(D/'NULL_SELECTION.json',dict(winners=winners,rule='CMm5, then LATE5, then lexical machine; before null outcomes'))
   with (folder/'null_packets.jsonl').open('w') as pf,(folder/'rows.jsonl').open('a') as rf:
    for p in stream(folder/'packets.jsonl'):
     assert time.monotonic()-start<2700
     r=p['row']
     if r['machine']!=winners[r['law']] or r['index']>=512:continue
     nn=null_packet(p,r['trial']);assert not DEC.audit(nn)
     if r['index']<16 or nn['row']['CMm5']:recount_packet(nn);checked+=1
     pf.write(canon(nn)+'\n');rf.write(canon(nn['row'])+'\n');rows.append(nn['row'])
  wanted={}
  for m in ['I_ARC','K0P']:
   if stage in ['pilot','anatomy']:
    for v in VARIANTS:
     if stage=='anatomy' and m=='K0P' and 'K0P '+v in read(D/'POWER.json')['drop_cells']:continue
     wanted[v+'__'+m]=128 if stage=='pilot' else 1024 if v=='REAL' else 512
   if stage in ['pilot','laws']:
    for l in ['RW','RD']:
     wanted[l+'__'+m]=n
     if stage=='pilot':wanted[l+'__'+m+'_NULL']=128
  if stage=='laws':wanted.update({l+'__'+m+'_NULL':512 for l,m in winners.items()})
  assert dict(collections.Counter(r['cell'] for r in rows))==wanted,'cohort inventory mismatch'
  assert len({(r['cell'],r['index']) for r in rows})==len(rows),'duplicate trial'
  assert all(r['language']==('en' if r['index']%2==0 else 'fi') for r in rows),'language rotation mismatch'
  allrows=rows+(list(stream(G/'anatomy/rows.jsonl')) if stage=='laws' else [])
  z=DEC.reduce(allrows,dict(complete=True,powered=stage!='pilot',faults=[]));write(D/(stage.upper()+'.json'),z);(D/(stage.upper()+'.md')).write_text(DEC.render(z))
  write(D/(stage.upper()+'_RUN.json'),dict(seconds=time.monotonic()-start,rows=len(rows),timings=dict(timings),proposals=dict(proposals),rejections=dict(rejections),independent_recounts=checked,prices={l:-math.log2((proposals[l]-rejections[l])/proposals[l]) for l in proposals}))
  checkpoint(stage+'_complete',seconds=time.monotonic()-start,rows=len(rows),label=z['label'],anatomy=z['anatomy']['label'])
 finally:bridge.close()
if __name__=='__main__':run(sys.argv[1])
