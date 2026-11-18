// Read and propagate the frozen engine with no search.
#define main pinned_search_main
#include DM1424_SOLVER
#undef main
#ifdef DM1424_ORACLE
#include "dm1424_floor.h"
#endif

int main(int argc, char** argv) {
#ifdef DM1424_ORACLE
    if (argc != 3 && (argc != 4 || string(argv[3]) != "--oracle")) return 2;
#else
    if (argc != 3) return 2;
#endif
#ifdef __APPLE__
    pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
#endif
    struct rlimit memory{4ull << 30, 4ull << 30};
    setrlimit(RLIMIT_DATA, &memory);
    Solver solver;
    solver.start = chrono::steady_clock::now();
    solver.out = argv[2];
    try {
        solver.read(argv[1]);
        if (!solver.propagate() || !solver.truthcompatible()) {
            throw runtime_error("planted root lost");
        }
        ofstream out(argv[2]);
        out << "{\"rows\":[";
        for (int x = 0; x < solver.a; ++x) {
            if (x) out << ',';
            out << solver.legalcount(x);
        }
        out << "],\"catalogue\":[";
        for (int x = 0; x < solver.a; ++x) {
            if (x) out << ',';
            out << solver.catalogue[x].size();
        }
        out << "],\"row_masks\":[";
        for (int x = 0; x < solver.a; ++x) {
            if (x) out << ',';
            out << '[';
            for (int r = 0; r < solver.n; ++r) {
                if (r) out << ',';
                out << solver.d[solver.ix(x, r)];
            }
            out << ']';
        }
#ifdef DM1424_ORACLE
        if (argc == 4) {
            OracleRow oracle(solver);
            out << "],\"oracle\":[";
            for (int x = 0; x < solver.a; ++x) {
                if (x) out << ',';
                out << oracle.count(x);
            }
        }
#endif
        out << "],\"truth_survives\":true,\"nodes\":0}\n";
    } catch (const Stop&) {
        cerr << "root propagation exceeded time\n";
        return 3;
    } catch (const exception& error) {
        cerr << error.what() << '\n';
        return 3;
    }
}
