"""Prospectively sealed whole-domain CPU, precision and output gate."""
import json
from datetime import datetime,timezone
from pathlib import Path
from spec816 import cases,NAMES
ROOT=Path(__file__).resolve().parent
def main():
    runtimes=[json.loads(p.read_text()) for p in sorted(ROOT.glob('RUNTIME_*.json'))]
    measured=sum(r['inclusive_cpu_seconds'] for r in runtimes)
    pilot=sum(r['inclusive_cpu_seconds'] for r in runtimes if r['stage'] in ('pilot_A','pilot_B','pilot_compare'))
    controls=json.loads((ROOT/'generated/controls/CONTROLS.json').read_text())
    dec=json.loads((ROOT/'generated/pilot_A/DECISION.json').read_text())
    bound=0
    for _,a,w in cases():
        N=1;m=0
        while N<2*(a+1)**(len(w)+1):N*=82;m+=1
        bound+=m*len(NAMES)
    # Two physical encodes (original/replay), two implementations, pilot + main.
    labels_bound=8*bound+1000
    charged=measured+30+len(runtimes) # preparation plus unsampled launcher tails
    forecast=2*(charged+2*pilot+60)
    now=datetime.now(timezone.utc)
    ok=(controls['status']=='PASS' and all(r['status']=='PASS' for r in runtimes)
        and labels_bound<=100000 and forecast<=600 and dec['max_precision_bits']<=2048
        and now<datetime(2026,11,1,12,17,26,tzinfo=timezone.utc))
    result={'status':'PASS' if ok else 'PILOT_TOO_SLOW','utc':now.isoformat(),
            'measured_cpu_before_gate':measured,'charged_cpu_before_gate':charged,
            'pilot_A_B_comparison_cpu':pilot,'factor_two_CPU_forecast':forecast,
            'CPU_limit':600,'analytic_labels_per_catalogue_bound':bound,
            'all_encodes_with_replays_and_control_allowance_bound':labels_bound,
            'retained_labels_per_catalogue':dec['label_total'],
            'max_precision_bits':dec['max_precision_bits'],'controls_status':controls['status']}
    (ROOT/'BUDGET_GATE.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result),flush=True)
    if not ok:raise SystemExit(1)
if __name__=='__main__':main()
