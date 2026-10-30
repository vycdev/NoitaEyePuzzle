"""Frozen numerical prose, rebuilt from serialized measurements."""
import math


def prose(s, states):
    ratios = [r['log2_sampled_max_over_min_M_interval'] for r in s['ratios']]
    finite = [x for x in ratios if isinstance(x[0], (int, float))]
    certified = sum(x[0] > 0 for x in finite)
    return f'''# Production synthetic completion profile — numerical result

No readable text was sought or produced. This is synthetic sampler calibration.

Measured {s['originals']} originals, {s['states']} positional states and {s['body_state_cells']} body/state cells, with {s['trials']} auxiliary trials and {s['successes']} legal fills. Per-cell successes range {s['per_cell_success_range']}. There are {s['positive_witness_cells']} positive-witness cells, {s['zero_observed_cells']} zero-success cells and {s['exact_zero_cells']} proved zero cells. Exact-count status totals: {s['exact_count_statuses']}.

The simultaneous q-interval envelope is {s['q_interval_envelope']}; family alpha is {s['family_alpha']} over {s['confidence_family']} predeclared cells, conditional on iid uniform-index trials. Numerical interval candidates are outward rounded to dyadics and certified by exact binomial-tail integer inequalities. No confidence coverage is asserted for the deterministic tagged generators used to obtain reproducible observations.

There are {s['unique_trial_P']} distinct (trial,P) states and {s['repeated_design_positions']} repeated design positions. Repeats remain in the design and receive separate auxiliary seed streams. The finite log2 M bound envelope is {s['finite_log2M_bound_envelope']}; {s['infinite_log_bound_states']} states retain infinite log bounds. Among the {len(finite)} packets with finite ratio intervals, {certified} have a strictly positive simultaneous lower bound on the log2 sampled maximum/minimum ratio. The envelope of those ratio intervals is {[min((x[0] for x in finite), default=None), max((x[1] for x in finite), default=None)]}. These compare only the three declared positions per original, never the chain's full support.

The minimum displayed A_100000 lower bound is {s['A_C_lower_min']}. The largest natural-log union upper bound on packet failure is {s['largest_log_failure_union_upper']}, including a 1e-8 outward allowance for log-space numerical propagation and outward conversion of rational q. Float A may round to 1 and failure may underflow to 0; retained log failure bounds carry the numerical meaning. No such rounding is an exact zero-probability claim. Exact zeros, where proved, have A=0 and are retained with certificates.

For each body, d=m!/product_v r_v! counts distinct residual orders. Equal labels have identical indexed permutation multiplicity, hence ideal indexed Fisher–Yates gives q=c/d. M=product_i c_i counts annotated completions for one P; distinct packets can have several compatible P. At a horizon with P law mu, successful P has weight mu(P) A_C(P), and ideal annotated packet mass divides by M(P). This study neither estimates mu nor aggregates annotations into a uniform distinct-packet law.

Cap success is A_C(P)=product_i[1-(1-q_i)^C]. Simultaneous q bounds propagate monotonically to this product. Integer c bounds intersect exact counts and observed distinct positive witnesses. Log2 M bounds sum integer-count logs, with a 1e-10 outward display allowance; c=0 gives log2 M=-infinity. A lower count of zero with no proof keeps a -infinity lower bound, not a zero-completion conclusion.

For iid uniform 32-bit words followed by floor conversion, below(n) has one-draw TV r(n-r)/(n 2^32), r=2^32 mod n. Coupling the descending shuffle gives delta_i=sum_n TV_n, so |q_floor-q_ideal|<=delta_i. Every cell retains this exact rational bound and the expanded floor-q interval; per-P floor cap bounds propagate those intervals. Maximum one-shuffle delta is {s['iid_floor_one_shuffle_delta_max']}; the minimum floor-word A_C lower bound is {s['iid_floor_A_C_lower_min']}, with largest log failure upper bound {s['iid_floor_largest_log_failure_union_upper']}. These bounds condition on fixed P and independent uniform words. They do not bound tagged PRNG error, chain mixing, or conditional completed-packet TV; the latter is deliberately unbounded here.

All production enumeration caps mean UNKNOWN. Zero probe successes alone cannot prove c=0. The six exact carriers retain their finite zero-fill, 96-versus-6 and disconnected-component counterexamples. Step428 remains stopped; step444 proves saved-path fidelity and finite examples only. No Eye input, p-value, 393 corner recount, queue228 regrade, new null law, recovery gate, connectivity or mixing conclusion is involved.
'''
