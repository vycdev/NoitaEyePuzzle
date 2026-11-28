// Exact window-arrow scores for Separator16 practice sheets.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <pthread/qos.h>
#include <random>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace {
constexpr int Cards = 83;
constexpr int Width = 16;
using Permutation = std::array<int, Cards>;
using Schedule = std::vector<int>;
using Clock = clockid_t;

double seconds(Clock id) {
    timespec now{};
    if (clock_gettime(id, &now) != 0) throw std::runtime_error("clock error");
    return now.tv_sec + now.tv_nsec * 1e-9;
}

Permutation identity() {
    Permutation values{};
    std::iota(values.begin(), values.end(), 0);
    return values;
}

struct Candidate {
    Permutation positions{}, move{};
    Schedule spaces;
};

struct Window {
    int left, left_start, right, right_start;
    std::vector<std::pair<int, int>> arrows;
};

struct Packet {
    int nodes = 0;
    std::vector<std::vector<int>> rows;
    std::vector<Window> windows;
    std::vector<int> ends, mutable_nodes;
    int opportunities = 0;

    void read() {
        int bodies = 0, count = 0;
        std::cin >> bodies >> nodes >> count;
        if (bodies != 9 || nodes < 1 || nodes > 1027 || count < 0 || count > 4096)
            throw std::runtime_error("packet dimensions");
        rows.resize(bodies);
        ends.resize(bodies);
        for (auto& body : rows) {
            int len = 0;
            std::cin >> len;
            if (len < 1 || len > 136) throw std::runtime_error("body size");
            body.resize(len);
            for (auto& cell : body) {
                std::cin >> cell;
                if (cell < 0 || cell >= nodes) throw std::runtime_error("cell index");
            }
        }
        for (int k = 0; k < count; ++k) {
            Window window{};
            int edges = 0;
            std::cin >> window.left >> window.left_start >> window.right >> window.right_start >> edges;
            if (edges < 1 || edges > Cards) throw std::runtime_error("arrow count");
            for (auto [body, start] : {std::pair{window.left, window.left_start},
                                       std::pair{window.right, window.right_start}}) {
                if (body < 0 || body >= bodies || start < 0 || start >= int(rows[body].size()))
                    throw std::runtime_error("window entrance");
                ends[body] = std::max(ends[body], start);
            }
            for (int e = 0; e < edges; ++e) {
                int a = 0, b = 0;
                std::cin >> a >> b;
                if (std::min(a, b) < 0 || std::max(a, b) >= Cards)
                    throw std::runtime_error("glyph range");
                window.arrows.emplace_back(a, b);
            }
            opportunities += edges;
            windows.push_back(std::move(window));
        }
        std::vector<bool> relevant(nodes);
        for (int body = 0; body < bodies; ++body)
            for (int t = 0; t < ends[body]; ++t) relevant[rows[body][t]] = true;
        for (int node = 0; node < nodes; ++node)
            if (relevant[node]) mutable_nodes.push_back(node);
        if (!std::cin) throw std::runtime_error("incomplete packet");
    }
};

bool valid(const Candidate& fit) {
    const auto indices = identity();
    auto positions = fit.positions, move = fit.move;
    std::sort(positions.begin(), positions.end());
    std::sort(move.begin(), move.end());
    int support = 0;
    for (int i = 0; i < Cards; ++i) support += fit.move[i] != i;
    return positions == indices && move == indices && support == Width &&
           std::all_of(fit.spaces.begin(), fit.spaces.end(), [](int x) { return x == 0 || x == 1; });
}

using Charts = std::vector<std::array<Permutation, 2>>;

void trace(const Packet& packet, const Candidate& fit, Charts& charts) {
    std::array<int, Width> sources{}, destinations{};
    int used = 0;
    for (int p = 0; p < Cards; ++p) {
        if (fit.move[p] != p) {
            destinations[used] = p;
            sources[used++] = fit.move[p];
        }
    }
    // Stationary reset labels. On a space only the shifted 16-card support moves.
    for (int body = 0; body < int(packet.rows.size()); ++body) {
        auto from_initial = identity(), labels = from_initial;
        for (int t = 0; t <= packet.ends[body]; ++t) {
            for (std::size_t w = 0; w < packet.windows.size(); ++w) {
                const auto& window = packet.windows[w];
                if (body == window.left && t == window.left_start) charts[w][0] = from_initial;
                if (body == window.right && t == window.right_start) charts[w][1] = from_initial;
            }
            if (t == packet.ends[body] || !fit.spaces[packet.rows[body][t]]) continue;
            std::array<int, Width> pulled{};
            for (int k = 0; k < Width; ++k) pulled[k] = labels[(sources[k] + t + 1) % Cards];
            for (int k = 0; k < Width; ++k) {
                int slot = (destinations[k] + t + 1) % Cards;
                labels[slot] = pulled[k];
                from_initial[pulled[k]] = slot;
            }
        }
    }
}

int score(const Packet& packet, const Candidate& fit, const Charts& charts) {
    int matches = 0;
    for (std::size_t w = 0; w < packet.windows.size(); ++w) {
        const auto& window = packet.windows[w];
        int delta = (window.right_start - window.left_start) % Cards;
        for (auto [a, b] : window.arrows) {
            int offset = charts[w][1][fit.positions[b]] - charts[w][0][fit.positions[a]];
            matches += offset == delta || offset == delta + Cards || offset == delta - Cards;
        }
    }
    return matches;
}

void print(const Packet& packet, const Candidate& fit, int matches, double cpu, long proposals) {
    if (!valid(fit)) throw std::runtime_error("illegal returned window model");
    std::cout.precision(10);
    std::cout << matches << ' ' << packet.opportunities << ' ' << cpu << ' ' << proposals << '\n';
    auto row = [](const auto& sequence) {
        for (int x : sequence) std::cout << x << ' ';
        std::cout << '\n';
    };
    row(fit.positions);
    row(fit.move);
    row(fit.spaces);
}

struct Search {
    const Packet& packet;
    std::mt19937_64 random;
    Charts current_charts, changed_charts;

    Search(const Packet& packet, std::uint64_t seed)
        : packet(packet), random(seed), current_charts(packet.windows.size()),
          changed_charts(packet.windows.size()) {}

    int choose(int count) { return std::uniform_int_distribution<int>(0, count - 1)(random); }
    double unit() { return std::generate_canonical<double, 48>(random); }

    Candidate start() {
        Candidate state{identity(), identity(), Schedule(packet.nodes)};
        std::shuffle(state.positions.begin(), state.positions.end(), random);
        auto support = identity();
        std::shuffle(support.begin(), support.end(), random);
        std::array<int, Width> images{};
        std::copy_n(support.begin(), Width, images.begin());
        do {
            std::shuffle(images.begin(), images.end(), random);
        } while ([&] {
            for (int i = 0; i < Width; ++i)
                if (images[i] == support[i]) return true;
            return false;
        }());
        for (int i = 0; i < Width; ++i) state.move[support[i]] = images[i];
        for (int node : packet.mutable_nodes) state.spaces[node] = choose(5) == 0;
        return state;
    }

    bool propose(Candidate& state) {
        int kind = choose(100);
        if (kind < 56) {
            std::swap(state.positions[choose(Cards)], state.positions[choose(Cards)]);
            return false;
        }
        if (kind < 87 && !packet.mutable_nodes.empty()) {
            int index = packet.mutable_nodes[choose(int(packet.mutable_nodes.size()))];
            if (kind < 79) state.spaces[index] ^= 1;
            else {
                int other = packet.mutable_nodes[choose(int(packet.mutable_nodes.size()))];
                std::swap(state.spaces[index], state.spaces[other]);
            }
            return true;
        }
        std::array<int, Width> support{};
        std::array<int, Cards - Width> rest{};
        int moved = 0, fixed = 0;
        for (int p = 0; p < Cards; ++p) {
            if (state.move[p] == p) rest[fixed++] = p;
            else support[moved++] = p;
        }
        const int a = support[choose(Width)];
        if (kind < 94) {
            const int b = support[choose(Width)];
            if (state.move[a] == b || state.move[b] == a) return false;
            std::swap(state.move[a], state.move[b]);
        } else {
            const int b = rest[choose(Cards - Width)];
            const auto swap_name = [a, b](int x) { return x == a ? b : (x == b ? a : x); };
            const auto old = state.move;
            for (int p = 0; p < Cards; ++p) state.move[swap_name(p)] = swap_name(old[p]);
        }
        return true;
    }

    void run(const Candidate* supplied, double budget, double deadline, double started) {
        Candidate current = supplied ? *supplied : start(), best = current;
        trace(packet, current, current_charts);
        int value = score(packet, current, current_charts), best_value = value;
        long proposals = 0;
        constexpr int Epoch = 102400;
        while (true) {
            if (proposals % 256 == 0 &&
                (seconds(CLOCK_PROCESS_CPUTIME_ID) - started >= budget ||
                 seconds(CLOCK_UPTIME_RAW) >= deadline ||
                 (supplied && best_value == packet.opportunities)))
                break;
            int phase = int(proposals % Epoch);
            if (proposals && phase == 0) {
                current = (proposals / Epoch % 4 == 0) ? start() : best;
                trace(packet, current, current_charts);
                value = score(packet, current, current_charts);
                if (value > best_value) {
                    best = current;
                    best_value = value;
                }
            }
            Candidate trial = current;
            bool recompute = propose(trial);
            if (recompute) trace(packet, trial, changed_charts);
            int result = score(packet, trial, recompute ? changed_charts : current_charts);
            const double temperature = 0.22 + 1.68 * (Epoch - phase) / Epoch;
            if (result >= value || unit() < std::exp((result - value) / temperature)) {
                current = std::move(trial);
                if (recompute) current_charts.swap(changed_charts);
                value = result;
                if (value > best_value) {
                    best = current;
                    best_value = value;
                }
            }
            ++proposals;
        }
        print(packet, best, best_value, seconds(CLOCK_PROCESS_CPUTIME_ID) - started, proposals);
    }
};
}  // namespace

int main() {
    pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    try {
        const double started = seconds(CLOCK_PROCESS_CPUTIME_ID);
        int mode = 0;
        std::uint64_t seed = 0;
        double budget = 0, deadline = 0;
        std::cin >> mode >> seed >> budget >> deadline;
        if (mode < 0 || mode > 2) throw std::runtime_error("unknown mode");
        Packet packet;
        packet.read();
        Candidate input;
        if (mode != 0) {
            for (int& p : input.positions) std::cin >> p;
            for (int& p : input.move) std::cin >> p;
            input.spaces.resize(packet.nodes);
            for (int& p : input.spaces) std::cin >> p;
            if (!std::cin || !valid(input)) throw std::runtime_error("supplied window model");
        }
        Search search(packet, seed);
        if (mode == 2) {
            trace(packet, input, search.current_charts);
            print(packet, input, score(packet, input, search.current_charts),
                  seconds(CLOCK_PROCESS_CPUTIME_ID) - started, 0);
        } else {
            search.run(mode == 1 ? &input : nullptr, budget, deadline, started);
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
