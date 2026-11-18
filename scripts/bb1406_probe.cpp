// Sound crib-only singleton filtering for supplemental practice-puzzle rows.
#define main frozen_refill_main
#include "fb1385_refill.cpp"
#undef main

struct ProbeCell {
    int variable;
    int options;
    int frequency;
};

int main(int argc, char** argv) {
    if (argc != 4) return 2;
#ifdef __APPLE__
    pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
#endif
    Solver solver;
    solver.start = chrono::steady_clock::now();
    solver.out = argv[2];
    solver.probe_mode = true;
    solver.branch_all = false;
    bool extra = string(argv[3]) == "bridge";
    if (!extra && string(argv[3]) != "types") return 3;
    try {
        solver.read(argv[1]);
        solver.rootok = solver.propagate();
        if (!solver.rootok) {
            solver.status = "UNSAT";
            solver.probe_output();
            return 0;
        }
        solver.trail.clear();
        // Permanently intersect the catalogue with the proved root domains.
        if (!solver.compact_rows()) throw runtime_error("empty consistent catalogue");
        if (extra) {
            vector<ProbeCell> cells;
            for (int group = 1; group <= solver.a; ++group) {
                auto freq = group == solver.a ? int(solver.links.size()) : solver.freq[group];
                for (int direction = 0; direction <= 1; ++direction) {
                    for (int slot = 0; slot < solver.n; ++slot) {
                        int variable = solver.ix(group, slot, direction);
                        int count = pc(solver.d[variable]);
                        if (count >= 2 && count <= 8) cells.push_back({variable, count, freq});
                    }
                }
            }
            sort(cells.begin(), cells.end(), [](const auto& left, const auto& right) {
                return make_tuple(left.options, -left.frequency, left.variable)
                     < make_tuple(right.options, -right.frequency, right.variable);
            });
            for (const auto& cell : cells) {
                int variable = cell.variable;
                Mask options = solver.d[variable];
                while (options) {
                    int value = bit(options);
                    Mask singleton = Mask(1) << value;
                    options &= options - 1;
                    if (!(solver.d[variable] & singleton) || pc(solver.d[variable]) == 1) continue;
                    if (solver.elapsed() >= solver.cap) throw Stop();
                    size_t mark = solver.trail.size();
                    bool ok;
                    try {
                        ok = solver.reduce(variable, singleton) && solver.propagate();
                    } catch (Stop&) {
                        solver.undo(mark);
                        throw;
                    }
                    solver.undo(mark);
                    ++solver.tested_cells;
                    if (!ok) {
                        ++solver.rejected_cells;
                        if (!solver.reduce(variable, solver.full & ~singleton) || !solver.propagate()) {
                            solver.rootok = false;
                            solver.status = "UNSAT";
                            solver.probe_output();
                            return 0;
                        }
                        solver.trail.clear();
                    }
                }
            }
        }
        solver.status = "ROUND_DONE";
    } catch (Stop&) {
        solver.status = "CAPPED";
    }
    solver.probe_output();
}
