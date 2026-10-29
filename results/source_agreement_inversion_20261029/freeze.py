from common import *
import subprocess
def main():
 clock('Stage2 before source-family/grid freeze; no fresh draws')
 cells=[]
 for e in [.05,.15,.3,.5,.7]:
  for L in [1,4,12]:
   for d in [0,-.5]:
    cells.append(dict(id=len(cells),e=e,L=L,d=d,status='IMPOSSIBLE' if e==.7 and L==1 else 'RUNNABLE'))
 books=json.loads((ROOT/'results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books']
 pins=[pin(ROOT/b['path']) for b in books]
 closure=json.loads(subprocess.check_output(['node','--single-threaded','--v8-pool-size=1','-e',"const w=require('./results/source_agreement_inversion_20261029/worker.cjs');process.stdout.write(JSON.stringify(w.inputs()));"],cwd=ROOT,env=env(),text=True))
 save('INPUT_CLOSURE.json',dict(status='SEALED_BEFORE_DRAWS',files=[pin(x) for x in closure],generator_warmup_only=True))
 p=dict(status='FROZEN',utc=dt.datetime.now(dt.timezone.utc).isoformat(),namespace=252000000,cells=cells,
  input_scope='Synthetic keys/texts only; published Eye constants from task only; forbidden running-step output paths never accessed.',
  source_law='Same pinned natural common template and exact opening tree as historical arm A. Replace original 12% independent substitutions with independent-per-body two-state edit masks after OPEN[i]+1. Retain exact historical copied-motif placements/tokens and BE3 builder. Replacement tape is a uniform contiguous window from the same book per body; a mask can select a letter equal to the template.',
  rate='e is starting marginal MASK occupancy, not changed-letter fraction. e_t=e*(1+d*k/(eligible-1)); d=-.5 halves the target along each mutable body. Initial state Bernoulli(e); P10=1/L; P01(t)=(e_t-e_previous*(1-1/L))/(1-e_previous). Thus marginal occupancy is exact and uncensored edit-run mean is L; finite masks, overlays and conditioning can alter realized summaries.',
  impossible='For L=1 edited sites cannot be adjacent, so stationary edit density cannot exceed 1/2. Both e=.7,L=1 cells request invalid transitions early, and are mathematically uninstantiable. Do not clip probabilities, invent samples, or count them as feasible.',
  packet_builder='TC-m16-L3 c=.015673386 makeKey/codec from step109; step121 BE3 forks, immediate length3 same-book overwrites, exact opening tree and universal no-double. Same key/template/copied motifs/BE3 plan in candidate and paired TB3-S0. Entire BE3 plans jointly rejected for opening violations in either arm, max100000. No outcome-based selection.',
  comparator_qualification='TB3-S0 retains exact historical independent 12% uniform-different-letter substitutions and motifs; candidate replaces that mask and replacement distribution with same-book tape. Thus paired intervention is the post-divergence edit law, not exclusively binary-mask bits. Joint opening conditioning is disclosed; not the identical marginal 239 cohort.',
  allocations=dict(pilot_base=252020000,quarantined_initial_pilot_base=252010000,grid_base=252100000,paired_pilot_base=252200000,pilot_n_per_runnable_cell=4,main_n_per_runnable_cell=16,balanced='Half EN/FI in every cell; alternating balanced trials; first8/last8 each balanced. Identical source/key trials across cells for paired descriptive contrasts, so cells are dependent.'),
  positive_control='On 4-packet pilot per cell: compute median F_late (lags17..32/S2) per cell. Average over the five e levels the paired difference (d=-.5 minus d=0) at L12. PASS iff absolute average change exceeds sample SD of the 28 cell medians. Direction also reported. No tuning/replacement draw. A failed control makes final label CAPABILITY FAIL and blocks Stage3; complete the unchanged main grid descriptively.',
  feasible='Central95 S2 contains66; central95 E8 contains.227; median E8<=.30; median b>=110.904; zero doubles. Central95 inverse empirical ranks ceil(.025n),ceil(.975n), two-middle median. Grid feasibility alone does not imply six-floor pass.',
  selection='Order cells using first8 only: descending number of joint packet hits (S2>=66, E8<=.227,b>=110.904), then descending number of S2/E8/b threshold containments, then ascending cell id. Select first overall-feasible cell whose first8 and other8 both independently satisfy the same feasibility rule; no reselection after fresh pilot.',
  law_test='Each cell S2 predicted median within20% observed; separately all four bin medians within20% (zero requires exact zero). All30/28 aggregate denominator distinctions explicit. Keyed singleton law is conditional identity even if100% passes; no state-free predictive accuracy claim.',
  reachable_max='Finite empirical envelope only: maximum median late-bin count among cells with median E8<=.227, plus observed packet maximum with packet E8<=.227 and its S2,b,C6. No universal/source-family upper bound or interpolation. With no qualifying cell report empty. Law identity supplies no extrapolation.',
  power='If positive control and feasible confirmation pass: paired grid candidate minus TB3-S0 E8 deltas. Empirical sign probabilities (ties retained); compute exact one-sided sign-test rejection probability by binomial non-tie count and conditional positive signs, p<.01. Try32 then48; stop if estimated power<.80. Plug-in finite-grid power is uncertain; report paired mean/variance and signs.',
  binding_pilot='Fresh n chosen32/48 paired groups; each of six structure floors in>=ceil(.1n); zero doubles; S2 central95 contains66; median b>=110.904; paired E8 decrease one-sided exact sign-test p<.01. CANDIDATE SOURCE LAW only if all pass, otherwise NONE; failed preconditions CAPABILITY FAIL or INFEASIBLE. No actual Eye run.',
  verification='Every emitted packet producer decode/encode, independent scatter decode and forward re-encryption. Independent six-scalar,C6,S2,E8,bins recount on>=8 fixed packets; all outcomes separate from law forecast seal. Replay four complete seeds. Source mask marginal/run and plan reconstruction checks. Non-singleton formula finite oracles.',
  definitions=dict(OPEN=OPEN,lag_bins=[[1,4],[5,8],[9,16],[17,32]],E8='first-eight/S2',eye=dict(S2=66,b=110.904,E8=.227,C6=32.509,lag_bins=[4,11,17,34],repeat_positions=363,repeat_classes=111),structure=dict(passages=18,extras=13,max_offsets=4,closures=69,noncommuting=119,triangle_agreements=25)),
  law_sha256=sha((OUT/'LAW_FREEZE.json').read_bytes()),input_closure=pin(OUT/'INPUT_CLOSURE.json'),books=books,book_pins=pins,
  code=[pin(OUT/n) for n in ['common.py','law_v2.py','worker.cjs','freeze.py','run.py']],
  prior_overlap='239 copy-only/all-same-input laws; step121 source edits;234 TB3 baseline. This is a new explicit drift/run grid, not a rerun or an Eye fit.')
 save('PROTOCOL.json',p);(OUT/'PROTOCOL.sha256').write_text(sha((OUT/'PROTOCOL.json').read_bytes())+'  PROTOCOL.json\n')
 clock('Stage2 grid protocol sealed checkpoint')
if __name__=='__main__':main()
