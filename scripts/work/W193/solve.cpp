// Color a labelled partial-permutation graph with rollback congruence closure.
#include <algorithm>
#include <ctime>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

namespace {
struct Merge {
    int parent;
    int child;
    int old_color;
    int old_size;
    std::size_t old_labels;
};

struct Problem {
    int size, edges, limit, top, glyph_count;
    std::vector<int> glyphs, hints;
    std::vector<std::unordered_map<int, int>> moves;

    explicit Problem(int n) : size(n), moves(n) {
        std::cin >> edges >> limit >> top >> glyph_count;
        glyphs.resize(glyph_count);
        for (auto &v : glyphs) std::cin >> v;
        for (int i = 0; i < edges; ++i) {
            int u, label, v;
            std::cin >> u >> label >> v;
            insert(u, label, v);
            insert(v, -label, u);
        }
        hints.resize(n);
        for (auto &hint : hints) std::cin >> hint;
    }

    void insert(int u, int label, int v) {
        auto prior = moves[u].emplace(label, v);
        if (prior.first->second != v) throw std::runtime_error("graph is not folded");
    }
};

class Closure {
public:
    std::vector<int> palette;
    unsigned long long trials = 0;
    explicit Closure(const Problem &p) : palette{p.top}, graph(p), parent(p.size),
        sizes(p.size, 1), colors(p.size, -1), moves(p.moves) {
        std::iota(parent.begin(), parent.end(), 0);
        colors[p.top] = 0;
        // Use disjoint internal names for card and site colors. A label never
        // mixes the two sorts, so the two palettes can be overlaid at output.
        for (int i = 0; i < p.glyph_count; ++i) colors[p.glyphs[i]] = p.limit + i;
    }

    int root(int v) const {
        while (parent[v] != v) v = parent[v];
        return v;
    }

    int color(int v) const { return colors[root(v)]; }
    int degree(int v) const { return static_cast<int>(moves[root(v)].size()); }
    std::size_t checkpoint() const { return journal.size(); }

    int overlap(int a, int b) const {
        a = root(a);
        b = root(b);
        if (moves[a].size() > moves[b].size()) std::swap(a, b);
        int shared = 0;
        for (const auto &edge : moves[a]) shared += moves[b].count(edge.first);
        return shared;
    }

    void rollback(std::size_t saved) {
        while (journal.size() > saved) {
            Merge change = journal.back();
            journal.pop_back();
            int a = change.parent;
            while (new_labels.size() > change.old_labels) {
                moves[a].erase(new_labels.back());
                new_labels.pop_back();
            }
            colors[a] = change.old_color;
            sizes[a] = change.old_size;
            parent[change.child] = change.child;
        }
    }

    void open_color(int v) {
        if (color(v) >= 0) throw std::runtime_error("opening a color for a colored class");
        colors[root(v)] = static_cast<int>(palette.size());
        palette.push_back(v);
    }

    void close_color() {
        colors[root(palette.back())] = -1;
        palette.pop_back();
    }

    bool assign(int v, int desired) {
        ++trials;
        pending.clear();
        pending.emplace_back(v, palette[desired]);
        while (!pending.empty()) {
            auto [u, w] = pending.back();
            pending.pop_back();
            int a = root(u), b = root(w);
            if (a == b) continue;
            if (colors[a] >= 0 && colors[b] >= 0 && colors[a] != colors[b]) return false;
            if (moves[a].size() < moves[b].size() ||
                (moves[a].size() == moves[b].size() && sizes[a] < sizes[b])) std::swap(a, b);
            journal.push_back({a, b, colors[a], sizes[a], new_labels.size()});
            parent[b] = a;
            sizes[a] += sizes[b];
            colors[a] = std::max(colors[a], colors[b]);
            for (const auto &[label, destination] : moves[b]) {
                auto result = moves[a].emplace(label, destination);
                if (result.second) {
                    new_labels.push_back(label);
                } else {
                    pending.emplace_back(destination, result.first->second);
                }
            }
        }
        return true;
    }

    std::vector<int> export_colors() const {
        std::vector<int> result;
        for (int v = 0; v < graph.size; ++v) {
            int chosen = color(v);
            if (chosen < 0) throw std::runtime_error("uncolored vertex");
            result.push_back(chosen >= graph.limit ? chosen - graph.limit : chosen);
        }
        // Check the completed assignment without consulting closure or rollback state.
        check(result);
        return result;
    }

private:
    const Problem &graph;
    std::vector<int> parent, sizes, colors;
    std::vector<std::unordered_map<int, int>> moves;
    std::vector<Merge> journal;
    std::vector<int> new_labels;
    std::vector<std::pair<int, int>> pending;

    void check(const std::vector<int> &result) const {
        std::unordered_map<long long, int> image;
        for (int u = 0; u < graph.size; ++u) {
            for (const auto &[label, v] : graph.moves[u]) {
                int stride = std::max(graph.limit, graph.glyph_count);
                auto key = static_cast<long long>(label) * stride + result[u];
                auto item = image.emplace(key, result[v]);
                if (item.first->second != result[v]) {
                    throw std::runtime_error("quotient fails a signed edge");
                }
            }
        }
    }
};

struct Search {
    double start;
    double seconds;
    unsigned long long steps = 0;
    int best = 0;
    int attempts = 0;
    bool capped = false;
    std::vector<int> colors;

    static double cpu() { return static_cast<double>(std::clock()) / CLOCKS_PER_SEC; }
    bool expired() {
        if (cpu() - start < seconds) return false;
        capped = true;
        return true;
    }
};

bool exact(Closure &state, const std::vector<int> &order, int limit, Search &search) {
    if (++search.steps % 256 == 0 && search.expired()) return false;
    int v = -1;
    for (int next : order) {
        if (state.color(next) < 0) {
            v = next;
            break;
        }
    }
    if (v == -1) return true;
    for (int c = 0; c < static_cast<int>(state.palette.size()); ++c) {
        auto saved = state.checkpoint();
        if (state.assign(v, c) && exact(state, order, limit, search)) return true;
        state.rollback(saved);
        if (search.capped) return false;
    }
    if (static_cast<int>(state.palette.size()) < limit) {
        state.open_color(v);
        if (exact(state, order, limit, search)) return true;
        state.close_color();
    }
    return false;
}

std::vector<int> ordered_vertices(const Problem &p, int mode, std::mt19937 &rng) {
    std::vector<int> order(p.size);
    std::iota(order.begin(), order.end(), 0);
    if (mode == 3) return order;
    if (mode == 4) {
        std::shuffle(order.begin(), order.end(), rng);
        return order;
    }
    std::vector<int> distance(p.size, p.size);
    std::vector<int> pending = {p.top};
    distance[p.top] = 0;
    for (std::size_t i = 0; i < pending.size(); ++i) {
        int v = pending[i];
        for (const auto &[label, next] : p.moves[v]) {
            if (distance[next] == p.size) {
                distance[next] = distance[v] + 1;
                pending.push_back(next);
            }
        }
    }
    std::vector<int> importance(p.size);
    for (int v = 0; v < p.size; ++v) {
        int degree = static_cast<int>(p.moves[v].size());
        if (mode == 0) importance[v] = -degree;
        if (mode == 1) importance[v] = distance[v];
        if (mode == 2) importance[v] = distance[v] - 3 * degree;
        if (mode == 5) importance[v] = distance[v] - 5 * degree + static_cast<int>(rng() % 30);
    }
    std::stable_sort(order.begin(), order.end(), [&](int a, int b) {
        return importance[a] < importance[b];
    });
    return order;
}

bool greedy(const Problem &p, Closure &state, const std::vector<int> &order,
            int policy, std::mt19937 &rng, Search &search) {
    int hint_shift = p.hints[p.top];
    std::vector<int> hint_colors(p.limit, -1);
    if (hint_shift >= 0 && hint_shift < p.limit) hint_colors[hint_shift] = 0;
    for (int i = 0; i < p.size; ++i) {
        if (i % 64 == 0 && search.expired()) return false;
        ++search.steps;
        int v = order[i];
        if (state.color(v) >= 0) continue;
        int used = static_cast<int>(state.palette.size());
        int hint = p.hints[v];
        int hinted = hint >= 0 && hint < p.limit ? hint_colors[hint] : -1;
        if (used < p.limit && (policy == 0 || (policy == 3 && hinted == -1))) {
            state.open_color(v);
            if (hint >= 0 && hint < p.limit && hinted == -1) hint_colors[hint] = used;
            continue;
        }
        std::vector<int> candidates(used);
        std::iota(candidates.begin(), candidates.end(), 0);
        if (policy == 4 || policy == 5) std::shuffle(candidates.begin(), candidates.end(), rng);
        if (policy == 1 || policy == 2 || policy == 4) {
            std::vector<int> cost;
            for (int rep : state.palette) cost.push_back(state.overlap(v, rep));
            std::stable_sort(candidates.begin(), candidates.end(), [&](int a, int b) {
                return policy == 2 ? cost[a] > cost[b] : cost[a] < cost[b];
            });
        }
        if (policy == 3 && hinted >= 0) {
            std::swap(candidates[0], candidates[hinted]);
        }
        bool assigned = false;
        auto saved = state.checkpoint();
        for (int c : candidates) {
            if (state.assign(v, c)) {
                assigned = true;
                break;
            }
            state.rollback(saved);
        }
        if (!assigned && used < p.limit) {
            state.open_color(v);
            assigned = true;
        }
        if (!assigned) {
            search.best = std::max(search.best, i);
            return false;
        }
    }
    search.best = p.size;
    return true;
}
}  // namespace

int main(int argc, char **argv) {
    if (argc != 5) return 2;
    bool exhaustive = std::string(argv[1]) == "exact";
    double seconds = std::stod(argv[2]);
    int max_attempts = std::stoi(argv[3]);
    unsigned seed = static_cast<unsigned>(std::stoul(argv[4]));
    std::mt19937 rng(seed);
    int n;
    while (std::cin >> n) {
        Search search{Search::cpu(), seconds, 0, 0, 0, false, {}};
        Problem problem(n);
        unsigned long long total_trials = 0;
        for (int attempt = 0; attempt < max_attempts && !search.expired(); ++attempt) {
            Closure state(problem);
            int ordering = attempt < 36 ? (attempt / 6) : (attempt % 6);
            auto order = ordered_vertices(problem, ordering, rng);
            ++search.attempts;
            bool sat = exhaustive ? exact(state, order, problem.limit, search)
                : greedy(problem, state, order, attempt % 6, rng, search);
            total_trials += state.trials;
            if (sat) search.colors = state.export_colors();
            if (exhaustive || sat) break;
        }
        const char *status = !search.colors.empty() ? "SAT"
            : exhaustive && !search.capped ? "EMPTY" : "UNKNOWN";
        std::cout << status << ' ' << search.attempts << ' ' << search.steps << ' '
                  << total_trials << ' ' << search.best << ' ' << Search::cpu() - search.start;
        for (int c : search.colors) std::cout << ' ' << c;
        std::cout << '\n' << std::flush;
    }
}
