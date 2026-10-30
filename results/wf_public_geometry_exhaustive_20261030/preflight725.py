from common725 import *
from reference725 import *
from evaluate725 import *
from report725 import *
import copy,itertools
clock('stage2_full_pipeline_before')
job={'id':'development_excluded','role':'development','kind':'plant','geometry':'WF11','trial':725050000}
save(G/'development.jobs.json',[job]);node(D/'factory725.cjs','packets',G/'development.jobs.json',G/'development.answers.json')
inp=read(G/'development.answers.json.inputs.json')[0]
z=solve(inp['S'],'development_positive',ids=['WF11'],cap=120);save(G/'development/result.json',z)
seal_outputs([(job['id'],G/'development/result.json')],D/'DEVELOPMENT_SEAL.json')
verify_seal([(job['id'],G/'development/result.json')],D/'DEVELOPMENT_SEAL.json')
p=read(G/'development.answers.json')[0];row=evaluate(p,z,120)
assert row['success'] and row['correct_share']==1
rows=[dict(row,id=i) for i in ORDER];ctrl=read(D/'CONTROLS.json');null={'readable':0,'accepted_keys':0,'accepted_margin':0}
checks=[]
for mask in range(64):
    r=copy.deepcopy(rows);c=copy.deepcopy(ctrl);n=null.copy()
    if mask&1:c['failed_control']=True
    if mask&2:c['completeness']=False
    if mask&4:
        for q in r[:2]:q.update(complete=False,success=False)
    if mask&8:n['readable']=1
    if mask&16:
        for q in r[:2]:q.update(success=False,correct_share=.5)
    expected=next((VERDICTS[k] for k in range(5) if mask&(1<<k)),'GATE_PASS')
    folder=G/'full_pipeline'/str(mask)
    save(folder/'rows.json',r);save(folder/'controls.json',c);save(folder/'null.json',n)
    a=from_files(folder/'rows.json',folder/'controls.json',folder/'null.json',folder/'out',120)
    assert a['verdict']==expected and render(read(folder/'out/SUMMARY.json'))==(folder/'out/TABLE.md').read_text()
    checks.append({'mask':mask,'verdict':a['verdict']})
# Real serialized source/input/output adapters: corrupt returned values, not ciphertext.
faults=[]
for what in ('alpha','pt','choice','body_count','seal'):
    bad=copy.deepcopy(z)
    if what=='alpha':bad['keys'][0]['alpha']=bad['keys'][0]['alpha']%82+1
    if what=='pt':bad['keys'][0]['pt'][0][50]=(bad['keys'][0]['pt'][0][50]+1)%27
    if what=='choice':
        q=bad['keys'][0];a=next(a for a in range(3,q['A']) if q['choices'][a]>=0);q['choices'][a]^=1
    if what=='body_count':bad['keys'][0]['pt'].pop()
    try:
        if what=='seal':
            bad['nodes']+=1
            save(G/'development/bad_result.json',bad);verify_seal([(job['id'],G/'development/bad_result.json')],D/'DEVELOPMENT_SEAL.json')
        else:certify(bad,inp['S'])
    except (AssertionError,IndexError):faults.append(what)
save(D/'FULL_PIPELINE_ADAPTER_ATTEMPT.json',{'caught':faults,'expected':5})
assert len(faults)==5
save(D/'FULL_PIPELINE_CONTROLS.json',{'status':'PASS','development':row,'verdict_branches_and_combinations':checks,'faulty_serialized_outputs_rejected':faults,'solver_input_fields':list(inp),'answers_opened_after_output_seal':True})
clock('stage2_full_pipeline_checkpoint')
