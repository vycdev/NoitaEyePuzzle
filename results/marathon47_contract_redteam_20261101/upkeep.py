"""Lane1 ledger/map bookkeeping, never scientific reconstruction."""
import hashlib
import json
import os
from pathlib import Path

D = Path(__file__).resolve().parent
ROOT = D.parents[1]
os.environ['TMPDIR'] = str(D/'generated/tmp')
os.environ['XDG_CACHE_HOME'] = str(D/'generated/cache')
ledger = ROOT/'notes/IDEAS.md'
pending = ROOT/'notes/pending/step846_IDEAS_ROWS.md'
provenance = json.loads((D/'PENDING846_PROVENANCE.json').read_text())
raw = pending.read_bytes()
assert hashlib.sha256(raw).hexdigest() == provenance['original_sha256']
old = ledger.read_text()
assert '<!-- step848 independent-stack-reciprocity -->' not in old
old = old.replace('## Daily summary — November 1, 2026, step845',
                  '## Previous daily summary — November 1, 2026, step845', 1)
prefix = '''## Daily summary — November 1, 2026, step848

We independently rebuilt an encoder that stores bits on a stack and checked which of two state-update rules lets a second transform undo a whole message.
All 492 fixed examples passed both complete cold runs and both separate main runs, with every saved report and consumer result agreeing.
Twenty small fault checks and four full physical fault catalogues were detected, while ten lawful control routes were accepted.
The stack versions differed in 36 pairs, and the deliberately nonreciprocal rule failed to undo itself in 24 examples; extra final-state checks explain four historical count differences.
No Eye data was used or readable text found, and both research tracks now rest until a concrete use changes a conclusion.

<!-- step848 independent-stack-reciprocity -->
## Step848 — independently rebuilt stack and reciprocity contracts

Planner acceptance: **cadence completed846 / nextdue851**;845remains partial.
848is a substantive independent REPLICATION_COMPLETE audit eligible for further credit, not an automatic cadence change or historical845main promotion.

|Date / Tier / ID|Question and frozen method|Result and evidence|Scope and decision|
|---|---|---|---|
|2026-11-01 /Tier1 /848-proof /new1044 /845-R1|Independently derive both contracts before845scientific code/detailed proof/bulk; only published note then exact constant recipes.|Paper1fffec63 at19:06:03Z,77s after19:04:46start. Nonzero increments/supplied inverse, unbounded distinguishable residuals versus <=3NB1, full-state copy; GOOD invariant state path and BAD100→110→101 with separate inverse. Full freeze c07adf9b at19:14:43Z. [Report](MARATHON47_CONTRACT_REDTEAM_20261101.md).|REPLICATION_COMPLETE BOTH contracts; known outcomes/one author/shared schema-renderer-parser-C, algorithmic independence only. No historical executable used;849/850not read/awaited/dependencies.|
|2026-11-01 /Tier1 /848-domain|Entire845domain retained, producer Cartesian expansion versus separate radix consumer recipes.|260S1/130FULL-B1pairs and232S2/116GOOD-BADpairs; cells7/3,83/27,83/30; both names,12epsilon rows/screen, all zero/unchanged/source-reset-name companions. Full IDs include entire source.|No smaller rescue domain; naming covariance is not a null. External length/reset/naming/framing/full entering stack and unbounded storage charged; source law/full83occupancy/mod101/arbitrary-copy assumptions unpaid.|
|2026-11-01 /Tier1 /848-rebuild|Linked arena forward/sentinel inverse A; reverse-prefix cancellation/state derivation B; top-first-string/literal-table/candidate-inverse C. B storage absent, no A reads.|Cold A/B and unchanged main A/B each cover all492rows; ten full semantic/decision/report/parsed/consumer streams235170bytes match in each comparison, sealed before comparing. S136/130wire contrasts,6/cell-name; S2116/116GOOD reciprocal,24/116BAD obstructions,100witness6/6.|Four full lawful routes per screen complete; no845main/cadence regrading. Source reciprocity is not a wire involution; no general classifier.|
|2026-11-01 /Tier1 /848-controls|Actual constructor→supplied inverse/replay→observer→decision→completeMarkdown→ENTIREparser→separateC.|10lawful empty/zero/unchanged/covariant/capped-INCOMPLETE accepted;20wire/inverse/replay/state/image/verdict/summary/omission/duplicate/format faults rejected. Supplied capped-status route retains full rows, not an OS-timeout simulation; owned probe separately interrupted/collected.|Interface/schema faults earn interface credit; no false physical sensitivity credit or unexpected required-control failure. C checks every expected8fields after omission/mismatch.|
|2026-11-01 /Tier1 /848-mutants|TWO full physical mutant catalogues PER screen, entire prescribed domain retained.|S1complement-push84wire/source differences+24state-only=108mismatches/152unchanged; bottom-pop36/224. S2GOOD-as-BAD60physical+32state-only=92/140; transformed-input BADinverse24/208. All12empty rows unchanged/mutant;2080S1/1856S2field comparisons plus every summary/observer check;0integrity errors/doubles.|Actual law/source changes, not exceptions/metadata. Every required physical sensitivity and lawful pilot/main/rebuild passed.|
|2026-11-01 /Tier1 /848-accounting|Fresh prelaunch full schedule and EIGHT reserve equivalents, never six; every recipe/forward/inverse/replay/second carrier/C and revisit paid.|4400constructions/catalogue; three summaries ×(246law+246name)=1476pair visits<2500component cap. Prelaunch53000constructions/8900000labels/510CPU; valid postpilot42560/5407224/401.140997CPU plus all other caps pass BEFORE main. [Authorization](../results/marathon47_contract_redteam_20261101/MAIN_AUTHORIZATION.json).|No binding component, budget, CPU, required pilot/mutant/main failure or postpilot scientific repair.845500-vs738failure retained as historical partial.|
|2026-11-01 /Tier1 /848-history|Only after own full science seal19:15:53Z read exact845PROOFS/compact counts19:16:14Z.|Proofs/lawful/physical failure counts agree. Raw56comparisons:52equal/4unequal due final-state-only24S1/32S2rows; sealed984row classifications explain discrepancies. Initial delivery assertion assumed identical totals, failed19:17:45Z, retained; receipt writer corrected to report unequal totals.|No scientific frozen file/outcome/gate altered or relaunched; administrative failure disclosed separately. Work/field schemas differ, no byte/counter identity claim across implementations.|
|2026-11-01 /Tier1 /848-runtime|One serial science worker,one-thread libs,absolute unchanged754boot/Python-I-S-B,non-login pipes,timers disabled,entry/faulthandler,local tmp/cache.|30360source/physical constructions,2485296scientific coordinate charges+300000admin=2785296inclusive;245104transitions,10174pairs,30816record visits,98354checks,0incidences/graphs.1.593951measured own-childCPU/321.593951conservative inclusive(round322);7/7science/probe children collected incl ownedSIGTERM/exit23;0stalls/science relaunches.|Exact generated bulk1689474bytes with manifest; conservative science2245746bytes+30MBadmin. All comparisons/delivery/map/tests/Git provisioned. No Eye/private/historical-answer,package/download/game/login/contact/post,other-clone write,unrelated-process/system/power/event-log action.|
|2026-11-01 /Tier1 /848-admin|Lane1 fold only already committed846handoff, retaining original hash/blob/commit/text and failed pre-physical preflight/reseal.|Planner accepts completed846/nextdue851;847already folded845not recreated. IDEASfive-sentence brief/README/map upkeep and required staged artifact/whitespace/map/tests. AGENTSunchanged.|845partial and historical810/822/823/824/827/829/834/835/838/840/841/842/843/844qualifications preserved. No family weight/bits/source likelihood/passive identifiability/Tier2/recovery credit;98%+equivalence gate unchanged/unused.|
|848-U1/unstarted rank1|Find a concrete existing cipher-family consumer whose conclusion changes when entering state or source-versus-wire reciprocity is charged.|UNSTARTED; best next. Committed summaries only until separately directed.|Both extension tracks rest absent such a consumer.|
|848-U2/unstarted rank2|Bounded-length retrieval memory lower bound for a specified interface.|UNSTARTED.|No automatic stack extension.|
|848-U3/unstarted rank3|Justified natural stack-source law with a falsifiable passive prediction.|UNSTARTED.|Requires concrete consumer; no likelihood credit here.|
|848-U4/unstarted rank4|Price non-reset entering-stack transmission in a selected protocol.|UNSTARTED.|No free checkpoint/copied-paragraph assumption.|
|848-U5/unstarted rank5|Source-versus-wire reciprocity interoperability in a named finite interface.|UNSTARTED.|Do not implement850general decision problem.|
|848-U6/unstarted rank6|Bit-complexity/storage cost model when a concrete conclusion depends on it.|UNSTARTED.|No OS/power experiment.|

## Step848 fold of already committed846handoff

Original846handoff follows verbatim, SHA2567631a89f8e18414d8f091cf2117c1a2f0a9aed090f58f233487262cee4c8a5ca, Gitbloba12293b73367afbfa35a94d2d809d340390fdcf3, last source commit0399a4b4f88834a80d1bd2abaf4ed34ddeaf6e2c; repository-relative paths retained exactly.

'''
suffix = '''

Step848 planner disposition: the846recommendation is accepted as **COMPLETED846 / NEXT_DUE851**. Preserve its72235606paper, initial pre-physical failed identity preflight and df49b285reseal;844stays failed and845stays partial. No847handoff recreated and no849/850work inspected or awaited.

'''
ledger.write_text(prefix+raw.decode()+suffix+old)
pending.unlink()

readme = '''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** [Step848 independent audit](notes/MARATHON47_CONTRACT_REDTEAM_20261101.md) completes both synthetic stack and reciprocity contracts. All492fixed rows pass coldA/B and unchanged mainA/B; each comparison matches ten complete streams/235170bytes. The stack companions differ in36/130pairs; GOOD is reciprocal in116/116rows, while BAD fails in24/116with100→110→101.

All10lawful control routes,20small fault checks and four full physical mutants pass their declared outcomes. Mutant wire/source failure counts84/36and60/24agree with845; additional final-state checks add24/32rows to the first mutants. Raw historical comparisons retain52agreements/four differences and one delivery assertion failure, without scientific repair. Correct eight-equivalent reserve accounting authorizes both mains:30360physical/source constructions,2785296inclusive coordinate charges,322conservative CPU seconds,7/7owned science/probe children collected.

The encoder pays external length/reset/framing/naming and unbounded stack storage; copied blocks require identical full entering state. Source reciprocity is not a wire involution. Neither contract supplies natural-source likelihood, full83occupancy, mod101prediction, passive identifiability, family weights/bits, Tier2or recovery credit. The98%plus proven-equivalence gate is unchanged and unused. Both extension tracks rest unless a concrete consumer changes a conclusion.

Planner accepts [846](notes/FIXED_MASK_CAPACITY_REDTEAM_20261101.md) as **cadence completed846 / nextdue851**, retaining its initial pre-physical failed preflight/reseal. Its committed handoff is folded with original provenance;847was already folded and is not recreated. [845](notes/MARATHON47_20261101.md) remains **USEFUL_PARTIAL / REQUIRED_COMPONENT_BOUND_STOP**,500versus738pair visits, no historical main or cadence promotion.849/850work was not read or used.

Preserve842required-reserve block/component-label miss,844failed pilot/18copy-IDmismatches,843paid framed interface,841external framing/nonconcatenation,840initial failure/reseal/guards,838failed pilot,835qualified partial,834shared_split exception,829original failure/prepilot repair/six-newscope,827frozen1188versus1494,823/824native aggregateNOT_RUN,822PILOT_TOO_SLOWand810miss. AGENTSdoes not grow.

NEXT: Identify a concrete cipher-family consumer whose conclusion changes after charging full entering state or distinguishing source from wire reciprocity; otherwise leave both extensions resting.
'''
(ROOT/'README.md').write_text(readme)
map_path = ROOT/'data/research-map.json'
data = json.loads(map_path.read_text())
summary = ('Step848/new1044/845-R1 REPLICATION_COMPLETE independent synthetic stack and reciprocity audit. '
           'Paper1fffec63 at19:06:03Z before exact845constant recipes/detailed proof/code; full freezec07adf9b at19:14:43Z before science. '
           'Entire260S1+232S2domain/both names/epsilon/zero/unchanged retained; linked-arena A, reverse-prefix B, independent string-table candidate-inverse C and radix recipe expansion. '
           'Four lawful full routes per screen complete; cold/main ten-stream235170byte matches after seals;20fault rejections/10lawful control accepts; supplied INCOMPLETE status uses full rows, actual owned interruption separate. '
           'Two full mutants/screen: physical84/36and60/24, additional final-state-only24/32on first mutants, all empty/unchanged rows retained. '
           'S136/130contrasts, GOOD116/116reciprocal, BAD24/116obstructions/100witness6contexts. Correct8-equivalent prelaunch53000constructions/8900000labels/510CPU and postpilot42560/5407224/401.140997CPU forecasts pass all components;1476law+name pair visits/catalogue explicitly pay all3summaries. '
           '30360physical/source constructions,2785296inclusive label charges,321.593951conservative CPU(round322),7/7science/probe children collected,0stalls/science relaunches. '
           'Only after own complete seals historical proof/count comparison:52equal/4raw unequal due extra final-state observables; retained initial administrative assertion, no frozen science repair/rerun. '
           'Fold committed846handoff verbatim SHA2567631a89f8e18414d8f091cf2117c1a2f0a9aed090f58f233487262cee4c8a5ca, initial pre-physical failed preflight/reseal/provenance preserved; planner acceptsCOMPLETED846/NEXT_DUE851. '
           '845remains partial500vs738/no main/no cadence;847already folded not recreated,849/850not read/awaited/dependencies. '
           'No new map node/Tier2, AGENTSgrowth, Eye/private/historical-answer access,text, package/download/game/login/contact/post, unrelated process, other-clone write or system/power/event-log action. '
           'No family weights/recovered bits/natural-source likelihood/passive identifiability/recovery credit;98%+equivalence gate unchanged. '
           'External length/reset/framing/naming/full entering state/unbounded stack charged; full83occupancy/mod101/arbitrary-copy obligations unpaid. Six followups ranked, none started; both extensions rest absent a concrete consumer changing a conclusion. '
           'Preserve810/822/823/824/827/829/834/835/838/840/841/842/843/844and845qualifications; detailed note notes/MARATHON47_CONTRACT_REDTEAM_20261101.md.')
data['history'].insert(0, dict(date='2026-11-01', summary=summary))
map_path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')
print('Folded committed846verbatim; updated five-sentence ledger brief, README and map history only.')
