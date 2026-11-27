"""Build the queue against the byte-verified step 1947 engine."""

import os
import subprocess

from aq1949_run import ARC, BINARY, BUILD, ROOT, SOURCE, check_clock, read, verified


def revise(source, queue):
    changes = (
        ("int arc_mode, const char* audit_file)", "int arc_mode, std::ostream& events, const char* audit_file)"),
        ("joint_mode(0), aj_mode(arc_mode) {", "joint_mode(0), aj_mode(arc_mode), aq_events(events) {"),
        ("            if (aj_mode) aj_prepare();", """            if (aj_mode) {
                aj_prepare();
                aq_after_root();
            }"""),
        ('aj_mode >= 2 && aj_root_ok ? "PROPAGATED"', '(aj_mode == 2 || aj_mode == 3) && aj_root_ok ? "PROPAGATED"'),
        ("        aj_write(receipt);", "        aj_write(receipt);\n        aq_write(receipt);"),
        ("    void scan_supports() {", queue + "\n    void scan_supports() {"),
        ("        if (!aj_mode) return resume();\n        const auto& domain = aj_state.domains[x];",
         """        if (aq_search()) return aq_bound(x, set, move, resume);
        if (!aj_mode) return resume();
        const auto& domain = aj_state.domains[x];"""),
        ("        if (!bind_reset(pos, reads[order[event]].glyph, proof)) return {false, proof};", """
        if (!bind_reset(pos, reads[order[event]].glyph, proof)) {
            aq_refute(Backward);
            return {false, proof};
        }""".lstrip("\n")),
        ("        Result result = chronological(event + 1);", """        const auto resume = [&] { return chronological(event + 1); };
        Result result = aq_search() && reset_trail.size() != aq_reset_mark
            ? aq_bound(-1, 0, nullptr, resume) : resume();"""),
        ("                observe_frontier_failure(index);\n                return {false, proof};",
         "                observe_frontier_failure(index);\n                aq_refute(Backward);\n                return {false, proof};"),
        ("            if (start >= 0 && pos != start) return {false, proof};", """            if (start >= 0 && pos != start) {
                aq_refute(Backward);
                return {false, proof};
            }"""),
        ("""        Result part;
        if (!learned_conflict(level, part.conflict)) {
            if (update_row_watches(x, all ^ support, part.conflict))
                part = aj_bind(x, aj_set_code(support), nullptr, resume);
            remember(part);
        }""", """        const AqTrial trial = aq_search() ? aq_begin_binding(x, false) : AqTrial{};
        Result part;
        if (!learned_conflict(level, part.conflict)) {
            if (update_row_watches(x, all ^ support, part.conflict))
                part = aj_bind(x, aj_set_code(support), nullptr, resume);
            else aq_refute(Backward);
            remember(part);
        } else aq_refute(Learned);
        if (aq_search()) aq_end_binding(trial, part);"""),
        ("""            Result part;
            if (!learned_conflict(level, part.conflict)) {
                if (update_row_watches(x, row.selected, part.conflict)) {
                    const AjMove chosen = aj_encode(row.selected, move);
                    part = aj_bind(x, aj_set(chosen), &chosen, resume);
                }
                remember(part);
            }""", """            const AqTrial trial = aq_search() ? aq_begin_binding(x, true) : AqTrial{};
            Result part;
            if (!learned_conflict(level, part.conflict)) {
                if (update_row_watches(x, row.selected, part.conflict)) {
                    const AjMove chosen = aj_encode(row.selected, move);
                    part = aj_bind(x, aj_set(chosen), &chosen, resume);
                } else aq_refute(Backward);
                remember(part);
            } else aq_refute(Learned);
            if (aq_search()) aq_end_binding(trial, part);"""),
        ("        if (!needs.possible) return combined;\n        const int level = new_level();", """        if (!needs.possible) {
            aq_refute(Backward);
            return combined;
        }
        const int level = new_level();
        const uint64_t aq_before = aq_trial;"""),
        ("""        combined.conflict.reset(level);
        --depth;
        remember(combined);
        return combined;
    }

    template<class Resume>
    Result branch_move""",
         """        if (aq_trial == aq_before) aq_refute(Backward);
        combined.conflict.reset(level);
        --depth;
        remember(combined);
        return combined;
    }

    template<class Resume>
    Result branch_move"""),
        ("        row_moves(x, row.selected, needs.permitted, [&](Move move) {",
         "        const uint64_t aq_before = aq_trial;\n        row_moves(x, row.selected, needs.permitted, [&](Move move) {"),
        ("""        combined.conflict.reset(level);
        --depth;
        remember(combined);
        return combined;
    }

    // These masks encode""",
         """        if (aq_trial == aq_before) aq_refute(Backward);
        combined.conflict.reset(level);
        --depth;
        remember(combined);
        return combined;
    }

    // These masks encode"""),
        ("                assert(deck[sites[x]] == reads[id].glyph);", """                if (deck[sites[x]] != reads[id].glyph) {
                    aq_refute(Replay);
                    aq_events << "R " << aq_parent << ' ' << id << '\\n';
                    aq_events.flush();
                    assert(false && "Physical replay disagrees");
                }"""),
        ("    if (argc != 15 && argc != 16) return 2;", "    if (argc != 16 && argc != 17) return 2;"),
        ('arc_mode > 3 ||', 'arc_mode > 4 ||'),
        ('(argc == 16 && arc_mode != 2)', '(argc == 17 && arc_mode != 2)'),
        ("    if (!input || !keys || !receipt || !learned) return 2;",
         """    std::ofstream events(argv[15]);
    if (!input || !keys || !receipt || !learned || !events) return 2;"""),
        ("arc_mode, argc == 16 ? argv[15] : nullptr", "arc_mode, events, argc == 17 ? argv[16] : nullptr"),
        ("    return keys && receipt && learned ? 0 : 2;",
         "    events.flush();\n    return keys && receipt && learned && events ? 0 : 2;"),
    )
    for old, new in changes:
        assert source.count(old) == 1, old
        source = source.replace(old, new)
    return source


def build(deadline):
    original = verified(read(ARC / "PILOT.json")["source"])
    source = revise(original.read_text(), (ROOT / "scripts/aq1949_queue.inc").read_text())
    SOURCE.write_text(source)
    subprocess.run([*BUILD, str(SOURCE), "-o", str(BINARY)], env=os.environ, check=True,
                   timeout=check_clock(deadline))
