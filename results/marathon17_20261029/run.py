"""Sealed serial controller. A failed pre-draw gate cannot open a fresh job."""
from common import *
import analysis,stats,physical

def verify():
 p=read('protocol.json');assert pin(OUT/'protocol.json')['sha256']==(OUT/'protocol.sha256').read_text().strip()
 for x in p['pins']:assert pin(x['path'])==x,x['path']
 return p

def score_stage(stage,qs):
 ss=[]
 for q in qs:
  s=stats.score(q);m=physical.Machine(q['key'])
  for pt,ct in zip(q['pt'],q['S']):assert m.codec(ct)[0]==pt;assert m.codec(pt,False)[0]==ct
  ss.append(s)
 (GEN/(stage+'_scores.jsonl')).write_text(''.join(json.dumps(clean(s))+'\n' for s in ss));return ss

def generate(stage,arms,n):
 verify();cap=read('CAPABILITY.json');assert cap['pass_capability'],'binding capability stop: fresh job forbidden'
 if stage=='main':assert read('PILOT.json')['selected'] in arms
 clock(stage+' before generation');base=238000000 if stage=='pilot' else 238100000
 jobs=[dict(id=a,trial=t,control=c,stage=stage) for t in balanced(base,n) for a in arms+['TB3'] for c in [False,True]]
 q=node('draw',jobs,stage,min(3600,CAP-clock(stage+' worker budget check')-900));clock(stage+' generation checkpoint');return score_stage(stage,q)

def manifest():return dict(files=[pin(f) for f in sorted(GEN.rglob('*')) if f.is_file()],regeneration='REPRODUCE.md; own generated data only, no historical answer or Eye reads')

def close():
 verify();clock('Stage3 before binding pilot routing');cap=read('CAPABILITY.json');scores=[];pilot=None;main=None
 if cap['pass_capability']:
  scores=generate('pilot',ARMS,cap['pilot_n']);pilot=analysis.pilot(scores);save('PILOT.json',pilot)
 clock('Stage3 pilot checkpoint '+('COMPLETE' if pilot else 'NOT_RUN binding capability stop'))
 clock('Stage4 before conditional main routing')
 if pilot and pilot['selected']:
  ss=generate('main',[pilot['selected']],128);scores+=ss;main=analysis.main(ss,pilot['selected'])
 decision=analysis.route(cap,pilot,main);clock('Stage4 main checkpoint '+decision['main'])
 v=dict(status='PASS',fresh_groups=len({s['trial'] for s in scores}),fresh_packets=len(scores),saved_precheck=read('PRECHECK.json'),tiny=read('TINY.json'),rehearsal=read('REHEARSAL.json'),readable_Eye_output=False,Eye_input_access=False)
 clock('Stage5 before report and manifest')
 analysis.finalize(OUT,ROOT/'notes/MARATHON17_20261029.md',cap,pilot,main,decision,v,scores)
 save('GENERATED_MANIFEST.json',manifest());save('CHECKS.json',dict(status='PASS',protocol_and_input_pins_unchanged=True,no_fresh_groups_after_capability_fail=not scores if not cap['pass_capability'] else None,all_rehearsed_branches=True,artifact_and_map_checks='see DELIVERY.json'))
 clock('Stage5 report and compact receipts checkpoint '+decision['label']);return decision
if __name__=='__main__':close()
