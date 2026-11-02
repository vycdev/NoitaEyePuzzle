from a30_speed942_native import *
def prototype():
 plan=[p for p in read(OLD939/'SHARD_PLAN.json')['shards']if p['rule']=='B3'and p['kind']=='PLANT'];plan=[plan[0],plan[3]];rows=[]
 for name in ['baseline939','mode1','mode2','mode3','mode4']:
  t=time.monotonic();e=Engine(G/f'{name}.dylib');e.init(30,'B3');setup=time.monotonic()-t
  for p in plan:
   inp=read(OLD939/'generated'/p['input']);assert sha(OLD939/'generated'/p['input'])==p['input_sha256'];e.prepare_packet(inp);s=e.search(inp,'B3',[-1]*6,p['lo'],p['hi'],cap=20);assert not s['stats']['capped'];rows.append(dict(engine=name,initialization_seconds=setup,plan=p,result=s,rate=s['stats']['tested']/s['seconds']))
 base=sum(r['result']['seconds']for r in rows if r['engine']=='baseline939');ratios={name:base/sum(r['result']['seconds']for r in rows if r['engine']==name)for name in ['mode1','mode2','mode3','mode4']};chosen=max(ratios,key=ratios.get)
 write(R/'PROTOTYPES.json',dict(rows=rows,aggregate_paired_speedups=ratios,chosen=chosen,passes_1_5=ratios[chosen]>=1.5,plan_sha256=sha(R/'SPEED_PLAN.md')))
 print(canon(dict(speedups=ratios,chosen=chosen)))
 assert ratios[chosen]>=1.5,'NO_SPEEDUP_STOP'
 import shutil;shutil.copyfile(G/f'{chosen}.dylib',G/'engine.dylib')
 # The chosen default is fixed in the persisted source, not a runtime switch.
 p=ROOT/'scripts/a30_speed942_engine.cpp';p.write_text(p.read_text().replace('#define MODE942 2',f'#define MODE942 {chosen[-1]}'))
 write(R/'ENGINE_SELECTION.json',dict(chosen=chosen,mode=int(chosen[-1]),source_sha256=sha(p),binary_sha256=sha(G/'engine.dylib'),selection='aggregate two paired B3 shard times',before_stage2=True))
if __name__=='__main__':stage('stage1_prototypes',prototype)
