"""Time reference packet setup and each glyph traversal on the archived pilot."""
from collections import Counter
import ctypes
import os

from cl1985_pilot import COHORTS, NativeDeck, deck, full_assignment, proposal_samples
from fc1987_build import materialize, replace
from fc1987_oracle import write_query
from fc1987_run import OLD, ROOT, WORK, begin, checkpoint, compile_native
from ft1578_runtime import environment, pin, read

PROFILE = WORK / "fc1987-profile.dylib"
PHASES = ("input_parse", "bridge_preparation", "trie_crib_preparation",
          "glyph_backward", "glyph_forward", "glyph_all", "total")


def build_profile(end):
    source = materialize(False, True).read_text()
    source = replace(source, "class Solver {", """struct PhaseTimer {
    double* total;
    double started = cpu();
    ~PhaseTimer() { *total += cpu() - started; }
    void switch_to(double& next) {
        const double now = cpu();
        *total += now - started;
        total = &next;
        started = now;
    }
};

class Solver {""")
    source = replace(source, "        build_bridges(in);", """
        parse_time = cpu() - start_cpu;
        build_bridges(in);
        bridges_time = cpu() - start_cpu - parse_time;""")
    source = replace(source, "            build_opening_pairs();\n        }\n    }", """
            build_opening_pairs();
        }
        setup_time = cpu() - start_cpu - parse_time - bridges_time;
    }

    void profile(double* times) const {
        times[0] = parse_time;
        times[1] = bridges_time;
        times[2] = setup_time;
        times[3] = backward_time;
        times[4] = forward_time;
        times[5] = phase_glyph;
        times[6] = cpu() - start_cpu;
    }""")
    source = replace(source, "    double phase_move", """
    double parse_time{}, bridges_time{}, setup_time{}, backward_time{}, forward_time{};
    double phase_move""")
    source = replace(source, "        ++glyph_passes;", """
        ++glyph_passes;
        PhaseTimer profile{&backward_time};""")
    source = replace(source, "        Mask root = s.reset[g];",
                     "        profile.switch_to(forward_time);\n        Mask root = s.reset[g];")
    source += '''
extern "C" int fc1987_profile(const char* packet, double cap, double deadline, double* times) {
    std::ifstream input(packet);
    if (!input)
        return 2;
    std::ostringstream sink;
    Solver solver(input, sink, cap, deadline, 1, sink);
    solver.run();
    solver.profile(times);
    return 0;
}
'''
    path = WORK / "fc1987_profile.cpp"
    path.write_text(source)
    compile_native(path, PROFILE, end, "-I", ROOT / "scripts", "-dynamiclib", "-DFC_PROBE")


def profile():
    # The original replay is already checkpointed. Keep the dedicated
    # instrumentation under the same 15-minute intake deadline.
    end = begin(0, 900)
    build_profile(end)
    run = ctypes.CDLL(str(PROFILE)).fc1987_profile
    run.argtypes = [ctypes.c_char_p, ctypes.c_double, ctypes.c_double,
                    ctypes.POINTER(ctypes.c_double)]
    run.restype = ctypes.c_int
    archived = read(OLD / "STAGE1.json")["cohorts"]
    panels = {}
    for label in COHORTS:
        packet, support, _, _ = deck(label)
        native = NativeDeck(packet, WORK / "profile_detail" / label, end)
        mix = [(full_assignment(83, choice), 10)
               for _, choice in proposal_samples(label, 83, support)]
        mix += [(row["core"], 3) for row in archived[label]["cases"] if "core" in row]
        totals = Counter()
        for literals, cap in mix:
            paths = write_query(native, literals)
            times = (ctypes.c_double * len(PHASES))()
            assert run(os.fsencode(paths["wire"]), cap, end, times) == 0
            totals.update(dict(zip(PHASES, times, strict=True)))
        panels[label] = dict(queries=len(mix), cpu_seconds=dict(totals))
    checkpoint("PROFILE_DETAIL", status="PASS", build=pin(PROFILE), panels=panels)


if __name__ == "__main__":
    environment(WORK / "cache")
    profile()
