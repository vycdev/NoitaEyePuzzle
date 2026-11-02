from common871 import *
from law871 import generate,SETTINGS,bad24
from anchors_sb871 import generate as sb
from pipeline871 import *
from decision871 import *
from scipy.stats import fisher_exact
def spec_for(law):
 ident=read(D/'SELECTION.json')[law];return next(s for s in SETTINGS[law]if s['id']==ident)
def sources(index,stage):
 base={'rehearsal':871300000,'pilot':871400000,'main':871500000}[stage];out={};drops={}
 for law in ['C1','G3L']:
  attempt=0
  while True:
   trial=base+index*1000+attempt;attempt+=1;s=generate(spec_for(law),trial,index)
   if not s['rejected']:break
   clock(stage+'_source_budget',index=index,law=law,attempt=attempt)if attempt%100==0 else None
  out[law]=s;drops[law]=attempt-1
 return out,drops
def reduce_rows(rows,stage):
 n={'rehearsal':8,'pilot':128,'main':1024}[stage];normal=[l+'__'+m for l in ['C1','G3L','SB3L']for m in ['I_ARC','K0P']]
 assert all(sum(r['cell']==a for r in rows)==n for a in normal),'missing physical row'
 assert len({(r['cell'],r['index'])for r in rows})==len(rows)and all(r['stage']==stage for r in rows),'row identity/stage mismatch'
 if stage!='main':assert all(sum(r['cell']==a+'_NULL'for r in rows)==n for a in normal if not a.startswith('SB3L'))
 else:assert sum(r['cell'].endswith('_NULL')for r in rows)==1024
 z=reduce_packets([dict(row=r)for r in rows],read(D/'CENSUS.json'),read(D/'SELECTION.json'),dict(complete=True,powered=True))
 z['stage']=stage;z['splits']={lang:{cell:summarize([r for r in rows if r['cell']==cell and r['language']==lang])for cell in sorted({r['cell']for r in rows})}for lang in ['en','fi']}
 for cell,g in z['groups'].items():
  if cell.endswith('_NULL')or cell.startswith('SB3L'):continue
  anchor=z['groups']['SB3L__'+cell.split('__')[1]]
  z['machine'][cell]['anchor_p_two']={f:float(fisher_exact([[g['events'][f]['k'],g['n']-g['events'][f]['k']],[anchor['events'][f]['k'],anchor['n']-anchor['events'][f]['k']]]).pvalue)for f in ['CMm5','LATE5']}
 return z
def compact(z):
 from census_run871 import copy_compact
 return copy_compact(z)
def run(stage):
 start=time.monotonic();n={'rehearsal':8,'pilot':128,'main':1024}[stage];clock(stage+'_before',n=n);assert read(D/'CONTROLS.json')['status']=='PASS'
 if stage=='main':assert read(D/'POWER.json')['pass']
 if stage=='main':
  core=['common871.py','law871.py','sb871.py','anchors_sb871.py','pipeline871.py','metrics871.py','recount871.py','codec871.py','decoder871.py','keys_law871.cjs','bridge871.cjs','decision871.py','study871.py','detector871.cpp','independent871.cpp','source_native871.cpp']
  write(D/'MAIN_RULE_FREEZE.json',dict(utc=clock('main_rules_fixed')['utc'],protocol_sha256=sha(D/'PROTOCOL.json'),selection=read(D/'SELECTION.json'),power_sha256=sha(D/'POWER.json'),controls_sha256=sha(D/'CONTROLS.json'),code={f:sha(D/f)for f in core},sealing_commit=False,labels=read(D/'PROTOCOL.json')['labels']))
 folder=G/stage;folder.mkdir(exist_ok=False);bridge=Bridge(stage);rows=[];dropcounts=collections.Counter();sourceproposals=collections.Counter();checked=0
 try:
  with(folder/'packets.jsonl').open('x')as pf,(folder/'rows.jsonl').open('x')as rf,(folder/'sources.jsonl').open('x')as sf:
   for index in range(n):
    limit=3600 if stage=='main'else 1800;assert time.monotonic()-start<limit,stage+' time limit'
    ss,drops=sources(index,stage);dropcounts.update(drops);sourceproposals.update({a:d+1 for a,d in drops.items()})
    trial={'rehearsal':871300000,'pilot':871400000,'main':871500000}[stage]+index
    for law,s in ss.items():sf.write(canon(s)+'\n')
    for machine in ['I_ARC','K0P']:
     # Source generation precedes keys; each same-language key is paired across
     # the two map-free laws and that machine's exact historical anchor law.
     attempt=0
     while True:
      s=sb(trial+attempt*100000,index,machine);attempt+=1
      if not s['reject_no24']:break
     dropcounts['SB3L__'+machine]+=attempt-1;sourceproposals['SB3L__'+machine]+=attempt
     sf.write(canon(dict(**s,law='SB3L',machine=machine))+'\n');k=key(bridge,trial,s['A'],machine)
     for law,source in [('C1',ss['C1']),('G3L',ss['G3L']),('SB3L',s)]:
      p=packet(source,k,law,machine,trial,index,stage)
      if index<16 or p['row']['CMm5']:recount_packet(p);checked+=1
      pf.write(canon(p)+'\n');rf.write(canon(p['row'])+'\n');rows.append(p['row'])
      if stage!='main'and law!='SB3L':
       null=null_packet(p,trial);recount_packet(null)if index<16 or null['row']['CMm5']else None
       pf.write(canon(null)+'\n');rf.write(canon(null['row'])+'\n');rows.append(null['row'])
    if(index+1)%16==0:pf.flush();rf.flush();sf.flush();clock(stage+'_progress',done=index+1,n=n,elapsed_s=time.monotonic()-start)
  if stage=='main':
   winners={law:max(['I_ARC','K0P'],key=lambda m:(sum(r['CMm5']for r in rows if r['cell']==law+'__'+m),sum(r['LATE5']for r in rows if r['cell']==law+'__'+m),m))for law in ['C1','G3L']}
   write(D/'NULL_SELECTION.json',dict(winners=winners,rule='main CMm5 count, tie LATE5, tie lexical machine; no null outcome used',n=512))
   with(folder/'null_packets.jsonl').open('x')as pf,(folder/'rows.jsonl').open('a')as rf:
    for line in(folder/'packets.jsonl').open():
     assert time.monotonic()-start<3600,'main including own nulls60minute limit'
     p=json.loads(line);r=p['row']
     if r['law']not in winners or r['machine']!=winners[r['law']]or r['index']>=512:continue
     nn=null_packet(p,r['trial']);recount_packet(nn)if r['index']<16 or nn['row']['CMm5']else None;pf.write(canon(nn)+'\n');rf.write(canon(nn['row'])+'\n');rows.append(nn['row'])
   assert all(sum(r['cell']==law+'__'+m+'_NULL'for r in rows)==512 for law,m in winners.items())
  assert time.monotonic()-start<(3600 if stage=='main'else 1800)
  z=reduce_rows(rows,stage);write(G/(stage+'_FULL.json'),z);write(D/(stage.upper()+'.json'),compact(z));(D/(stage.upper()+'.md')).write_text(render(z))
  write(D/(stage.upper()+'_RUN.json'),dict(n=n,rows=len(rows),source_proposals=dict(sourceproposals),source_rejections=dict(dropcounts),rejection_rates={a:dropcounts[a]/v for a,v in sourceproposals.items()},checked_parent_packets=checked,seconds=time.monotonic()-start))
  historical(z,stage)
  checkpoint(stage+'_complete',seconds=time.monotonic()-start,rows=len(rows),label=z['label'])
 finally:bridge.close()
def historical(z,stage):
 oldI=read(ROOT/'results/arc_family_20261031/MAIN_COMPACT_TABLES.json')['groups']['I_ARC/all']
 oldK=read(ROOT/'results/k0_lawful_support_parity_20261102/MAIN_COMPACT.json')['groups']['K0P_FSL/all']
 tests={}
 for machine,old in [('I_ARC',oldI),('K0P',oldK)]:
  a=z['groups']['SB3L__'+machine];tests[machine]={}
  for f in ['CMm5','LATE5']:
   o=old['events'][f];b=a['events'][f];p=float(fisher_exact([[b['k'],b['n']-b['k']],[o['k'],o['n']-o['k']]]).pvalue);tests[machine][f]=dict(fresh=b,historical=o,p_two=p,consistent=p>=.002)
 write(D/(stage.upper()+'_ANCHOR_CHECK.json'),dict(tests=tests,pass_=all(v['consistent']for t in tests.values()for v in t.values()),rule='Four two-sided exact comparisons; mismatch if p<.002, pre-main check',source_definitions=dict(I_ARC='settled3 unfenced787',K0P='no-back F4 SB3L866_FSL')))
 if stage=='pilot':assert all(v['consistent']for t in tests.values()for v in t.values()),'anchor outside sampling error'
if __name__=='__main__':run(sys.argv[1])
