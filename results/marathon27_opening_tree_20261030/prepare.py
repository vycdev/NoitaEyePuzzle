"""Stage0 catalogue and pre-generation specification. Synthetic inputs only."""
import datetime as dt
import hashlib
import json
import shutil
import time
from pathlib import Path

D = Path(__file__).resolve().parent
ROOT = D.parents[1]
G = D / 'generated'
START = dt.datetime.fromisoformat('2026-10-30T03:27:53+00:00')

def save(name, value):
    (D/name).write_text(json.dumps(value, indent=2, sort_keys=True)+'\n')

def pin(p):
    b = p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())

# These are reasoning perspectives of one serial executor, not agent processes.
personas = ['Codebook accession clerk', 'Telegraph key-sheet dispatcher',
            'Software build dependency engineer', 'Phylogenetic coalescent modeler',
            'Roguelike terrain seed programmer', 'Wreath-product algebraist']
ideas = [
 ('RI3',1,True,0,'Ternary indicator trie', 'Independent three-trit message indicators select nested face relabelings at three cumulative geometric(1/8) epochs during a32-token common leader.', 'More indicator-shaped rooted clades and variable depths than the conditioned B0 tree; short same-clock isomorphs after key release.', 'IM21-SHARED; divergence-profile opening-tree row', 'Those rows condition on a specified source tree; this samples a radix key trie and release epochs.'),
 ('STB',2,True,3,'Random binary copy stemma', 'Random nonempty binary splits recursively copy a common32-token leader; cumulative geometric(1/8) branch lengths and distinct child fork letters.', 'Higher binary-node fraction, random labeled clades and depths; K0 keeps long later copied motifs.', 'IM21-AS2; related-text genealogy triples/all', 'Prior laws reorder fixed E1/W1 spans or fix two root triples; this samples tree topology and edge depths.'),
 ('CGE',3,True,5,'Cyclic key epochs', 'A common uniform83-cycle face permutation, independent uniform message exponents and one geometric(1/8) release clock act on a common32-token leader.', 'An early multifurcation and long nonliteral aligned header maps; same-clock maps form powers of one generator before the leader ends.', 'step210 finite-cycle coset; IM20-CG8', 'Coset work tests published maps and CG8 aliases action letters; neither generates nine message keys by cyclic powers at a release clock.'),
 ('HSH',4,True,2,'Hash avalanche child keys', 'Each child indicator hashes its parent deck to an unrelated starting deck after a public leader.', 'A star of divergences at release and loss of cross-clade resumed covariance unless the shared actions stay fixed.', 'IM18-RA12 chart; IM20-RK0', 'Child keys depend on parent indicators, rather than context charts or an identical reset deck.'),
 ('FIF',5,True,1,'Key-sheet queue inheritance', 'Messages consume nested prefixes of a FIFO queue of seed updates; queue exhaustion releases child-specific decks.', 'Depth gaps quantized by key-sheet chunk size; siblings share queue-tail maps.', 'IM17-Q4; IM20-RK0', 'Q4 is per-letter mutable state; this queue manages per-message initialization.'),
 ('COW',6,True,4,'Copy-on-write RNG state', 'A seed tree clones PRNG state, then each leaf skips a sampled number of draws before deriving its deck.', 'Clades follow common draw histories; seed skip distances predict coset-like maps only for linear output permutations.', 'A81 RNG rejection; IM24-ID83', 'Historical RNG work directly emits labels; this generates correlated legal deck keys.'),
 ('WRH',7,True,5,'Wreath-product indicator blocks', 'An indicator permutes disjoint face blocks and independently rotates each block at release.', 'Divergence outputs localize to moved blocks and partial passage maps share a block system.', 'IM20-IS8; step210 coset', 'Block system belongs to correlated message-key space, not a single action island.'),
 ('CAD',8,True,0,'Codebook accession prefix', 'A variable-length prefix code encodes an accession path before all bodies return to the common K0 channel.', 'Kraft-constrained depth inventory and rejoined common channel, unlike continued source forks.', 'terminal wrapper completion; opening-tree carrier-capacity I1', 'Prior wrappers concern suffix checksums/carrier capacity, not a generative prefix code.'),
 ('DAG',9,True,2,'Build-dependency key cache', 'Message keys are cached at dependency nodes and reused until a parent content hash changes.', 'Tree-shaped openings can have cross-tree identical key states and non-tree covariance cycles.', 'IM20-DD4; related-text templates', 'This is a content-addressed message-key DAG rather than a routing deck.'),
 ('BRN',10,False,3,'Fixed edited root triples', 'Two fixed source roots receive independent sparse edits under reset K0.', 'Given the tree, no new key-management prediction.', 'related-text genealogy triples/all; step393 A+BE3', 'Explicit baseline extension; catalogue only.'),
 ('REF',11,False,1,'Repeated telegraph refrain', 'A fixed repeated phrase follows each changed address under K0.', 'Copied phrase isomorphs; does not force equal ciphertext or the full mask.', 'IM21-REFRAIN', 'Same source principle, no new prediction.'),
 ('RST',12,False,4,'Periodic deck reset', 'At fixed token boundaries every message resets to the common deck.', 'Shared tails can rejoin exactly, but covariance can break across reset boundaries.', 'IM20-RK0; IM18 resynchronization', 'Changed clock trigger only; no new principle credit.'),
 ('ANAG',13,False,3,'Anagram ancestor edits', 'Descendants reorder equal-length words in an inherited source opening.', 'Equal end states only when the ordered action products coincide.', 'IM21-ANAG4/WORD/BLOCK8', 'Closed source-reordering principle.'),
 ('GEO',14,False,5,'Sparse action discrepancy', 'All messages share one key; differing source tokens perturb a small action support.', 'Shared continuation can avoid discrepancy support and resume literal agreements.', 'IM20-IS8; thirteen-run R3', 'Known transported-reader avoidance, not new tree generation.'),
 ('LAT',15,False,0,'Common source with Latin reader', 'A short input register permutes the semantic read bank.', 'Local finite-memory differences without a new tree prior.', 'IM21-LF4; IM22-LF4', 'Existing reader family; catalogue only.'),
]
catalog = [dict(id=x[0],rank=x[1],new=x[2],persona=personas[x[3]],name=x[4],mechanism=x[5],prediction=x[6],nearest_closed=x[7],distinction=x[8],selected=x[1]<=3,cheapness=6-(x[1]-1)//3,plausibility=6-(x[1]-1)//3) for x in ideas]
save('CATALOG.json', dict(personas=personas,ideas=catalog,new=9,extensions=6,novelty_scope='Concrete repository-scoped message-generation laws; no worldwide novelty claim. Rank is ordinal cheapness times plausibility; ties catalogue order.'))
read_notes = ['notes/THIRTEEN_RUN_THEORY_20261029.md','notes/MARATHON20_MERGEABLE_DECKS_20261029.md','notes/MARATHON21_SOURCE_LAW_13RUN_20261029.md','notes/MARATHON26_RETURN_TIMING_20261030.md','notes/W1_E2_COSET_CERTIFICATE_SCREEN_20261029.md','notes/COSET_FINITE_CYCLE_CERTIFICATES_20261029.md','notes/IDEAS.md','data/research-map.json','notes/K0_S2_E8_JOINT_CENSUS_20261030.md','notes/K0_SIX_FLOOR_FRESH_CALIBRATION_20261030.md']
save('OVERLAP.json', dict(pins=[pin(ROOT/p) for p in read_notes],terms=['opening tree','indicator','stemma','per-message seed','parent message','key derivation','349','393'],findings='Fixed-tree source laws and source reorders are prior; variable key-indicator tries and message-key cyclic epochs were not found. Manuscript-stemma persona already occurs in IM21, so the new perspective is a coalescent generative model, not that name.'))
protocol = dict(
    stage0_deadline_seconds=2400, cap_seconds=14400, workers=1,
    arms=['B0','RI3','STB','CGE'],pilot_n=8,main_n=32,
    seeds=dict(rehearsal=461000000,pilot=461010000,main=461100000,bootstrap=461900000),
    balance='Alternate English and Finnish; inherited trial modulo9 book selector; exactly half each.',
    B0='Unchanged step393/370 A+BE3 TB3 m16 source; RA12 ordered TC8 K0; edit namespace271000000.',
    generated_leader='Replace first32 plaintext tokens by one independently sampled common same-book32-token window. Keep all later A+BE3 source tokens. This32 power-of-two window is fixed before generation; no Eye depth sets a mechanism parameter.',
    RI3='Three independent trits per body. Cumulative geometric(1/8) epochs, each >=1. At each epoch<32, left relabel the physical deck by a permutation derived from the nonempty indicator prefix; digit0 gets identity. Same prefix means same permutation. No per-outcome rejection.',
    STB='Random recursive binary partition: shuffle members, uniform split1..m-1. Each node fork at parent fork+geometric(1/8), root parent0. If fork>=32 stop recursion and mark censored. Distinct uniform fork letters for the two children. Modify only fork positions, keep common leader elsewhere. No per-outcome rejection.',
    CGE='One uniform83-cycle g, one geometric(1/8) release clock. Independent body exponents uniform0..82. If release<32, left relabel deck once by g^exponent. Keep actual prior emitted face at release. No per-outcome rejection.',
    codec='Persistent physical K0 deck D; emit through injective read bank excluding the actual previous output via one spare-face guard; update D by the unchanged letter action. A release left-relabels D before the current bank. Guard changes the effective bank only, matching393. Independent face-to-site decode and re-encrypt.',
    null='One own protected-block null per original. Detect all canonical length>=24/strength>=3/max25%literal-equality isomorph blocks. Preserve full observed longest opening per body plus its fork symbol, body histograms, detected block kernels under a common feasible label permutation, and zero doubles. 2048 feasible transposition proposals plus residual shuffle. No uniform mixing claim. Only task-local copy of393 null; no444 paths.',
    primary=dict(RI3=dict(statistic='tree_distance',direction=1,eye=0),STB=dict(statistic='binary_fraction',direction=1,eye=.4),CGE=dict(statistic='aligned_iso_length',direction=1,eye=None)),
    candidate='Same statistic and direction as primary. Require separation from B0, null specificity, floor retention, published Eye statistic inside mechanism central95 and outside B0. CGE has no published aligned-isomorph length target in the supplied scalar set, so cannot earn CANDIDATE from an invented target. The literal target tree has distance0 and binary fraction2/5; B0 contains these by construction. No tree-only CANDIDATE can occur.',
    statistics=dict(
      tree='All36 pairwise LCPs; sorted internal (leafset,depth,arity) nodes; topology Robinson-Foulds symmetric difference to quoted Eye clades, plus mean absolute36-depth difference/32 =>tree_distance. Binary fraction among internal nodes. Fork depth sorted vector and unlabeled arities. Source and ciphertext trees both retained.',
      divergence='For every actual internal node: outgoing symbol multiplicity, arity, fanout concentration sum(child_size/n)^2; first-fork output repeat/semantic input repeat counts; leading shared length. No new Eye scalar estimated.',
      passages='Canonical unchanged detector; all extras and distinct signed offsets, plus sum(length) of same-clock offset0 nonliteral passages (aligned_iso_length), count passing start>=pair LCP, and arrow-map covariance agreements across overlapping passages. Full E1/W1 mask first49 and Hamming agreement with quoted24=4!=4=4!=13=; no full-mask probability claim.',
      coset='For W1/E2, choose longest detected passage per distinct signed offset; first four ordered offsets. Record count, common-domain commutator evidence, and necessary single83-cycle coset constraints at those actual offsets (no arrow fitting). Less than four is UNAVAILABLE, nonrejection UNRESOLVED. Existing actual W1/E2 remains UNRESOLVED.',
      floors='Canonical six counts and hits at18/13/4/69/119/25, closure UNKNOWN not a hit, triangle conflict veto. FLOOR_LOSS if ANY floor fails in >n/2 mechanism groups. Joint and every marginal rate with intervals reported.',
      card='All six v3 scalars: flatness,b,bc,T_b,T_bc,EW_b; retain canonical OPEN masks for historical scalar comparability even when generated tree differs; additionally report generated-opening b. These are descriptive, no card gate. S2/E8 are descriptive compatibility counters, no timing-law search.',
    ),
    separation='One-sided paired sign test on primary statistic; ties omitted. Main Bonferroni alpha=.05/3 for both mechanism-minusB0 and own-null-minusB0; report whole-group paired stratified bootstrap95 mean differences, 2000 draws. Pilot plug-in bootstrap:2000 balanced n32 resamples of eight paired differences; require >=.8 rejection at alpha=.05/3 and positive mean. Pilot bounds are empirical conditional projections, not guaranteed power.',
    null_reaches='Own null separates from B0 in same direction at alpha=.05/3 AND absolute primary mean(mechanism-null)<=.1*abs(mean(mechanism-B0)). Opening-tree signatures are null invariants by construction; such results are expected non-specificity, not a cipher discovery.',
    verdict_order=['FAILED_CONTROL','NULL_REACHES','FLOOR_LOSS','INDISTINGUISHABLE','CANDIDATE','EYE_CONSISTENT_BOTH'],
    fallback='The requested final enum is used only after all earlier kill tests. Explicit placement flags still state INSIDE_BOTH, INSIDE_B0_ONLY, INSIDE_MECHANISM_ONLY,OUTSIDE_BOTH, or UNAVAILABLE; the enum alone does not establish coverage.',
    controls='Before pilot, run serialized physical groups through score/export/aggregator/prose for every verdict branch. Rehearsal reference targets are independently generated synthetic statistics, never modified Eye numbers. Repeated realizable groups are allowed only as correlated capability instruments; no population power credit. Reject missing/duplicate/altered score rows, bad key replay, bad null histogram and bad null block map.',
    stage_gates='If no mechanism pilot power passes, PILOT_STOP. Otherwise main on surviving arms+B0+own nulls; fresh seeds,32 groups per arm. Full replay and seals before aggregation. No Eye inputs or unknown-key recovery.'
)
save('DESIGN.json',protocol)
save('IDEA_SEAL.json',dict(before_any_generated_cohort=True,pins=[pin(D/n) for n in ['CATALOG.json','OVERLAP.json','DESIGN.json']]))
base=ROOT/'results/k0_s2_e8_joint_census_20261030'
for src,dst in [('source.cjs','source.cjs'),('tc109.cjs','tc109.cjs'),('encoders.cjs','encoders.cjs'),('physical.py','physical_base.py'),('block_null.cjs','block_null_initial.cjs')]:
    shutil.copyfile(base/src,D/dst)
shutil.copyfile(ROOT/'results/marathon18_late_resync_20261029/encoders.cjs',D/'core.cjs')
shutil.copyfile(ROOT/'results/canonical_saved_card_census_20261029/counters.py',D/'counters.py')
closure=json.loads((base/'INPUT_CLOSURE.json').read_text())['files']
local=[]
for q in closure:
    old=q['path'];part=old.split('/NoitaEyePuzzle',1)[1];part=part[part.index('/'):]
    p=ROOT/part.lstrip('/')
    assert p.exists(),str(p)
    item=pin(p)
    assert item['sha256']==q['sha256'],str(p)
    local.append(item)
save('INPUT_CLOSURE.json',dict(files=local))
for n in ['tmp','cache']:(G/n).mkdir(parents=True,exist_ok=True)
save('ACCESS.json',dict(owned=['notes/MARATHON27_OPENING_TREE_20261030.md','notes/pending/step461_IDEAS_ROWS.md','results/marathon27_opening_tree_20261030/'],read_notes=read_notes,shared_code_and_books=[q['path'] for q in local],forbidden_steps=[425,450,452,444,453,454,455],raw_eye_reads=0,private_fixture_reads=0,other_clone_writes=0))
used=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
assert used<2400
with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage='stage0 checkpoint',utc=dt.datetime.now(dt.timezone.utc).isoformat(),charged_seconds=used))+'\n')
print(json.dumps(dict(stage0='PASS',ideas=len(catalog),new=9,extensions=6,selected=['RI3','STB','CGE'],charged_seconds=used)))
