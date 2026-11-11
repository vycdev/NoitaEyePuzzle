"""Compact final READERBR report and lane-owned pending rows."""
from tw1318_common import *
import re

def run():
    clock('report_before')
    s1=read(R/'STAGE1.json');s2=read(R/'STAGE2.json');s3=read(R/'STAGE3.json');eqs=read(R/'READER_EQUIVALENCE.json')['rows'];audit=read(R/'AUDIT.json');tiny=read(R/'BLOCK_CHECKS.json')['tiny']
    plants=[r for r in s2['rows'] if r['tag'].startswith('block')];ceil=[r for r in s2['rows'] if r['tag'].startswith('ceiling')]
    passes=s2['passes'];u=sum(r['certified'] for r in s1['rows'] if r['tag'].endswith('unknown'));c=sum(r['certified'] for r in s1['rows'] if r['tag'].endswith('supplied'))
    hits=', '.join(str(r.get('readers_up_to_rotation','—')) for r in plants);ceilinghits=' and '.join(str(r.get('readers_up_to_rotation','—'))+'/27' for r in ceil)
    ceilingpasses=sum(r['success'] for r in ceil);st3='Stage3 not run: Stage2 below the required3/4 threshold. No75% masks, fresh plants or shuffled-text null were run; no lowest passing rung is established.' if passes<3 else str(s3)
    def fmt(r):return str(r.get('readers_up_to_rotation','—'))
    rows=[]
    for i,r in enumerate(plants):
        unknown=next(v for v in s1['rows'] if v['tag']==f'exact_{i}_unknown');supplied=next(v for v in s1['rows'] if v['tag']==f'exact_{i}_supplied')
        rows.append(f"|{i} / {'EN' if i<2 else 'FI'}|{'YES' if unknown['certified'] else 'CAPPED'} / {'YES' if supplied['certified'] else 'CAPPED'}|{'YES' if r['success'] else 'NO'} / {r.get('required_position_hits','—')}|{fmt(r)}|")
    appearance='No new readable text was recovered. Supplied whole-text projections are not recovered decodes.' if passes==0 else 'Only supplied synthetic practice text was certified; no Eye text was accessed.'
    report=f'''# READERBR — step 1318, lane 2

**Reader blocks certify {passes}/4 plants, versus1313’s0/4; the full27-reader layout is not unique on this cohort.** Supplied-name exact search returns{u}/4 keys, with{c}/4 reader-supplied controls; all unsuccessful calls are CAPPED. {appearance} These are development results on reused synthetic plants, with zero owner-gate or83-card credit.

|Plant|Stage1: unknown / supplied readers|Stage2: certificate / required-position hits (of1027)|Readers recovered /27, best rotation|
|---|---|---|---|
'''+ '\n'.join(rows)+f'''

The true-name ceiling is **{ceilingpasses}/2 certified** (P0EN/P2FI), with **{ceilinghits}** readers after rotation. True reset names are clamped throughout native search; the original smoother is retained and moves/readers remain unknown. Every pilot projection contains all1,027 supplied letters, so its nominal plaintext agreement is automatic. A pass requires≥1,007/1,027 correct **and** an independently legal all-nine-message physical decode/re-encryption, certifying every residual difference. The table’s required-position hits expose failed key fits.

Only23/23/21/20 reader labels occur. All **4/4 explicit alternative layouts preserve the reset deck and every original move**, and re-encrypt all4,108 characters exactly. Permuting absent labels leaves the bank fixed; legal unused actions can always be assigned by identity or a3-cycle whose preimage of reader−1 lies outside the bank. This proves at least **24/24/720/5,040** equivalent reader layouts at fixed names and used actions. These post-answer witnesses earn no recovery credit. Uniqueness and practical recovery of used readers with unknown moves remain unresolved by the capped exact searches.

Stage0 passes **4/4 native/physical known-key round trips,4,108 characters**. Saved1313 supplied/unknown outputs reproduce YES/NO,1,027/191 required-position hits and27/3 readers after rotation; eight source pins match. All4 full-size fixed-key CP controls pass. An independent5-card/2-letter oracle enumerates66 legal keys: CP finds the identical single exact key, and a wrong first emission is UNSAT.

Stage1 uses single-worker CP-SAT with true reset names supplied and reader0 rotated to0. Exact identity/3-cycle/two-swap endpoints encode `position_next=T_letter^-1(position−1)`, sharing repeated reset prefixes and enforcing all729 no-double constraints. Eight600-second inclusive calls cap; the reader-supplied controls also cap. No second-key CP or exclusion credit is claimed.

Stage2 retains1313’s LM, Hungarian names, local moves, reheating and seed1283, including the120-second smoother within each1,200-second call. Every16th proposal scores all16 free positions,26 reader swaps and the current position exactly. Every64th block additionally rounds the chosen letter’s move exhaustively against one-step transition evidence, then fully rescores it; this is a move proposal, not a joint optimum. Controls pass **{tiny['tiny_block_calls']} blocks /{tiny['candidate_full_rescores']} candidate rescores /zero mismatches**,36 roundings and3 exhaustive maxima; four full keys pass both native modes. All selections are sealed before stage grading. **{st3}**

|Date|Step|Solver|Family|Known letters needed|Budget/status|
|---|---|---|---|---|---|
|2026-11-11|1318|Exact paths + per-letter reader blocks|L1249,A27,43cards,names/readers unknown|Not established: {passes}/4 with1027 supplied|600s exact /1200s annealing;≤2 workers;development only|

Start **2026-11-11 12:23:32 UTC**, initial free disk **97.275 GiB**, launch floor6GiB. Audit at **{audit['awake_seconds']:.1f} awake seconds**, all{audit['timed_children']} logged children reaped; closeout remains under10,800 seconds. Read-only replay verifies10 sealed/equivalent keys and10,270 characters. Bulk/temp/cache stay in `generated/tw1318`;1313/1317 storage is read only. No Eye input read/hash/fit, restricted-lane reads or other-process intervention; shared ledgers/history preserved. Receipts: `results/readerbr_1318_20261111/`; BULK_MANIFEST lists hashes, commands and dependencies.

NEXT: Test an exact global reader-assignment best response from whole-text path counts, including all no-double constraints, on synthetic plants.
'''
    replacements={'versus1313’s0/4':'versus 1313’s 0/4','full27-reader':'full 27-reader','or83-card':'or 83-card','Stage0':'Stage 0','Stage1':'Stage 1','Stage2':'Stage 2','Stage3':'Stage 3','reader0':'reader 0','Only23/23/21/20':'Only 23/23/21/20','all1,027':'all 1,027','all4,108':'all 4,108','all4':'all 4','all9':'all 9','all36/176':'all 36/176','on5/7cards':'on 5/7 cards','A27,43cards':'A27, 43 cards','with1027':'with 1,027','Every16th':'Every 16th','all16':'all 16','and26':'and 26','every64th':'every 64th','at600':'at 600','eight600-second':'eight 600-second','track24,129':'track 24,129','the1313':'the 1313','seed1283':'seed 1283','within each1,200':'within each 1,200','plus36':'plus 36','and3 independent':'and 3 independent','No75%':'No 75%','required3/4':'required 3/4','under10,800':'under 10,800','floor6GiB':'floor 6 GiB','1313/1317':'1313/1317','all8':'all 8','source pins':'source pins','finite5-card':'finite 5-card','separate5-card':'separate 5-card','enumerates66':'enumerates 66','≥1,007/1,027':'≥ 1,007/1,027','≤2':'≤ 2'}
    replacements.update({'verifies10':'verifies 10','and10,270':'and 10,270','/1,200 s':'/ 1,200 s',';≤ 2':'; ≤ 2','returns0/4':'returns 0/4','with0/4':'with 0/4','of1027':'of 1,027','P0EN/P2FI':'P0 EN / P2 FI','requires≥':'requires ≥','a3-cycle':'a 3-cycle','trips,4,108':'trips, 4,108','Saved1313':'Saved 1313','YES/NO,1,027':'YES/NO, 1,027','and27/3':'and 27/3','All4':'All 4','independent5-card':'independent 5-card','to0':'to 0','Eight600-second':'Eight 600-second','retains1313':'retains 1313','the120-second':'the 120-second','positions,26':'positions, 26','Every64th':'Every 64th',' /293':' / 293',' /zero':' / zero','**,36':'**, 36','and3 exhaustive':'and 3 exhaustive','L1249,A27':'L1249, A27','cards,names':'cards, names','600s':'600 s','1200s':'1,200 s','workers;development':'workers; development','`;1313/1317':'`; 1313/1317','Tier1':'Tier 1','Four43-card1313':'Four 43-card 1313','readers,600':'readers, 600','AMBIGUITY:4/4':'AMBIGUITY: 4/4',';≥24':' ; ≥ 24','keys0/4':'keys 0/4','and0/4':'and 0/4','repairs1313’s0/4':'repairs 1313’s 0/4','seed 1283,1,200':'seed 1283, 1,200','budget:0/4':'budget: 0/4','vs0/4':'vs 0/4','PASS:4/4':'PASS: 4/4','Stage 0,4,108':'Stage 0, 4,108','characters;66':'characters; 66','set;120':'set; 120','mismatches;3':'mismatches; 3','Stage 2≥3/4':'Stage 2 ≥ 3/4','Tracked row:2026':'Tracked row: 2026','established(0/4 at1027)':'established (0/4 at 1,027)','orp83 improvement':'or 83-card improvement'})
    for bad,good in replacements.items():report=report.replace(bad,good)
    report=re.sub(r'(?<=all)(?=\d)', ' ',report)
    (ROOT/'notes/READERBR_20261111.md').write_text(report)
    summary=f'''The reader positions are not uniquely determined by these four practice texts, because unused letters can move while every message still re-encrypts exactly. The exact solver capped in all eight comparisons, and the reader block annealer certified {passes} of four plants against the earlier zero of four; {appearance.lower()}

|Tier1 hypothesis|Expected observation / test|Verdict / numerical line|
|---|---|---|
|Names and whole text identify the full reader layout.|Four43-card1313 plants, exact disturbed-card CP paths; unknown/supplied readers,600s each; explicit alternative-key checks.|AMBIGUITY:4/4 different legal layouts preserve every move and exactly re-encrypt all9 messages;≥24/24/720/5,040 layouts from absent-label permutations. Exact keys{u}/4 unknown and{c}/4 supplied, all8 capped; used-reader identifiability UNKNOWN.|
|A per-letter exact reader response repairs1313’s0/4.|Same four plants/seed1283,1200s inclusive; all free positions/swaps, exact scores and periodic exhaustive legal move rounding.|{'NOTHING under tested budget' if passes<3 else 'DEVELOPMENT PASS'}:{passes}/4 certified vs0/4; readers after best rotation {hits} out of 27. Whole-text projections are not recovered text.|
|Supplied names provide a ceiling.|P0EN/P2FI, true reset names clamped, moves/readers unknown;1200s each.|{ceilingpasses}/2 certified; readers {ceilinghits}.|
|The exact constraints and reader scores are implemented correctly.|Known-key/native replay, exhaustive tiny key/action oracles, independent full block rescoring and rounding maxima.|CALIBRATION PASS:4/4 Stage0,4,108 characters;66 tiny legal keys/identical exact solution set;120 blocks/293 candidate rescores/0 mismatches;3 exhaustive rounding maxima.|
|75% masks and fresh sources establish a lower passing rung.|Only after Stage2≥3/4; two masks, four fresh plants and shuffled-text null.|{st3}|

Tracked row:2026-11-11 /1318 /exact paths+reader blocks /L1249,A27,n43,names/readers unknown /known letters not established({passes}/4 at1027) /600s exact,1200s annealing,≤2 workers,development only; no owner-gate orp83 improvement.

[Report](../READERBR_20261111.md); [receipts](../../results/readerbr_1318_20261111/).
'''
    # The summary must be exactly two plain-English sentences.
    first=summary.split('\n\n')[0];first=first.replace(appearance.lower(),'no new readable recovery appeared.' if passes==0 else 'only supplied synthetic practice text was certified.')
    summary=first+'\n\n'+summary.split('\n\n',1)[1]
    for bad,good in replacements.items():summary=summary.replace(bad,good)
    (ROOT/'notes/pending/step1318_IDEAS_ROWS.md').write_text(summary)
    dump('TRACKED_NUMBER',dict(date='2026-11-11',step=1318,family='L1249 A27 n43, names/readers unknown',known_letters_needed=None,whole_text_passes=passes,total=4,baseline_passes=0,exact_unknown_keys=u,exact_supplied_reader_keys=c,reader_hits=[r.get('readers_up_to_rotation') for r in plants],ceiling_passes=ceilingpasses,ceiling_reader_hits=[r.get('readers_up_to_rotation') for r in ceil],owner_gate_credit=0,p83_credit=0))
    checkpoint('report_complete')
if __name__=='__main__':run()
