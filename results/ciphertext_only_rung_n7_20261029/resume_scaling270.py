"""Use ONLY after the frozen driver exits on an unhandled whole-case timeout.

No solver/code/cap/seed/selection changes. Preserve completed output; record a
missing capped output as failure; continue remaining cases before answer reveal.
"""
import json,subprocess,sys,time
from common import ROOT,save,clock,digest,history
from development270 import seal
from solver270 import physical,aligned_distance

TAGS=[270400000,270400001,270500000,270500001]

def timeout_output(tag,seconds):
    stem=f'scale{tag}';packet=json.loads((ROOT/f'generated/solver/{stem}.input.json').read_text())
    table=ROOT/f'generated/solver/{stem}.tsv';keys=hits=0
    if table.exists():
        with table.open() as f:
            for line in f:keys+=1;hits+=int(line.split('\t',1)[0])
    result=dict(tag=tag,N=packet['params']['n'],return_status='WHOLE_CASE_TIMEOUT',
        stats=dict(draws=None,full_decode_hits=hits,distinct_witnesses=keys,best_decoded_prefix=sum(packet['params']['lengths']) if keys else None,seconds=None),
        classes=[],selected_text=None,selected_key=None,accepted=False,exact_reencryption=False,seconds=seconds,
        all_witnesses_independently_replayed=None,candidate_sha256=digest(table) if table.exists() else None,
        limitation='Raw complete native candidates existed but full verification/source scoring/selection did not return before the frozen180s process cap. No post-cap selection or rescore.')
    save(f'generated/solver/{stem}.output.json',result)

def main():
    clock('scaling_timeout_continuation_before')
    assert not (ROOT/'SCALING_OUTPUT_SEAL.json').exists(),'No continuation after scaling answer evaluation/seal'
    frozen=json.loads((ROOT/'SOLVER_FREEZE.json').read_text())['files']
    from common import REPO
    assert all(digest(REPO/x)==h for x,h in frozen.items())
    save('TIMEOUT_CONTINUATION.json',dict(reason='Original driver raised unhandled subprocess.TimeoutExpired at the frozen180s whole-case cap. This continuation records capped missing outputs as failures and runs unattempted cases with the identical frozen worker, caps and seeds; no scientific setting/selection changed.',
        helper_sha256=digest(ROOT/'resume_scaling270.py'),answers_opened=False,checkpoint=clock('timeout_handling_addendum')))
    for i,tag in enumerate(TAGS):
        path=ROOT/f'generated/solver/scale{tag}.output.json'
        if path.exists():continue
        native=ROOT/f'generated/solver/scale{tag}.native'
        if native.exists():timeout_output(tag,180.);continue
        clock(f'scale{tag}_continuation_before');before=time.monotonic()
        try:
            child=subprocess.run([sys.executable,'-B',str(ROOT/'solver270.py'),f'generated/solver/scale{tag}.input.json',f'scale{tag}','--cap','60','--seed',str(270700000+i)],capture_output=True,text=True,timeout=180)
            if child.returncode:raise RuntimeError(child.stderr)
            print(child.stdout.strip(),flush=True)
        except subprocess.TimeoutExpired:
            timeout_output(tag,time.monotonic()-before)
            print(json.dumps(dict(tag=tag,status='WHOLE_CASE_TIMEOUT',seconds=time.monotonic()-before)),flush=True)
    seal('SCALING_OUTPUT_SEAL',[ROOT/f'generated/solver/scale{tag}.output.json' for tag in TAGS])
    rows=[]
    for tag in TAGS:
        packet=json.loads((ROOT/f'generated/solver/scale{tag}.input.json').read_text());p=packet['params'];ct=packet['ciphertext']
        output=json.loads((ROOT/f'generated/solver/scale{tag}.output.json').read_text())
        answer=json.loads((ROOT/f'generated/evaluator/scale{tag}.answer.json').read_text());assert physical(answer['key'],answer['plaintext'])==ct
        pt=output['selected_text'];accuracy=0.;reencrypt=False;scores=None
        cause='search: no selected output before whole-case cap' if output.get('return_status')=='WHOLE_CASE_TIMEOUT' else 'search: no complete positive-source witness'
        if pt is not None:
            reencrypt=physical(output['selected_key'],pt)==ct
            accuracy=1-aligned_distance([x for row in answer['plaintext'] for x in row],[x for row in pt for x in row],p['a'])/sum(p['lengths'])
            from prior270 import score
            from fractions import Fraction as Q
            planted=score(answer['key'],answer['plaintext'],p);returned=score(output['selected_key'],pt,p);scores=dict(planted=planted,returned=returned)
            cause=None if accuracy>=.98 else ('information: alternative annotated recipe score >= planted' if Q(returned['exact'])>=Q(planted['exact']) else 'search: returned annotated recipe score < planted')
        rows.append(dict(tag=tag,N=p['n'],L=sum(p['lengths']),accuracy=accuracy,returned_key=pt is not None,exact_reencryption=reencrypt,
            seconds=output['seconds'],stats=output['stats'],cause=cause,scores=scores,return_status=output.get('return_status','COMPLETE'),oracle='unavailable; annotated recipe comparisons do not give a full class posterior'))
    save('SCALING.json',dict(rows=rows,checkpoint=clock('stage4_checkpoint')))
    print(json.dumps(dict(scaling=rows)),flush=True)
if __name__=='__main__':main()
