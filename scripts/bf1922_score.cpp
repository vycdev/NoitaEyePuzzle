// Sample moved sets from the frozen W4 route pools and score them with the clamped reader.
#include "bf1922_pool.inc"

#include <random>

namespace {

class FrequencyPilot {
public:
    static void sample_pools(const Puzzle& puzzle, std::istream& plan, std::ostream& output,
                             double deadline) {
        int trials;
        plan >> trials;
        std::ostringstream ignored;
        PositionSearch search(puzzle, ignored, std::numeric_limits<double>::infinity(), 0,
                              deadline, false, "");
        const double started = cpu();
        search.run(true);
        assert(!search.impossible && !search.interrupted);
        output << "index\trow\tpool_size\ttrue_present\tcandidates\n";
        for (int i = 0; i < trials; ++i) {
            int index, row, sample_size;
            uint32_t planted;
            uint64_t seed;
            plan >> index >> row >> planted >> sample_size >> seed;
            assert(plan && awake() < deadline);
            const auto& candidates = search.domains.at(row).candidates;
            const bool present = std::find(candidates.begin(), candidates.end(), planted) != candidates.end();
            assert(candidates.size() >= size_t(sample_size + present));
            std::mt19937_64 rng(seed);
            std::uniform_int_distribution<size_t> pick(0, candidates.size() - 1);
            std::set<uint32_t> drawn{planted};
            output << index << '\t' << row << '\t' << candidates.size() << '\t' << present;
            for (int j = 0; j < sample_size;) {
                const uint32_t candidate = candidates[pick(rng)];
                if (drawn.insert(candidate).second) {
                    output << '\t' << candidate;
                    ++j;
                }
            }
            output << '\n';
        }
        std::cerr << "Route-pool process CPU seconds " << cpu() - started << '\n';
    }

    static void score(const Puzzle& puzzle, std::istream& plan, std::ostream& output,
                      std::ostream& witnesses, double deadline, uint64_t arc_limit) {
        int trials;
        plan >> trials;
        assert(plan && arc_limit > 0);
        output.precision(9);
        output << "index\treads\tanchors\tarcs\tstatus\tcpu_seconds\tbuild_cpu_seconds\n";
        std::vector<uint32_t> assignment(puzzle.a);
        for (int i = 0; i < trials; ++i) {
            int index, assigned;
            plan >> index >> assigned;
            assert(plan && awake() < deadline);
            std::fill(assignment.begin(), assignment.end(), Unassigned);
            for (int j = 0; j < assigned; ++j) {
                int row;
                uint32_t value;
                plan >> row >> value;
                assert(plan && assignment.at(row) == Unassigned && puzzle.fixed.at(row).mode == -1);
                assignment[row] = value;
            }
            pi_node_limit = arc_limit;
            pi_trace_rows = pi_failed_corridors = 0;
            std::istringstream wire(puzzle.wire(assignment));
            std::ostringstream keys, receipt;
            const double started = cpu();
            Search inner(wire, keys, std::numeric_limits<double>::infinity(), 0, deadline, false, "");
            inner.run(receipt);
            const double elapsed = cpu() - started;
            assert(inner.nodes <= arc_limit && awake() < deadline);
            const char* status = inner.capped ? "CAPPED" : inner.witnesses ? "KEY" : "KEYLESS";
            output << index << '\t' << inner.max_reads << '\t' << inner.max_static << '\t'
                   << inner.nodes << '\t' << status << '\t' << elapsed << '\t' << inner.build_cpu << '\n';
            if (inner.witnesses) {
                assert(inner.witnesses == 1);
                witnesses << index << '\t' << keys.str();
            }
        }
    }
};

}  // namespace

int main(int argc, char** argv) {
#ifdef __APPLE__
    pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
#endif
    assert(argc == 6 || argc == 8);
    const std::string mode(argv[1]);
    std::ifstream puzzle_file(argv[2]), plan(argv[3]);
    std::ofstream output(argv[4]);
    assert(puzzle_file && plan && output);
    const Puzzle puzzle(puzzle_file);
    const double deadline = std::stod(argv[5]);
    if (mode == "pool") {
        assert(argc == 6);
        FrequencyPilot::sample_pools(puzzle, plan, output, deadline);
    } else {
        assert(mode == "score" && argc == 8);
        std::ofstream witnesses(argv[6]);
        assert(witnesses);
        FrequencyPilot::score(puzzle, plan, output, witnesses, deadline, std::stoull(argv[7]));
    }
}
