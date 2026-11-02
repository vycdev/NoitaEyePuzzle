"""Input-only solver process. Does not import source/null generators or evaluator."""
from runtime898 import *

def run(stage):
    manifest=read(f'generated/{stage}_INPUTS.json');t=time.monotonic();rows=[]
    for inp in manifest:
        q=read(inp['path']);A=q['A'];bound=read(f'SCORE{A}.json')['threshold']
        # Pilot null score measurement is stronger than threshold-only search:
        # exhaust the same finite width without any language pruning.
        if stage=='pilot' and q['kind']!='PLANT':bound=-1e290
        cap=180 if stage=='pilot' else read('REPLACEMENT_SETTINGS.json')['per_record_cap_seconds']
        s=search(q['ciphertext'],A,q['fixed'],model(A),bound,cap=cap)
        s.update(case=q['case'],kind=q['kind'],A=A,input_hash=digest(q),bound=bound)
        dump(f'generated/{stage}_outputs/{q["case"]}.json',s)
        rows.append({'case':q['case'],'output_sha256':hashlib.sha256((ROOT/f'generated/{stage}_outputs/{q["case"]}.json').read_bytes()).hexdigest(),'seconds':s['seconds']+s['label_filter']['seconds'],'found':s['found'],'capped':s['capped']})
        print(stage,q['case'],'words',s['tested_words'],'seconds',round(s['seconds'],3),'found',s['found'],'capped',s['capped'],flush=True)
        assert time.monotonic()-t<2600,'SOLVER_COHORT_RESERVE'
    dump(f'{stage.upper()}_SEAL.json',{'stage':stage,'outputs':rows,'all_outputs_sealed_before_answers':True,'seconds':time.monotonic()-t,'inputs_manifest_hash':digest(manifest)})
    machine(stage+'_solver',time.monotonic()-t)
    checkpoint(stage+'_outputs_sealed',seconds=time.monotonic()-t)
if __name__=='__main__':run(sys.argv[1])
