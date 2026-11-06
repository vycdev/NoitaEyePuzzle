"""Close the task-owned report and the side-lane pending ledger handoff."""
from bf1092_common import *
def main():
    clock('report_before');pilot=read(R/'PILOT1092.json');full=read(R/'FULLTEXT1092.json');ladder=read(R/'LADDER1092.json');rec=read(R/'RECOUNT1092.json');replay=read(R/'SEED_REPLAY1092.json');an=read(R/'ANATOMY1092.json');disp=read(R/'DISPOSITION1092.json')
    p=ROOT/'notes/BANKFIRST_20261106.md';s=p.read_text()
    intro='Only supplied synthetic prose was recovered; no unknown or Eye plaintext appeared. **BANKFIRST passes the power pilot and is FULLTEXT_RELIABLE on four fresh books.** '
    intro+='The lowest demonstrated recovering rung is **'+ladder['lowest_recovering_rung']+'**. '
    intro+=('No long-job draft, price, submission or Eye run is supported.' if not disp['draft'] else 'An unsubmitted request describes the conditional gate-first continuation.')
    s=s.replace('Only supplied synthetic prose has been recovered; no unknown or Eye plaintext has appeared. This report will be closed after the frozen benchmark and conditional crib ladder.',intro)
    table=''
    for rung in ladder['reached']:
        tr=[z for z in ladder['rows'] if z['rung']==rung and not z['wrong_crib']];wr=[z for z in ladder['rows'] if z['rung']==rung and z['wrong_crib']]
        p0=read(ROOT/tr[0]['call']['input']['path']);literal=sum(v>=0 for body in p0['crib'] for v in body)
        table+=f'|{rung}|{literal}|{ladder["recoveries"][rung]}/{len(tr)}|'+', '.join(f'{z["seconds"]:.3f}' for z in tr)+'|'+', '.join(f'{z["status"]} in {z["seconds"]:.3f} s' for z in wr)+'|\n'
    section='''The crib ladder follows KL, keeps the passages and fork constraints, and supplies no language prior or true deck/readers/actions. The results are:

|Rung|Literal positions|Exact or qualifying recoveries|True-call seconds|Other-book wrong crib|
|---|---:|---:|---|---|
'''+table+'\n'
    for rung in ladder['reached']:
        aa=[z for z in an['rows'] if z['name'].startswith(rung+'_plant')]
        if aa:
            section+=f'{rung} static anatomy: '+ '; '.join(f'plant {z["name"].split("plant")[-1]} has {z["named_classes"]}/{z["classes"]} named classes, {z["latent_classes"]} latent classes and {z["propagated_named_positions"]} named positions after equality propagation' for z in aa)+'. These are input facts, not solver-domain counts.\n\n'
    zero=next((r for r in ladder['reached'] if not ladder['recoveries'][r]),None)
    if zero:section+=f'The frozen stop rule fires at {zero}; '+', '.join(r for r in ['P4','P2','P1'] if r not in ladder['reached'])+' are not run. No key re-encrypting a wrong crib was returned. A wrong-crib UNKNOWN would remain unresolved; it is not counted as UNSAT.\n\n'
    section+='The lowest demonstrated recovering rung is '+ladder['lowest_recovering_rung']+'. The shortest necessary crib is UNKNOWN: a 604-literal cap failure is no information-theoretic lower bound. The eyes could supply only the 151-literal P1 shape through the named menus; that rung has no demonstrated recovery here. No measured completion curve credibly prices P1 within four hours per cube. The draft prerequisite is unmet, so no resumable long-job program, kill/resume campaign, owner gate or REQUEST_DRAFT_1092_READY is built. All UNKNOWN outcomes remain censored.\n\n' if not disp['draft'] else ''
    section+='JOBQUEUE1092 keeps the running M69 package first and the unchanged 1059 Kalevala tail next; the joint solver is not inserted and has no new price. Nothing is submitted. The live M69 tree remains unopened.\n\n' if not disp['draft'] else ''
    s=s.replace('The crib ladder is pending. It starts at KL P4 (604 literals), retains all 18 passage relations and 36 fork constraints, supplies no true deck/readers/actions and uses no language prior. Every reached rung includes one other-book wrong-crib call. A zero-recovery rung stops the descent. These guaranteed-copy plants establish no source-copy claim about the actual eyes.',section+'These guaranteed-copy plants establish no source-copy claim about the actual eyes.')
    close=f'''RECOUNT1092 independently authenticates all completed call seals and counts **{rec['calls']} harness calls**, including six controlled calls and {rec['benchmark_calls']} benchmark/ladder calls. It separately recounts 14 CP-SAT solver invocations across four reduced class comparisons, 48 matching units and 96 bank-partition units. Its forward card-deck implementation independently re-encrypts **{rec['sat_characters']:,} characters in {rec['sat_witnesses']} returned SAT witnesses**. Historical plant packets add 2,054 independently replayed characters; the four fresh packets add 4,108. Recovered plaintexts, legal actions, cribs, cubes, equality classes and affine priors all verify. No completed call is repeated. UNSAT is a recounted solver result, not an external proof trace.

SEED_REPLAY1092 recreates all four fresh sources, keys and packets from pinned normalized public books and seeds in new owned storage. Its independent key sampler and forward encoder reproduce all eight packet/answer SHA values exactly. GENERATED_MANIFEST1092 commits SHA/size commitments for ignored bulk, package/compiler versions and reproduction commands. Run `bf1092_storage.py` first when recreating the task root; it creates the owned ignored bulk area without a shared ignore edit. The original reservation audit is tied to its retained local commit refs; future mutable refs cannot reproduce that historical snapshot merely by rerunning discovery.

PRESERVATION1092 authenticates the historical pins and confirms no shared file edits, protected input access, live-job tree access or submission. All own numerical helpers have returned. The Stage 5 checkpoint and final publication clock are in CLOCK1092; the measured UTC-elapsed budget includes research, controls, replay and closeout. The staged artifact-budget check and requested Git delivery are recorded separately after this report is written.

'''
    s=s.replace('Pending closeout. ',close)
    now=dt.datetime.now(dt.timezone.utc);s+='\nCloseout report checkpoint: **'+now.isoformat()+'**, **'+f'{(now-START).total_seconds()/60:.3f}'+' charged awake minutes**; hard cap remains 225 minutes.\n'
    nexttask='Extend the native bank-first propagator to latent plaintext classes and test it first on fresh P4 synthetic plants, with exact reduced-model controls.'
    s+='\nNEXT: '+nexttask+'\n';p.write_text(s)
    summary=f'Bank-first branching finds legal exact-reencryption keys for all four fresh whole-text plants in 3.44–8.82 seconds, with four selected wrong-origin refutations and both historical affine pilot recoveries. '
    summary+=f'The partial-crib ladder reaches {", ".join(ladder["reached"])} and recovers '+str(sum(ladder['recoveries'].values()))+' texts; no unknown or Eye plaintext appears and no long-job draft or slot submission is made.'
    pending=summary+'\n\n|Task ID / reference|Tier|Hypothesis or tool|Result and scope|Receipts / next|\n|---|---|---|---|---|\n'
    pending+='|BF1092_BANK / JP1088_TRANSPORT|1|Bank-role membership before readers/actions after naming fixes|FULLTEXT_RELIABLE:4/4 fresh KL exact,3.44–8.82s;4/4 selected wrong origins UNSAT;K0/4 at240s. Pilot KL1 closes15.905s,KL0 regression12.022s,K0 caps. Four class sets,48matching,96bank cases,2witnesses,4faults pass; no owner gate or Eye credit|BANKFIRST_20261106;BANKFIRST1092;FULLTEXT1092;RECOUNT1092|\n'
    pending+='|BF1092_CRIB / JP1088_TRANSPORT|1|Frozen KL crib ladder with passages and no language prior|'+str(ladder['recoveries'])+'; lowest demonstrated '+ladder['lowest_recovering_rung']+'. No qualifying short-crib long-job price/draft;M69 first,1059 tail next. Latent backend retains inherited SMT search, not native bank-first propagation|LADDER1092;ANATOMY1092;JOBQUEUE1092;NEXT:'+nexttask+'|\n'
    (ROOT/'notes/pending/step1092_IDEAS_ROWS.md').write_text(pending)
    clock('report_checkpoint')
if __name__=='__main__':main()
