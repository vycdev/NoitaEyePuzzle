from rsync997_common import *
import rsync997_fallback_models as M
from rsync997_fallback_campaign import eligible

def main():
 qs=eligible();assert qs and read(R/'GATE_FB_SOURCES997.json')['complete']
 files={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('rsync997_fallback_*'))if p.is_file()}
 for name in['common.py','nulls.py','nullcert.py','null_kernel.cpp','null_detect.cpp','sources.py','reference.py','models.py']:
  p=ROOT/('scripts/rsync997_'+name);files[str(p.relative_to(ROOT))]=sha(p)
 f=dict(before_gate_plants=True,proposals=qs,domain=[0,M.DOMAIN],nominal_keys=M.DOMAIN,seconds_per_call=1200,selection='Minimum numeric complete legal key; no crib, corpus lookup or language score.',owner_rule='>=3/4 EXACT planted plaintexts, independent exact full-packet re-encryption, zero keys in every matched null. Stronger than98%+equivalence, no retries after failure.',source_books=read(R/'GATE_FB_SOURCES997.json')['chosen'],sources_sha256=sha(R/'GATE_FB_SOURCES997.json'),source_recipe_sha256=sha(ROOT/'scripts/rsync997_fallback_source.py'),seeds='997500000/997510000/997520000+10*j+i for source/key/null,i0..3',files=files,binary_sha256=sha(G/'fallback_sweep.dylib'),null_binary_sha256=sha(G/'null.dylib'),source_rule='Word-boundary copied phrases including6 preceding characters; explicit two-letter edits24/32 followed by spaces27/35; no ciphertext selection.',separation='Generate, input-only solve, full-cohort output seal, then grade; procedural single-executor separation only.')
 write(R/'GATE_FB_FREEZE997.json',f)
 write(R/'EYE_FB_FREEZE997.json',dict(before_gate_plants=True,proposals=qs,domain=[0,M.DOMAIN],files=files,binary_sha256=f['binary_sha256'],null_binary_sha256=f['null_binary_sha256'],packet_sha256=PACKET_SHA,null_seeds='997900000+4*(32+j)+i,i0..3',order='Four certified Eye-parent null searches and their seal, zero legal keys required; then one whole-domain Eye call. No repeats.',seconds_per_call=1200,latest_start_awake_seconds=12900,naming='Only frozen nonlinear naming and affine m,b; register q paid. No fitted output relabelling.'))
 (R/'GATE_FB997.md').write_text(f'''# GATE997 fallback extension — frozen before these fresh plants

Eligible local indices{qs}, global indices32+j. Complete(m,q,b) key domains
have{M.DOMAIN:,} keys: m1..82,q0..82,b0..82. Public independent reader jumps,
nonlinear83-label naming and clock reset rates are fixed in FALLBACK_FREEZE997.
A guarded candidate equal to the previous raw label advances by1; disjoint
successor sets prove unique newest-letter decoding and no adjacent doubles.
The register resets after spaces to q+rate*(t+1). A four-letter synchronizing
word is proved in CONTROLS_FB997; a space-free word can preserve state
differences forever, so this is outside every uniform SY_k.

All calls use the exact input-only native whole-key census,1200second cap,
1000survivor cap, minimum numeric legal-key selection, independent literal
re-encryption, and all1027 positions. No crib, language score, source identity
or book search reaches the solver. Four fresh books per alphabet are disjoint
by IDs and raw/exact/collapsed hashes from506 original metadata manifests and
all main-gate/rejected books. They are selected before plants using metadata
only in GATE_FB_SOURCES997. The source recipe conditions public prose on word
boundaries, explicit edits24/32 and spaces27/35. It keeps the933 prefix tree
and relocated18 copied24-letter passages with6 preceding characters. Source
feasibility retries are frozen at32 and inspect no ciphertext; no encrypted
plant is redrawn. Gate structure/flatness/occupancy are reported without
selection. These are synthetic edited/copy-joined texts, not untouched prose.

Source/key/null seeds997500000/997510000/997520000+10*j+i,i0..3. Seal the
whole cohort's outputs before answer grading. This is procedural input-only
separation, not an independent-human or OS blinding claim. Pass requires3/4
EXACT plaintexts, exact independent re-encryption and all four certified
matched nulls exhausting with zero legal keys. This is stricter than the
owner98%+proven-equivalence rule. No retry follows a failed gate. A null key
is LEGALITY_LOOSE and stops that member. No Eye call precedes this pushed
protocol and the pushed passing gate results.
''')
 (R/'EYE_RUN_FB997.md').write_text(f'''# EYE_RUN997 fallback extension — once per passing member

Only GATE_FB997 passers qualify. Reuse the authenticated single-law-read933
packet SHA{PACKET_SHA}; no new raw read or new law check. Four certified
Eye-parent nulls precede each actual call, seeds997900000+4*(32+j)+i,i0..3.
The same904/759 builder and independent959 detector protect all detected
isomorphs and borders. No replacement seed. Exhaust and seal all four domains;
any legal null key stops the member. Then exactly one crib-free call exhausts
all{M.DOMAIN:,} complete keys, cap1200seconds, same minimum-key rule, no extra
naming/phase or language score. Independently re-encrypt any survivor, record
exact text and key and stop for readability review. Readable text stops all
other work. Empty domains exclude only these finite frozen members. Calls
start by3h35, hard4h awake/300machine minutes/two workers. Unaffordable work
goes only to unsubmitted REQUEST_FB_DRAFT_997.json. No long-job changes.
''')
if __name__=='__main__':stage('stage3_fallback_gate_protocol',main)
