"""Freeze before accessing any lane-8 saved packet counts."""
from common import *

clock('Stage1 before theory/protocol seal')
dump('PROTOCOL.json',dict(task=256,namespace=256000000,
    saved_validation_packets=64,selection='first 64 TB3 records in lane8 main_v2 file order',
    saved_outcomes_not_yet_accessed=True,
    class_definition='all distributions over fixed N83 injective readers, S and letter permutations U=S T; universal no-double; optional support<=2m and TC restrictions; includes cyclic/affine banks and periodic actions',
    key_law='quenched per-letter actions, retained in transfer state',
    source='exact step121 TB3 S0; no source changes or Eye data',
    objective='ratio of expected lag17..32 count to expected lag1..32 count',
    constraints={'E_b_min':110.904,'E_C6_min':32.509,'E_S2_min':40},
    secondary='opportunity-weighted log-rate OLS of four expected bins with .5 half-count',
    validation='exact conditional relative-permutation operator on supplied key/source paths; seal predictions before reveal; every saved lag integer, independent physical/scalar recount; 95% packet-cluster mean intervals per bin',
    fail='any exact saved/predicted count or rational scalar difference => THEORY FAIL and stop',
    optimization='derive exact outer collision relaxation, certify primal/dual if attainable; attempt source-aware action constraints. A loose upper bound or a finite source sample is not the requested S0 maximum.',
    verdicts=['OBSTRUCTION','ESCAPE-CANDIDATE','ESCAPE-NONE','CAPABILITY FAIL','THEORY FAIL'],
    stage3='only on certified ESCAPE, power check from 234/248 paired variances then fresh paired32 pilot with binding stated criteria; otherwise not run',
    prior_exposure=['named finished reports, theory summaries and published Eye scalars; no lane8 packet/score counts opened',
                    'notes/research-map filename and keyword discovery displayed unrelated summary references; prohibited running directories not opened'],
    scope='synthetic only; no unknown-key recovery or recovery-gate credit'))
seal('PROTOCOL_SEAL.json',[OUT/'PROTOCOL.json',OUT/'THEORY.md',OUT/'predict.py',
     OUT/'validate.py',OUT/'finite.cpp',OUT/'FINITE.json'])
clock('Stage1 theory/protocol checkpoint sealed')
