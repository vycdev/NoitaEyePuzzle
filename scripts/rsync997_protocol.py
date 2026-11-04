from rsync997_common import *
import rsync997_extended as M
from rsync997_campaign import eligible

def main():
 qs=eligible();assert qs
 assert read(R/'GATE_SOURCES997.json')['complete']
 files={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('rsync997_*'))if p.is_file()}
 base=dict(before_gate_plants=True,proposals=qs,domain=[0,M.DOMAIN],key_bits=math.log2(M.DOMAIN),seconds_per_call=1200,max_survivors=1000,selection='Minimum numeric complete legal key, all survivors retained. No crib, language model or book identity.',files=files,binaries=read(R/'BINARIES997.json'),source_books=read(R/'GATE_SOURCES997.json')['chosen'],sources_sha256=sha(R/'GATE_SOURCES997.json'),source_inventory_sha256=sha(R/'SOURCE_INVENTORY997.json'),source_recipe_sha256=sha(ROOT/'scripts/rsync997_source.py'),procedural_separation='Separate generate, input-only solve, cohort seal and answer-grade invocations in one executor. No independent-human or OS blinding claim.',owner_rule='>=3/4 EXACT planted plaintexts (stronger than98% plus proven equivalence), exact independent all-message re-encryption; every matched null exhausts with zero legal keys; no retries after a failed gate.',seeds='997300000/997310000/997320000+10*j+i for source/key/null,i0..3',structure='Frozen synthetic933 prefix tree and two-edit E1/W1 skeleton. Shifted copy topology18 relocated after49,24 symbols with3 preceding letters. Gate structure/occupancy/flatness are all reported; no rejection sampling on ciphertext. Source-only32 feasibility attempts frozen. Initial screen is finite, not a universal flatness claim.')
 write(R/'GATE_FREEZE997.json',base)
 eye=dict(before_gate_plants=True,proposals_in_order=qs,domain=[0,M.DOMAIN],nominal_keys=M.DOMAIN,seconds_per_call=1200,frame='933 c0-dropped E1,W1,E2,W2,E3,W3,E4,W4,E5',packet_sha256=PACKET_SHA,source='Single law-stage raw read, reused authenticated generated packet; no second raw read',nulls=4,null_seeds='997900000+4*j+i, original proposal indexj, i0..3',null_builder='Owned996 production904/759 plus independent959 certificate. All detected parent isomorphs and borders protected; no regenerated seed.',order='Gate passing only. Four certified Eye-parent null full-domain calls, seal, require zero legal keys; then exactly one crib-free full-domain Eye call. No retries or rescoring.',readable_stop='Every surviving complete key independently re-encrypted and candidate text recorded. Stop further work for immediate readability review; readable text stops other research.',files=files,binaries=base['binaries'],latest_eye_start_awake_seconds=12900,whole_call_cap_seconds=1200,request='Unaffordable domains only in unsubmitted REQUEST_DRAFT_997.json; no job modification or contact.')
 write(R/'EYE_FREEZE997.json',eye)
 (R/'GATE997.md').write_text(f'''# GATE997 — frozen before gate generation

Eligible indices {qs}; rules in MEMBERS997/EXPANSION_FREEZE997. Each complete
key is affine83 naming multiplier1..82, salt0..40, offset0..82: {M.DOMAIN:,}
keys ({math.log2(M.DOMAIN):.3f} bits). The alphabet order, reset history000,
public clock and context circuits are fixed and have no unpaid naming freedom.
Each input-only search exhausts the full domain, cap1200seconds/1000survivors.
Select the smallest legal key. No crib, text scoring, corpus identity or search
of the source books is used. Every full-packet survivor is re-encrypted by the
separate literal arithmetic encoder. Exact legality covers all1027 symbols.

Four fresh books per alphabet are pinned in GATE_SOURCES997.json and tested
against506 committed source manifests including numeric994, using book IDs and
raw/exact/collapsed normalized hashes. Books are shared between mechanisms;
no independence across mechanism results is claimed. They were selected using
metadata only. The original Finnish numeric range exhausted; the disclosed
public-language catalogue supplement supplies the remaining books before any
gate plant or score. Source joins, copied windows and two synthetic edits are
disclosed in rsync997_source.py. Copied passage coordinates differ from996.

Seeds source/key/null997300000/997310000/997320000+10*j+i, i0..3.
At most32 source-only feasibility attempts (+1000*attempt); no encrypted
plant may be retried. All eight outputs per mechanism AND the whole cohort
must be sealed before any answers are read. Separation is procedural with
input-only consumer invocations; no independent-human or OS blinding claim.

Pass requires at least3/4 EXACT plaintext recoveries, with independent exact
re-encryption and zero legal keys in all four certified matched structural
nulls. This is stronger than the owner98%-plus-proven-equivalence gate, and
avoids assuming the plaintext class is nontrivial. If partial candidates occur,
record their accuracy and legal re-encryption but they do not qualify here.
No retry, solver adjustment or regrading follows a failed gate. Null keys mean
LEGALITY_LOOSE and stop that member. A pass authorizes only the once-only Eye
procedure below. All structure facts are reported without selecting/redrawing
any gate ciphertext. Occupancy/flatness screen success is a finite statement.
''')
 (R/'EYE_RUN997.md').write_text(f'''# EYE_RUN997 — one crib-free whole-key call per passing member

This document and the gate are pushed before any gate plant. Use only the
frozen933 framed packet SHA256 {PACKET_SHA}, read once at the law stage under
LAWS997. Reusing this packet for authorized searches does not reopen raw input.

Only GATE_PASS members qualify. Before each actual call, generate four
Eye-parent nulls with seeds997900000+4*j+i, original proposal j and i0..3.
Use the fixed904/759 builder with all959 detected isomorph blocks and borders
protected; independently certify body histograms, forks, no doubles, labels,
protected blocks, fixed values, and nontrivial change. The builder does not
promise to preserve the extra49-tick mask; its actual mask is recorded.
No replacement null seed is permitted. Exhaust all four domains and seal
outputs first; any legal null key stops that member.

Then exactly one exhaustive call checks all{M.DOMAIN:,} complete keys, under
the same1200-second cap, minimum-key selection and exact1027-symbol legality.
No Eye crib, language score, book search, naming fit, partial domain or repeat
is allowed. Every legal candidate is re-encrypted independently, exact text
and key recorded, and further work stops for readability review. Readable text
ends all other research. Empty domains exclude only these frozen finite models.
All nine bodies and published structural facts were exposed previously; no
held-out message claim is made. New calls stop by3h35; hard cap4h awake,
300 summed machine minutes, at most2 workers. Unaffordable domains go only to
unsubmitted REQUEST_DRAFT_997.json; never change or submit a long job.
''')
if __name__=='__main__':stage('stage3_gate_eye_protocol',main)
