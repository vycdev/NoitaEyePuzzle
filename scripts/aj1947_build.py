"""Build aj1947-v1 from the exact frozen js1932-v1 source and the relation code."""

import os
import subprocess
import sys

from aj1947_run import BINARY, BUILD, JOINT, ROOT, SOURCE, WORK, awake, deadline_for, read, verified


def revise(parent, implementation):
    changes = (
        ("#include <algorithm>", "#include <algorithm>\n#include <map>\n#include <memory>"),
        ("bool keep_clauses, int joint_mode)\n", "bool keep_clauses, int arc_mode, const char* audit_file)\n"),
        ("random(seed), joint_mode(joint_mode) {", "random(seed), joint_mode(0), aj_mode(arc_mode) {"),
        ("        if (!invalid) prepare();", """        if (audit_file) {
            std::ifstream audit(audit_file);
            aj_reference.resize(a);
            for (auto& row : aj_reference)
                for (int p = 0; p < n; ++p) audit >> row[p];
            assert(audit);
        }
        if (!invalid) prepare();"""),
        ("            if (scan_row >= 0) {", """            if (aj_mode) aj_prepare();
            if (aj_mode && !aj_root_ok) {
                assert(aj_reference.empty() || capped);
            } else if (aj_mode == 3) {
                aj_count_pair();
            } else if (aj_mode == 2) {
                assert(aj_root_ok);
            } else if (scan_row >= 0) {"""),
        ('status = capped ? "CAPPED" : scan_row', 'status = capped ? "CAPPED" : aj_mode >= 2 && aj_root_ok ? "PROPAGATED" : scan_row'),
        ("        write_joint(receipt);", "        aj_write(receipt);"),
        ("    const int joint_mode;", "    const int joint_mode;\n    const int aj_mode;"),
        ("    void scan_supports() {", implementation + "\n    void scan_supports() {"),
        ("""            return std::tuple(support_bound(rows[x], needs), -int(needs.touches.size()),""",
         """            const auto bound = aj_mode && needs.possible ? aj_state.domains[x]->sets : support_bound(rows[x], needs);
            return std::tuple(bound, -int(needs.touches.size()),"""),
        ("""        if (!row.pool.empty()) {
            for (Mask support : row.pool) {""",
         """        if (aj_mode) {
            uint32_t previous = 0;
            for (AjMove value : aj_state.domains[x]->values) {
                if (aj_set(value) == previous) continue;
                previous = aj_set(value);
                Mask support = aj_support(value);
                if ((required & ~support) || (support & ~eligible)) continue;
                if (!visit(support)) break;
            }
        } else if (!row.pool.empty()) {
            for (Mask support : row.pool) {"""),
        ("""        if (!seed || count(support) < 3) return row.each_move(support, permitted, visit);""",
         """        if (aj_mode) return row.each_move(support, permitted, [&](Move move) {
            const AjMove encoded = aj_encode(support, move);
            const auto& values = aj_state.domains[x]->values;
            const auto [start, end] = aj_equal_range(values, aj_set(encoded));
            return std::find(start, end, encoded) == end || visit(move);
        });
        if (!seed || count(support) < 3) return row.each_move(support, permitted, visit);"""),
        ("""            if (update_row_watches(x, all ^ support, part.conflict)) part = resume();""",
         """            if (update_row_watches(x, all ^ support, part.conflict))
                part = aj_bind(x, aj_set_code(support), nullptr, resume);"""),
        ("""                if (update_row_watches(x, row.selected, part.conflict)) part = resume();""",
         """                if (update_row_watches(x, row.selected, part.conflict)) {
                    const AjMove chosen = aj_encode(row.selected, move);
                    part = aj_bind(x, aj_set(chosen), &chosen, resume);
                }"""),
        ("""        Result combined{false, needs.proof};
        if (!needs.possible) return combined;""",
         """        Result combined{false, needs.proof};
        if (aj_mode) combined.conflict |= aj_context(depth);
        if (!needs.possible) return combined;"""),
        ("""        Result combined{false, needs.proof};
        const int level = new_level();""",
         """        Result combined{false, needs.proof};
        if (aj_mode) combined.conflict |= aj_context(depth);
        const int level = new_level();"""),
        ("    if (argc != 15) return 2;", "    if (argc != 15 && argc != 16) return 2;"),
        ("""    const int joint_mode = std::stoi(argv[14]);
    if (joint_mode < 0 || joint_mode > 2 ||
        (joint_mode && (seed || arc_base || mode == "supports"))) return 2;""",
         """    const int arc_mode = std::stoi(argv[14]);
    if (arc_mode < 0 || arc_mode > 3 ||
        (arc_mode && (seed || arc_base || mode == "supports")) || (argc == 16 && arc_mode != 2)) return 2;"""),
        ('seed, arc_base, keep == "1", joint_mode);',
         'seed, arc_base, keep == "1", arc_mode, argc == 16 ? argv[15] : nullptr);'),
    )
    for old, new in changes:
        assert parent.count(old) == 1, old
        parent = parent.replace(old, new)
    return parent


def build(pair=False):
    deadline = deadline_for(1)
    original = verified(read(JOINT)["source"])
    implementation = ROOT / "scripts/aj1947_relations.inc"
    source, binary = SOURCE, BINARY
    code = revise(original.read_text(), implementation.read_text())
    if pair:
        # Only the diagnostic admission guard differs from the pilot binary.
        source, binary = WORK / "aj1947-pair.cpp", WORK / "aj1947-pair"
        guard = "routes.size() != 461 || a != 28"
        assert code.count(guard) == 1
        code = code.replace(guard, "routes.size() != 461 || a != 27")
    source.write_text(code)
    env = os.environ | {"TMPDIR": str(WORK / "tmp")}
    subprocess.run([*BUILD, str(source), "-o", str(binary)], env=env, check=True, timeout=deadline - awake())


if __name__ == "__main__":
    build(pair=sys.argv[1:] == ["pair"])
