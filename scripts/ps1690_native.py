"""Change the output sinks of the pinned native traversals, retaining their search order."""

from pathlib import Path


def replace(source, before, after):
    assert source.count(before) == 1, before
    return source.replace(before, after)


def stock_source(source):
    source = source[:source.index('extern "C" int ore1638_sweep')]
    source = "#include <string>\n#include \"ps1690_emit.h\"\n" + source
    source = replace(source, '''    std::unordered_set<std::string> texts;
    std::ofstream hits;
    double deadline;
    bool all_keys, seed_legal = false;

    Sweep(std::istream& input, const char* output, double stop, bool toy)
        : hits(output), deadline(stop), all_keys(toy) {''', '''    ReadingCallback callback;
    double deadline;
    bool seed_legal = false;

    Sweep(std::istream& input, ReadingCallback cb, double stop)
        : callback(cb), deadline(stop) {''')
    source = replace(source, ' || !hits)', ')')
    start = source.index('    void record(')
    end = source.index('    bool run()', start)
    source = source[:start] + '''    int record(ReadingSink& sink, int varied, const Row& row, const std::string& text) {
        std::array<std::uint8_t, 10> token{};
        token[0] = varied + 1;
        token[1] = 2 * row.size;
        for (int i = 0; i < row.size; ++i) {
            token[2 + 2*i] = row.sites[i];
            token[3 + 2*i] = row.sources[i];
        }
        return sink.push(token.data(), token.size(), text);
    }

''' + source[end:]
    source = replace(source, '        std::string weak_text;', '''        ReadingSink sink(callback, 10 + bodies[weak].cipher.size());
        std::string weak_text;''')
    source = replace(source, '        if (seed_legal) record(-1, Row{}, weak_text);',
                     '        if (seed_legal && record(sink, -1, Row{}, weak_text)) return false;')
    source = replace(source, '                    record(varied, row, weak_text);',
                     '                    if (record(sink, varied, row, weak_text)) return false;')
    source = replace(source, '        return awake() <= deadline;',
                     '        return !sink.flush() && awake() <= deadline;')
    return source + '''
extern "C" int ps1690_stock(const char* source, double deadline, ReadingCallback callback,
                            std::uint64_t* counts) {
    try {
        std::istringstream input(source);
        Sweep sweep(input, callback, deadline);
        const bool complete = sweep.run();
        counts[0] = sweep.catalogue.size();
        counts[1] = sweep.seed_legal;
        for (int x = 0; x < sweep.a; ++x) {
            counts[2 + 2*x] = sweep.tried[x];
            counts[3 + 2*x] = sweep.legal[x];
        }
        return complete ? 0 : 2;
    } catch (...) {
        return -1;
    }
}
'''


def pair_source(source):
    source = "#include <string>\n#include \"ps1690_emit.h\"\n" + source
    source = replace(source, 'extern "C" int pr1688_unseen_sweep(', 'extern "C" int ps1690_unseen_sweep(')
    source = replace(source, '''        const Card* cipher, const Card* supplied, const Card* fixed, const char* filename,
        int cap, double deadline, std::uint64_t* metrics) {''', '''        const Card* cipher, const Card* supplied, const Card* fixed, ReadingCallback callback,
        double deadline, std::uint64_t* metrics) {''')
    source = replace(source, '''        std::ofstream output(filename, std::ios::binary);
        if (!output) return -1;
        std::string text(size, '\\0');
        std::unordered_set<std::string> seen;''', '''        ReadingSink sink(callback, 2*n + size);
        std::string text(size, '\\0');''')
    start = source.index('            if (!seen.insert(text)')
    end = source.index('\n        };', start)
    source = source[:start] + '''            ++legal;
            return sink.push(chosen.data(), 2*n, text);''' + source[end:]
    source = replace(source, 'std::uint64_t tested = 0, active_used = 0;',
                     'std::uint64_t tested = 0, active_used = 0, legal = 0;')
    source = replace(source, 'metrics[3] = seen.size();', 'metrics[3] = legal;')
    source = replace(source, '        return conclude(awake() < deadline ? 0 : 2);',
                     '        return conclude(!sink.flush() && awake() < deadline ? 0 : 2);')
    return source


def generate(root, work):
    inputs = (("ore1638_search.cpp", "stock", stock_source),
              ("pr1688_trace.cpp", "trace", pair_source))
    for source, label, transform in inputs:
        output = work / "tmp" / f"ps1690_{label}.cpp"
        output.write_text(transform((root / "scripts" / source).read_text()))


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    generate(root, root / "generated/poolstream660_1690")
