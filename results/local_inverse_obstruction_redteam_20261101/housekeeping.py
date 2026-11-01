"""Lane1 documentary integration, only the two explicitly authorized handoffs."""
import json,hashlib,subprocess,datetime
from pathlib import Path
D=Path(__file__).resolve().parent; ROOT=D.parents[1]
def git(*args): return subprocess.check_output(['git','-c','pack.threads=1','-c','index.threads=1','-c','maintenance.auto=false','-c','gc.auto=0',*args],cwd=ROOT)
def pin(path):
    raw=(ROOT/path).read_bytes(); committed=git('show','HEAD:'+path)
    if raw!=committed: raise RuntimeError('handoff not ready committed '+path)
    return raw,dict(path=path,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),blob=git('rev-parse','HEAD:'+path).decode().strip(),last_source_commit=git('log','-1','--format=%H','--',path).decode().strip())
summary='''## Daily summary — November 1, 2026 (UTC), step860

We independently confirmed that a message can be decoded from its beginning even when no fixed local output window can reveal the original letter.
Two implementations and a separate checker agreed on all 140 prescribed examples, and all 21 controls and both complete physical mutants behaved as expected.
Both main runs matched exactly, but an early batch exceeded the limit on simultaneous administrative calls, so this work does not qualify as a completed independent review.
We preserved earlier failures, folded only the two authorized committed handoffs with their original provenance, and kept the research schedule unchanged.
No Eye data was accessed or readable Eye text found; work on this local decoding question now rests while the next proposed task develops a distinct deck construction.

<!-- step860 local-inverse-obstruction-redteam -->
## Step860 — universal local decoding obstruction verified; administrative resource violation

Planner remains **COMPLETED852 / NEXT_DUE857**, overdue. Status **USEFUL_PARTIAL_ADMINISTRATIVE_RESOURCE_RULE_VIOLATION**: six concurrent initial read-only administrative calls exceeded two, and initial results filename discovery was broader than the exact allowlist. All scientific stages executed successfully, but numerical/parser success does not confer whole-contract completion or cadence. No repair, reseal, rerun or follow-up is started.

|Date / Tier / ID|Question and frozen method|Result and evidence|Scope and decision|
|---|---|---|---|
|2026-11-01 /Tier1 /860-proof /new1072 /852-S2-R1|Independent all-source DIFF inverse, no-double proof and bounded two-sided output-window obstruction before852details.|Freeze7c88a6cb at22:37:35.834329Z,621.834329s after22:27:14Zstart. h greedy digits sum N followed by arbitrary K zeros: equal clock/interior wire windows but source difference NmodA. Positive lookahead, equal length and EOF addressed; A-divides-N clock-local formula on paper only. [Report](LOCAL_INVERSE_OBSTRUCTION_REDTEAM_20261101.md).|Concrete exact-solver consumer must carry source state or justify extra interface/source information. No Eye likelihood/source prior or boundary screen.|
|2026-11-01 /Tier1 /860-consumer|Chronological A/prefix-sum B/literal independent C; actual physical output -> original inverse/replay -> observer -> complete report -> entire parser -> C.|Each140rows/468events/12epsilon; all6DIFF collisions and6DIRECT separations,140inverses/replays,zero doubles.21controls pass,18semantic/incomplete+3syntax-only;13full fixed control catalogues paid. Six planned catalogues840rows/2808events/72epsilon.|Shared literal recipes/schema/parser/report assembly,one author and known expectations disclosed; B/C import no A kernel. No candidate/source grammar/unknown-key search.|
|2026-11-01 /Tier1 /860-mutants-main|Two full physical mutants with ORIGINAL inverse/source/replay expectations, both names and all three cells.|M1:26bad/114unchangedrows,84wrong source events,94action/90coordinate/90label errors. M2:64bad/76unchanged,234source/action/226coordinate/226label errors. All12epsilon retained each,zero doubles. Both cold/main A/B seven streams225606bytes/side match whole-byte AND semantics, B absent-storage seals before comparison.|Original-source replay fails26/64rows while recovered-wrong-source replay passes; replay alone insufficient. No statistical/passive discrimination.|
|2026-11-01 /Tier1 /860-budget-runtime|Six actual+EIGHT additional unused equivalents before science; four spent+TWICE two remaining+eight unused+all fixed before main.|1110initial/1140premain/990final conservative inclusiveCPU, below1200.149644instrumentedocc/41511114coord/13995045scalar/21411028bytes; full final conservative410000occ/65.4Mcoord/77Mscalar/220MB.10/10owned children collected incl probe-15;3.159976childCPU/.241898supervisorCPU. No scientific failure or unrun stage.|All component caps retained. Byte counter coalesces read/hash; explicit separate-pass literal bound2793880<ORIGINAL3M was within prepaid full allowance; no cap expansion/refund. Initial six-call administrative resource violation withholds whole-contract/cadence credit.|
|2026-11-01 /Tier1 /860-history|Only after own22:37:46.719631 numerical seal read852named proof/note/compact receipts; no historical kernels or ignored bulk.|90/90normalized fields agree,zero discrepancies. Different schemas225606vs85905S2bytes and source-event84/234vs source-row26/64units retained.852diagnostic6.4M/640MB versus original6M/600MB BEFORE-main audit qualification unchanged.|Preserve838/845partial,857third-parser-bound partial,856/859required-control failures. No861/862read/dependency/await.98%+equivalence unchanged/unused; no Eye/private/historical-answer access,weights/bits/source prior/Tier2/recovery/cadence credit.|
|2026-11-01 /Tier1 /860-housekeeping|Fold ONLY committed858/859verbatim with SHA256/blob/last-source-commit provenance,delete only those pending files; qualify858worker shorthand from committed44e2490e.|858catalogue-only2<6novelty shortfall remains unstarted; its initial THREE simultaneous admin calls exceeded two, distinct from our SIX.859first-lawful-control undefined accounting variable remains failed,0/19faults and416pilot/mutants/mains unrun. Other prior folds not repeated.|Five-sentence brief,short README,existing map history and required checks; AGENTSunchanged. DIFF/local-inversion work rests absent a NEW concrete consumer.|
|860-U1 /unstarted rank1|Develop858Fano point/line character counterexample into a complete budgeted83-label deck proof/control protocol.|UNSTARTED.|Single proposed next task; no extension or scientific launch here.|
|860-U2 /unstarted rank2|Specify858legal physical-site swap connectivity invariant/path certificate before enumeration.|UNSTARTED.|New direction required.|
|860-U3 /unstarted rank3|Name an existing deck solver consumer of character-only versus ordered observations.|UNSTARTED.|Audit a concrete interface before general work.|
|860-U4 /unstarted rank4|Audit nilpotent transitive83-site novelty against the prime observable-register theorem.|UNSTARTED.|No newness claim from a renamed premise.|
|860-U5 /unstarted rank5|Audit positive source relations for exact overlap and a fully funded literal domain.|UNSTARTED.|No reduced-domain rescue or decoder rebuild.|
|860-U6 /unstarted rank6|Revisit source-state substring interfaces only for a NEW named consumer that changes a decision.|UNSTARTED; rest otherwise.|No third856/859decoder retry.|

'''
ledger=ROOT/'notes/IDEAS.md'; existing=ledger.read_bytes()
marker=b'<!-- step857 passive-additive-membership-redteam -->'
if marker not in existing: raise RuntimeError('expected prior summary boundary')
retained=existing[existing.index(marker):]
folds=[]; folded=[]
for step in (858,859):
    path=f'notes/pending/step{step}_IDEAS_ROWS.md'
    raw,meta=pin(path); folds.append(meta)
    wrapper=(f'\n\n## Step860 fold of committed step{step} handoff — verbatim\n\n'
             f'Original source `{path}`, SHA256 `{meta["sha256"]}`, Git blob `{meta["blob"]}`, last source commit `{meta["last_source_commit"]}`. The following source bytes are retained verbatim, including historical relative links and qualifications.\n\n').encode()
    folded.append(wrapper+raw)
qualpath='results/marathon49_20261101/DELIVERY_QUALIFICATION.md'; qraw,qmeta=pin(qualpath)
qualification=('\n\n### Step858 worker-shorthand qualification (committed administrative record)\n\n'
 'The preceding unchanged handoff says "One serial worker". The committed [administrative concurrency qualification](../results/marathon49_20261101/DELIVERY_QUALIFICATION.md), commit `44e2490e8f2968b647fb7b1b3fe9e741283e69ab`, records initial read-only batches of THREE concurrent administrative calls, above the requested two. No whole-run two-process compliance is claimed; scientific screens were unselected/unrun. Its 2/2 supervised probe/audit collection and 700.304276 conservative CPU seconds are retained. This is distinct from step860\'s SIX-call initial batch and grants neither run completion/cadence.\n\n'
 f'Qualification source SHA256 `{qmeta["sha256"]}`, blob `{qmeta["blob"]}`. For the unchanged step859 relative handoff link, the integrated [report](DIFFERENTIAL_SUBSTRING_CANDIDATES_REBUILD_20261101.md) remains authoritative.\n').encode()
new=summary.encode()+retained+b''.join(folded)+qualification
for step in (858,859):
    raw=(ROOT/f'notes/pending/step{step}_IDEAS_ROWS.md').read_bytes()
    if new.count(raw)!=1: raise RuntimeError('verbatim fold duplicate/missing')
ledger.write_bytes(new)
for step in (858,859): (ROOT/f'notes/pending/step{step}_IDEAS_ROWS.md').unlink()
(D/'FOLD_PROVENANCE.json').write_text(json.dumps(dict(folds=folds,qualification=qmeta,verbatim=True,other_pending_folds=[]),sort_keys=True,indent=2)+'\n')
readme='''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** The [independent local decoding review](notes/LOCAL_INVERSE_OBSTRUCTION_REDTEAM_20261101.md) confirms that exact decoding from a message's beginning does not imply a bounded local plaintext inverse. All 140 prescribed examples, 21 controls and two full physical mutants pass their numerical contracts; both main runs match in every byte and semantic field.

**Step860 remains qualified partial work.** Its initial six simultaneous administrative calls exceeded the limit of two. This prevents whole-contract completion and cadence credit, despite the valid proof and numerical evidence. All 10 owned children were collected; the conservative inclusive CPU charge is 990 seconds. The exact solver must carry source state or justify extra interface information.

Planner remains **COMPLETED852 / NEXT_DUE857**, overdue. Preserve step857's third-parser-bound failure, steps856/859's required-control failures, step854's mutant/helper qualifications, step851's reserve/preparation failure and step852's controller qualification. Only committed858/859 handoffs were newly folded verbatim, with858's administrative concurrency qualification beside its original shorthand.

No Eye data, family weights, recovered bits, source prior, Eye likelihood, Tier2 or recovery credit. The 98% plus proven-equivalence gate is unchanged and unused; AGENTS is unchanged. Local inversion work rests absent a new concrete consumer.

NEXT: Develop the unstarted Fano point/line deck counterexample into a complete budgeted proof-and-control protocol.
'''
(ROOT/'README.md').write_text(readme)
mapfile=ROOT/'data/research-map.json'; data=json.loads(mapfile.read_text())
data['history'][:0]=[
 dict(date='2026-11-01',summary='Step860/new1072/852-S2-R1 USEFUL_PARTIAL_ADMINISTRATIVE_RESOURCE_RULE_VIOLATION. Independent proof and entire physical A/B/C consumer frozen7c88a6cb at22:37:35.834329Z,621.834329s after22:27:14Zstart, before852detailed S2 proof/code/receipts. For arbitraryN>A>=2,A not divide N, h greedy bdigits sumN then arbitraryKzeros give equal-clock interior output suffixes and unequal source states; bounded two-sided output-only inverse impossible even with supplied key/clock/length/EOF/positive lookahead. Reset-prefix inverse/re-encryption/no-doubles all-source; A-divides-N local formula paper only. Exact solver must carry source state or justify additional interface/source premise. Full140rows/468events/12epsilon per catalogue; all6DIFF collisions/6DIRECT separations and inverses/replays pass,zero doubles.21controls pass,18semantic/incomplete+3syntax-only;13full fixed-work control catalogues paid. Two full physical mutants:M1 26bad/114unchangedrows,84source/94action/90coordinate/90label event errors;M2 64bad/76unchanged,234source/action/226coordinate/226label errors;all12epsilon retained and source-replay failures26/64 despite wrong-recovered-source replay passing. Cold/full main A/B seven streams225606bytes/side match whole-byte and semantics, B absent-storage seals first. Initial14equivalent1110CPU and stronger16equivalent1140CPU/610000occ/95.4Mcoord/102Mscalar/250MBfund every component; final six+all fixed990CPU/410000occ/65.4Mcoord/77Mscalar/220MB,8reservesunused. Instrumented149644occ/41511114coord/13995045scalar/21411028bytes; byte read/hash counter coalescence qualified, separate-pass literal bound2793880<ORIGINAL3M prepaid catalogue cap.10/10ownedchildren collected incl probe-15,3.159976childCPU/.241898parentCPU;0scientific failures/retries/unrun stages. BUT initial SIX concurrent read-only administrative calls exceeded maximumTWO; initial results filename discovery broader than exact allowlist; no whole-contract resource completion or cadence. After own22:37:46.719631seal,90/90normalized852S2fields agree,no historical kernels/ignored bulk, schemas and event/row units distinguished. Preserve852controller6.4M/640MB vs original6M/600MBbefore-main qualification,838/845partial,857parser-bound partial,856/859control failures. PlannerCOMPLETED852/NEXT_DUE857 unchanged/overdue; no Eye/private/historical-answer/other-clone write/861-862dependency,weights/bits/source prior/Tier2/recovery/cadence credit.98%+equivalence unchanged/unused;DIFF/local-inversion rests absentNEWconcreteconsumer. Report notes/LOCAL_INVERSE_OBSTRUCTION_REDTEAM_20261101.md.'),
 dict(date='2026-11-01',summary='Step860lane1 folds ONLY ready committed858/859handoffs VERBATIM with originalSHA256/Gitblob/last-source-commit provenance,then deletes those two pending files.858CATALOGUE_ONLY_PARTIAL_NEWNESS_SHORTFALL2<6,all screens unselected/unrun; original one-serial-worker shorthand retained but explicitly qualified by committed44e2490e DELIVERY_QUALIFICATION:initial THREE concurrent read-only admin calls exceededTWO,2/2supervised probe/audit and700.304276CPUretained,no whole-run resource/cadence claim.859first lawful route fails undefined accounting variable afterC;960tupleoracle but0/19faultcontrols/416pilot/mutants/mains, no repair/rebuild.855/856already folded857,852/853already854,849/850already851; no other fold or861/862read/await/dependency. Five-sentence daily brief,shortREADME,existingmap history/checks;AGENTSunchanged. Own860SIX-call administrative violation distinct and preserved, no entire-contract/cadence credit.')]
mapfile.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
# Keep raw original source objects and UTC separate from any later rebase IDs.
freeze=ROOT/'results/local_inverse_obstruction_redteam_20261101/FREEZE.json'; f=json.loads(freeze.read_text()); commit='7c88a6cbce67b26965c0848d5efac09272a39e57'
rawcommit=git('cat-file','commit',commit)
sources=[]
for name,sha in f['source_sha256'].items():
    path=str(D.relative_to(ROOT)/name); blob=git('rev-parse',commit+':'+path).decode().strip()
    raw=git('cat-file','blob',blob)
    if hashlib.sha256(raw).hexdigest()!=sha: raise RuntimeError('original blob mismatch')
    sources.append(dict(path=path,blob=blob,bytes=len(raw),sha256=sha))
(D/'SOURCE_PROVENANCE.json').write_text(json.dumps(dict(original_freeze_commit=commit,raw_commit_sha256=hashlib.sha256(rawcommit).hexdigest(),raw_commit_bytes=len(rawcommit),original_utc=f['seal_utc'],source_blobs=sources,rebase_lineage=[]),sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(folds=folds,map_nodes=len(data['nodes']),history_added=2,scientific_sources_changed=False),sort_keys=True))
