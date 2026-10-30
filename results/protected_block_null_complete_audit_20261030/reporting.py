"""Frozen numerical prose for complete, capped, unknown and stopped branches."""
from tiny_oracle import ERROR


def report(summary):
    lines = ['# Protected-block complete null audit: generated numerical report', '',
             'Synthetic only. No unknown readable text was sought or appeared.',
             'This is a NEW corrected protocol. Step428 remains stopped and unchanged.',
             'Original H constructs the protected union. Saved-null H is independent detector metadata.',
             'No H equality, identical-arrow, detector-maximality or extra-passage requirement is imposed.', '']
    if 'pairs' in summary:
        p = summary['pairs']
        lines += [f"Status: {p['status']}. Completed independent saved-path pairs: {p['pairs']}/{p['requested_pairs']}.",
                  f"Languages: {p['languages']}. S/P/receipt differences: {p['differences']}; invariant failures: {p['invariant_failures']}.",
                  f"RNG calls: {p['trace_calls']}; proposals: {p['proposal_decisions']}; accepted moves: {p['accepted']}; caps: {p['caps']}.",
                  f"H metadata unequal pairs: {p['H_unequal_pairs']}; changed common-span arrow lists: {p['H_common_changed_arrow_lists']}.",
                  f"Original-only/saved-only geometries: {p['H_original_only_geometries']}/{p['H_saved_only_geometries']}.",
                  'These H differences are descriptive metadata differences, not construction failures.', '']
        if p['status'] != 'MATCH':
            lines += [f"First precise witness: {p.get('first_witness')}. Uncompleted coverage is not credited.", '']
    lines += ['| Carrier | Feasible P | Components | Identity support | Positive M | Zero M states | Annotated | Distinct packets | Exact stationary packet TV |',
              '|---|---:|---|---:|---|---:|---:|---:|---|']
    for s in summary.get('oracles', []):
        lines.append(f"| {s['name']} | {s['feasible_P']} | {s['components']} | {s['identity_component']} | {s['positive_M_values']} | "
                     f"{len(s['zero_completion_P'])} | {s['annotated_count']} | {s['distinct_packets']} | {s['stationary_ideal_infinite_cap_packet_TV_exact']} |")
    lines += ['', 'Exact arithmetic covers feasible graphs, ordered counts, detailed balance, completion multiplicities,',
              'Fisher-Yates rational shuffle probabilities, and stationary ideal-index infinite-cap laws.',
              f'Horizon 0/1/16/256/2048 laws are floating point with a declared TV allowance {ERROR:g}.',
              'They are checked by sequential propagation and binary matrix powers, with explicit bounds in each summary.', '',
              'The literal tagged PRNG path is deterministic. iid ideal indices and iid uniform 32-bit floor-word indices',
              'are separate stochastic surrogates; neither asserts independence of literal PRNG outputs.', '',
              'For ideal indices, q_i(P)=c_i(P)/d_i(P), M(P)=product_i c_i(P).',
              'The cap success factor is A_C(P)=product_i[1-(1-q_i(P))^C].',
              'Successful P mass is mu_h(P)A_C(P)/Z. An ideal annotated (P,packet) receives this mass divided by M(P).',
              'Distinct-packet mass sums over all compatible P. For floor words use exact legal shuffle mass w_i/q_i instead of 1/c_i.',
              'An independent exact first-success recursion at C=3 verifies conditioning and a second whole-body enumeration verifies counts and aggregation.',
              'At C=100000 positive factors are rounded to 1 within B*exp(-100000/1024); zero-fill factors stay exactly zero.', '']
    for s in summary.get('oracles', []):
        lines += [f"## {s['name']}", '', f"Packet enumeration: {s['packet_enumeration']}.",
                  f"Exact maximum conditional floor-word body TV: {s['max_floor_conditional_body_TV_exact']}.",
                  f"Combined floating TV bound: {s['error_budget']['combined_TV_bound']:.12g}.",
                  f"Sequential/binary maximum L1 difference: {s['independent_propagation_max_L1_difference']:.12g}.",
                  '| Model:h | P TV reachable | P TV global | Success | Annotated TV reachable | Packet TV reachable | Packet TV global |',
                  '|---|---:|---:|---:|---:|---:|---:|']
        for key, v in s['horizons'].items():
            names = ['P_TV_reachable_uniform', 'P_TV_global_uniform', 'success_probability',
                     'annotated_TV_reachable_uniform', 'packet_TV_reachable_uniform', 'packet_TV_global_uniform']
            lines.append('| '+key+' | '+' | '.join('UNKNOWN' if v[n] is None else f'{v[n]:.12g}' for n in names)+' |')
        lines.append('')
    if 'sensitivity' in summary:
        s = summary['sensitivity']
        lines += [f"Asymmetric-proposal witness: {s['witness']['forward']} forward, {s['witness']['reverse']} reverse.",
                  f"Completion-weight intervention changes the packet law by {s['completion_weight_change_TV_exact']} TV.",
                  'These are finite-carrier instrument-sensitivity controls only.', '']
    if 'artificial' in summary:
        a = summary['artificial']
        lines += [f"Artificial serialized jobs: {a['jobs']}; successful pairs: {a['pairs']}; caps: {a['caps']}.",
                  f"No-completion cap and positive-completion cap branches: {a['cap_controls']}.",
                  f"Product-ceiling UNKNOWN branch: {a['product_unknown']}.", '']
    lines += ['Production conclusions are bounded to exact saved-path fidelity and deterministic construction invariants.',
              'No step393 joint-corner recount, Eye p-value, family odds, uniform-completed-packet claim,',
              'replacement Eye-null sampler, N83 connectivity/mixing certificate, cipher SIGNAL or recovery-gate credit follows.', '']
    return '\n'.join(lines)
