#84 completed: fresh unknown-key cubic-graph recovery passes4/4

Status: synthetic capability PASS, October16,2026;0 Eye access or SIGNAL.

The frozen solver recovered every one of four fresh complete keys and all
nine plaintext streams per case. Exact key means all83 coordinate values R,
all27/28 plaintext shifts b and the common primer x0. The ONLY allowed
equivalence negates R,b,x0 simultaneously; plaintext remains identical.
83's full-host symmetry enumeration established precisely that ambiguity.

| Case | Inventory size | Distinct observed edges | Nodes | Seconds | Exact key/sign | Exact allnine plaintext |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| G01 |27|722|12044|3.24591|yes/+|yes|
| G02 |28|731|1463|0.606344|yes/+|yes|
| G03 |27|738|24778|6.40497|yes/-|yes|
| G04 |28|734|34765|12.3336|yes/-|yes|

Required>=3/4 on EACH measure; observed4/4,4108 exact plaintext characters.
No cap, retry, seed replacement or tuning. Allfour cases happened to expose
all83 labels; no missing labels were completed. Total73050 nodes and about
22.591 solver seconds, within120s/250000nodes per case. Complete solver
keys/texts are ignored generated data, pinned in MANIFEST rather than Git.

## What was actually fitted

Unknown R embeds the observed directed label graph into the fixed cubic
host: edgeu->v permits only R(v)-R(u)^3 in the28 allowed shifts. Propagation
uses directed supports, singleton AllDifferent, a global-domain Hall necessity
and observed reciprocal-degree<=host-degree. Missing observed edges have NO
constraint; repeated edges do not count twice. Sign is broken by R(0)<=41.
Branch MRV, incident edge degree, then label; values ascending. At a full
embedding the supplied98-character crib must derive a complete injective
meaning table/primer and allnine messages must decode/re-encrypt exactly.
The first complete decoder is sealed; this is not a uniqueness proof.

These fixtures have one complete known E1 pangram, covering every declared
meaning. EN27/EN28 are A-Z,SPACE / A-Z,SPACE,period. Other plaintext is uniform
filler with the observed length/header/shared-opening geometry, not a natural
language holdout. Arbitrary random complete R/action keys are generated once
from a secret seed after freeze; no source-derived key or known identity book.

## Separation and audit

The managed solver worktree was sparse-checked out to AGENTS.md ONLY before
export; root verified its top-level inventory. No historical data/results or
truth payloads remained. Exported files were solver.cpp, ignored solver.exe
and INPUT_PACKET.txt. Generator/evaluator code and EVALUATOR_PRIVATE.json
remained OUTSIDE that worktree. C++ file access reads only its explicit input
packet and writes its explicit output. All four outputs were copied/sealed
before evaluator answer access. Shared account/Git objects remain accessible:
this is evaluator/process-source separation, NOT OS-enforced blinding.

FREEZE and public controls were committed in cae73bd before packet generation.
Hash checks before generation,sealing and evaluation enforce unchanged source,
binary and original protocol snapshot. Public controls check4000 known events,
sign equivalence, separate singleton/edge contradictions, non-induced missing
edges, zero-node cap and unseen-label UNKNOWN policy; they earn0 fresh-key
credit. The four packet cases alone supply the fresh recovery result.

The post-seal evaluator compared proposed R,b,x0 and plaintext exactly, without
language scoring or hidden key equivalences. The seed appears only in that
post-seal EVALUATION receipt, allowing later reproduction without representing
it as fresh or blind. Original answer artifacts and every ignored output are
preserved; none is casually deleted or moved.

## Limits and next gate

This passes the retained recovery requirement for this specific frozen model,
but supplies no Eye evidence or plaintext.0 canonical/sourcepack access,
actual-input fitting, SIGNAL, Tier2 promotion or research-map nodes. The
earlier21 inverse-J fitter and other failed usefulness gates remain stopped.

An actual study still requires separate frozen source/settings/budget,
matched nulls and checked predictions. A lore crib may omit letters, unlike
this complete-coverage pangram. Unknown meanings cannot be filled or counted
as a complete decoder; changing recovery/acceptance criteria requires explicit
capability justification rather than quietly transferring a stronger claim.

## Reproduction

Python3.12 stdlib/Clang21.1.8 C++17. Exact compile command is in PUBLIC_CONTROL;
sources, original snapshots, binary,input,private answers,sealed output and
compact receipts have MANIFEST hashes. Original once-only sequence:

```
python scripts/cubic_graph_gate.py prepare
python scripts/cubic_graph_gate.py generate
<managed-worktree>/generated/solver.exe <managed-worktree>/generated/INPUT_PACKET.txt <managed-worktree>/generated/OUTPUT.json
python scripts/cubic_graph_gate.py seal
python scripts/cubic_graph_gate.py evaluate
```

For a fresh reproduction, create a NEW sparse managed worktree, use a new OUT,
WT and future authorized operational DEADLINE in a copied driver, and record
those edits. Source snapshots and original paths remain unchanged. To replay
the same cases, replace only the generator's secret seed draw with the published
post-seal seed and label the run REPRODUCTION, not fresh validation. Keep all
other generation/search/rules/budgets identical. No external dependencies,
downloads, login, private fixture, run_all, broad scan, new app task or posting.
