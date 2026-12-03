// Refill maps on opposite sides of a supplied bipartition using W075 equality.
#include "../W075/chart_native.hpp"

#include <array>
#include <cassert>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <random>
#include <string>

struct Attempt {
    int labels, charts, max_release;
    unsigned right;
    Maps maps;
    std::vector<Edge> pairs, answer, best_placement;
    std::vector<std::vector<int>> palette;
    std::vector<unsigned> occupied;
    Budget time;
    std::mt19937 engine;
    bool constructive;
    std::array<std::uint64_t, 4> fragments{};
    std::uint64_t nodes = 0, leaves = 0, color_nodes = 0, restarts = 0, color_caps = 0;
    int radius = 0, deepest = 0, restart_nodes = 0;

    Attempt(int labels, int charts, unsigned right, Maps maps, std::vector<Edge> starting,
            int max_release, double seconds, unsigned seed)
        : labels(labels), charts(charts), max_release(max_release), right(right), maps(std::move(maps)),
          pairs(std::move(starting)), occupied(charts), time{std::clock(), seconds}, engine(seed),
          constructive(seed != 0) {}

    bool crosses(int a, int b) const { return ((right >> a) & 1u) != ((right >> b) & 1u); }

    void mark(int a, int b) {
        occupied[a] ^= 1u << b;
        occupied[b] ^= 1u << a;
    }

    bool fill(Equality &equal, int depth) {
        if (constructive && restart_nodes++ >= 600) return false;
        if ((++nodes & 31) == 1) time.check();
        if (depth > deepest) {
            deepest = depth;
            best_placement = pairs;
        }
        if (depth == int(maps.size())) {
            ++leaves;
            Budget leaf{std::clock(), std::min(0.25, time.limit - time.elapsed())};
            Coloring color(labels, charts, equal, constructive ? leaf : time);
            try {
                palette = color.finish();
            } catch (const Capped &) {
                ++color_caps;
                if (!constructive) throw;
                time.check();
            }
            color_nodes += color.nodes;
            if (palette.empty()) return false;
            answer = pairs;
            return true;
        }

        int selected = -1;
        std::vector<Edge> best;
        auto checkpoint = equal.mark();
        std::vector<int> pending;
        for (int i = 0; i < int(maps.size()); ++i) if (pairs[i].first < 0) pending.push_back(i);
        if (constructive) {
            std::shuffle(pending.begin(), pending.end(), engine);
            if (pending.size() > 6) pending.resize(6);
        }
        for (int i : pending) {
            std::vector<Edge> options;
            for (int a = 0; a < charts; ++a) {
                for (int b = 0; b < charts; ++b) {
                    if (!crosses(a, b) || (occupied[a] & (1u << b))) continue;
                    if (equal.add(a, b, maps[i])) options.emplace_back(a, b);
                    equal.rewind(checkpoint);
                }
                if (selected >= 0 && options.size() >= best.size()) break;
            }
            if (options.empty()) return false;
            if (selected < 0 || options.size() < best.size()) {
                selected = i;
                best = std::move(options);
            }
        }
        if (constructive) {
            std::vector<std::pair<std::uint64_t, Edge>> ranked;
            const auto prior = equal.equal_vertex_pairs();
            const unsigned jitter = std::array<unsigned, 4>{20, 80, 200, 500}[restarts % 4];
            for (auto [a, b] : best) {
                if (!equal.add(a, b, maps[selected])) std::abort();
                auto score = equal.equal_vertex_pairs() - prior +
                             4 * (std::popcount(occupied[a]) + std::popcount(occupied[b]));
                ranked.push_back({score + engine() % jitter, {a, b}});
                equal.rewind(checkpoint);
            }
            std::stable_sort(ranked.begin(), ranked.end(), [](const auto &a, const auto &b) {
                return a.first < b.first;
            });
            for (std::size_t i = 0; i < best.size(); ++i) best[i] = ranked[i].second;
        }
        for (auto [a, b] : best) {
            if (!equal.add(a, b, maps[selected])) std::abort();
            mark(a, b);
            pairs[selected] = {a, b};
            if (fill(equal, depth + 1)) return true;
            pairs[selected] = {-1, -1};
            mark(a, b);
            equal.rewind(checkpoint);
            if (constructive && restart_nodes >= 600) break;
        }
        return false;
    }

    bool refill() {
        if ((++fragments[radius] & 31) == 1) time.check();
        Equality equal(labels, charts);
        std::fill(occupied.begin(), occupied.end(), 0);
        int depth = 0;
        for (int i = 0; i < int(maps.size()); ++i) {
            auto [a, b] = pairs[i];
            if (a < 0) continue;
            if (!crosses(a, b) || (occupied[a] & (1u << b)) || !equal.add(a, b, maps[i])) return false;
            mark(a, b);
            ++depth;
        }
        return fill(equal, depth);
    }

    bool release(const std::vector<int> &fixed, int begin, int count) {
        if (count == 0) return refill();
        for (int i = begin; i <= int(fixed.size()) - count; ++i) {
            int map = fixed[i];
            Edge prior = pairs[map];
            pairs[map] = {-1, -1};
            if (release(fixed, i + 1, count - 1)) return true;
            pairs[map] = prior;
        }
        return false;
    }

    bool solve() {
        if (constructive) return build();
        std::vector<int> fixed;
        for (int i = 0; i < int(maps.size()); ++i) if (pairs[i].first >= 0) fixed.push_back(i);
        for (int released = 0; released <= max_release; ++released) {
            radius = released;
            if (release(fixed, 0, released)) return true;
        }
        return false;
    }

    bool build() {
        int opposite = 1;
        while (opposite < charts && !crosses(0, opposite)) ++opposite;
        assert(opposite < charts);
        while (true) {
            time.check();
            ++restarts;
            restart_nodes = 0;
            std::fill(pairs.begin(), pairs.end(), Edge{-1, -1});
            pairs[0] = ((restarts - 1) / 2) % 2 ? Edge{opposite, 0} : Edge{0, opposite};
            if (deepest >= 8 && restarts % 2 == 0) {
                std::vector<int> present;
                for (int i = 1; i < int(maps.size()); ++i) {
                    if (best_placement[i].first >= 0) present.push_back(i);
                }
                std::shuffle(present.begin(), present.end(), engine);
                const std::size_t count = std::min(present.size(), std::size_t(4 + engine() % 9));
                pairs[0] = best_placement[0];
                for (std::size_t i = 0; i < count; ++i) pairs[present[i]] = best_placement[present[i]];
            }
            if (refill()) return true;
        }
    }

    void emit(const char *state) const {
        std::cout << "{\"status\":\"" << state << "\",\"cpu_s\":" << std::setprecision(9) << time.elapsed()
                  << ",\"deepest\":" << deepest << ",\"nodes\":" << nodes << ",\"color_leaves\":" << leaves
                  << ",\"color_nodes\":" << color_nodes << ",\"color_caps\":" << color_caps
                  << ",\"restarts\":" << restarts << ",\"radius\":" << radius << ",\"fragments\":[";
        for (int i = 0; i < int(fragments.size()); ++i) std::cout << (i ? "," : "") << fragments[i];
        std::cout << ']';
        if (!answer.empty()) {
            std::cout << ",\"witness\":{\"pairs\":[";
            for (int i = 0; i < int(answer.size()); ++i) {
                auto [a, b] = answer[i];
                std::cout << (i ? "," : "") << '[' << a << ',' << b << ']';
            }
            std::cout << "],\"charts\":[";
            for (int i = 0; i < charts; ++i) {
                std::cout << (i ? ",[" : "[");
                for (int j = 0; j < labels; ++j) std::cout << (j ? "," : "") << palette[i][j];
                std::cout << ']';
            }
            std::cout << "]}";
        }
        std::cout << "}\n";
    }
};

int main(int argc, char **argv) {
    int labels, charts, n, radius;
    unsigned right;
    double seconds;
    if (!(std::cin >> labels >> charts >> n >> right >> radius >> seconds)) return 1;
    assert(labels > 0 && labels <= 83 && charts >= 2 && charts <= 10 && n > 0 && n <= 18);
    assert(radius >= 0 && radius <= 3);
    Maps maps(n);
    for (auto &arrows : maps) {
        int length;
        std::cin >> length;
        arrows.resize(length);
        for (auto &[x, y] : arrows) std::cin >> x >> y;
    }
    std::vector<Edge> starting(n);
    for (auto &[a, b] : starting) std::cin >> a >> b;
    unsigned seed = argc > 1 ? std::stoul(argv[1]) : 0;
    Attempt attempt(labels, charts, right, std::move(maps), std::move(starting), radius, seconds, seed);
    try {
        attempt.emit(attempt.solve() ? "SAT" : "EXHAUSTED");
    } catch (const Capped &) {
        attempt.emit("UNKNOWN");
    }
}
