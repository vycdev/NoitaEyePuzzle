"""Add provenance hooks without changing the fast check's propagation order."""
from unittest.mock import patch

import fc1987_build as original
from fc1987_build import replace

from ex1990_run import EXPLAIN, SCRIPTS, WORK, compile_native


def instrument(source):
    source = replace(source, "    bool propagate_bridges(State& s, bool& changed) {",
                     '#include "ex1990_trace.hpp"\n\n'
                     "    bool propagate_bridges(State& s, bool& changed) {")
    source = replace(source, """                valid_space |= bit(p);
        }
        changed |= spaces""", """                valid_space |= bit(p);
            else if (trace) {
                auto reason = BridgeProof::membership(*this, s.required_move, s.possible_move,
                    rotate(bridge_required, p), rotate(bridge_excluded, p), 0,
                    [](int x) { return x; });
                assert(reason);
                trace->names[a - 1][p] = *reason;
            }
        }
        if (trace && !valid_space) {
            trace->phase = 1;
            trace->conflict = Trace::collect(trace->names[a - 1], full);
        }
        changed |= spaces""")
    source = replace(source, "        auto reader_domains = relative_domains;",
                     """        std::optional<BridgeProof> proof;
        if (trace) {
            proof.emplace(*this, space);
            for (Mask scan = bridge_required; scan;)
                trace->entered[proof->absolute(take(scan))] = proof->gauge;
            for (Mask scan = bridge_excluded; scan;)
                trace->left[proof->absolute(take(scan))] = proof->gauge;
        }
        auto reader_domains = relative_domains;""")
    source = replace(source, """            reader_domains[component] &= rotate(s.names[reader], (2 * n - space - offset) % n);
            if (!reader_domains[component])
                return false;""", """            const int shift = (space + offset) % n;
            const Mask allowed = rotate(s.names[reader], (n - shift) % n);
            if (proof)
                for (Mask scan = reader_domains[component] & ~allowed; scan;) {
                    const int p = take(scan);
                    proof->readers[component][p] = proof->gauge |
                        trace->names[reader][(p + shift) % n];
                }
            reader_domains[component] &= allowed;
            if (!reader_domains[component])
                return proof ? proof->fail(Trace::collect(proof->readers[component], full)) : false;""")
    source = replace(source, "        for (const auto& bridge : bridges) {",
                     """        for (const auto& bridge : bridges) {
            if (proof) {
                proof->earlier = 0;
                proof->rejected.clear();
            }""")
    source = replace(source, """                    count(possible & ~candidate.excluded) < width)
                    continue;""", """                    count(possible & ~candidate.excluded) < width) {
                    if (proof)
                        proof->eliminate(bridge, candidate, left, right, required, possible, move);
                    continue;
                }""")
    source = replace(source, """                if (!compatible)
                    continue;
                ++survivors;""", """                if (!compatible) {
                    if (proof)
                        proof->eliminate(bridge, candidate, left, right, required, possible, move);
                    continue;
                }
                ++survivors;""")
    source = replace(source, """            if (!survivors)
                return false;
            reader_domains[bridge.left] = left_ok;""", """            if (!survivors)
                return proof ? proof->fail(proof->earlier) : false;
            if (proof) {
                proof->restrict_readers(bridge, left, right, left_ok, right_ok);
                proof->restrict_support(required, possible, must_enter, must_leave);
            }
            reader_domains[bridge.left] = left_ok;""")
    source = replace(source, """            if (always_missing && !(can_enter & required))
                support_demands.push_back(rotate(can_enter, space));""", """            if (always_missing && !(can_enter & required)) {
                support_demands.push_back(rotate(can_enter, space));
                if (proof)
                    trace->demands |= proof->gauge | proof->earlier;
            }""")
    source = replace(source, "                move[p] &= target_union[p];",
                     """                if (proof)
                    proof->restrict_arrows(p, move[p], target_union[p]);
                move[p] &= target_union[p];""")
    source = replace(source, "                    move[p] &= ~bit(q);",
                     """                    if (proof && (move[p] & bit(q)))
                        trace->arrows[absolute[p]][absolute[q]] = proof->gauge | proof->earlier;
                    move[p] &= ~bit(q);""")
    source = replace(source, """            if (!constrain_arrow(s, absolute[p], rotate(move[p], space), changed))
                return false;""", """            if (!constrain_arrow(s, absolute[p], rotate(move[p], space), changed))
                return proof ? proof->fail(Trace::collect(trace->arrows[absolute[p]], full)) : false;""")
    source = replace(source, """            changed |= reduced != s.names[reader];
            s.names[reader] = reduced;""", """            if (proof)
                for (Mask scan = s.names[reader] & ~reduced; scan;) {
                    const int p = take(scan);
                    trace->names[reader][p] = proof->gauge |
                        proof->readers[component][(p + 2 * n - space - offset) % n];
                }
            changed |= reduced != s.names[reader];
            s.names[reader] = reduced;""")

    source = instrument_move(source)
    source = instrument_glyphs(source)

    source = replace(source, "            support_demands.clear();",
                     """            support_demands.clear();
            if (trace)
                trace->demands = 0;""")
    source = replace(source, """            bool consistent = prepare_sites(s, changed) &&
                (crib_components.empty() || propagate_crib(s, changed)) &&
                propagate_opening_pairs(s, changed) && forced_motion(s, changed);
            if (consistent) {
                const auto previous = s.reset;
                consistent = hall(s.reset, n, true);
                changed |= s.reset != previous;
            }""", """            bool consistent = trace_phase(s, 3, [&] { return prepare_sites(s, changed); }) &&
                (crib_components.empty() ||
                 trace_phase(s, 4, [&] { return propagate_crib(s, changed); })) &&
                trace_phase(s, 5, [&] { return propagate_opening_pairs(s, changed); }) &&
                trace_phase(s, 6, [&] { return forced_motion(s, changed); });
            if (consistent) {
                const auto previous = s.reset;
                consistent = trace_phase(s, 7, [&] { return hall(s.reset, n, true); });
                changed |= s.reset != previous;
            }""")
    source = replace(source, "const bool legal_support = propagate_support_demands(s, changed);",
                     """const bool legal_support = trace_phase(s, 9, [&] {
                return propagate_support_demands(s, changed);
            });""")
    source = replace(source, "consistent = reader_footprints(s, changed);",
                     """consistent = trace_phase(s, 10, [&] { return reader_footprints(s, changed); });""")
    source = replace(source, '#include "fc1987_api.hpp"',
                     '#include "fc1987_api.hpp"\n#include "ex1990_api.hpp"')
    return source


def instrument_move(source):
    first = source.index("    bool prepare_move(")
    last = source.index("    bool forced_motion(", first)
    body = source[first:last]
    body = replace(body, "        Mask occupied = 0;",
                   """        std::optional<MoveProof> proof;
        if (trace)
            proof.emplace(*this);
        Mask occupied = 0;""")
    body = replace(body, """            if (!(s.move_domains[p] & bit(p)))
                s.required_move |= bit(p);""", """            if (!(s.move_domains[p] & bit(p))) {
                if (proof && !(s.required_move & bit(p)))
                    trace->entered[p] = trace->arrows[p][p];
                s.required_move |= bit(p);
            }""")
    body = replace(body, """            if (occupied & bit(dst))
                return false;
            occupied |= bit(dst);
            if (p == dst)
                s.possible_move &= ~bit(p);
            else
                s.required_move |= bit(p) | bit(dst);""", """            if (occupied & bit(dst))
                return proof ? proof->fail(proof->occupied[dst] | trace->forced[p]) : false;
            if (proof) {
                proof->occupied[dst] = trace->forced[p];
                if (p == dst && (s.possible_move & bit(p)))
                    trace->left[p] = trace->forced[p];
                if (p != dst)
                    for (const int moved : {p, dst})
                        if (!(s.required_move & bit(moved)))
                            trace->entered[moved] = trace->forced[p];
            }
            occupied |= bit(dst);
            if (p == dst)
                s.possible_move &= ~bit(p);
            else
                s.required_move |= bit(p) | bit(dst);""")
    body = replace(body, """            count(s.possible_move) < width)
            return false;
        if (count(s.possible_move) == width)""", """            count(s.possible_move) < width) {
            if (proof) {
                auto reason = BridgeProof::membership(*this, s.required_move, s.possible_move,
                    0, 0, 0, [](int p) { return p; });
                assert(reason);
                return proof->fail(*reason);
            }
            return false;
        }
        if (proof)
            proof->support(s);
        if (count(s.possible_move) == width)""")
    body = replace(body, """                if (!move.forward[p])
                    return false;
                continue;""", """                if (proof)
                    proof->restrict_row(s, p, occupied, move.forward[p]);
                if (!move.forward[p])
                    return proof ? proof->fail(Trace::collect(trace->arrows[p], full)) : false;
                continue;""")
    body = replace(body, """            move.forward[p] = d & s.move_domains[p];
            if (!move.forward[p])
                return false;""", """            move.forward[p] = d & s.move_domains[p];
            if (proof)
                proof->restrict_row(s, p, occupied, move.forward[p]);
            if (!move.forward[p])
                return proof ? proof->fail(Trace::collect(trace->arrows[p], full)) : false;""")
    body = replace(body, """        if (square_search && !hall(move.forward, n, true))
            return false;""", """        if (square_search) {
            if (!trace) {
                if (!hall(move.forward, n, true))
                    return false;
            } else {
                const auto before_matching = move.forward;
                if (!hall(move.forward, n, true))
                    return proof->fail(trace->input);
                for (int p = 0; p < n; ++p)
                    Trace::remove(trace->arrows[p], before_matching[p], move.forward[p], trace->input);
            }
        }""")
    body = replace(body, """                s.push[p] = dst;
            } else""", """                if (proof && s.push[p] != dst)
                    proof->force_arrow(p, dst);
                s.push[p] = dst;
            } else""")
    body = replace(body, """            if (!move.backward[p])
                return false;""", """            if (!move.backward[p])
                return proof ? proof->fail(trace->input) : false;""")
    return source[:first] + '#include "ex1990_move.hpp"\n\n' + body + source[last:]


def instrument_glyphs(source):
    path = (SCRIPTS / "fc1987_paths.hpp").read_text()
    path = replace(path, "    ++glyph_passes;", """    ++glyph_passes;
    PathProof* proof = path_proof ? &*path_proof : nullptr;
    if (proof)
        proof->start_glyph(s, g);""")
    path = replace(path, """        if (!child)
            return false;
        const auto actions""", """        if (!child)
            return proof ? proof->fail(proof->children(v)) : false;
        const auto actions""")
    path = replace(path, """        if (!domain)
            return false;
        if (!first_glyph""", """        if (!domain)
            return proof ? proof->fail(proof->backward(v).viable) : false;
        if (!first_glyph""")
    path = replace(path, """    if (!root)
        return false;
    changed |= root""", """    if (!root)
        return proof ? proof->fail(proof->root()) : false;
    if (proof && root != s.reset[g]) {
        proof->resets[g] = proof->root();
        assert(proof->resets[g].allowed == root);
    }
    changed |= root""")
    path = replace(path, """        if (!reduced)
            return false;
        if (s.action[v] != reduced) {""", """        if (!reduced)
            return proof ? proof->fail(proof->forward(v).viable) : false;
        if (s.action[v] != reduced) {
            if (proof) {
                const auto branches = proof->forward(v);
                assert(branches.ordinary.allowed == o && branches.space.allowed == p);
                if (!(reduced & Normal))
                    proof->disabled[v][0] = proof->closed(branches.ordinary);
                if (!(reduced & Space))
                    proof->disabled[v][1] = proof->closed(branches.space);
            }""")
    path = replace(path, """                if (!learn_at_space(s, move, v, advanced, changed))
                    return false;""", """                if (!learn_at_space(s, move, v, advanced, changed)) {
                    if (proof) {
                        trace->phase = 8;
                        trace->conflict = trace->input;
                    }
                    return false;
                }""")
    path = replace(path, """                if (!possible_space)
                    return false;""", """                if (proof && possible_space != s.names[a - 1]) {
                    const auto branches = proof->forward(v);
                    proof->names[a - 1] = proof->meet(proof->names[a - 1],
                        proof->guarded(branches.space, branches.ordinary));
                    assert(proof->names[a - 1].allowed == possible_space);
                }
                if (!possible_space)
                    return proof ? proof->fail(proof->names[a - 1]) : false;""")
    path = replace(path, """                if (!named)
                    return false;""", """                if (proof && named != s.names[cell.clue]) {
                    proof->names[cell.clue] = proof->meet(proof->names[cell.clue], proof->forward(v).viable);
                    assert(proof->names[cell.clue].allowed == named);
                }
                if (!named)
                    return proof ? proof->fail(proof->names[cell.clue]) : false;""")
    header = WORK / "ex1990_paths.hpp"
    header.write_text(path)
    source = replace(source, '#include "fc1987_paths.hpp"',
                     '#include "ex1990_path_proof.hpp"\n#include "ex1990_paths.hpp"')
    source = replace(source, """            last_path_glyph = -1;
            for (int i = 0; i < n; ++i)""", """            last_path_glyph = -1;
            if (trace)
                path_proof.emplace(*this, s, move);
            for (int i = 0; i < n; ++i)""")
    source = replace(source, """                    phase_glyph += cpu() - begin;
                    return false;
                }
            }
            phase_glyph += cpu() - begin;""", """                    path_proof.reset();
                    phase_glyph += cpu() - begin;
                    return false;
                }
            }
            if (path_proof) {
                path_proof->flush(s);
                path_proof.reset();
            }
            phase_glyph += cpu() - begin;""")
    return source


def build(end):
    with patch.object(original, "WORK", WORK):
        fast = original.materialize(True, True)
    source = WORK / "ex1990.cpp"
    source.write_text(instrument(fast.read_text()))
    compile_native(source, EXPLAIN, end, "-I", SCRIPTS, "-I", WORK, "-dynamiclib", "-DFC_PROBE", "-DFC_FAST")
