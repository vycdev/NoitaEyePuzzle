// Give each learned-search worker a fresh native glyph-path check per call.
#define main sb1982_cli
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wreturn-type"
#include "sb1982_v1.cpp"
#pragma clang diagnostic pop
#undef main

extern "C" int cl1985_check(const char* packet, const char* keys,
                            const char* receipt, const char* progress,
                            double cap, double deadline, uint64_t limit) {
    try {
        std::ifstream input(packet);
        std::ofstream output(keys), status(receipt), log(progress);
        if (!input || !output || !status || !log)
            throw std::runtime_error("could not open puzzle input or output");
        Solver solver(input, output, cap, deadline, limit, log);
        solver.run();
        solver.receipt(status);
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "cl1985-v1: " << error.what() << '\n';
        return 1;
    }
}
