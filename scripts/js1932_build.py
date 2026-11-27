"""Build the joint branch without modifying the frozen rs1931-v1 source."""

import subprocess

from cd1917_intake import ROOT, awake, read
from dw1923_run import verified
from js1932_run import BUILD, PARENT, OUT
from js1932_panel import BINARY, SOURCE


def revised(parent, joint):
    changes = (
        ("uint64_t seed, uint64_t arc_base, bool keep_clauses)\n",
         "uint64_t seed, uint64_t arc_base, bool keep_clauses, int joint_mode)\n"),
        ("keep_clauses(keep_clauses), random(seed) {",
         "keep_clauses(keep_clauses), random(seed), joint_mode(joint_mode) {"),
        ("    std::mt19937_64 random;\n", "    std::mt19937_64 random;\n    const int joint_mode;\n"),
        ('        receipt << ",\\"cpu_samples_10ms\\"', '        write_joint(receipt);\n        receipt << ",\\"cpu_samples_10ms\\"'),
        ("return capped || restart_pending;", "return capped || restart_pending || joint_pending;"),
        ("const auto root_watches = arc_base ? route_watches", "const auto root_watches = (arc_base || joint_mode) ? route_watches"),
        ("            static_read(0);\n            if (arc_base)",
         """            if (joint_mode == 2) choose_test_focus();
            if (joint_focus < 0) {
                joint_detecting = joint_mode == 1;
                static_read(0);
                joint_detecting = false;
            }
            if (joint_focus >= 0) {
                assert(!depth && watch_trail.empty() && reset_trail.size() == root_resets);
                assert(route_watches == root_watches);
                for (const Row& row : rows) assert(!row.support_level && !row.move_level);
                joint_pending = false;
                joint_search();
                break;
            }
            if (arc_base)"""),
        ("        if (point.cell == -2) {\n            explain_route",
         "        if (point.cell == -2) {\n            observe_frontier_failure(index);\n            explain_route"),
        ("        return bind_reset(point.pos, route.reset_glyph, proof);",
         """        const bool compatible = bind_reset(point.pos, route.reset_glyph, proof);
        if (!compatible) observe_frontier_failure(index);
        return compatible;"""),
        ("        max_static = std::max(max_static, index);\n",
         """        max_static = std::max(max_static, index);
        if (joint_level && index > joint_focus && !joint_tuple_passed) {
            ++joint_prefix_passes;
            joint_tuple_passed = true;
        }
"""),
        ("int pos, int start, Reasons proof) {",
         "int pos, int start, Reasons proof, bool pivot = false) {"),
        ("match(index, event, deck, clock, pos, start, proof);",
         "match(index, event, deck, clock, pos, start, proof, pivot);"),
        ("return static_read(index + 1);", "return static_read(pivot ? 0 : index + 1);"),
        ("                ++corridor_rejects;\n                return {false, proof};",
         "                ++corridor_rejects;\n                observe_frontier_failure(index);\n                return {false, proof};"),
        ("    void scan_supports() {", joint + "\n    void scan_supports() {"),
        ("            if (decision[level].row < 0) return;\n            clause.push_back(decision[level]);",
         """            if (level == joint_level) {
                for (int x : joint_rows) clause.push_back({x, rows[x].selected, -1});
            } else {
                if (decision[level].row < 0) return;
                clause.push_back(decision[level]);
            }"""),
        ("        assert(clause.size() == size);\n",
         """        if (clause.size() > 12) {
            ++learning_skips;
            return;
        }
"""),
        ("    if (argc != 14) return 2;", "    if (argc != 15) return 2;"),
        ('    const std::string keep = argv[13];', '''    const std::string keep = argv[13];
    const int joint_mode = std::stoi(argv[14]);
    if (joint_mode < 0 || joint_mode > 2 ||
        (joint_mode && (seed || arc_base || mode == "supports"))) return 2;'''),
        ('seed, arc_base, keep == "1");', 'seed, arc_base, keep == "1", joint_mode);'),
    )
    for before, after in changes:
        assert parent.count(before) == 1, before
        parent = parent.replace(before, after)
    return parent


def build():
    freeze_path = OUT / "FREEZE.json"
    freeze = read(freeze_path) if freeze_path.exists() else None
    parent = verified(read(PARENT / "FREEZE.json")["source"])
    joint = ROOT / "scripts/js1932_joint.inc"
    SOURCE.parent.mkdir(parents=True, exist_ok=True)
    (SOURCE.parent / "tmp").mkdir(exist_ok=True)
    if not freeze or not SOURCE.exists():
        SOURCE.write_text(revised(parent.read_text(), joint.read_text()))
    if freeze:
        verified(freeze["source"])
        if BINARY.exists():
            verified(freeze["binary"])
            return
    stage = OUT / "STAGE2_START.json"
    timeout = read(stage)["deadline"] - awake() if not freeze and stage.exists() else 60
    subprocess.run([*BUILD, str(SOURCE), "-o", str(BINARY)], check=True, timeout=timeout)
    if freeze:
        verified(freeze["binary"])


if __name__ == "__main__":
    build()
