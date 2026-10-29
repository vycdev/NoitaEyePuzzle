"""Fixed-snapshot, hash-idempotent lane1 fold. Deletes integrated handoffs only."""
import sys
sys.dont_write_bytecode=True
import hashlib
import json
from pathlib import Path
import re
import subprocess
import study as S

REPORTS={
123:'KNOWN_TEXT_DECK_RUNG_20261029.md',156:'QUARANTINE_AMPLITUDE_DIAL_20261029.md',
163:'TC_REPEAT_CRIB_SEQUENCED_20261029.md',164:'RETURN_RUN_DISCRIMINATOR_20261029.md',
165:'SAVED_V5_CARD_REREAD_20261029.md',166:'TB3_FRESH_SHAPE_MARGINALS_20261029.md',
167:'RATE_MIXTURE_RETURN_ACCOUNTING_20261029.md',168:'REDUCED_SOURCE_LIKELIHOOD_REDTEAM_20261029.md',
169:'MARATHON11_SD_MW_ER_SCREEN_20261029.md',170:'EQUIVALENCE_CLASS_CRIB_SOLVER_20261029.md',171:'MARATHON14_20261029.md',
173:'QM8_INDEPENDENT_V5_REDTEAM_20261029.md',174:'TC_READER_REACHABILITY_CENSUS_20261029.md',
175:'TC_M24_COMPLETE_REDTEAM_20261029.md',176:'Q4_TS4_FIXED_KEY_MOMENTS_20261029.md',
177:'RETURN_RUN_CENSUS_REDTEAM_20261029.md',178:'TS_FRAME_COMPLETE_SCREEN_20261029.md',
179:'TRAINING_VS_FUNCTIONAL_KEY_FREEDOM_20261029.md',180:'WH2_SPARSE_HANDOFF_20261029.md',
181:'FULL_PARTITION_INFORMATION_BOUND_20261029.md',182:'CR_PQ_FINITE_MEMORY_SCREEN_20261029.md',
183:'TC_SUPPORT_PATH_CENSUS_20261029.md',184:'SUPPLIED_SR_ACTION_AMBIGUITY_20261029.md',
185:'SELF_WINDOW_ENCODER_SCREEN_20261029.md',186:'TC_VERSE_REFRAIN_SCREEN_20261029.md',
188:'TRAINING_FUNCTIONAL_COUNTS_REDTEAM_20261029.md',189:'LR16_AGE_TAGGED_LEASE_SCREEN_20261029.md',
190:'SAME_OFFSET_CHART_CENSUS_20261029.md',191:'S01_FAVOURED_FACE_SCREEN_20261029.md',192:'W1_E2_COSET_CERTIFICATE_SCREEN_20261029.md',
}

def git(*args):return subprocess.check_output(['git',*args],cwd=S.ROOT,text=True).strip()

def rows(text):
    count=0
    for line in text.splitlines():
        if not line.startswith('|'):continue
        cells=[x.strip()for x in line.strip('|').split('|')]
        if all(not x or re.fullmatch(r'[-: ]+',x)for x in cells):continue
        first=cells[0].lower()
        if first.startswith(('date','id','hypothesis','idea','audit','step','tier')):
            # Literal Tier1 / Step IDs also appear as data; inspect cell contents.
            if first in ('tier','tier 1','tier1')and len(cells)>2 and ('step' in line.lower()or first=='tier 1'):pass
            elif first.startswith(('step1','step 1')):pass
            else:continue
        if first in ('1','173','174','175','176','177','178','179','180','181','182','183','184','185','186','188','189','190','191','192')or first.startswith(('2026-','step','tier 1','sixteen','independent','167','168','169','170','171','104')):count+=1
        else:count+=1
    return count

def transform(text,step):
    text=text.replace('](../../results/','](../results/').replace('](../notes/','](')
    text=re.sub(r'\]\(\.\./([^/)]+\.md)(\))',r'](\1\2',text)
    text=re.sub(r'^#{1,2} ', '### ', text, flags=re.M)
    if step==175:
        text=text.replace('only one onset corner','one historical CORNER+E8 case (current onset: 0)')
        text=text.replace('TC 100/71/1 corner/triple/onset of 256','TC 100/71 corner/triple of 256; historical CORNER+E8 count 1; current onset count 0')
        text+='\n\nOwner correction in this fold: the old onset count 1 uses CORNER+E8 without C6; the current triple+E8 onset count is 0. The original note and sealed receipts remain historical.\n'
    return text.strip()

CORRECTIONS='''Owner corrections applied without rewriting historical notes or sealed receipts:

- **158:** the “EMPTY implies family-wide exclusion” branch is withdrawn. The reduced inverse model also misses the known TC+BE(3) control; its empty region excludes no physical cipher family.
- **175:** the published count 1 is the historical **CORNER+E8** predicate, omitting C6. **Current onset (TRIPLE+E8) is 0/256**; onset+D66 is 0. Preparation remains descriptive/incomplete.
- **156/171:** their F values and bin-index slope are **156's rate-based diagnostics**, not 155's count fractions and bin-midpoint slope. They must not be treated as 155 marginal containments or packet-v5 evidence.
'''

def main():
    snapshot=json.loads((S.OUT/'FOLD_SNAPSHOT.json').read_text());path=S.ROOT/'notes/IDEAS.md';ledger=path.read_text()
    receipt=S.OUT/'LEDGER_FOLD.json'
    if receipt.exists():
        old=ledger;data=json.loads(receipt.read_text())
        for e in data['entries']:
            if e['status']in ('FOLDED','ALREADY_FOLDED'):
                assert ledger.count('sha256:'+e['sha256'])==1
                assert not(S.ROOT/e['path']).exists()
        S.dump('FOLD_REPLAY.json',dict(status='PASS',ledger_unchanged=ledger==old,duplicate_blocks_added=0,integrated_pending_files_absent=True,eligible_files=len(data['entries'])))
        print(json.dumps(dict(idempotent=True,**{k:data[k]for k in ('new_handoffs','new_research_rows','already_integrated','deleted_pending')})))
        return
    entries=[];blocks=[]
    for r in snapshot['pending']:
        if not r['eligible']:
            entries.append(dict(**r,status='EXCLUDED'));continue
        p=S.ROOT/r['path'];b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==r['sha256']
        step=r['step'];report=REPORTS[step]
        # The fixed origin snapshot must contain this exact handoff and its final
        # report. This checks finished publication, without reading any packets.
        origin=snapshot['origin_main']
        original=subprocess.check_output(['git','show',origin+':'+r['path']],cwd=S.ROOT)
        assert original==b,('published pending differs',r['path'])
        subprocess.run(['git','cat-file','-e',origin+':notes/'+report],cwd=S.ROOT,check=True)
        e=dict(**r,report='notes/'+report,research_rows=rows(b.decode()),source_commit=git('log','-1','--format=%H','--',r['path']))
        if 'sha256:'+r['sha256']in ledger:
            assert ledger.count('sha256:'+r['sha256'])==1;e['status']='ALREADY_FOLDED'
        else:
            assert 173<=step<=192 and step!=187,('older missing integration',step)
            block=f'<!-- step198-fold sha256:{r["sha256"]} step:{step} -->\n\n### Step {step} handoff\n\n'+transform(b.decode(),step)+f'\n\nSource report: [{report}]({report}).\n\n<!-- /step198-fold -->'
            blocks.append(block);e['status']='FOLDED'
        entries.append(e)
    new=[e for e in entries if e['status']=='FOLDED'];old=[e for e in entries if e['status']=='ALREADY_FOLDED']
    nr=sum(e['research_rows']for e in new)
    summary=f'''On October 29, 2026, we proved when copied artificial text keeps the same pattern of repeated output symbols.
Checks on nine saved mechanisms matched all nine structure predictions and 8,166 passage lengths exactly.
TS4 needed four shared letters to settle, while the simpler random-bank calculation explained four short-survival mechanisms.
We folded {len(new)} new finished handoffs containing {nr} research rows, removed {len(new)+len(old)} accounted-for pending files, and recorded three explicit interpretation corrections.
No readable Eye plaintext was sought or found, and the next useful task is to test the exact symmetry condition on saved non-deck route and context traces.
'''
    top='''
## Isomorph preservation theory and lane1 fold — October 29, 2026

Owner/orchestrator step198/lane1; synthetic Tier1, saved packets only. [Report](ISOMORPH_PRESERVATION_THEORY_20261029.md), [saved validation](../results/isomorph_preservation_theory_20261029/VALIDATION.json), [classification](../results/isomorph_preservation_theory_20261029/CLASSIFICATION.md), [fold receipt](../results/isomorph_preservation_theory_20261029/LEDGER_FOLD.json). No Eye read/hash/fit, new source/key draws, readable Eye plaintext, cipher SIGNAL, Tier2 promotion or recovery-gate credit.

'''+CORRECTIONS+f'''
| Date / tier / ID | Hypothesis / expected observation | Test | Result / numerical line | Limits |
| --- | --- | --- | --- | --- |
|2026-10-29 / Tier1 / IP198-theory|A fixed output relabelling survives exactly when the paired continuation states remain output-compatible.|Equality-kernel theorem, greatest fixed-sigma bisimulation, label-action commuting proof, no-double killed-chain recurrence.|NOTHING / conditional theory established; 7,380 kernel pairs,511 fixed-action words,15 exhaustive no-double recurrence checks; planted failure at symbol3.|Preservation alone implies none of the six frequency floors; face/clock dependence is not a universal refutation.|
|2026-10-29 / Tier1 / IP198-saved|Fixed actions or synchronized frames retain copied passages; unrelated moving banks shorten them.|32 balanced saved originals per9 mechanisms; independent forward state machine, sealed length predictions, separate equality-kernel measurement and canonical detector.|NOTHING / informed validation PASS:9/9 cohort predictions,8,166 lengths with0-character error,295,776 characters and4,445 detector hits replayed; TS4 all998 suffixes survive after4letters.|Retrospective selected saved cohorts, dependent copies, supplied synthetic keys; no blind population accuracy or recovery claim.|
|2026-10-29 / Tier1 / IP198-classification|The historical failures have distinct transition, frame, source or graph causes.|Classify documented screens/re-screens100–192; retain stops and unexecuted variants.|UNCLEAR for cipher identity; WH8 actually passes six floors, refrain retains TC but changes source, and four hash/rebuild means8.857–8.995 agree with independent-bank8.910 within.09character.|Non-TC equivariant machines and compatible sparse interruptions remain open; no new encoder built.|
|2026-10-29 / Tier1 / IP198-fold|Finished handoffs can be integrated once and pending copies retired.|Fixed30-file snapshot, origin blob checks, exact SHA markers, three owner corrections, idempotent replay.|NOTHING / documentation PASS:{len(new)} new handoffs/{nr}rows,{len(old)}already integrated,{len(new)+len(old)}pending files removed;187and193+excluded.|Original notes/receipts and Git history preserved; no new AGENTS completed section.|

### Finished lane handoffs in the fixed step198 snapshot

'''+('\n\n'.join(blocks))+'\n\n### Previous daily summary retained\n\n'
    path.write_text(summary+top+ledger)
    updated=path.read_text()
    for e in entries:
        if e['status']in ('FOLDED','ALREADY_FOLDED'):
            assert updated.count('sha256:'+e['sha256'])==1
            if e['status']=='FOLDED':assert transform((S.ROOT/e['path']).read_text(),e['step'])in updated
    # Delete only after all integration and publication assertions pass.
    for e in entries:
        if e['status']in ('FOLDED','ALREADY_FOLDED'):(S.ROOT/e['path']).unlink()
    S.dump('LEDGER_FOLD.json',dict(status='PASS',snapshot_sha256=S.pin(S.OUT/'FOLD_SNAPSHOT.json')['sha256'],entries=entries,new_handoffs=len(new),new_research_rows=nr,already_integrated=len(old),deleted_pending=len(new)+len(old),excluded_steps='187 and >=193; only start snapshot considered',corrections=[158,175,'156/171'],historical_notes_and_receipts_unchanged=True,ledger_sha256_after_fold=S.pin(path)['sha256'],code_sha256=S.pin(Path(__file__))['sha256']))
    print(json.dumps(dict(new_handoffs=len(new),new_research_rows=nr,already_integrated=len(old),deleted_pending=len(new)+len(old))))

if __name__=='__main__':main()
