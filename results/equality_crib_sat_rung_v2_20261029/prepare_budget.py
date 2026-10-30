"""After successful selection only: allocate primary C1 time, then require a fresh budget-route rehearsal."""
from experiment import *
CAPS={'C0/plant':60,'C0/null':30,'C1/plant':180,'C1/null':15,'C2/plant':60,'C2/null':15}

def prepare():
 p=json.loads((H/'PILOT.json').read_text())
 if not p.get('complete') or p.get('status')!='PASS':raise ValueError('pilot must pass before main-budget amendment')
 clock('pre-freeze budget amendment before');originals={n:(H/n).read_text() for n in ('experiment.py','stages.py','controls.py','pipeline.py','PROTOCOL_DEVELOPMENT.md')}
 if 'def case_limit(' in originals['experiment.py']:raise ValueError('budget amendment already applied')
 snapshot={}
 for name,s in originals.items():
  path=G/('pre_budget_'+name);path.write_text(s);snapshot[name]={'archived':path.name,**digest(path)}
 dump(H/'PILOT_CODE_SNAPSHOT.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'code_that_ran_pilot':snapshot,'reason':'Only time allocation changes; identical solver/model/class projection/source/cribs/nulls and success rule. Same worst-case main forecast8640s plus1200s delivery reserve.'})
 s=originals['experiment.py'];s=s.replace('def run(label,',"def case_limit(seconds,level,kind):\n return float(seconds[f'{level}/{kind}']) if isinstance(seconds,dict) else float(seconds)\n\ndef run(label,")
 s=s.replace("limit=seconds\n", "limit=case_limit(seconds,level,kind)\n")
 import ast
 ast.parse(s);(H/'experiment.py').write_text(s)
 s=originals['stages.py']
 old="remaining=clock('stage3 budget forecast')['remaining_s'];seconds=min(60,int((remaining-1200)/144))\n if seconds<10:raise TimeoutError('remaining awake budget cannot cover frozen main and delivery')"
 new="remaining=clock('stage3 budget forecast')['remaining_s']\n if not json.loads((H/'BUDGET_REHEARSAL.json').read_text())['complete']:raise ValueError('full budget-route rehearsal required')\n raw_caps={'C0/plant':60,'C0/null':30,'C1/plant':180,'C1/null':15,'C2/plant':60,'C2/null':15};scale=min(1,(remaining-1200)/8640)\n if scale<=0:raise TimeoutError('remaining awake budget cannot cover main and delivery')\n caps={k:max(1,int(v*scale)) for k,v in raw_caps.items()};forecast=24*sum(caps.values())+1200\n if forecast>remaining:raise TimeoutError('main forecast exceeds remaining hard budget')"
 if old not in s:raise ValueError('unexpected main budget prelude')
 s=s.replace(old,new).replace("'PROTOCOL_DEVELOPMENT.md'];pins", "'PROTOCOL_DEVELOPMENT.md','budget_rehearsal.py'];pins")
 s=s.replace("'case_cap_s':seconds", "'case_caps_s':caps,'pilot_receipt':digest(H/'PILOT.json'),'budget_rehearsal':digest(H/'BUDGET_REHEARSAL.json')")
 s=s.replace("'budget_forecast_s':144*seconds+1200", "'budget_forecast_s':forecast")
 s=s.replace("s['l'],seconds,pins=pins", "s['l'],caps,pins=pins")
 s=s.replace("summary['case_cap_s']=seconds", "summary['case_caps_s']=caps;summary['case_cap_s']=max(caps.values())")
 ast.parse(s);(H/'stages.py').write_text(s)
 cs=originals['controls.py'];body=cs[cs.index('def rehearsal():'):cs.index("if __name__=='__main__':")]
 body=body.replace('def rehearsal():','def budget_rehearsal():').replace("'rehearsal'","'budget_rehearsal'").replace("'REHEARSAL_","'BUDGET_REHEARSAL_").replace("'REHEARSAL.json'","'BUDGET_REHEARSAL.json'").replace('seconds=60','seconds=CAPS').replace("'bad_'+label","'bad_budget_'+label").replace("'corrupt_'+label","'corrupt_budget_'+label")
 script='"""Repeat the complete production route with final per-arm caps; preserve the original rehearsal."""\nfrom controls import *\nCAPS='+repr(CAPS)+'\n\n'+body+"\nif __name__=='__main__':\n try:\n  budget_rehearsal()\n except BaseException as e:\n  dump(H/'BUDGET_INVALID.json',{'stage':'budget_rehearsal','error':repr(e),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});raise\n"
 ast.parse(script);(H/'budget_rehearsal.py').write_text(script)
 with (H/'PROTOCOL_DEVELOPMENT.md').open('a') as f:
  f.write('\n## Pre-freeze budget amendment '+datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n\nThe passed pilot took96–209s on some complete LF4 C1 cases. Before drawing any main seed, allocate C0 plant/null60/30s, C1 plant/null180/15s, C2 plant/null60/15s, identically for both readers. This supersedes the prospective common60s main cap, keeping the exact same worst-case main solver budget:24 reader-pairs x360s=8640s plus1200s delivery reserve. If necessary all caps are scaled down together before freeze to fit the remaining hard budget. Core CNF, source, nulls, classes, main seeds and verdict are unchanged. A second complete2-pair production rehearsal uses these dictionary caps, with identical throwaway inputs but distinct preserved output paths; supplied-key checks precede it. Any mismatch stops INVALID. The pilot source revision is preserved in PILOT_CODE_SNAPSHOT.json and ignored pre_budget_ sources.\n')
 clock('pre-freeze budget amendment checkpoint')

if __name__=='__main__':prepare()
