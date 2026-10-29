"""Step172 lane1 documentation fold. Fixed start inventory only; idempotent SHA markers.
No linked experimental data is read. Pending originals are preserved by owner direction.
"""
from pathlib import Path
import datetime as dt
import hashlib
import json
import re
import subprocess

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
REPORTS={123:'KNOWN_TEXT_DECK_RUNG_20261029.md',156:'QUARANTINE_AMPLITUDE_DIAL_20261029.md',163:'TC_REPEAT_CRIB_SEQUENCED_20261029.md',164:'RETURN_RUN_DISCRIMINATOR_20261029.md',165:'SAVED_V5_CARD_REREAD_20261029.md',166:'TB3_FRESH_SHAPE_MARGINALS_20261029.md',167:'RATE_MIXTURE_RETURN_ACCOUNTING_20261029.md',168:'REDUCED_SOURCE_LIKELIHOOD_REDTEAM_20261029.md',169:'MARATHON11_SD_MW_ER_SCREEN_20261029.md',170:'EQUIVALENCE_CLASS_CRIB_SOLVER_20261029.md',171:'MARATHON14_20261029.md'}
SUMMARY='''On October 29, 2026, we checked 3,200 saved artificial message sets without drawing new cases or fitting the Eye messages.
The original onset counts reproduced, and four separately identified groups passed the complete comparison that adds the four published shape ranges.
Those broad ranges do not show that the Eye messages are typical, equivalent to the artificial cases, or solved.
We folded 11 finished handoffs containing 40 research rows, preserving earlier stops, failed controls and the distinction between return rates and first-return chances.
No readable Eye text appeared, and an accidental opening of an excluded later report is disclosed as an access error.'''
REVIEW='''Reviewed distinctions: step155's four marginal choices were selected with Eye knowledge, so the old row caption “Non-Eye-fitted marginals” is inaccurate and remains historical wording only. Non-rejection and marginal containment are not equivalence. Step164's minimum attainable Holm4 adjusted two-sided empirical p is 8/257=.031128 at n256 (8/129=.062016 at n128), above its .02 cutoff; its NON-DISCRIMINATING label is preserved and cannot establish that populations agree. Step158's failed known-positive control makes the inverse reduction unreliable and prohibits a family-wide EMPTY theorem. Step170 generated and searched zero recovery plants and zero nulls. Step171's rising curve is equality occupancy, including later returns, not first-return hazard; its conditional-multinomial packet box was an invented extra geometry and is not adopted packet-v5. Its original NONE/pilot STOP and all other frozen verdicts remain unchanged.'''


def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def published(path):return subprocess.run(['git','cat-file','-e','origin/main:'+path],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0
def marker(row):return '<!-- step172-fold sha256:'+row['sha256']+' step:'+str(row['step'])+' -->'
def transform(text):
    text=re.sub(r'\]\(\.\./\.\./results/','](../results/',text)
    text=re.sub(r'\]\(\.\./([^/)]+\.md)(?=[#)])',lambda m:']('+m.group(1),text)
    # Demote only headings; preserve all old verdict and table text.
    return re.sub(r'^#(#+)? ',lambda m:'###'+(m.group(1) or '')+' ',text,flags=re.M)
def data_rows(text):
    count=0
    for line in text.splitlines():
        if not line.startswith('|'):continue
        cells=[x.strip() for x in line.strip().strip('|').split('|')]
        if all(re.fullmatch(r'[:\- ]*',x) for x in cells):continue
        if cells[0].lower() in ['date / tier / id','date / tier / idea','date / tier','date / tier / id','date / tier / id','date / tier / idea','tier','tier 1','tier1 id','id','idea / hypothesis']:
            # A data row with literal Tier1 at start is handled by its other cells.
            if not (cells[0].lower()=='tier 1' and 'step 166' in line.lower()):continue
        if cells[0].lower().startswith('date'):continue
        count+=1
    return count

def main():
    snapshot=json.loads((OUT/'START_AND_FOLD_INVENTORY.json').read_text());path=ROOT/'notes/IDEAS.md';ledger=path.read_text();initial=ledger
    prior=[]
    for rel in ['results/flat_hazard_theory_20261029/LEDGER_FOLD.json','results/lag_profile_inverse_design_20261029/LEDGER_FOLD.json']:
        prior.extend(json.loads((ROOT/rel).read_text())['handoffs'])
    prior_hashes={x['sha256'] for x in prior}
    entries=[];blocks=[]
    for row in snapshot['pending_at_start']:
        p=ROOT/row['path'];raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==row['sha256'],('fixed inventory changed',str(p))
        step=row['step'];assert step<=171
        report='notes/'+REPORTS[step]
        source_commit=git('log','-1','--format=%H','--',row['path']).decode().strip()
        e=dict(row,report=report,source_commit=source_commit,research_rows=data_rows(raw.decode()),pending_preserved=True)
        if row['sha256'] in prior_hashes:e.update(status='DEFERRED_ALREADY_INTEGRATED',reason='Exact content SHA appears in historical fold receipts')
        elif not published(row['path']) or not published(report):e.update(status='DEFERRED_UNPUBLISHED',reason='Handoff or exact report absent from origin/main snapshot')
        else:
            committed=git('show','origin/main:'+row['path']);assert hashlib.sha256(committed).hexdigest()==row['sha256'],('origin handoff differs',row['path'])
            # The named final report headers record terminal completion or a binding stop.
            header='\n'.join((ROOT/report).read_text().splitlines()[:7]);e['completion_evidence']=header
            e['status']='FOLDED'
            if marker(row) not in ledger:
                blocks.append(marker(row)+'\n\n'+f'### Step {step} handoff\n\n'+transform(raw.decode()).strip()+'\n\n'+f'Source report: [{REPORTS[step]}]({REPORTS[step]}).\n\n'+'<!-- /step172-fold -->')
            else:e['already_present_on_rerun']=True
        entries.append(e)
    if blocks:
        top='\n\n## Canonical saved-card census and reviewed handoffs — October 29, 2026\n\nOwner/orchestrator step172/lane1, synthetic Tier1. [Census](CANONICAL_SAVED_CARD_CENSUS_20261029.md), [definitions](../results/canonical_saved_card_census_20261029/DEFINITIONS.md), [numerical checks](../results/canonical_saved_card_census_20261029/VALIDATION.json), [fold ledger](../results/canonical_saved_card_census_20261029/LEDGER_FOLD.json). No new source/key draws, Eye input or fit, recovery search, exclusion test or gate change. Numeric PASS is separate from the disclosed access-scope deviation.\n\n'+REVIEW+'''

| Date / tier / ID | Question | Test | Result | Limits |
| --- | --- | --- | --- | --- |
|2026-10-29 / Tier1 / CSC172-definitions|Can complete definitions reconcile the saved cards?|Freeze exact155 fractions/midpoint slope/ratio; retain134 onset convention; saved-only preparation and capability fixtures.|PASS: historical121 TB3/TB6 onset19/9,14111,148TS4 confirmation30;166182/145/10 and four intervals reproduced.|155 choices use Eye knowledge;171 rate/index diagnostics and packet box are distinct.|
|2026-10-29 / Tier1 / CSC172-census|Do saved cohorts contain every current marginal and original card item?|Independent detector/counters on3200 records in19 separate cohorts;21 prefreeze and32 additional physical decodes; separate complete reaggregation.|NUMERIC PASS: maximum float error1.21e-11; four named v5 cohorts121TB3/TB6,141TB3,166TB3; onset19/9/11/10 respectively;134m24L2 historical1 versus common current0.|No historical verdict rewritten; no packet-v5 tolerance, calibrated Eye probability, new population sample, readable Eye text or recovery credit.|
|2026-10-29 / Tier1 / CSC172-scope|Does the run obey its input boundary?|Exact allowlist and runtime pins; disclosed filename-selection error.|ACCESS-SCOPE DEVIATION: step173 note was displayed accidentally; its packets, scores and runtime were excluded from census.|Full task access-scope compliance is not claimed; numeric reproduction and deviation are separate findings.|
|2026-10-29 / Tier1 / CSC172-fold|Can finished handoffs be integrated without losing stops?|Fixed11-file start inventory through171, published blob checks, SHA markers and idempotent replay.|DOCUMENTATION PASS:11 handoffs/40 research rows folded,0 deferred; pending originals preserved.|No in-flight/new172+ handoffs, scoreboard, strategy, recovery gate or RESEARCH_STATE/STATUS changes.|

## Lane handoffs folded during step172 — October 29, 2026

Only the fixed start inventory is eligible. Pending files remain unchanged under the specific preservation instruction; content hashes and markers prevent duplicate integration. Corrections above accompany the exact old verdicts below.

'''+('\n\n'.join(blocks))+'\n\n### Previous daily summary retained\n\n'
        old_summary,rest=ledger.split('\n\n',1)
        ledger=SUMMARY+top+old_summary+'\n\n'+rest
        path.write_text(ledger)
    # Verify every folded block and every preserved pending file after mutation.
    for e in entries:
        assert hashlib.sha256((ROOT/e['path']).read_bytes()).hexdigest()==e['sha256']
        if e['status']=='FOLDED':
            assert ledger.count(marker(e))==1
            expected=transform((ROOT/e['path']).read_text()).strip()
            assert expected in ledger
    folded=[e for e in entries if e['status']=='FOLDED'];deferred=[e for e in entries if e['status']!='FOLDED']
    if not (OUT/'LEDGER_FOLD.json').exists():
        receipt=dict(status='PASS',fixed_inventory_sha256=hashlib.sha256((OUT/'START_AND_FOLD_INVENTORY.json').read_bytes()).hexdigest(),entries=entries,folded_handoffs=len(folded),folded_research_rows=sum(e['research_rows'] for e in folded),deferred=deferred,prior_cumulative_handoffs=51,prior_cumulative_rows=130,cumulative_handoffs=51+len(folded),cumulative_rows=130+sum(e['research_rows'] for e in folded),pending_files_preserved=True,no172plus_folded=True,code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),scope='Documentation only; no linked experimental packets, Eye receipts or arrays read.')
        (OUT/'LEDGER_FOLD.json').write_text(json.dumps(receipt,indent=2)+'\n')
    else:
        (OUT/'FOLD_REPLAY.json').write_text(json.dumps(dict(status='PASS',unchanged=ledger==initial,sha_markers=len(folded),pending_files_unchanged=True),indent=2)+'\n')
        assert ledger==initial,'fold replay changed ledger'
    print(json.dumps(dict(status='PASS',folded=len(folded),rows=sum(e['research_rows'] for e in folded),deferred=len(deferred),idempotent=ledger==initial)))
if __name__=='__main__':main()
