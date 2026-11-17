"""Write compact WIDEREFILL receipts and lane1 shared-ledger closeout."""
from wr1377_run import *

def metrics(z):
 accuracy='—' if z['best_correct'] is None else f"{z['best_correct']}/{z['worst_correct']}"
 returned='none; abstain' if z['returned'] is None else f"{z['returned']['correct'] or 'null'}; S={z['returned']['S']:.6f}; 1360={'pass' if z['returned']['rule1360_pass'] else 'fail'}"
 return f"|{z['tag']}|{z['distinct_texts']}|{accuracy}|{returned}|{z['deepest_emissions']}|{z['deepest_fixed_rows']}/{z['deepest_fixed_names']}|"

def close():
 clock('close_start');s1=read(R/'STAGE1.json');s2=read(R/'STAGE2.json');s3=read(R/'STAGE3.json')
 calls=s1['calls']+s2['calls'];plants=[z for z in calls if not z['plant'].startswith('null')];nulls=[z for z in calls if z['plant'].startswith('null')]
 assert all(not z['manual_read_required'] or z.get('manual_read_verdict') is not None for z in nulls),'Read sealed null return and record verdict first'
 accepted=[z for z in plants if z['returned'] and z['returned']['correct']>=1007]
 nullclean=all(z['null_clean'] for z in nulls);fifty=[z for z in s2['calls'] if not z['plant'].startswith('null')]
 handoff=len(fifty)==4 and all(z['returned'] and z['returned']['correct']>=1007 for z in fifty) and nullclean
 if handoff:
  checkpoint('FRESH_HANDOFF',status='READY_FOR_LATER_LANE3_NOT_LAUNCHED',model='W4, names unknown,29cards,27letters including space, supplied floor(29x/27)readers; row0identity; reset per message',known='511/1027,50% per-message prefix floors',binary=pin(G/'refill'),source=pin(ROOT/'scripts/wr1377_refill.cpp'),S=[pin(S/f'S_{la}.bin') for la in ('en','fi')],cap_seconds=1200,frontier_states=20000,frontier_bytes=256<<20,rule='TopS; abstain gap<=.00533242768; >=3/4>=1007 correct, legal all-nine replay and all differences certified equivalent; null unaccepted/unreadable under1360 and manual read',fresh_cases='2EN+2FI+matched shuffled-text null; unused whole works excluding all1370 S training and1321 plant works; fresh keys; freeze source aliases before generation; seal outputs before reveal',forbidden='No Eye input or long-job request from this run',exclusions=read(R/'SOURCE_ALIAS.json'))
 else:checkpoint('HANDOFF_DECISION',status='NOT_QUALIFIED',reason='All four50percent plants must return>=98percent and null must be clean',fifty_calls=len(fifty),fifty_98=sum(z['returned'] is not None and z['returned']['correct']>=1007 for z in fifty),null_clean=nullclean)
 best=max((z['best_correct'] for z in plants if z['best_correct'] is not None),default=None)
 outcome=f"{'No recovery within these caps: ' if not accepted else ''}{len(accepted)}/{len(plants)} full-blank plant calls returned at least 98%; best certified accuracy {best if best is not None else 'N/A'}"
 table='|Call|Distinct texts|Best/worst correct|Returned correct / score|Emissions|Rows/names|\n|---|---:|---:|---|---:|---:|\n'+'\n'.join(metrics(z) for z in calls)
 ladder='\n'.join(metrics(z) for z in s3['ladder'])
 larger=s3['larger'];largertext=(f"Larger frontier: {larger['distinct_texts']} texts, best {larger['best_correct']}, {larger['deepest_emissions']} emissions; {larger['frontier_peak']}/{larger['frontier_cap']} states, {larger['beam_pruned']} pruned, 900s." if larger else 'Larger-frontier call not triggered: no capped zero-certificate50% call filled its frontier.')
 nexttask='Test emission-directed branching before prefix MRV in the indexed W4 solver on these same open plants and null, preserving exhaustive toy text sets.'
 source=read(R/'SOURCE_ALIAS.json');sourceids=', '.join(z['source_id'] for z in source['plants'])
 replay=read(R/'FINAL_REPLAY.json');elapsed=clock('close_report')
 text=f'''# WIDEREFILL — step 1377, November 17, 2026

**{outcome}.** {'Fresh handoff prepared, not launched.' if handoff else 'No fresh handoff or Eye run is authorized by this development result.'} Full-blank results are below; capped search remains UNKNOWN for family exclusion. Readable complete synthetic text appeared in supplied-row/known-key correctness controls.

W4 has29cards and27letters including space; names unknown, supplied readers floor(29x/27), reset per message; emit, cyclic advance, then any permutation touching at most4positions. Row0 is structural identity; every other row and all29names start blank. The task's “27rows except identity” means27total rows/26unknown nonzero rows in these packets. Prefix floors give766known at75% and511at50%, of1027. Missing ignored1334 inputs were rebuilt deterministically from the same1321 answers/seeds, without opening fresh cases.

**Stage0 PASS.** Seven-card W4 catalogue407 equals all5040permutations filtered by support≤4;29-card221474 equals1321 moves.npz exactly. Exhaustive toy:544320W4 key candidates give5distinct texts, identical in DFS and uncapped best-first;226800L1249 candidates give2texts, identical in the W4 binary's L1249 mode and original1375. All toy certificates physically replay. True W4 rows/blank names on EN0at50% recover1027/1027; wrong first prefix character UNSAT. Known-key EN/FI roundtrips pass18messages/2054characters with lengths98,102,117,101,136,123,118,119,113.

**Frozen method.** Touched-site index unchanged;1375/1370 best-first block byte-identical. Priority mean order5S on determined unknown characters +0.35×determined fraction; empty mean−3.5, original ties and branching. Frontier≤20000states or256MiB; effective state caps in receipts. Return topS certified text, abstain top-two gap≤0.00533242768. This is a bounded heuristic, not an optimality guarantee. Every output is hashed/sealed before grading; every distinct text independently checks legal W4 moves, supplied information and exact all-nine replay.

**75% and50% blank-start results.** Budgets600s at75%;{1200 if s2['expanded'] else 600}s at50%. Best/worst is out of1027; “—” means no certified text. Counts include all distinct legal texts found, not only returns. Every call's enumeration status, frontier and meanS/1360score are in compact VERIFIED receipts; full text/witness streams stay ignored.

{table}

1360 rule: legal full physical certificate, exact all-nine re-encryption, mean conditional frozen order4score over unknown suffix positions≥−2.46. {'Both nulls return no text and pass the clean-null rule.' if all(z['returned'] is None for z in nulls) else 'Null read/verdict details are retained in VERIFIED receipts.'} A legal certificate alone is insufficient, as1321's shuffled-text control already showed. All full-blank enumerations {'remain capped' if all(not z['enumeration_finished'] for z in calls) else 'have their individual completion states recorded in receipts'}; partial rows/names are guesses, not extension certificates. Row counts include identity.

**Stage3 diagnostics**,13true nonzero rows supplied plus identity, names blank; seed1377013,300s each:

|Call|Distinct texts|Best/worst correct|Returned correct / score|Emissions|Rows/names|
|---|---:|---:|---|---:|---:|
{ladder}

{largertext} The1334 annealer had618EN/596FI correct without certificates after10–80minutes. {'No certified blank-start text is available for a numerical accuracy comparison here.' if best is None else f'This search reaches best certified {best}/1027.'} No owner-gate credit follows from reused development plants or supplied-row diagnostics.

**Sources and resources.** Plant source IDs: {sourceids}. S usesPG74880/74888/74896 andPG11940/36190. No exact provider-ID overlap; Finnish title aliases differ. The1321 reservation code excludes previously used numeric/normalized-title aliases; this task replays its metadata and does not open new works. S hashes unchanged; no retraining. Start2026-11-17T15:52:35Z, initial free66.38GiB; close{elapsed:.1f}/12600awake seconds. At most2one-thread workers,3GiB RSS child guard,6GiB disk launch floor; all solver/certifier children timed and reaped, peak{replay['peak_rss_bytes']/1024**2:.1f}MiB. Bulk/temp/cache under generated/wr1377; receipts under results/widerefill_1377_20261117. No fresh/Eye/private input, other-clone write, long job, install, external post or system change.

NEXT: {nexttask}
'''
 # Keep the short report readable despite compact numerical receipt fields.
 for before,after in [
  ('W4 has29cards and27letters','W4 has 29 cards and 27 letters'),
  ('touching at most4positions','touching at most 4 positions'),
  ('Row0 is structural identity; every other row and all29names','Row 0 is structural identity; every other row and all 29 names'),
  ('The task\'s “27rows except identity” means27total rows/26unknown nonzero rows in these packets. ',''),
  ('give766known at75% and511at50%, of1027','give 766 known at 75% and 511 at 50%, of 1,027'),
  ('ignored1334 inputs','ignored 1334 inputs'),('same1321 answers/seeds','same 1321 answers/seeds'),
  ('**Stage0 PASS.**','**Stage 0 PASS.**'),('catalogue407','catalogue 407'),('all5040permutations','all 5,040 permutations'),
  ('29-card221474','29-card 221,474'),('equals1321','equals 1321'),
  ('544320W4 key candidates give5distinct texts','544,320 W4 key candidates give 5 distinct texts'),
  ('226800L1249 candidates give2texts','226,800 L1249 candidates give 2 texts'),('original1375','original 1375'),
  ('on EN0at50% recover1027/1027','on EN0 at 50% recover 1,027/1,027'),
  ('pass18messages/2054characters','pass 18 messages / 2,054 characters'),
  ('order5S','order-5 S'),('Frontier≤20000states or256MiB','Frontier ≤20,000 states or 256 MiB'),
  ('topS certified','top-S certified'),('top-two gap≤','top-two gap ≤'),
  ('Budgets600s at75%;','Budgets: 600 s at 75%; '),('s at50%.',' s at 50%.'),
  ('out of1027','out of 1,027'),('meanS/1360score','mean S / 1360 score'),
  ('order4score','order-4 score'),('positions≥','positions ≥'),('as1321','as 1321'),
  ('**Stage3 diagnostics**,13true','**Stage 3 diagnostics**, 13 true'),('seed1377013,300s','seed 1377013, 300 s'),
  ('The1334 annealer had618EN/596FI','The 1334 annealer had 618 EN / 596 FI'),('after10–80minutes','after 10–80 minutes'),
  ('usesPG74880/74888/74896 andPG11940/36190','uses PG74880/74888/74896 and PG11940/36190'),
  ('The1321 reservation','The 1321 reservation'),('Start2026','Start 2026'),('free66.38GiB','free 66.38 GiB'),
  ('At most2one-thread workers,3GiB RSS child guard,6GiB','At most 2 one-thread workers, 3 GiB RSS child guard, 6 GiB'),
 ]:text=text.replace(before,after)
 (ROOT/'notes/WIDEREFILL_20261117.md').write_text(text)
 summary=f'''<!-- BEGIN_DAILY_WIDEREFILL_1377 -->
## Daily summary — November 17, 2026, step1377

We tested an indexed exact card-filling search on synthetic English and Finnish messages whose moves may touch four cards.
The small exhaustive comparisons and the controls with true moves or keys supplied passed every required correctness check.
The blank searches returned at least ninety-eight percent accuracy in {len(accepted)} of {len(plants)} plant calls at three-quarters and half of the message supplied.
{'Neither shuffled control returned a text, so both stayed clean.' if all(z['returned'] is None for z in nulls) else 'The shuffled controls were checked with the same certificate and readability rules.'}
Readable complete text appeared in the supplied-move controls, and the next useful test is to choose moves by the next unexplained symbol.
<!-- END_DAILY_WIDEREFILL_1377 -->

<!-- BEGIN_WIDEREFILL_1377 -->
## Step1377 — WIDEREFILL

|Date / Tier1 / ID|Hypothesis and expected observation / test|Result and numerical scope|
|---|---|---|
|2026-11-17 /1377-CORRECT|Indexed propagation preserves every legal W4 puzzle text.|PASS:407/221474catalogues; exhaustive W4sets5=5=5,L1249sets2=2; oracle1027/1027,wrong prefixUNSAT;18known-key messages/2054characters. [Report](WIDEREFILL_20261117.md).|
|2026-11-17 /1377-BLANK|Frozen1370 best-first returns a98% text from blank W4 rows/names at75% then50%.|UNCLEAR within caps:certified counts{[z['distinct_texts'] for z in calls]};best{best};98%returns{len(accepted)}/{len(plants)};nullclean={nullclean};no fresh or Eye credit.|
|2026-11-17 /1377-LADDER|Thirteen true rows identify the remaining solver distance.|Certificates{[z['distinct_texts'] for z in s3['ladder']]};best{[z['best_correct'] for z in s3['ladder']]};largerfrontier={'run900s' if larger else 'not triggered'};300s/ladder call.|

|Date|Step|Solver|Version|Known fraction|Dev result|Budget per call|
|---|---|---|---|---|---|---|
|2026-11-17|1377|indexed exact refill, frozen1370 best-first|W4, names unknown, 29 cards|75%=766/1027;50%=511/1027|certificates{[z['distinct_texts'] for z in calls]};98%returns{len(accepted)}/{len(plants)};nullclean={nullclean}|75%600s;50%{1200 if s2['expanded'] else 600}s;ladder300s;conditional large900s|

NEXT: {nexttask}
<!-- END_WIDEREFILL_1377 -->

'''
 ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();assert '<!-- BEGIN_WIDEREFILL_1377 -->' not in old
 pending=list((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));folded=[]
 for p in sorted(pending):
  value=p.read_text();old+='\n\n'+value;folded.append(dict(path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(value.encode()).hexdigest()));p.unlink()
 ledger.write_text(summary+old)
 readme=ROOT/'README.md';old=readme.read_text();old=old.replace('# Noita Eye Messages\n','# Noita Eye Messages\n\n'+f"**W4 indexed refill: {len(accepted)}/{len(plants)} full-blank plant calls return98%.** [WIDEREFILL](notes/WIDEREFILL_20261117.md) passes all correctness controls;75%/50% certificate counts{[z['distinct_texts'] for z in calls]}, nulls{'clean' if nullclean else 'not clean'}. No fresh gate or Eye input.\n",1)
 old=old.rsplit('NEXT:',1)[0]+'NEXT: '+nexttask+'\n';readme.write_text(old)
 path=ROOT/'data/research-map.json';data=read(path);line=f" Step1377 WIDEREFILL: W4,unknown names,29cards;75%/50% frozen1370 best-first certificates{[z['distinct_texts'] for z in calls]};98%returns{len(accepted)}/{len(plants)},nullclean={nullclean};13row ladder{[z['distinct_texts'] for z in s3['ladder']]};all Stage0checks pass;open development only,no Eye/gate credit."
 node=next(n for n in data['nodes'] if n['id']=='tc-k0-unpowered-1234');node['observed']+=line;node['next']=nexttask
 node['evidence'].append(dict(path='notes/WIDEREFILL_20261117.md',label='Step1377 W4 indexed refill and synthetic development controls'))
 data['updated']='2026-11-17';path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 checkpoint('CLOSE',outcome=outcome,accepted98=len(accepted),plant_calls=len(plants),null_clean=nullclean,handoff=handoff,pending_folded=folded,next=nexttask,report=pin(ROOT/'notes/WIDEREFILL_20261117.md'))
 # Owned generated outputs only; no cross-clone or private-path discovery.
 manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
 checkpoint('MANIFEST',files=manifest,regenerate='python -B scripts/wr1377_build.py; python -B scripts/wr1377_run.py init,stage0,stage1,stage2,stage3; timed replay; python -B scripts/wr1377_close.py',dependencies='Python3.12,numpy,Appleclang++; no installs',bulk_bytes=sum(p['bytes'] for p in manifest))

if __name__=='__main__':close()
