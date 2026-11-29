// Learn a common circular order from masked (glyph, body clock) observations.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>

namespace {
constexpr int cards = 83;
constexpr int block = 256;
using Ring = std::array<int, cards>;
using Observations = std::array<std::vector<int>, cards>;

int wrap(int position) {
    return position < 0 ? position + cards : position >= cards ? position - cards : position;
}

double cpu_seconds() { return double(std::clock()) / CLOCKS_PER_SEC; }

struct Score {
    const Observations& clock;
    const bool contrast;
    Ring position{};
    Ring counts{};
    int value = 0;

    void change(int glyph, int coordinate, int direction) {
        for (const int time : clock[glyph]) {
            const int site = wrap(coordinate - time);
            const int old = counts[site];
            if (contrast) {
                // Sum over sites of twice the coincident pairs minus adjacent pairs.
                const int neighbors = counts[wrap(site - 1)] + counts[wrap(site + 1)];
                value += direction * (2 * (old - (direction < 0)) - neighbors);
            } else {
                value += direction * (old - (direction < 0));
            }
            counts[site] += direction;
        }
    }

    void reset(const Ring& order) {
        position = order;
        counts.fill(0);
        value = 0;
        for (int glyph = 0; glyph < cards; ++glyph) change(glyph, position[glyph], 1);
    }

    void swap(int a, int b) {
        const int x = position[a], y = position[b];
        change(a, x, -1);
        change(b, y, -1);
        change(a, y, 1);
        change(b, x, 1);
        std::swap(position[a], position[b]);
    }
};

struct Random {
    std::mt19937_64 engine;
    int pick(int range) { return int(engine() % range); }
    double unit() { return double(engine() >> 11) * 0x1.0p-53; }
};

Ring identity() {
    Ring order{};
    std::iota(order.begin(), order.end(), 0);
    return order;
}

void emit(const Score& state, std::uint64_t proposals, int starts, double time) {
    std::cout << state.value << ' ' << proposals << ' ' << starts << ' ' << time << '\n';
    for (int position : state.position) std::cout << wrap(position - state.position[0]) << ' ';
    std::cout << '\n';
}
}  // namespace

int main(int argc, char* argv[]) {
    if (argc != 8) return 2;
    const double started = cpu_seconds();
    const std::string mode = argv[1];
    const std::string objective = argv[2];
    if (objective != "pair" && objective != "contrast") return 2;
    const int depth = std::stoi(argv[3]);
    const int per_start = std::stoi(argv[4]);
    const double budget = std::stod(argv[5]);
    const auto proposal_cap = std::stoull(argv[6]);
    Random rng{std::mt19937_64(std::stoull(argv[7]))};
    Observations observations;
    int n = 0, used = 0;
    if (!(std::cin >> n)) return 2;
    for (int i = 0; i < n; ++i) {
        int glyph, clock;
        if (!(std::cin >> glyph >> clock) || glyph < 0 || glyph >= cards || clock < 0) return 2;
        if (clock >= depth) continue;
        observations[glyph].push_back(clock % cards);
        ++used;
    }
    Score state{observations, objective == "contrast"};
    if (mode == "score" || mode == "audit") {
        Ring positions{};
        for (int& p : positions) if (!(std::cin >> p)) return 2;
        Ring sorted = positions;
        std::sort(sorted.begin(), sorted.end());
        if (sorted != identity()) return 2;
        state.reset(positions);
        if (mode == "audit") {
            Score full{observations, state.contrast};
            for (int i = 0; i < 2048; ++i) {
                const int a = rng.pick(cards), b = (a + 1 + rng.pick(cards - 1)) % cards;
                state.swap(a, b);
                full.reset(state.position);
                if (state.value != full.value || state.counts != full.counts) return 3;
                if ((i & 1) == 0) state.swap(a, b);
            }
            state.reset(positions);
        }
        emit(state, 0, 0, cpu_seconds() - started);
        return 0;
    }
    if (mode != "fit" || per_start < block || per_start % block || used == 0) return 2;
    const double scale = std::sqrt(double(used) / cards) * (state.contrast ? 2.4 : 1.0);
    const double upper = 8.0 * scale;
    const double lower = 0.16 * scale;
    std::vector<std::vector<double>> acceptance;
    const int blocks = per_start / block;
    for (int i = 0; i < blocks; ++i) {
        const double temperature = upper * std::pow(lower / upper, double(i) / (blocks - 1));
        std::vector<double> odds(384);
        for (int loss = 0; loss < int(odds.size()); ++loss) odds[loss] = std::exp(-loss / temperature);
        acceptance.push_back(odds);
    }
    Ring best_positions = identity();
    state.reset(best_positions);
    int best = state.value;
    std::uint64_t done = 0;
    int starts = 0;
    while (done + block <= proposal_cap && cpu_seconds() - started < budget) {
        Ring trial = identity();
        if (starts % 4 < 3 || starts == 0) {
            for (int i = cards - 1; i > 0; --i) std::swap(trial[i], trial[rng.pick(i + 1)]);
        } else {
            trial = best_positions;
            for (int i = 0; i < 8; ++i) std::swap(trial[rng.pick(cards)], trial[rng.pick(cards)]);
        }
        state.reset(trial);
        ++starts;
        for (const auto& odds : acceptance) {
            for (int i = 0; i < block; ++i) {
                const int a = rng.pick(cards), b = (a + 1 + rng.pick(cards - 1)) % cards;
                const int previous = state.value;
                state.swap(a, b);
                const int loss = previous - state.value;
                if (loss > 0 && (loss >= int(odds.size()) || rng.unit() >= odds[loss])) {
                    state.swap(a, b);
                } else if (state.value > best) {
                    best = state.value;
                    best_positions = state.position;
                }
            }
            done += block;
            if (done + block > proposal_cap || cpu_seconds() - started >= budget) break;
        }
    }
    state.reset(best_positions);
    if (state.value != best) return 3;
    emit(state, done, starts, cpu_seconds() - started);
}
