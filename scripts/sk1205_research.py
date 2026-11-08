"""Matched skeleton power pilots; synthetic data only until admitted gate."""
from sk1205_selector import *
from sk1205_harness import *
from sk1205_stage1 import source_packet,structural_null

def matched():
 clock('stage3_matched_start');assert read(R/'CONTROLS1205.json')['status']=='PASS';sk=read(R/'SKELETON1205.json')['levels'];packets=read(R/'MATCHED_INPUTS1205.json')['packets'];rows=[]
 plan=dict(host='M1-6',cap_seconds=600,levels=['R','S2','S1'],packets=packets,selection='Completed full plants; then outer settings visited; then chronological depth; fixed tie order S2,S1.',S1_diagnostic='Proved redundant for reset host; measured anyway as requested. Timing/counters do not create new plaintext information.',no_answers=True)
 write(R/'MATCHED_PLAN1205.json',plan);checkpoint('stage3 matched R S2 S1 plan before full-size searches')
 for level in plan['levels']:
  classes=[]if level=='R'else sk[level];jobs=[]
  for i,p in enumerate(packets):jobs.append((dict(config=config(),ct=read(ROOT/p['owned']['path'])['ct'],ties=classes),600,f'matched_{level}_{i}'))
  oo=batch(jobs);write(R/f'MATCHED_OUTPUT_SEAL_{level}1205.json',dict(outputs=[compact(o)for o in oo],both_sealed=True,old_answers_opened=False))
  for i,o in enumerate(oo):
   ct=read(ROOT/packets[i]['owned']['path'])['ct'];check(o,config(),ct,classes);rows.append(dict(level=level,language=packets[i]['language'],**compact(o)))
  write(R/'MATCHED1205.json',dict(rows=rows,plan=pin(R/'MATCHED_PLAN1205.json')));clock('stage3_matched_level_complete',level=level);checkpoint('matched '+level+' EN FI outputs sealed')
 ranks={lev:(sum(x['status']=='SAT'for x in rows if x['level']==lev),sum(x.get('global_settings',0)for x in rows if x['level']==lev),sum(x.get('max_depth',0)for x in rows if x['level']==lev))for lev in('S2','S1')};best=max(('S2','S1'),key=lambda v:ranks[v]);write(R/'ENGINE_CHOICE1205.json',dict(host='M1-6',level=best,ranks=ranks,criteria=plan['selection']));clock('stage3_matched_complete',best=best)

def plant(host,seed,lang,tag,book=None):
 c=config(host);pt,pr=source_packet(lang,seed,mode='A30'if host=='A30'else'A27',book=book);k,s=draw(c,seed^0x12050000);ct=encode(c,k,s,pt);sk=read(R/'SKELETON1205.json')['levels'];assert ties_hold(pt,sk['S2'])
 ip=G/f'inputs/packet_{tag}.json';ap=G/f'answers/{tag}.json';write(ip,dict(ct=ct));write(ap,dict(plaintext=pt,key=k,sigma=s,provenance=pr,seed=seed,language=lang,host=host));return dict(packet=pin(ip),answer=pin(ap),language=lang,host=host,seed=seed)

def pilot(host='M1-6'):
 clock('stage3_pilot_start',host=host);level=read(R/'ENGINE_CHOICE1205.json')['level']if host=='M1-6'else'S2';sk=read(R/'SKELETON1205.json')['levels'][level];idx=('M1-6','CARRY','A30').index(host)
 pp=[plant(host,1205300000+idx*100+i,lang,f'pilot_{host}_{i}')for i,lang in enumerate(('EN','FI'))]
 ct=read(ROOT/pp[0]['packet']['path'])['ct'];nu,cert=structural_null(ct,1205350000+idx);np=G/f'inputs/pilot_null_{host}.json';write(np,dict(ct=nu,certificate=cert));jobs=[(dict(config=config(host),ct=read(ROOT/p['packet']['path'])['ct'],ties=sk),1800,f'pilot_{host}_{i}')for i,p in enumerate(pp)]+[(dict(config=config(host),ct=nu,ties=sk),1800,f'pilot_{host}_null')]
 write(R/f'PILOT_INPUT_SEAL_{host}1205.json',dict(plants=pp,null=pin(np),null_certificate=cert,level=level,cap_seconds=1800,all_before_decode=True,gate_credit=False));checkpoint('seal '+host+' fresh 1800s pilot inputs')
 oo=[]
 for spec,cap,tag in jobs:
  # Every admitted case retains its full frozen cap. Preserve the final
  # fifteen minutes for replay, ledger/map checks, commit and push.
  if remaining()<cap+900:
   oo.append(dict(status='UNRUN_TIME_LIMIT',seconds=0,reason='A full1800second case plus900second closeout reserve no longer fits.'))
  else:oo.append(call(spec,cap,tag))
 write(R/f'PILOT_OUTPUT_SEAL_{host}1205.json',dict(outputs=[compact(o)for o in oo],all_sealed_before_answers=True,unrun=sum(o['status']=='UNRUN_TIME_LIMIT'for o in oo)));grades=[]
 for p,o in zip(pp,oo):
  a=read(ROOT/p['answer']['path']);ct=read(ROOT/p['packet']['path'])['ct'];grades.append(grade(o,a,config(host),ct,sk,'pilot_'+host+'_'+p['language']))
 null=oo[-1];check(null,config(host),nu,sk)
 # Any complete null requires the pinned A27v3 readability computation before
 # a gate is admitted. No complete output is silently called unreadable.
 nullout=dict(status=null['status'],seconds=null['seconds'],readability='NO_OUTPUT'if null['status']!='SAT'else'FROZEN_A27v3',output=null.get('output'))
 if null['status']=='SAT':
  from sk1205_readability import score
  q,sel=select(null,config(host),nu,sk);feat=score(q['plaintext'],config(host)['alphabet']);nullout.update(readable=bool(feat['accepted_v3']),features=feat,selector=sel)
 else:nullout['readable']=False
 powered=all(g['success']for g in grades);write(R/f'POWERED_{host}1205.json',dict(host=host,level=level,POWERED1205=powered,NULL1205=nullout,grades=grades,outputs=[compact(o)for o in oo],gate_credit=False,pilot_complete=all(o['status']!='UNRUN_TIME_LIMIT'for o in oo)))
 clock('stage3_pilot_complete',host=host,powered=powered);checkpoint(host+' power pilot sealed and graded')
 return powered

def main():
 if sys.argv[1]=='matched':matched()
 elif sys.argv[1]=='pilot':pilot(sys.argv[2]if len(sys.argv)>2 else'M1-6')
if __name__=='__main__':main()
