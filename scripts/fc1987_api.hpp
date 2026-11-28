// The CLI and C-call interface consume the same packet as step 1985.
namespace {
#ifdef FC_FAST
class PreparedChecks {
    std::string base;
    std::unique_ptr<Solver> solver;

public:
    Solver* load(const char* path, std::ostream& keys, std::ostream& progress,
                 double cap, double end, uint64_t limit) {
        std::ifstream file(path, std::ios::binary);
        if (!file)
            throw std::runtime_error("could not open puzzle packet");
        std::string wire((std::istreambuf_iterator<char>(file)), {});
        size_t after_header = 0, after_masks = 0;
        for (int i = 0; i < 6; ++i) {
            after_masks = wire.find('\n', after_masks);
            if (after_masks == std::string::npos)
                break;
            ++after_masks;
            if (i == 3)
                after_header = after_masks;
        }
        if (after_masks != std::string::npos) {
            std::string fixed = wire.substr(0, after_header) + "0\n0\n" +
                                wire.substr(after_masks);
            std::istringstream masks(wire.substr(after_header, after_masks - after_header));
            if (!solver || fixed != base) {
                // Parse the original packet first, so any accepted alternate
                // formatting still uses the ordinary parser.
                std::istringstream input(wire);
                solver = std::make_unique<Solver>(input, keys, cap, end, limit, progress);
                base = std::move(fixed);
                if (!solver->can_reuse(masks, after_header, after_masks))
                    base.clear();
                return solver.get();
            }
            if (solver->reuse(masks, keys, progress, cap, end, limit))
                return solver.get();
        }
        base.clear();
        std::istringstream input(wire);
        solver = std::make_unique<Solver>(input, keys, cap, end, limit, progress);
        return solver.get();
    }
};
thread_local PreparedChecks prepared_checks;
#endif

template <typename Operation>
int with_solver(const char* packet, std::ostream& keys, std::ostream& log, double cap,
                double deadline, uint64_t limit, Operation operation) {
#ifdef FC_FAST
    return operation(*prepared_checks.load(packet, keys, log, cap, deadline, limit));
#else
    std::ifstream input(packet);
    if (!input)
        throw std::runtime_error("could not open puzzle packet");
    Solver solver(input, keys, cap, deadline, limit, log);
    return operation(solver);
#endif
}
}

extern "C" int cl1985_check(const char* packet, const char* keys, const char* receipt,
                            const char* progress, double cap, double deadline, uint64_t limit) {
    try {
        std::ofstream output(keys), status(receipt), log(progress);
        if (!output || !status || !log)
            throw std::runtime_error("could not open puzzle check output");
        return with_solver(packet, output, log, cap, deadline, limit, [&](Solver& solver) {
            solver.run();
            solver.receipt(status);
            return 0;
        });
    } catch (const std::exception& error) {
        std::cerr << "fc1987: " << error.what() << '\n';
        return 1;
    }
}

extern "C" int fc1987_root(const char* packet, double cap, double deadline,
                            unsigned char* digest, double* seconds) {
    try {
        std::ostringstream sink;
        const double start = cpu();
        return with_solver(packet, sink, sink, cap, deadline, 1, [&](Solver& solver) {
            const int verdict = solver.check_root(digest);
            *seconds = cpu() - start;
            return verdict;
        });
    } catch (const std::exception& error) {
        std::cerr << "fc1987 root: " << error.what() << '\n';
        return -2;
    }
}
