"""Pre-group theory receipt and freeze; uses historical synthetic pilot only."""
from common582 import *
import collections,csv,itertools,sys
from second582 import codec
import study582 as T
def cycle_witness():
    specs=json.loads((G/'tiny_specs.json').read_text())
    # Last-output locations and the common queue suffice after the flush.
    # An edge is retained only when effective sites differ, preserving failure
    # of the deck relabelling. A reachable directed cycle refutes every finite bound.
    for k in specs:
        if not k['guard']:continue
        n=len(k['deck']);A=len(k['read']);d=k['d'];R=k['read'];s=k['spare'];invs=[]
        for U in k['actions']:
            inv=[0]*n
            for i,j in enumerate(U):inv[j]=i
            invs.append(inv)
        # Independently reconstruct actual states after an isolated fork and d common letters.
        for common in itertools.product(range(A),repeat=d):
            def state(seq):
                D0=k['deck'][:];q=[-1]*d;last=-1
                for a in seq:
                    site=R[(a+sum(x+1 for x in q if x>=0))%A]
                    if D0[site]==last:site=s
                    last=D0[site];old=q.pop(0);q.append(a);U=k['S'] if old<0 else k['actions'][old];D0=[D0[p] for p in U]
                return tuple(q),D0.index(last)
            q,p=state([0,*common]);q2,r=state([1,*common]);assert q==q2
            if p==r:continue
            root=(q,p,r);visited=set();active={};path=[]
            def dfs(v):
                if v in active:return dict(states=path[active[v]:],closing=v)
                if v in visited:return None
                visited.add(v);active[v]=len(path);queue,p,r=v
                for a in range(A):
                    site=R[(a+sum(x+1 for x in queue))%A];x=s if p==site else site;y=s if r==site else site
                    if x==y:continue
                    inv=invs[queue[0]];nxt=(queue[1:]+(a,),inv[x],inv[y]);path.append(dict(state=v,input=a,next=nxt));z=dfs(nxt)
                    if z:return z
                    path.pop()
                del active[v];return None
            z=dfs(root)
            if z:return dict(key=k,isolated_fork=[0,1],d_common=list(common),root=root,cycle=z,scope='Concrete exhaustive-toy reachable persistent guard failure; no finite queue-only settling bound for the general guarded QT law.')
    raise AssertionError('need a cycle witness or weaken claim')
def main():
    clock('stage1_before');witness=cycle_witness();save('GUARD_CYCLE.json',witness)
    old=list(csv.DictReader((OLD/'PILOT_FEATURES.csv').open()));history={}
    import statistics
    for name in ('K0','PIPE2','PIPE4','PIPE6'):
        rs=[r for r in old if r['id']==name]
        history[name]={f:statistics.median(float(r[f]) for r in rs) for f in ('S2','E8',*[f'occupancy_{s}' for s in T.BINS])}
    save('PREDICTIONS.json',dict(historical_pilot_medians=history,late_background='For dose m, use the queue/last-location augmented 490 operator in THEORY. The exact expectation is not monotone in m. The pre-group hypothesis is lower 9–64 occupancy for TC4 -> TC6 -> K0 at fixed d, while class trapping can keep the stationary background above1/83. RAIL -> TC4 is a mechanism comparison, not a pure dose step.',zero_early_without_guard=True,zero_early_with_guard=False,state_settling_common_letters='d',output_settling_with_guard='conditional on equal last locations or both outside read; no finite queue-only bound in general',pilot_control_predictions=dict(K0_minus_null_noncommutation='nonzero; sign not constrained',RAIL4_minus_K0_early='negative',all_original_and_null_doubles=0,physical_roundtrip='exact',independent_encoder_mismatch=0,guard_bank_condition_mismatch=0)))
    protocol=dict(step=582,namespace=582000000,start_utc=START.isoformat(),cap_awake_seconds=CAP,reserve_seconds=RESERVE,synthetic_only=True,source='Unchanged548 TB3/A+BE3; nine pinned public books; EDIT_NAMESPACE582000000',cells=T.CELLS,references=T.REFS,delays=[2,3,4,5],tapes=['K0 core8','TC6 prefix6','TC4 prefix4','RAIL548 parity rails'],reader='QT: read[(a+sum(q+1)) mod A]; nonpersistent spare-bank guard exactly k0.cjs; RAIL: modulo41 even reader, no guard',emit_then_commit=True,blank_commit='S',floors=T.FLOORS,corner=dict(joint_six_floors=True,S2_inclusive=[45,95],occupancy_1_4_max=6/144,occupancy_5_8_min=8/144),eye_occupancy_rates=dict(zip(T.BINS,T.EYE)),shape='sum over five bins (group_rate-Eye_rate)^2/Eye_rate; secondary only',pilot=dict(n=16,EN=8,FI=8,base=582100000,paired_K0_and_K0_null=True,own_cell_nulls='also collected for instrument completeness; not pilot selection criteria',power=['K0 minus K0-null noncommutation exact two-sided paired sign-flip p<=.05','RAIL4 minus K0 early occupancy exact two-sided paired sign-flip p<=.05','1.5 times measured packet cost forecast for64groups*2*(kept+2references) fits research time'],failure='UNPOWERED; no main or tuning; report observed-effect80percent planning count',kills=['any double -> DOUBLES_KILL','zero joint/16 while K0>=4/16 -> FLOOR_KILL'],rank='outside-band S2 distance /50 + max(occ1_4-6/144,0) + max(8/144-occ5_8,0) + median group shape distance; ties lexicographic cell name',selection='Top3 survivors; replace third by best real-tape survivor if needed. If none real, NONE_REAL_TAPE and still run best surviving RAIL cells.'),main=dict(n=64,EN=32,FI=32,base=582200000,balanced_books='Within each language counts differ by at most1; trial%9 source assignment; alternateEN/FI',uncertainty_unit='whole nine-message group',null='548 protected detected-block common-label permutation,2048 feasibility-conditioned proposals, body histograms, opening/forks,no doubles; no mixing/uniformity claim',kills='any double; or zerojoint/64 while K0>=16/64',best_cell='among nonkilled: descending corners, descending joints, ascending median shape, lexicographic id',verdict_order=['DOUBLES_KILL','FLOOR_KILL','NULL_REACHES: own null corner rate>=cell rate including zero ties','CANDIDATE: >=7/64corners; aboveK0 and ownnull with exact one-sided paired binary sign-flip p<=.05 each; joints>=K0-.05','PARTIAL: joints>=K0-.05 AND median shape<K0 AND exact one-sided paired sign test for lower shape p<=.01; OR corner rate>K0 without significance','NONE'],none_real='NONE_REAL_TAPE supersedes overall verdict; RAIL cell results still shown',corner_interval='Clopper-Pearson95%',tape_contrasts='stronger-minus-weaker pooled-bin9–64 occupancy per group;10000 fixed-seed paired whole-group bootstrap95% per fixed d; main only where both cells kept, otherwise pilot estimates explicitly labelled',passage_loss='paired K0 passages minus cell passages,10000 whole-group bootstrap95%',report_only=['13-run','98-bit syntheticE1/W1 mask'],multiplicity='fixed selection and individual exploratory paired tests; no family exclusion or cipher SIGNAL from this synthetic comparison'),weights={'CANDIDATE':{'Context':3,'Heavy':-2,'Letter-dependent':-1},'PARTIAL':{'Context':1,'Heavy':-1},'NONE':{'Context':-1,'Letter-dependent':1},'NONE_REAL_TAPE':{'Context':-1,'Letter-dependent':1},'UNPOWERED':{},'FAILED_CONTROL':{},'NULL_REACHES':{},'DOUBLES_KILL':{},'FLOOR_KILL':{}},control_expected=dict(independent_mismatches=0,no_guard_early_equals=0,guard_condition_mismatches=0,deck_map_changes_after_flush=0,guard_early_equals='allowed only when both selected guards fire',guard_settled_output_violations='allowed exactly at differing guarded sites; count rather than assert zero'),runtime_policy='one worker, all numerical libraries1thread, inheritednice10; stop research before last25minutes; no agents')
    save('PROTOCOL.json',protocol)
    closure=json.loads((OLD/'PIPELINE_INPUT_CLOSURE.json').read_text())['files'];paths=[ROOT/q['path'] for q in closure]
    paths += [OLD/x for x in ('THEORY.md','machines548.cjs','k0.cjs','core.cjs','source.cjs','detector.cjs','counters.py','block_null.cjs','study548.py','common548.py','second548.py','PILOT_FEATURES.csv','PILOT_FULL_CARD.json','PROTOTYPES.json','PIPELINE_INPUT_CLOSURE.json')]
    paths += [ROOT/'notes/MARATHON31_DELAYED_COMMIT_20261030.md',ROOT/'results/lf4_k0_fresh_replication_20261030/encoders.cjs',ROOT/'results/lf4_k0_fresh_replication_20261030/tc109.cjs',ROOT/'results/lf4_k0_fresh_replication_20261030/lf_generate.cjs',ROOT/'results/lf4_k0_fresh_replication_20261030/k0_generate.cjs']
    save('INPUTS.json',dict(files=[pin(p) for p in sorted(set(paths))],owned_paths=['results/queued_reader_tape_grid_20261030/','notes/QUEUED_READER_TAPE_GRID_20261030.md','notes/IDEAS.md','README.md','research map generated by script','notes/pending/*_IDEAS_ROWS.md administrative delivery fold only'],forbidden_running_steps=[547,552,554,555,573,581],safety='No Eye body, private fixture, historical answer or forbidden running-step output; no other-process intervention, downloads, settings or external posts. Historical548 and completed570 only.'))
    seal('STAGE1_FREEZE.json');clock('stage1_checkpoint')
if __name__=='__main__':main()
