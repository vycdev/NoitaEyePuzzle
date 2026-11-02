"""Input-only controller; imports no generator or evaluator, opens no answers."""
from runtime904 import *
def run():
 checkpoint('stage3_pilot_solver_before');t=time.monotonic();manifest=read(G/'pilot_INPUTS.json');native=Native();outputs=[]
 for m in manifest:
  inp=read(R/m['path']);assert sha(R/m['path'])==m['sha256'];A=inp['A'];ls,lr=native.labels(inp['ciphertext'],A);full=countwords(A,ls,[-1]*6);s=native.search(inp['ciphertext'],A,inp['fixed'],cap=600.,labelset=ls);s.update(case=inp['case'],A=A,kind=inp['kind'],input_sha256=m['sha256'],label_filter=lr,full_word_checks=full)
  p=G/f'pilot_outputs/{inp["case"]}.json';write(p,s);outputs.append(dict(case=inp['case'],sha256=sha(p),seconds=s['seconds']+lr['seconds']));print(inp['case'],'words',s['tested_words'],'seconds',round(s['seconds'],3),'found',s['found'],'capped',s['capped'],flush=True)
  assert time.monotonic()-t<1250,'stage3 25 minute machine reserve'
 write(R/'PILOT_SEAL.json',dict(outputs=outputs,seconds=time.monotonic()-t,manifest_sha256=sha(G/'pilot_INPUTS.json'),all_outputs_sealed_before_answers=True,sealed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 charge('stage3_pilot_solver',time.monotonic()-t);checkpoint('stage3_pilot_sealed',records=len(outputs),seconds=time.monotonic()-t)
if __name__=='__main__':run()
