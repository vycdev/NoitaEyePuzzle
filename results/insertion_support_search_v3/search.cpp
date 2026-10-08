#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>

// Unknown side bits only. No plaintext, initial deck, or planted side assignment.
int main(int argc, char** argv) {
    if (argc != 5) return 2;
    std::ifstream in(argv[1]);
    int n, k, events;
    const int inventory = std::stoi(argv[4]);
    if (inventory < 1 || inventory >= 83) return 8;
    if (!(in >> n >> k >> events) || n != 83 || k != 41 || events < 1) return 3;
    std::vector<std::array<int, 82>> rows(events);
    for (auto& row : rows) for (int& c : row) if (!(in >> c)) return 4;
    std::mt19937_64 rng(std::stoull(argv[2]));
    std::uniform_real_distribution<double> uniform(0., 1.);
    std::array<int, 82> bits{}, best_bits{};
    int global_best = 84;
    double best_cost = 1e9;
    auto cost = [inventory](const std::array<int, 83>& counts, int support) {
        auto ordered = counts;
        std::nth_element(ordered.begin(), ordered.begin() + inventory, ordered.end(), std::greater<int>());
        return std::accumulate(ordered.begin() + inventory, ordered.end(), 0) + support * 0.01;
    };
    constexpr int restarts = 8, steps = 100000;
    std::vector<int> ranks(events), next(events);
    std::ofstream out(argv[3]);
    if (!out) return 5;
    out << "{\"restarts\":" << restarts << ",\"steps_per_restart\":" << steps << ",\"restart_minima\":[";
    for (int restart = 0; restart < restarts; ++restart) {
        std::iota(bits.begin(), bits.end(), 0);
        std::shuffle(bits.begin(), bits.end(), rng);
        for (int& b : bits) b = b < k;
        std::array<int, 83> counts{};
        for (int i = 0; i < events; ++i) {
            int dot = 0;
            for (int j = 0; j < 82; ++j) dot += rows[i][j] * (2 * bits[j] - 1);
            if ((dot & 1) || dot < -82 || dot > 82) return 6;
            ranks[i] = (82 + dot) / 2;
            ++counts[ranks[i]];
        }
        int support = std::count_if(counts.begin(), counts.end(), [](int c){return c > 0;});
        double score = cost(counts, support);
        int local_best = support;
        if (score < best_cost) {best_cost = score; global_best = support; best_bits = bits;}
        for (int step = 0; step < steps; ++step) {
            int a = rng() % 82, b = rng() % 82;
            while (bits[a] == 0) a = rng() % 82;
            while (bits[b] == 1) b = rng() % 82;
            auto next_counts = counts;
            int proposal = support;
            for (int i = 0; i < events; ++i) {
                next[i] = ranks[i] - rows[i][a] + rows[i][b];
                if (next[i] < 0 || next[i] >= 83) return 7;
                if (--next_counts[ranks[i]] == 0) --proposal;
                if (next_counts[next[i]]++ == 0) ++proposal;
            }
            // Fixed annealing schedule; no adaptation to planted answers.
            const double temperature = 6.0 * std::pow(1.0 / 120.0, double(step) / (steps - 1));
            double proposed_score = cost(next_counts, proposal);
            bool accept = proposed_score <= score || uniform(rng) < std::exp((score - proposed_score) / temperature);
            if (accept) {
                std::swap(ranks, next); counts = next_counts; support = proposal;
                bits[a] = 0; bits[b] = 1; score = proposed_score;
                local_best = std::min(local_best, support);
                if (score < best_cost) {best_cost = score; global_best = support; best_bits = bits;}
            }
        }
        if (restart) out << ',';
        out << local_best;
    }
    out << "],\"best_support\":" << global_best << ",\"side_bits\":[";
    for (int j = 0; j < 82; ++j) {if (j) out << ','; out << best_bits[j];}
    out << "]}\n";
    return 0;
}
