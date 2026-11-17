// Grow synthetic word cribs with the unchanged 1390 root propagation rules.
#include <map>
#define main cr1391_frozen_main
#include "fg1386_refill.cpp"
#undef main

struct PrefixStep {
    size_t trail_start;
    int state;
    bool new_state;
};

class PrefixProbe {
    Solver solver;
    map<pair<int, int>, int> original_edges;
    vector<PrefixStep> steps;
    string current;
    int boundary, base_state, base_letter, offset;

    void remove_step(const PrefixStep& step) {
        solver.undo(step.trail_start);
        if (!step.new_state) return;
        const auto link = solver.links.back();
        solver.adj[link.b].pop_back();
        solver.adj[link.f].pop_back();
        solver.adj.pop_back();
        solver.links.pop_back();
        solver.d.resize(solver.adj.size() * 2 * solver.n);
        solver.dirty.resize(solver.adj.size() + solver.links.size());
    }

    bool push(int letter, PrefixStep& step) {
        const int parent = steps.empty() ? base_state : steps.back().state;
        const int edge_letter = steps.empty() ? base_letter : current.back() - 'a';
        const auto edge = original_edges.find({parent, edge_letter});
        step = {solver.trail.size(), 0, false};
        if (edge_letter < 0) {
            step.state = solver.a;
        } else if (edge != original_edges.end()) {
            step.state = edge->second;
        } else {
            // A new trajectory node is appended only while the work queue is empty.
            const int child = int(solver.adj.size()), link_id = int(solver.links.size());
            solver.links.push_back({parent, edge_letter, child});
            solver.adj[parent].push_back(link_id);
            solver.adj[edge_letter].push_back(link_id);
            solver.adj.push_back({link_id});
            solver.d.resize(solver.adj.size() * 2 * solver.n, solver.full);
            solver.dirty.resize(solver.adj.size() + solver.links.size(), 0);
            solver.schedule(child);
            solver.schedule(int(solver.adj.size()) + link_id);
            step.state = child;
            step.new_state = true;
        }
        const int symbol = solver.fullcipher[boundary].at(offset + current.size());
        return solver.assign(step.state, solver.readers.at(letter), symbol) && solver.propagate();
    }

public:
    PrefixProbe(const string& input, const string& scratch, int b) : boundary(b) {
        solver.start = chrono::steady_clock::now();
        solver.out = scratch;
        solver.read(input);
        if (!solver.blocked.empty() || !solver.propagate())
            throw runtime_error("Expected an unblocked root-consistent synthetic packet");
        for (const auto& link : solver.links) original_edges[{link.b, link.f}] = link.c;
        base_state = solver.a;
        base_letter = -1;
        offset = 0;
        for (int letter : solver.knowntext.at(boundary)) {
            if (letter < 0) break;
            if (base_letter >= 0) base_state = original_edges.at({base_state, base_letter});
            base_letter = letter;
            ++offset;
        }
    }

    string test(const string& suffix, double cap) {
        if (suffix.empty() || suffix.size() + offset > solver.fullcipher[boundary].size())
            throw runtime_error("Invalid synthetic suffix size");
        solver.start = chrono::steady_clock::now();
        solver.cap = cap;
        solver.propops = 0;
        size_t common = 0;
        while (common < current.size() && common < suffix.size() && suffix[common] == current[common])
            ++common;
        while (current.size() > common) {
            remove_step(steps.back());
            steps.pop_back();
            current.pop_back();
        }
        for (size_t i = common; i < suffix.size(); ++i) {
            PrefixStep step{};
            const int letter = suffix[i] - 'a';
            bool ok = false;
            try {
                ok = push(letter, step);
            } catch (const Stop&) {
                remove_step(step);
                return "CAPPED";
            }
            if (!ok || solver.elapsed() > cap) {
                remove_step(step);
                return solver.elapsed() > cap ? "CAPPED" : "UNSAT";
            }
            steps.push_back(step);
            current.push_back(suffix[i]);
        }
        return "ROOT_CONSISTENT";
    }
};

int main(int argc, char** argv) {
    if (argc != 4) return 2;
#ifdef __APPLE__
    pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
#endif
    try {
        PrefixProbe probe(argv[1], argv[2], stoi(argv[3]));
        cout << "READY" << endl;
        string suffix;
        double cap;
        while (cin >> cap >> suffix) {
            const auto start = chrono::steady_clock::now();
            const auto status = probe.test(suffix, cap);
            const double seconds = chrono::duration<double>(chrono::steady_clock::now() - start).count();
            cout << status << ' ' << seconds << endl;
        }
    } catch (const exception& error) {
        cerr << error.what() << '\n';
        return 3;
    } catch (const Stop&) {
        cerr << "base propagation capped\n";
        return 4;
    }
}
