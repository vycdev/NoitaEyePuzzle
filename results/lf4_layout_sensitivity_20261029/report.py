"""Frozen complete, stop and invalid reporting route; scientific summaries only."""
import json,sys
from pathlib import Path
P=Path(__file__).resolve().parent
def render(status,pilot=None,main=None):
 if status=='INVALID':return '# LF4 layout sensitivity\n\n**INVALID.** A production validation or reconstruction control failed. No inferential claim is supported.\n'
 if status=='RUNTIME_STOP':return '# LF4 layout sensitivity\n\n**RUNTIME_STOP.** The conservative completion forecast exceeded the remaining budget; no main was run.\n'
 if status=='PILOT_STOP':return '# LF4 layout sensitivity\n\n**PILOT_STOP.** The predeclared pilot sensitivity prerequisite failed; no main was run.\n\n```json\n'+json.dumps(pilot,indent=2,sort_keys=True)+'\n```\n'
 if status=='COMPLETE':return '# LF4 layout sensitivity\n\n**'+main['verdict']+'.**\n\n```json\n'+json.dumps(main,indent=2,sort_keys=True)+'\n```\n'
 raise ValueError(status)
if __name__=='__main__':
 status=sys.argv[1];p=json.loads((P/'PILOT.json').read_text()) if (P/'PILOT.json').exists() else None;m=json.loads((P/'MAIN.json').read_text()) if (P/'MAIN.json').exists() else None
 print(render(status,p,m))
