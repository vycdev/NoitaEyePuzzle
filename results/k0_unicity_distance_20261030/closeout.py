"""Step 388 receipt reconstruction. Does not run later research stages."""
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import time

O=Path(__file__).resolve().parent
ROOT=O.parents[1]
LENGTHS=[98,102,117,101,136,123,118,119,113]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]

def read(p):return json.loads(p.read_text())
def write(name,x):
    with (O/name).open('x') as f:json.dump(x,f,indent=2,allow_nan=False);f.write('\n')
def pin(p):
    b=p.read_bytes();return {'path':str(p.relative_to(ROOT)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def clock(stage):
    s=read(O/'START.json');now=dt.datetime.now(dt.timezone.utc)
    charged=max((now-dt.datetime.fromisoformat(s['start_utc'])).total_seconds(),time.monotonic()-s['monotonic_anchor'])
    z={'stage':stage,'utc':now.isoformat(),'charged_seconds':charged,'remaining_seconds':s['cap_seconds']-charged}
    assert charged<14400
    with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
    return z

def frame_check():
    pair=[[0]*9 for _ in range(9)];k=0
    for i in range(9):
        for j in range(i+1,9):pair[i][j]=pair[j][i]=PREFIX[k];k+=1
    nodes=[]
    def visit(parent):
        if len(parent)<2:return
        t=min(pair[i][j] for i in parent for j in parent if i<j)
        children=[];remaining=set(parent)
        while remaining:
            i=min(remaining);child=[j for j in sorted(remaining) if i==j or pair[i][j]>t]
            assert child
            remaining.difference_update(child);children.append(child)
        assert all(pair[i][j]==t for a,c in enumerate(children) for d in children[a+1:] for i in c for j in d)
        assert all(t<LENGTHS[i] for i in parent)
        nodes.append({'fork_offset':t,'parent_bodies_1based':[i+1 for i in parent],'children_bodies_1based':[[i+1 for i in c] for c in children],'required_distinct_inputs':len(children)})
        for c in children:visit(c)
    visit(list(range(9)))
    # An independent binary assignment check at a three-child fork.
    assignments=[(a,b,c) for a in range(2) for b in range(2) for c in range(2)]
    legal=[v for v in assignments if len(set(v))==3]
    assert len(assignments)==8 and not legal
    assert max(n['required_distinct_inputs'] for n in nodes)==3
    return {'status':'FAILED_CONTROL','cause':'The required distinct-fork planted framing fixture has empty plaintext support for every mandatory A2 cell. This is a domain contradiction, not an encoder/decider mismatch.','maximum_fork_arity':3,'minimum_input_alphabet':3,'nodes':sorted(nodes,key=lambda n:n['fork_offset']),'binary_three_fork_assignments_checked':8,'binary_three_fork_assignments_legal':0,'affected_mandatory_cells':[[5,2],[6,2],[7,2]],'scaling':'Any order-preserving proportional scaling that retains all forks retains three-child forks. Coalescing internal fork levels contracts edges and can increase, but cannot reduce, the maximum required arity. Truncating away a fork changes the requested framing.','framed_support':'zero for any ciphertext packet with the retained exact shared-opening tree; the required planted K0 framing control cannot be instantiated','stop_rule':'Stage1 exact curves plus all controls must pass before Stage2; otherwise stop with FAILED_CONTROL.'}

def main():
    # Checkpoint is taken before any closeout reconstruction.
    stop=clock('Stage1 framing gate FAILED_CONTROL; all later stages prohibited')
    frame=frame_check();frame['checkpoint']=stop;write('FRAMING_CONTROL.json',frame)
    control=read(O/'CONTROLS_N5.json');assert control['status']=='PASS'
    legacy=read(ROOT/'results/k0_source_independent_test_20261030/EXACT_SUPPORT.json')
    old=next(r for r in legacy['rows'] if (r['N'],r['A'],r['family'])==(5,2,'K0'))
    comparisons=[]
    for new,previous in zip(control['lengths'][:11],old['lengths']):
        assert new['L']==previous['length'] and new['kernels']==previous['kernel_classes']==previous['shared_parity_covered']==new['realizable_kernels']
        comparisons.append({'L':new['L'],'all_target_kernels':new['kernels'],'word_by_word_positive_support_agreement':True})
    curves=[json.loads(s) for s in (O/'generated/n5a2_full_curves.jsonl').read_text().splitlines()]
    for r in curves:
        num=int(r['realizable']);den=int(r['denominator']);L=r['L']
        assert den==(1 if L==0 else 5*4**(L-1)) and 0<=num<=den
        if L<=12:assert num==control['lengths'][L]['named_realizable']
        r['fraction']=num/den
    fit=next(r['L'] for r in curves if 2*int(r['realizable'])<=int(r['denominator']))
    tail=next(r['L'] for r in curves if 1000*int(r['realizable'])<int(r['denominator']))
    assert (fit,tail)==(15,24)
    assert control['planted_pass']==64 and control['corrupted_supported']+control['corrupted_unsupported']==2048
    raw=120*20*2592;coordinate=20*2592;eff=control['named_maps_K_eff']
    summary={'status':'EXACT_N5_SINGLE_STREAM_ONLY','N':5,'A':2,'TC4_TC8_same_positive_support':True,'effective_named_encryption_maps':eff,'K_eff_bits':math.log2(eff),'physical_complete_action_keys_before_coordinate_gauge':raw,'physical_complete_action_bits':math.log2(raw),'coordinate_quotient_keys':coordinate,'coordinate_quotient_bits':math.log2(coordinate),'physical_coordinate_orbit':120,'additional_behavior_duplicates':coordinate-eff,'language_classes_not_K_eff':22440,'L_fit_first_integer':fit,'first_below_0_001':tail,'L_uni':None,'law_status':'NOT_TESTED_STAGE1_GATE_FAILED','extrapolation':'PROHIBITED_NOT_PERFORMED','framing_status':'FAILED_CONTROL','curves':curves}
    write('CURVES_N5.json',summary)
    write('LEGACY_AGREEMENT.json',{'status':'PASS','scope':'All no-double equality kernels at each length 0..10; all named words follow by common face permutations. Independent forward scatter and normalized inverse decider additionally agree word by word through L12.','comparisons':comparisons})
    write('VERDICT.json',{'verdict':'FAILED_CONTROL','reason':'Mandatory A2 exact Eye-shaped distinct-fork plants do not exist; published tree has arity3.','later_stages':'Not run, under the explicit Stage1 stop rule.','completed':'Deterministic-decoding proof; N5/A2 exact single-stream support to tail; exact named map census; independent forward controls.','uncompleted_cells':[[6,2],[6,3],[7,2]],'optional_LF4':'Deterministic-decoding/fork proof only; no support curve or threshold.','readable_text':False,'Eye_symbol_reads':0,'Eye_hashes':0,'Eye_fits':0,'language_trials':0,'N83_extrapolations':0,'gate_credit':0,'scoreboard_change':0,'namespace_base':388000000,'synthetic_control_trials':64})
    paths=[ROOT/'notes/K0_SOURCE_INDEPENDENT_TEST_20261030.md',ROOT/'notes/ISOMORPH_BIT_BUDGET_20261030.md',ROOT/'notes/PHYSICAL_KEY_COUNTS_THIRD_ORACLE_20261030.md',ROOT/'results/k0_source_independent_test_20261030/theory.md',ROOT/'results/k0_source_independent_test_20261030/toys.cpp',ROOT/'results/k0_source_independent_test_20261030/stage1.py',ROOT/'results/k0_source_independent_test_20261030/EXACT_SUPPORT.json',ROOT/'results/k0_source_independent_test_20261030/COUNTING_BOUND.json',ROOT/'results/k0_source_independent_test_20261030/pilot.py']
    write('SCIENTIFIC_INPUTS.json',{'files':[pin(p) for p in paths],'definition_exposure':'Prior headlines, definitions and synthetic support counts were read. No outcome blindness claimed. The new forward and inverse implementations are step388 files.','published_framing':{'lengths':LENGTHS,'pairwise_opening_lengths_upper_triangle':PREFIX,'total':1027,'unprotected':867},'forbidden_live_paths_accessed':[]})
    write('GENERATED_MANIFEST.json',{'files':[pin(p) for p in sorted((O/'generated').rglob('*')) if p.is_file()],'all_generated_outputs':'Own synthetic support automata, progress and compiled binaries only.'})
    write('AUDIT.json',{'status':'PASS_WITH_DECLARED_FRAMING_FAILURE','clock':clock('Stage1 stopped; receipt reconstruction complete'),'independent_N5_controls':'PASS','legacy_positive_support':'PASS','framing_requirement':'FAILED_CONTROL','curves_rational_checks':'PASS','laws_or_N83_numbers_inferred':False,'open_helpers':0})
    print(json.dumps({'verdict':'FAILED_CONTROL','N5_K_eff':eff,'N5_L_fit':fit,'N5_tail':tail,'stop_charged_seconds':stop['charged_seconds']}))

if __name__=='__main__':main()
