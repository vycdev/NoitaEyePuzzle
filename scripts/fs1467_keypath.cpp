// Offline verifier for synthetic planted paths. The timed solver never invokes this.
#define main frontier_main
#include "observer.cpp"
#undef main

int main(int argc, char** argv) {
    if (argc != 6) return 2;
    try {
        Solver solver;
        solver.start = chrono::steady_clock::now();
        solver.out = argv[3];
        solver.reader_path = argv[2];
        solver.read(argv[1]);
        solver.cap = 30;

        ifstream planted(argv[4]);
        vector<int> values(solver.d.size());
        for (int& value : values) {
            if (!(planted >> value) || value < 0 || value >= solver.n) {
                throw runtime_error("invalid offline planted domain values");
            }
        }

        const auto compatible = [&] {
            for (size_t i = 0; i < values.size(); ++i) {
                if (!(solver.d[i] & (Mask(1) << values[i]))) return false;
            }
            return true;
        };

        ifstream decisions(argv[5]);
        ofstream receipt(solver.out + ".path.txt");
        bool ok = solver.propagate();
        receipt << "root " << ok << ' ' << compatible() << '\n';
        int variable, pivot, arm;
        while (ok && compatible() && decisions >> variable >> pivot >> arm) {
            if (variable < 0 || size_t(variable) >= values.size() ||
                pivot < 0 || pivot >= solver.n || arm != int(values[variable] != pivot)) {
                throw runtime_error("invalid planted arm in decision stream");
            }
            solver.trail.clear();
            const Mask cell = Mask(1) << pivot;
            ok = solver.reduce(variable, arm == 0 ? cell : solver.full & ~cell);
            ok = ok && solver.propagate();
            Solver::Partial partial;
            if (ok && compatible()) partial = solver.partial();
            receipt << "child " << ok << ' ' << compatible() << ' '
                    << partial.bad << ' ' << partial.decided << '\n';
        }
    } catch (const exception& error) {
        cerr << error.what() << '\n';
        return 3;
    }
}
