// Audit just the planted branch after the answer-free frontier has finished.
#define main frontier_main
#include "trace.cpp"
#undef main

int main(int argc, char** argv) {
    if (argc != 6) return 2;
    try {
        Solver solver;
        solver.start = chrono::steady_clock::now();
        solver.out = argv[3];
        solver.reader_path = argv[2];
        solver.read(argv[1]);
        solver.cap = 60;

        ifstream planted(argv[4]);
        vector<int> values(solver.d.size());
        for (int& value : values) {
            if (!(planted >> value) || value < 0 || value >= solver.n)
                throw runtime_error("bad planted domain values");
        }
        auto compatible = [&] {
            for (size_t i = 0; i < values.size(); ++i) {
                if (!(solver.d[i] & (Mask(1) << values[i]))) return false;
            }
            return true;
        };

        ifstream decisions(argv[5]);
        ofstream out(argv[3]);
        auto check = [&] {
            bool agrees = compatible();
            auto partial = solver.partial();
            out << agrees << ' ' << partial.bad << ' ' << partial.decided;
            for (const auto& body : partial.text) out << ' ' << body.size();
            out << '\n';
            if (!agrees || partial.bad) throw runtime_error("planted state lost");
        };
        if (!solver.propagate()) throw runtime_error("planted root contradiction");
        check();
        int variable, pivot, arm;
        while (decisions >> variable >> pivot >> arm) {
            if (variable < 0 || size_t(variable) >= values.size() ||
                pivot < 0 || pivot >= solver.n || arm != int(values[variable] != pivot))
                throw runtime_error("bad replay decision");
            solver.trail.clear();
            const Mask cell = Mask(1) << pivot;
            if (!solver.reduce(variable, arm == 0 ? cell : solver.full & ~cell) ||
                !solver.propagate())
                throw runtime_error("planted child contradiction");
            check();
        }
        return 0;
    } catch (const exception& error) {
        cerr << error.what() << '\n';
        return 3;
    }
}
