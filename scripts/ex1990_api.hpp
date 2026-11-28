// For the practice packet's fixed space coordinate, return the unchanged
// root verdict/digest and the input card positions used by a contradiction.
extern "C" int ex1990_root(const char* packet, double cap, double deadline,
                            unsigned char* digest, uint64_t* cause, int* phase) {
    try {
        std::ostringstream sink;
        return with_solver(packet, sink, sink, cap, deadline, 1, [&](Solver& solver) {
            return solver.explain_root(digest, cause, phase);
        });
    } catch (const std::exception& error) {
        std::cerr << "ex1990 root: " << error.what() << '\n';
        return -2;
    }
}
