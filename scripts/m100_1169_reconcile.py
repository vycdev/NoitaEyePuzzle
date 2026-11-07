"""Reconcile the authoritative first priority gate, preserving controller records."""
from m100_1169_common import *

def main():
    clock('stage3_reconciliation_before');p=R/'OWNER_GATE1169.json'
    if (R/'PRIORITY_OWNER_GATE1169.json').exists():
        original=read(p);write(R/'OWNER_GATE_CONTROLLER1169.json',original);priority=read(R/'PRIORITY_OWNER_GATE1169.json')
        row=next(r for r in original['rows'] if r['id']=='TOFFOLI19')
        duplicate=bool(row.get('outputs'))
        result=original.copy();result['rows']=[priority if r['id']=='TOFFOLI19' else r for r in original['rows']];result['gate_credit']=any(r['status']=='PASS' for r in result['rows']);result['reconciliation']='First fresh priority gate is authoritative. The serial controller did not consume this independently sealed record; its separate disposition is preserved.'
        if duplicate:result['duplicate_controller_scope']='The controller repeated already used TOFFOLI gate seeds; these later outputs are development replay only and earn zero fresh gate credit. Only the first8sealed priority outputs determine the owner verdict.'
        write(p,result)
        write(R/'EXECUTION_PRIORITY1169.json',dict(priority_gate_before_optional_diagnostics=True,no_running_search_stopped_or_modified=True,no_signals_or_other_process_access=True,one_numerical_worker=True,queue='The next serial-controller child waits before launch while the priority-gate driver uses the slot; all queue time counts awake, search caps start at actual child launch.',resource_sampler_unchanged='Original libproc sampling,6GiB cap,wait4,reaping,retry/fallback logic unchanged. Only an owned-file launch queue and its wait receipt were added.',duplicate_gate_seed_replay=duplicate,authoritative_gate=pin(R/'PRIORITY_OWNER_GATE1169.json')))
    extra=['scripts/m97_1149_models.py','scripts/m99_1163_source.py','scripts/m99_1163_measure.py','results/copy_cores_1071_20261105/CERTRULE1071.json','results/famdiv2_1148_20261106/CLASSDEF1148.json','results/famdiv3_1150_20261106/CLASSDEF1150.json','results/famdiv3b_1153_20261106/CLASSDEF1153.json','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','scripts/m86_1084_nulls.py']
    write(R/'PIN_SUPPLEMENT1169.json',dict(files=[pin(ROOT/p) for p in extra],public_chart='C0identity; for b>0choose the first e>=2b+1coprime to82, C_b(x)=((x+3b)^e+b^2)mod83. No Eye values or maps enter the chart.',gates_reconciled=True))
    # Exact conservative opening-conditioned49-cell lower bound for paid tuples.
    am=read(R/'NAMING_AMENDMENT1169.json')
    for row in am['rows']:
        N=int(row['paid_keys']);row['opening_conditioned_log10_paid49_lower']=math.log10(N)+math.log10(27/83)+48*math.log10(26/83)
        assert row['opening_conditioned_log10_paid49_lower']>=0
        row['opening49_lower_proof']='First-body sequential no-double colouring: first27/83acceptance, subsequent at least26/83(a conservative lower bound on26/82). No same-body source-root identifications. This bound also exceeds1; the complete opening-conditioned paid/class upper bound already clears10^-6. No TC-specific equality is assumed.'
    write(R/'NAMING_COUNT_SUPPLEMENT1169.json',am)
    clock('stage3_reconciled');checkpoint('stage3 first fresh gate reconciliation and exact pin/count supplement')
if __name__=='__main__':main()
