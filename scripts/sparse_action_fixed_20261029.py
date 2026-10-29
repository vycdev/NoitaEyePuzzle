"""Post-benchmark supplied-key diagnostics; no recovery or gate credit."""
import json
from pathlib import Path
from sparse_action_run_20261029 import OUT, checkpoint, protocol, save, child, truth_for
from sparse_action_verify_20261029 import evaluate


def main():
    checkpoint('stage4_fixed_diagnostics_before');rows=[]
    tested=json.loads((OUT/'TESTED_SIZES.json').read_text())
    for cell in protocol()['cells']:
        if cell['N'] not in tested:continue
        for lang in ['en','fi']:
            ident=f"sparse_n{cell['N']}_paired_{lang}0"
            dose=cell['doses'][-1]
            path=f'generated/packets/{ident}_l{dose}.json'
            p=json.loads((OUT/path).read_text());t=truth_for(p)
            fixed=f'generated/fixed/{ident}.json';save(fixed,t['key'])
            out=child(path,'sparse','posthoc_fixed_'+ident,5,fixed=fixed)
            rows.append({'id':ident,'N':cell['N'],'dose':dose,
                         **{k:v for k,v in out.items() if k!='key'},
                         'evaluation':evaluate(p,t,out)})
    save('FIXED_DIAGNOSTICS.json',{'selection':'post-benchmark first EN/FI paired key per tested N, larger frozen dose; no solver change',
         'cap_seconds':5,'recovery_credit':0,'rows':rows})
    checkpoint('stage4_fixed_diagnostics_after')


if __name__=='__main__':main()
