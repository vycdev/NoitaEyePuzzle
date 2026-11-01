"""Stop-only delivery: stat/hash, compact receipts, exact committed handoff folds.

Never parses report.json/parsed.json, never imports or invokes scientific kernels.
"""
import json,hashlib,subprocess,datetime,math
from pathlib import Path
D=Path(__file__).resolve().parent;REPO=D.parents[1]
FREEZE='0d759f3b7e59cce5c0cd46a78d0d95bbe9cc6d02'
def read(n):return json.loads((D/n).read_text())
def put(n,x):(D/n).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def git(*args):return subprocess.check_output(['git','-c','pack.threads=1','-c','index.threads=1','-c','maintenance.auto=false','-c','gc.auto=0',*args],cwd=REPO)
def main():
    now=datetime.datetime.now(datetime.timezone.utc).isoformat()
    names=['graph','path','physical','inverse','observer','decision','report','parsed','C','witness','metadata']
    sizes={k:(D/'generated/coldA'/(k+'.json')).stat().st_size for k in names}
    total=sum(sizes.values());assert total>30000000
    cert=read('generated/coldA/C.json');assert cert['verdict']=='PASS'
    supervision=read('SUPERVISION.json');assert len(supervision)==3 and all(r['collected'] for r in supervision)
    child=sum(r['child_cpu'] for r in supervision)
    meter=read('generated/coldA/meter.json');assert meter['calls']=={'parser':1,'C':1}
    status={'status':'FAILED_REQUIRED_COMPONENT_LIMIT_COLD_A','UTC':now,'freeze_commit_original':FREEZE,
      'failed_assertion':"sum(all11stream_bytes)<=UNIT['serialize'][3]",'allowed_bytes':30000000,'actual_stream_bytes':total,
      'excess_bytes':total-30000000,'stream_bytes':sizes,'C_before_failure':cert,'calls_before_failure':meter['calls'],
      'controls':{'total':36,'parser_calls':36,'C_calls':33,'syntax_only':3,'all_expected_outcomes_passed':True},
      'unrun':['coldB','PILOT_COMPARE','M_identity full','M_pre full','POSTPILOT_AUTHORIZATION','mainA','mainB','MAIN_COMPARE',
        'step862 detailed note/theorem/arithmetic/controls/compact normalized comparison'],
      'no_repair_retry_reseal_or_rescue':True,'additional_unused_reserves':8,'sealed_full_catalogues':0,
      'historical_comparison':'NOT_AUTHORIZED_AFTER_REQUIRED_STOP; only allowed committed handoffs folded administratively',
      'preparation_failure':'directory symlink interpreter command exit126 before Python; retained, fixed-work charged',
      'input_scope_qualification':'initial ledger regex/tracked filename discovery broader than narrow exact-path request; no detailed862kernels,864/865content,Eye/private/raw/truth/scratch opened',
      'CPU':{'full_failed_catalogue_fee':90,'all48fixed_slots_fee':67.5,'fixed_delivery_fee':130,
        'all_measured_child_cpu_extra':child,'conservative_inclusive_seconds':math.ceil(287.5+child)},
      'collection':{'owned_children':3,'collected':3,'probe_exit':-15,'scientific_worker_failures':1,'descendants':0,
        'relaunches':0,'administrative_preparation_failure_exit':126},
      'cadence':'COMPLETED852/NEXT_DUE857 unchanged; no accepted completion','readable_Eye_text':False}
    put('FAILURE.json',status)
    # Keep exact current committed pending bytes; reject any uncommitted handoff.
    provenance=[];folds=[]
    for step in [861,862]:
        rel=f'notes/pending/step{step}_IDEAS_ROWS.md';p=REPO/rel;b=p.read_bytes();committed=git('show','HEAD:'+rel)
        assert b==committed,rel
        blob=git('rev-parse','HEAD:'+rel).decode().strip();last=git('log','-1','--format=%H','--',rel).decode().strip()
        item={'source':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob':blob,'last_source_commit':last,
          'raw_commit':git('cat-file','commit',last).decode(),'fold':'verbatim; preserve omitted controls, invalid main authorization and filename qualification'}
        provenance.append(item)
        folds.append(f"\n<!-- step863 verbatim committed step{step} -->\n## Administrative fold of step{step}\n\nSource `{rel}`; SHA256 `{item['sha256']}`; Git blob `{blob}`; last source commit `{last}`. The following handoff is copied verbatim. This is administrative provenance, not an independent review or acceptance of its claims.\n\n"+b.decode()+"\n")
    put('FOLD_PROVENANCE.json',provenance)
    own=read('FREEZE.json');source=[]
    for p in own['source_pins']:
        rel=str((D/p['path']).relative_to(REPO));source.append(dict(p,git_blob=git('rev-parse',FREEZE+':'+rel).decode().strip()))
    put('SOURCE_PROVENANCE.json',{'freeze_commit_original':FREEZE,'raw_commit':git('cat-file','commit',FREEZE).decode(),
      'source_objects':source,'preservation':'source bytes, raw original commit/UTC/object IDs retained; any rebase mapping appended separately'})
    ledger=REPO/'notes/IDEAS.md';body=ledger.read_text();assert '<!-- step863 legal-action-connectivity-redteam -->' not in body
    old=body.index('<!-- step860 local-inverse-obstruction-redteam -->')
    top='''## Daily summary — November 1, 2026 (UTC), step863

We independently proved when a fixed reading position gives an action that prevents repeated neighbouring symbols and how every legal action can be reached by legal swaps.
The full first catalogue passed its independent checker on all 7,980 artificial messages, and all 36 controls behaved as expected.
Writing that catalogue exceeded its frozen storage component, so we stopped before the second catalogue, full faults or main runs and did not complete the independent review.
We preserved the earlier omitted controls and invalid main approval, folded only the two authorized committed handoffs with their provenance, and left the research schedule unchanged.
No Eye data was accessed or readable Eye text found; the next proposed task is to design a new independently audited accounting contract before another complete review.

<!-- step863 legal-action-connectivity-redteam -->
## Step863 — legal action connectivity proved; required component failure stops first pilot

Planner remains **COMPLETED852 / NEXT_DUE857**, overdue. Status **FAILED_REQUIRED_COMPONENT_LIMIT_COLD_A**. Freeze `0d759f3b` preceded every physical result; all36controls and the full coldA parser/C reconstruction passed, but all11stream writes total35,023,988bytes exceeded the ORIGINAL30,000,000byte serialization component. No repair/retry/reseal, component transfer, global-slack rescue or dependent scientific run follows. No completed independent review or cadence credit.

|Date / Tier / ID|Question / frozen method|Result / evidence|Scope and decision|
|---|---|---|---|
|2026-11-01 /Tier1 /863-proof /862-R1|Independent universal fixed-reader domain-action proof before862details.|Legal iff U^-1(r_a) outside R; nonempty legal graph connected with path<=N-1; (N-A)(N-1)! vertices, degree C(N,2)-A, independent full-menu Cartesian product. N1/A=N empty, N2/A1 singleton. [Report](LEGAL_ACTION_SWAP_CONNECTIVITY_REDTEAM_20261101.md).|No mixing, ciphertext-conditioned connectivity, coupled prior/fixed cycle type, variable readers or inverse convention extension. Full native source-bank injection/no-double proof; no Eye evidence.|
|2026-11-01 /Tier1 /863-coldA|Independent image-array A and third inverse-matching/BFS/dictionary C, full original inverse/replays/copies/reset and entire strict parsed report.|C verifies1740vertices/1132legal/608rejected/24324candidates/6866edges/8components/1136paths;7980rows/11400primaryevents/1140epsilon,0source/replay/rule/double failures. All7980rows unchanged. C success precedes worker's serialization-size assertion; NO sealed catalogue receipt.|B token/matching implementation is frozen but full coldB/mainB UNRUN. No whole-byte/semantic A/B match claimed.|
|2026-11-01 /Tier1 /863-controls|All semantic and boundary controls actually traverse parser/C, prospectively correcting861omission within this independent task.|36/36expected outcomes:33parser+C calls,3syntax-only. Lawful zero-size, A=N, N1, singleton, epsilon and zero/unchanged, plus true cap0 INCOMPLETE branch with0constructors, all explicit receipts. Faults include graph/path/endpoint/inverse, actual reset/action/order, omitted/duplicate/all-empty rows and forged witness/verdict/summary/completion.|861historical empty/cap0 omission and invalid numerical-main authorization stay unchanged. Small controls do not substitute for either full mutant.|
|2026-11-01 /Tier1 /863-stop|Whole frozen component book, six actual+eight ADDITIONAL reserves and prospective16equivalent gate.|Initial/static16eq+fixed forecast4,978,000occ/253,500,144coords/482,750,096scalar/3.275GB/1637.5CPU passes on paper. ACTUAL first stream writes35,023,988>30,000,000, excess5,023,988. Static checker therefore insufficient as a complete construction-to-output bound. Failed full unit and ALLfixed fees retained.|ColdB/pilotcompare/bothfullmutants/postpilot/mainA/mainB/maincompare/historical862normalizedreview UNRUN by mandatory rule. Eight reservesunused. No receipt or cap change.|
|2026-11-01 /Tier1 /863-runtime-scope|Serial administrative calls, one science child at a time, unchanged754bootstrap/absolutePython12 -I-S-B, one-thread, no inheritedOWNtimers.|3/3ownedchildren collected incl probeSIGTERM-15 and failedcoldA; no descendants/relaunches. Conservative inclusive300CPUseconds includes full failed90fee+all48fixed67.5+delivery130+11.983252measuredchild extra. One pre-freeze command exit126 before Python preserved. Initial filename/text discovery broader than exact request, scope-qualified.|No detailed862sources/ignoredbulk,864/865content, Eye/private fixture/historical answers/raw/truth/scratch/other-clone writes, games/login/install/download/contact/post/process/settings/power/event logs.98%+equivalence unchanged/unused; no weights/bits/source prior/Eye likelihood/Tier2/recovery/cadence.|
|2026-11-01 /Tier1 /863-housekeeping|Fold only ready committed861/862handoffs verbatim with originalSHA256/blob/commit provenance.|861required controls omitted and numerical mains invalid, plus its filename-scope qualification, remain explicit.862handoff's claims retained as supplied, detailed independent comparison UNRUN.860own SIX-call/scope failure remains separate;858/859alreadyfolded860notrepeated.|No AGENTSgrowth or new map node; existing map history only, brief/readme/checks updated. Six followups ranked below; none started.|
|863-U1 /unstarted rank1|Design a new independently audited full-output/component accounting contract for this exact review, paying all11streams and parser/C branches before a fresh freeze.|UNSTARTED; do not repair or rerun this freeze.|Single proposed NEXT; requires new direction.|
|863-U2 /unstarted rank2|Under a future new direction, finish a full cold token/matching reconstruction and both named physical mutants with original inverse/replay.|UNSTARTED.|No copied862kernels or dropped rows.|
|863-U3 /unstarted rank3|Independently normalize862compact identities and physical/source/replay units only after qualifying own seals.|UNSTARTED.|Handoff wording is not a validated discrepancy.|
|863-U4 /unstarted rank4|Audit a concrete existing solver's use of these legal swaps before any mixing claim.|UNSTARTED.|No topology extension here.|
|863-U5 /unstarted rank5|For the exact861Fano example, specify an anchored ordered-generator observer with explicit reset/source costs.|UNSTARTED.|Preserve861control failure; no character-study restart.|
|863-U6 /unstarted rank6|Study source-state interfaces only when a NEW named consumer changes a decision.|UNSTARTED.|No third856/859decoder retry.|
'''
    assert total==35023988,total
    ledger.write_text(top+'\n'+''.join(folds)+'\n'+body[old:])
    for item in provenance:(REPO/item['source']).unlink()
    mapping=json.loads((REPO/'data/research-map.json').read_text())
    mapping['history'].insert(0,{'date':'2026-11-01','summary':
      'Step863/862-R1 FAILED_REQUIRED_COMPONENT_LIMIT_COLD_A. Independent universal legality/connectivity/path<=N-1/count-degree/full-menu product proof frozen0d759f3b before physical results or862details. All36controls pass33actual parser+C/3syntax-only, including genuine cap0 zero-constructor and complete empty branches;861omission corrected prospectively only. Full coldA C verifies1740vertices/1132legal/608rejected/24324candidates/6866edges/1136paths/7980rows/11400events/1140epsilon,zero law/source/replay/doubles. But all11stream writes35023988>ORIGINAL30000000serialization component; required STOP before coldB, fullmutants, postpilot, mains, comparisons and detailed862review. No repair/retry/reseal/slack rescue. Initial16eq+fixed static4978000occ/253500144coords/482750096scalar/3.275GB/1637.5CPU insufficient for real output bound; retain staticPASS as prospective failed accounting. Entire failed unit+all fixed paid,300conservative inclusiveCPU,11.983252measuredchildCPU,3/3children collected incl ownSIGTERM and failedcoldA,0descendants/relaunches. Pre-freeze exit126 before Python retained; initial broad filename/text discovery scope-qualified. Fold ONLY committed861/862verbatim SHA256/blob/rawcommit provenance, preserving861omitted controls/invalid numerical mains/filename qualification;860six-call/scope failure distinct, prior858/859fold not repeated. No864/865content/dependency, detailed862kernels/ignoredbulk,Eye/private/raw/truth/scratch/other-clone writes,weights/bits/source prior/Tier2/recovery/cadence credit;98%+equivalence unchanged/unused. PlannerCOMPLETED852/NEXT_DUE857 unchanged. Six followups unstarted; no topology extension. Report notes/LEGAL_ACTION_SWAP_CONNECTIVITY_REDTEAM_20261101.md.'})
    (REPO/'data/research-map.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2)+'\n')
    manifest=[]
    for p in sorted((D/'generated').rglob('*')):
        if p.is_file():
            data=p.read_bytes();manifest.append({'path':str(p.relative_to(D)),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
    put('GENERATED_MANIFEST.json',{'files':manifest,'total_bytes':sum(x['bytes'] for x in manifest),'regeneration':'REPRODUCE.md; scientific streams deterministic, meters/logs retained run-specific'})
    print(json.dumps({'status':status['status'],'actual_stream_bytes':total,'inclusive_CPU':status['CPU']['conservative_inclusive_seconds'],'manifest_files':len(manifest),'UTC':now}))
if __name__=='__main__':main()
