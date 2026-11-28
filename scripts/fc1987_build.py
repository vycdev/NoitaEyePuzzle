"""Generate the optimized and instrumented native builds from the pinned solver."""
from fc1987_run import FAST, FAST_LIB, OLD, ROOT, WORK, compile_native
from ft1578_runtime import pin, read, verify

SCRIPTS = ROOT / "scripts"
REF_PROBE = WORK / "fc1987-reference-probe.dylib"


def replace(source, anchor, change):
    assert source.count(anchor) == 1, anchor
    return source.replace(anchor, change)


def move_fields(source, start, end):
    first = source.index(start, source.index("class Solver"))
    last = source.index(end, first)
    return source[:first] + source[last:], source[first:last]


def optimized(source):
    fields = []
    for start, end in (
        ("    double next_progress", "    int n{}"),
        ("    uint64_t crib_removed", "    int peak_bound_reads"),
        ("    Slots move_touches", "    bool static_bridge_impossible"),
        ("    double phase_bridge", "    Mask bridge_required"),
        ("    std::array<double, Cards> relative_score", "\n\n    struct RelativeReader"),
        ("    double phase_move", "\n\n    static int slot"),
    ):
        source, moved = move_fields(source, start, end)
        fields.append(moved)
    source = replace(source, "    int peak_bound_reads = 0, supplied_arrows = 0, peak_learned_arrows = 0;",
                     "    int supplied_arrows = 0;\n    bool supplied_space = false;")
    fields += ["    int peak_bound_reads = 0, peak_learned_arrows = 0;\n",
               "    std::array<double, Cards> membership_weight{};\n"]
    fields[4] = ""
    fields[5] = fields[5].replace("bool static_impossible = false, interrupted = false, limited = false,",
                                  "bool interrupted = false, limited = false,")
    source = replace(source, "    Mask bridge_required{}, bridge_excluded{};",
                     "    Mask bridge_required{}, bridge_excluded{};\n"
                     "    bool static_impossible = false;\n"
                     "    std::array<double, Cards> relative_score{};")
    source = replace(source, "class Solver {",
                     "struct RunFields {\n" + "".join(fields) +
                     "\n};\n\nclass Solver : private RunFields {")
    source = replace(source, "#include <fstream>", "#include <fstream>\n#include <functional>")
    source = replace(source, "    std::ostream& out;\n    std::ostream& log;",
                     "    std::reference_wrapper<std::ostream> out, log;")
    source = replace(source, "    const double cap, stop_at;", "    double cap, stop_at;")
    source = replace(source, "    const uint64_t max_mechanics;", "    uint64_t max_mechanics;")
    source = replace(source, "    const double start_cpu, start_awake;", "    double start_cpu, start_awake;")
    source = replace(source, "            log <<", "            log.get() <<")
    start = source.index("            out <<", source.index("    void witness("))
    end = source.index("            ++saved;", start)
    source = source[:start] + source[start:end].replace("out <<", "out.get() <<").replace(
        "array_json(out,", "array_json(out.get(),") + source[end:]
    source = replace(source, "        initial.required_move = read_mask(in);",
                     "        in >> std::ws; masks_begin = in.tellg();\n"
                     "        initial.required_move = read_mask(in);")
    source = replace(source, "        const Mask excluded = read_mask(in);",
                     "        const Mask excluded = read_mask(in);\n"
                     "        in >> std::ws; masks_end = in.tellg();")
    source = replace(source, "        const bool rotation_free",
                     "        supplied_space = one(initial.names[a - 1]);\n"
                     "        const bool rotation_free")
    source = replace(source, "        for (int g = 0; g < n; ++g)\n            glyph_order.push_back(g);",
                     "        index_paths();\n        for (int g = 0; g < n; ++g)\n"
                     "            glyph_order.push_back(g);")
    start = source.index("    bool glyph_pass(")
    end = source.index("    bool reader_footprints(", start)
    source = source[:start] + '#include "fc1987_paths.hpp"\n\n' + source[end:]
    source = replace(source, "            for (int i = 0; i < n; ++i) {\n"
                             "                if ((i % 8 == 0 && stop())",
                     "            last_path_glyph = -1;\n"
                     "            for (int i = 0; i < n; ++i) {\n"
                     "                if ((i % 8 == 0 && stop())")
    source = replace(source, "            Mask result = mask & ~affected;\n"
                             "            mask &= affected;\n"
                             "            while (mask && result != full) {\n"
                             "                const int p = take(mask);\n"
                             "                result |= table[p];\n"
                             "            }\n"
                             "            return result;",
                     "            const Mask outside = mask & ~affected;\n"
                     "            mask &= affected;\n"
                     "            if (!mask || mask == affected)\n"
                     "                return outside | mask;\n"
                     "            Mask image = 0;\n"
                     "            do {\n"
                     "                image |= table[take(mask)];\n"
                     "            } while (mask && image != affected);\n"
                     "            return outside | image;")
    source = replace(source, "\nprivate:\n    std::reference_wrapper",
                     '\n#include "fc1987_reuse.hpp"\n\nprivate:\n    std::reference_wrapper')
    return source.replace("sb1982-v1", "fc1987-v1")


def materialize(fast, probe):
    original = SCRIPTS / "sb1982_v1.cpp"
    verify(read(OLD / "STAGE0.json")["builds"]["sb1982-v1"]["source"], original)
    source = original.read_text()
    if fast:
        source = optimized(source)
    if probe or fast:
        source = replace(source, "#include <stdexcept>", "#include <stdexcept>\n#include <sstream>")
        source = replace(source, "#include <sstream>", "#include <sstream>\n#ifdef FC_PROBE\n"
                         "#include <CommonCrypto/CommonDigest.h>\n#endif")
        source = replace(source, "\nprivate:\n    std::", '\n#ifdef FC_PROBE\n'
                         '#include "fc1987_probe.hpp"\n#endif\n\nprivate:\n    std::')
        source = source[:source.index("\nint main(")] + '''
#ifdef FC_PROBE
#include "fc1987_api.hpp"
#endif
''' + source[source.index("\nint main("):]
    name = "fc1987" if fast else "fc1987_reference"
    path = WORK / f"{name}.cpp"
    path.write_text(source)
    return path


def build(end):
    include = ("-I", SCRIPTS)
    fast = materialize(True, True)
    compile_native(fast, FAST, end, *include)
    library = ("-dynamiclib", "-DFC_PROBE")
    compile_native(fast, FAST_LIB, end, *include, *library, "-DFC_FAST")
    compile_native(materialize(False, True), REF_PROBE, end, *include, *library)
    return [pin(path) for path in (FAST, FAST_LIB, REF_PROBE)]
