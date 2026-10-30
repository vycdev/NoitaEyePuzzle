"""Primitive fixtures, faulty real consumers and serialized finalizer rehearsal."""
import copy,statistics,time
from runtime744 import *

def reduce_layers(row):
    sums={k:sum(v[k] for name,v in row['layers'].items() if name!='interpreter_imports') for k in ['wall','cpu']}
    for k in sums:assert abs(sums[k]-row[k])<=max(.01,.01*row[k]),('nonexclusive layer total',k,sums[k],row[k])
    return sums

def accept_stamp(row):
    assert row['replay_done']<=row['found_seconds']<=row['pipeline_seconds'];return row['found_seconds']
def cap_status(row):return 'COMPLETE' if row['complete'] else 'UNKNOWN'
def aligned_grade(truth,other,A):return aligned_correct(truth,other,A)

def controls():
    clock('controls_before');entries=[];details=[]
    parameterized_legality_control()
    def done(name,fn,role='VERDICT'):
        value=fn();details.append(dict(name=name,value=value));entries.append(dict(name=name,role=role,status='DONE',receipt='CONTROL_RECEIPTS.json',index=len(details)-1))
    def rejection(mutant,expected):
        try:value=mutant()
        except AssertionError:return True
        assert value!=expected,('mutant not detected',value,expected);return True
    base=dict(layers={n:dict(wall=v,cpu=v/2) for n,v in [('ortools_construction',1),('cnf_translation',2),('solving',3),('class_blocks',4),('replay',5),('control_serialization',6)]},wall=21,cpu=10.5)
    done('wall_and_process_cpu_timer',lambda: dict(wall_clock=time.get_clock_info('monotonic').monotonic,cpu_clock=time.get_clock_info('process_time').monotonic))
    done('exclusive_layer_reducer',lambda:reduce_layers(base))
    def double_count():
        x=reduce_layers(base);x['wall']+=base['layers']['cnf_translation']['wall'];return x
    done('fault_layer_double_counted',lambda:rejection(double_count,reduce_layers(base)))
    stamp=dict(replay_done=10.,found_seconds=10.1,pipeline_seconds=11.)
    done('class_timestamp_after_replay',lambda:accept_stamp(stamp))
    def early_consumer():
        x=copy.deepcopy(stamp);x['found_seconds']=x['replay_done']-1;return accept_stamp(x)
    done('fault_timestamp_before_replay',lambda:rejection(early_consumer,accept_stamp(stamp)))
    truth=[0,1,2,0,1,2];other=[1,2,0,1,2,0]
    done('global_alignment_grader',lambda:aligned_grade(truth,other,3))
    def unaligned_consumer():return sum(x==y for x,y in zip(truth,other))
    done('fault_unaligned_alphabet',lambda:rejection(unaligned_consumer,6))
    capped=dict(complete=False,classes=[])
    done('cap_is_unknown',lambda:cap_status(capped))
    def empty_consumer():return 'COMPLETE' if not capped['classes'] else cap_status(capped)
    done('fault_cap_as_empty',lambda:rejection(empty_consumer,'UNKNOWN'))
    done('98_boundary',lambda: [gate(1007,1027),gate(1006,1027),gate(49,50),gate(48,50)])
    assert gate(1007,1027) and not gate(1006,1027) and gate(49,50) and not gate(48,50)
    done('fault_rounded98',lambda:rejection(lambda:round(1006/1027,2)>=.98,False))
    fixtures=[]
    causes=[(3.,12.8,1.,'CODE_PATH'),(1.,40.,1.,'LOAD_OR_CORE'),(1.,12.,1.,'NOT_REPRODUCED'),(2.,30.,1.,'MIXED')]
    # All branches in the task's fixed order, each backed by reachable primitives.
    for ratio,wall,cal,wantcause in causes:
        for label,good,share,ran,stop in [('COST_IN_CERTIFICATION',6,.6,True,False),('FIRST_CLASS_USEFUL',6,.4,True,False),('DISCOVERY_CAPPED',2,.6,True,False),('MIXED',4,.6,True,False),('NOT_RUN',0,0,False,False),('DISCOVERY_CAPPED_AT_N9',0,0,False,True)]:
            rows=[dict(grades=[dict(correct=100 if i<good else 0,total=100)]) for i in range(8)]
            data=dict(ratio=ratio,wall=wall,calibration=cal,rows=rows,n9=[dict(after_useful_share=share)],ran=ran,n9stop=stop)
            fixtures.append(dict(id=f'{wantcause}_{label}',data=data,expected=dict(cause=wantcause,discovery=label,weights=0)))
    save('FINALIZER_FIXTURES.json',fixtures)
    disk=read('FINALIZER_FIXTURES.json')
    results=[]
    for f in disk:
        got=validate_final(f['data']);assert got==f['expected'];results.append(dict(id=f['id'],result=got))
    save('FINALIZER_REHEARSAL.json',results);(ROOT/'FINALIZER_REHEARSAL.md').write_text(render_final(disk))
    done('all_cause_label_branches',lambda:dict(fixtures=len(fixtures),labels=sorted({r['result']['cause'] for r in results})))
    done('all_discovery_label_branches',lambda:sorted({r['result']['discovery'] for r in results}))
    done('real_finalizer_renderer_validation_adapter',lambda:dict(json_roundtrip=True,markdown_sha256=digest(ROOT/'FINALIZER_REHEARSAL.md')))
    # Tampered serialized labels are rejected by the same generic auditor.
    def coherence(fs):
        for f in fs:assert validate_final(f['data'])==f['expected']
        return len(fs)
    assert coherence(disk)==24
    mutant=copy.deepcopy(disk);mutant[0]['expected']['cause']='NOT_REPRODUCED'
    done('generic_coherence_audit',lambda:rejection(lambda:coherence(mutant),24))
    payload=dict(a=744000000,b=[1,2,3]);save('generated/tmp/seal_fixture.json',payload);pin=digest(ROOT/'generated/tmp/seal_fixture.json')
    save('generated/tmp/seal_fixture.json',payload);assert digest(ROOT/'generated/tmp/seal_fixture.json')==pin
    done('seal_hash_roundtrip',lambda:dict(sha256=pin,stable=True))
    # Hard outer cap is exercised on own child, without a helper thread.
    import subprocess
    t=time.monotonic();p=subprocess.Popen([PYTHON,'-c','import time;time.sleep(10)'])
    try:p.wait(timeout=.05);raise AssertionError('cap fixture did not cap')
    except subprocess.TimeoutExpired:p.terminate();p.wait()
    done('own_child_wall_cap',lambda:dict(terminated=True,seconds=time.monotonic()-t))
    entries.append(dict(name='parameterized_F_legality_adapter',role='VERDICT',status='DONE',receipt='PARAMETERIZED_LEGALITY_CONTROL.json'))
    save('CONTROL_RECEIPTS.json',details)
    save('CONTROL_CHECKLIST.json',dict(status='PRELIMINARY_DONE',entries=entries,pending_verdict=['detection_attribution','tiny_catalogue_identity','physical_replay','seed_replay','preproduction_freeze'],descriptive=[dict(name=x,role='DESCRIPTIVE',status='PENDING') for x in ['scale_fit','table_rebuild','report_consumer']],checkpoint=clock('controls_checkpoint')))


def parameterized_legality_control():
    base=ROOT.parents[1]/'results/root_tie_scale_audit_20261030/generated/packets'
    packet=json.loads((base/'732100000.input.json').read_text());cat=json.loads((base/'732100000.catalogue.json').read_text())
    index,row=next((i,r) for i,r in enumerate(cat['rows']) if Fraction(r['A_weight'])>0)
    at=0;text=[]
    for n in packet['params']['lengths']:text.append(row['plaintext'][at:at+n]);at+=n
    assert legal_key(row['key'],packet['params']) and physical(row['key'],text)==packet['ciphertext']
    wrong=copy.deepcopy(row['key']);wrong['F'].append(next(x for x in range(9) if x not in wrong['F']));assert not legal_key(wrong,packet['params'])
    save('PARAMETERIZED_LEGALITY_CONTROL.json',dict(status='PASS',packet=732100000,catalogue_index=index,F_size=3,packet_declared_f=3,positive_source=True,source_likelihood=str(Fraction(row['A_weight'])/Fraction(row['class_mass'])),parameterized_legality=True,independent_replay=True,wrong_F_size_rejected=True,encoder_exclusion=False,encoder_admission_scope='Admission follows the exact physical/source model and general finite-relation equivalence proof; this receipt tests the legality adapter and physical replay, not a separate fixed-key SAT invocation.',scope='Post-SAT legality adapter parameterization; finite encoder already admits the key. No production output existed.'))

if __name__=='__main__':controls()
