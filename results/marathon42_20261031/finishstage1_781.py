print('781_FINISH_STAGE1_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common781 import *
from saved781 import desc
v=[r for slot in range(2) for r in rows(G/f'saved_census{slot}.jsonl')]
assert len(v)==256*10,(len(v),collections.Counter(r['cell'] for r in v))
out={}
for s in [0,3]:
 x=[r for r in v if r['settle']==s];out[str(s)]=dict(n=len(x),cells=dict(collections.Counter(r['cell'] for r in x)),R=statistics.median(r['detected']['R']-r['plain']['R'] for r in x),J=statistics.median(r['detected']['J']-r['plain']['J'] for r in x),M=statistics.median(r['detected']['M']-r['plain']['M'] for r in x),largest=statistics.median(r['detected']['largest']-r['plain']['largest'] for r in x))
save('STAGE1_SHIFTS.json',dict(status='FROZEN_BEFORE_FRESH_DRAWS',scope='Pooled median detected minus full-body literal census, separately at s0 and s3. Equal256 observations per saved cell; no claim of source-independent transport.',shifts=out,source_hashes=[sha(G/f'saved_census{k}.jsonl') for k in range(2)],screen='Necessary empirical proxy only: source does not determine accidental ciphertext isomorphs or overhangs. Stage3 proceeds regardless of predictive error.'))
flat={**read(D/'SAVED_TABLES_PART0.json'),**read(D/'SAVED_TABLES_PART1.json')};save('SAVED_TABLES.json',flat)
brief={k:dict(n=z['n'],s=z['settle'],M_error=z['prediction']['M']['heldout_abs_error']['median'],M_range=z['prediction']['M']['heldout_abs_error']['range95'],largest_error=z['prediction']['largest']['heldout_abs_error']['median'],largest_range=z['prediction']['largest']['heldout_abs_error']['range95'],p_small=z['detected_small_given_plain_small'],shiftR=z['prediction']['R']['all_median_detected_minus_plain'],shiftJ=z['prediction']['J']['all_median_detected_minus_plain']) for k,z in flat.items()}
save('STAGE1_BRIEF.json',dict(cells=brief,shifts=out,screen_predictive=False))
save('PRECHECK_REPAIRS.json',dict(before_first_fresh_cipher=True,no_value=[dict(issue='754 bootstrap omits task directory from sys.path',fix='Marker/faulthandler then insert task directory in entry scripts.'),dict(issue='Historical object replay used fresh781 namespace and ordinary K0_LOW constructor',fix='Restore751 namespace for historical replay only and use pinned accepted-low constructor; all8 whole object hashes match.'),dict(issue='771 saved packets omit H',fix='Recount committed detector on saved synthetic ciphertext only; no new cipher.'),dict(issue='Book metadata dictionaries are not grouping keys',fix='Use book id; source/cipher measurements unchanged.')],definition_logic=[dict(issue='Prototype plaintext census excluded each maximum opening; task words require every full-body nonzero-offset run.',fix='Use full bodies with no opening cut in both native and independent census. Preserve prototype tables/bulk; rerun all saved source censuses. No fresh source or cipher draw had occurred and no menu used prototype values.',retired='generated/retired_opening_cut',status='CORRECTED_BEFORE_FRESH_SOURCE_DRAWS')],post_cipher_no_value=0,post_cipher_logic=0,post_cipher_formatting=0))
save('STAGE1_CHECKPOINT.json',dict(clock=clock('stage1_after'),saved_rows=len(v),complete=True,shifts_frozen=True))
print(canon(dict(saved_rows=len(v),shifts=out,cells=brief)),flush=True)
