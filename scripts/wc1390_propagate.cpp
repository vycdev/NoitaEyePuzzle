// Root-only entry point for the exact, frozen L1249 puzzle propagator.
#define main wc1390_frozen_main
#include "fg1386_refill.cpp"
#undef main

int main(int argc, char** argv) {
    if (argc != 3) return 2;
#ifdef __APPLE__
    pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
#endif
    Solver solver;
    solver.start = chrono::steady_clock::now();
    solver.out = argv[2];
    try {
        solver.read(argv[1]);
        solver.rootok = solver.propagate();
        solver.rootdone = true;
        solver.rootseconds = solver.elapsed();
        solver.rootfixed = solver.fixed();
        solver.status = solver.rootok ? "ROOT_CONSISTENT" : "UNSAT";
    } catch (Stop&) {
        solver.status = "CAPPED";
    } catch (const exception& error) {
        cerr << error.what() << '\n';
        return 3;
    }
    solver.output();
    return 0;
}
