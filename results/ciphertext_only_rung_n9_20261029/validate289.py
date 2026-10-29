"""Close all eight v2 development outputs before reading saved exact oracles."""
import json,subprocess,sys
from fractions import Fraction as Q
from common import ROOT,REPO,save,clock,digest,canon

def seal(name,paths):
    row=dict(files={str(p.relative_to(ROOT)):digest(p) for p in paths},checkpoint=clock(name))
    save(name+'.json',row);return row

def run(path,stem,seed,native_cap,whole_cap):
    clock(stem+'_controller_before')
    try:
        child=subprocess.run([sys.executable,'-B',str(ROOT/'solver289.py'),path,stem,'--cap',str(native_cap),'--seed',str(seed)],capture_output=True,text=True,timeout=whole_cap)
        if child.returncode:
            if 'subprocess.TimeoutExpired' in child.stderr:
                save(f'generated/solver/{stem}.output.json',dict(accepted=False,selected_text=None,selected_key=None,normalized_weights=[],importance_normalized_weights=[],classes=[],stats={},seconds=min(whole_cap,native_cap+30),return_status='NATIVE_CASE_TIMEOUT'))
                print(json.dumps(dict(stem=stem,status='NATIVE_CASE_TIMEOUT')),flush=True);return
            raise RuntimeError(child.stderr)
        print(child.stdout.strip(),flush=True)
    except subprocess.TimeoutExpired:
        # No output is selected after a cap. A raw native file is diagnostic only.
        save(f'generated/solver/{stem}.output.json',dict(accepted=False,selected_text=None,selected_key=None,normalized_weights=[],importance_normalized_weights=[],classes=[],stats={},seconds=whole_cap,return_status='WHOLE_CASE_TIMEOUT'))
        print(json.dumps(dict(stem=stem,status='WHOLE_CASE_TIMEOUT')),flush=True)

def main():
    clock('stage2_unbiasedness_before')
    assert json.loads((ROOT/'CONTROLS.json').read_text())['status']=='PASS'
    caps=dict(native_seconds=120,whole_case_seconds=240)
    files=['search289.cpp','solver289.py','solver270.py','common.py','controls289.py','validate289.py']
    save('VALIDATION_PROTOCOL.json',dict(tags=list(range(197450000,197450008)),other56='not accessed',seeds=list(range(289020000,289020008)),caps=caps,TV_gate=.02,returned_class='must equal270 selected class',speed_gate='both first two N7 packets >=10 times instrumented-v1 native full-hit rate; v2 counts Rao-Blackwell complete action extensions per base-prior draw, including cache replays',N7_mass='unchanged270 exact distinct witness mass: native integer coefficient tally evaluated by197 rational coefficient; importance estimator also checked independently',N9_mass='Rao-Blackwell importance estimator over sampled reader/region/shuffle; effective action probabilities sum ALL ordered recipes and divide by legal rejection normalizers',pins={x:digest(ROOT/x) for x in files},checkpoint=clock('stage2_validation_fixed')))
    for i,tag in enumerate(range(197450000,197450008)):
        run(f'generated/solver/dev{tag}.input.json',f'dev{tag}',289020000+i,caps['native_seconds'],caps['whole_case_seconds'])
    seal('VALIDATION_OUTPUT_SEAL',[ROOT/f'generated/solver/dev{tag}.output.json' for tag in range(197450000,197450008)])
    profiles={r['tag']:r for r in json.loads((ROOT/'PROFILE.json').read_text())['rows']};rows=[]
    for tag in range(197450000,197450008):
        result=json.loads((ROOT/f'generated/solver/dev{tag}.output.json').read_text())
        oracle=json.loads((REPO/f'results/full_partition_scaling_20261029/generated/posterior/case{tag}.json').read_text())
        original=json.loads((REPO/f'results/ciphertext_only_rung_n7_20261029/generated/solver/dev{tag}.output.json').read_text())
        exact={tuple(r['plaintext']):float(Q(r['posterior'])) for r in oracle['normalized_weights']}
        found={tuple(r['plaintext']):r['posterior'] for r in result['normalized_weights']}
        imp={tuple(r['plaintext']):r['posterior'] for r in result['importance_normalized_weights']}
        tv=.5*sum(abs(exact.get(t,0)-found.get(t,0)) for t in exact.keys()|found.keys())
        itv=.5*sum(abs(exact.get(t,0)-imp.get(t,0)) for t in exact.keys()|imp.keys())
        selected=canon(x for row in result['selected_text'] or [] for x in row)
        old_selected=canon(x for row in original['selected_text'] or [] for x in row)
        row=dict(tag=tag,TV=tv,importance_TV=itv,returned_class_equals270=selected==old_selected,stats=result['stats'],seconds=result['seconds'])
        if tag in profiles:
            rate=result['stats'].get('full_decode_hits',0)/max(1e-12,result['stats'].get('seconds',caps['whole_case_seconds']))
            row.update(complete_hits_per_second=rate,v1_complete_hits_per_second=profiles[tag]['complete_hits_per_second'],speed_ratio=rate/profiles[tag]['complete_hits_per_second'])
        rows.append(row)
    good=all(r['TV']<=.02 and r['returned_class_equals270'] for r in rows)
    speed=all(r.get('speed_ratio',float('inf'))>=10 for r in rows)
    save('VALIDATION.json',dict(status='PASS' if good else 'SOLVER FAIL',unbiasedness_pass=good,speed_pass=speed,rows=rows,checkpoint=clock('stage2_checkpoint')))
    print(json.dumps(dict(status='PASS' if good else 'SOLVER FAIL',speed_pass=speed,rows=rows)),flush=True)
if __name__=='__main__':main()
