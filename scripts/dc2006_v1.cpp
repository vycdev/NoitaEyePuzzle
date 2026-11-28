// Glyph-coincidence annealer for synthetic Noita Separator16 puzzle sheets.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <ctime>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <pthread/qos.h>
#include <random>
#include <set>
#include <stdexcept>
#include <string_view>
#include <vector>

namespace {
constexpr int N = 83, Bodies = 9, Cells = 1027;
using Deck = std::array<int, N>;
using Mass = int64_t;

double seconds(clockid_t clock) {
    timespec stamp{};
    if (clock_gettime(clock, &stamp) != 0) throw std::runtime_error("clock failed");
    return stamp.tv_sec + stamp.tv_nsec * 1e-9;
}

int wrap(int position) {
    if (position < 0) return position + N;
    if (position >= N) return position - N;
    return position;
}

Deck identity() {
    Deck deck{};
    std::iota(deck.begin(), deck.end(), 0);
    return deck;
}

struct Contribution {
    int bin, weight;
};

struct Packet {
    // Each assignment overlays a sparse phase histogram for one glyph.
    std::array<std::array<std::vector<Contribution>, N>, N> terms;
    Mass self_pairs = 0;
    int cap = 0;

    explicit Packet(bool capped) {
        std::array<std::array<int, N>, N> by_age{};
        std::set<std::vector<int>> prefixes;
        int cells = 0, mass = 0;
        for (int i = 0; i < Bodies; ++i) {
            int length = 0;
            std::cin >> length;
            if (length <= 0 || length > Cells) throw std::runtime_error("bad body length");
            cells += length;
            std::vector<int> prefix;
            for (int t = 0; t < length; ++t) {
                int glyph = -1;
                std::cin >> glyph;
                if (glyph < 0 || glyph >= N) throw std::runtime_error("bad glyph");
                prefix.push_back(glyph);
                if (!prefixes.insert(prefix).second) continue;
                const int weight = std::lround(6 + 58 * std::exp(-t / 28.0));
                by_age[glyph][t % N] += weight;
                mass += weight;
                self_pairs += Mass(weight) * (weight - 1) / 2;
            }
        }
        cap = capped ? mass / 27 : mass;
        if (!std::cin || cells != Cells) throw std::runtime_error("bad packet");
        for (int glyph = 0; glyph < N; ++glyph) {
            for (int site = 0; site < N; ++site) {
                for (int age = 0; age < N; ++age) {
                    int weight = by_age[glyph][age];
                    if (weight) terms[glyph][site].push_back({wrap(site - age), weight});
                }
            }
        }
    }

    Mass phase_pairs(int mass) const {
        const Mass limited = std::min(mass, cap);
        return limited * (limited - 1) / 2;
    }
};

struct Move {
    // Destination at i receives the glyph formerly at source[i].
    std::array<int, 12> site{}, source{};
    int size = 0;
};

struct State {
    const Packet& packet;
    Deck deck, hist{};
    Mass score;

    State(const Packet& data, const Deck& start) : packet(data), deck(start), score(-data.self_pairs) {
        for (int site = 0; site < N; ++site) add(deck[site], site);
    }

    void add(int glyph, int site) {
        for (auto [bin, weight] : packet.terms[glyph][site]) {
            const int before = hist[bin];
            hist[bin] += weight;
            score += packet.phase_pairs(hist[bin]) - packet.phase_pairs(before);
        }
    }

    void remove(int glyph, int site) {
        for (auto [bin, weight] : packet.terms[glyph][site]) {
            const int before = hist[bin];
            hist[bin] -= weight;
            score += packet.phase_pairs(hist[bin]) - packet.phase_pairs(before);
        }
    }

    void propose(const Move& move, std::array<int, 12>& old) {
        for (int i = 0; i < move.size; ++i) {
            old[i] = deck[move.site[i]];
            remove(old[i], move.site[i]);
        }
        for (int i = 0; i < move.size; ++i) {
            int glyph = old[move.source[i]];
            deck[move.site[i]] = glyph;
            add(glyph, move.site[i]);
        }
    }

    void revert(const Move& move, const std::array<int, 12>& old) {
        for (int i = 0; i < move.size; ++i) remove(deck[move.site[i]], move.site[i]);
        for (int i = 0; i < move.size; ++i) {
            deck[move.site[i]] = old[i];
            add(old[i], move.site[i]);
        }
    }
};

struct Search {
    const Packet& packet;
    std::mt19937_64 engine;
    uint64_t proposals = 0, accepted = 0, blocks = 0;
    int restarts = 0;
    Mass best_score = -1000000000;
    Deck best{};

    Search(const Packet& data, uint64_t seed) : packet(data), engine(seed) {}

    int sample(int max) {
        return std::uniform_int_distribution<int>(0, max - 1)(engine);
    }

    Move move(bool only_swap = false) {
        Move result;
        int left = sample(N), right = sample(N - 1);
        if (right >= left) ++right;
        int kind = only_swap ? 0 : sample(32);
        if (kind < 28) {
            result.size = 2;
            result.site = {left, right};
            result.source = {1, 0};
        } else if (kind < 30) {
            int third = sample(N);
            while (third == left || third == right) third = sample(N);
            result.size = 3;
            result.site = {left, right, third};
            result.source = {1, 2, 0};
        } else {
            int width = 2 + sample(5);
            right = wrap(left + width + sample(N - 2 * width + 1));
            result.size = 2 * width;
            for (int i = 0; i < width; ++i) {
                result.site[i] = wrap(left + i);
                result.site[i + width] = wrap(right + i);
                result.source[i] = i + width;
                result.source[i + width] = i;
            }
        }
        return result;
    }

    void save(const State& state) {
        if (state.score > best_score) {
            best_score = state.score;
            best = state.deck;
        }
    }

    void emit(const char* label, double cpu) const {
        std::cout << label << ' ' << cpu << ' ' << best_score;
        // Canonical representative with glyph 0 at slot 0.
        const auto anchor = std::find(best.begin(), best.end(), 0) - best.begin();
        for (int i = 0; i < N; ++i) std::cout << ' ' << best[(i + anchor) % N];
        std::cout << '\n' << std::flush;
    }

    double temperature_scale(State& state) {
        std::array<Mass, 129> differences{};
        for (Mass& difference : differences) {
            auto trial = move(true);
            std::array<int, 12> previous{};
            Mass before = state.score;
            state.propose(trial, previous);
            difference = std::abs(state.score - before);
            state.revert(trial, previous);
        }
        auto median = differences.begin() + differences.size() / 2;
        std::nth_element(differences.begin(), median, differences.end());
        return std::max<Mass>(1, *median);
    }

    void run(double budget, double deadline, const Deck* oracle_start) {
        const double start = seconds(CLOCK_PROCESS_CPUTIME_ID);
        const int epochs = oracle_start ? 8 : 36;
        double elapsed = 0, next_emit = 5;
        for (int epoch = 0; epoch < epochs && elapsed < budget; ++epoch) {
            if (seconds(CLOCK_UPTIME_RAW) >= deadline) break;
            Deck deck = identity();
            if (oracle_start && epoch == 0) {
                deck = *oracle_start;
            } else if (oracle_start || epoch % 3 == 2) {
                deck = best;
                for (int i = 0; i < 8 + 4 * (epoch % 5); ++i) {
                    auto trial = move();
                    Deck old = deck;
                    for (int j = 0; j < trial.size; ++j)
                        deck[trial.site[j]] = old[trial.site[trial.source[j]]];
                }
            } else {
                std::shuffle(deck.begin(), deck.end(), engine);
            }
            ++restarts;
            State current(packet, deck);
            save(current);
            if (epoch == 0) emit("curve", 0);
            const double scale = temperature_scale(current);
            const double cutoff = budget * (epoch + 1) / epochs;
            const double length = budget / epochs;
            do {
                const double phase = std::clamp(1 - (cutoff - elapsed) / length, 0.0, 1.0);
                const double temperature = scale * (oracle_start ? 0.5 : 2.5) * std::pow(0.003, phase);
                for (int i = 0; i < 1024; ++i) {
                    auto trial = move();
                    std::array<int, 12> previous{};
                    const Mass before = current.score;
                    current.propose(trial, previous);
                    const Mass delta = current.score - before;
                    ++proposals;
                    blocks += trial.size > 2;
                    if (delta >= 0 || std::generate_canonical<double, 53>(engine) <
                                          std::exp(delta / temperature)) {
                        ++accepted;
                        save(current);
                    } else {
                        current.revert(trial, previous);
                    }
                }
                elapsed = seconds(CLOCK_PROCESS_CPUTIME_ID) - start;
                if (elapsed >= next_emit) {
                    emit("curve", elapsed);
                    next_emit = 5 * (std::floor(elapsed / 5) + 1);
                }
                if (seconds(CLOCK_UPTIME_RAW) >= deadline) break;
            } while (elapsed < cutoff);
        }
        if (!restarts) throw std::runtime_error("no restart before deadline");
        emit("best", elapsed);
        std::cout << "work " << proposals << ' ' << accepted << ' ' << blocks << ' ' << restarts << '\n';
    }
};
}  // namespace

int main(int argc, char** argv) {
    try {
        pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
        std::cout << std::setprecision(11);
        int mode = 0;
        uint64_t seed = 0;
        double budget = 0, deadline = 0;
        std::cin >> mode >> seed >> budget >> deadline;
        if (argc > 2 || (argc == 2 && std::string_view(argv[1]) != "--uncapped"))
            throw std::runtime_error("expected optional --uncapped");
        const Packet packet(argc == 1);
        Deck deck{};
        if (mode != 0) {
            for (int& glyph : deck) std::cin >> glyph;
            Deck sorted = deck;
            std::sort(sorted.begin(), sorted.end());
            if (!std::cin || sorted != identity()) throw std::runtime_error("bad oracle permutation");
        }
        if (mode == -1) {
            std::cout << "score " << State(packet, deck).score << '\n';
        } else if (mode == 0 || mode == 1) {
            if (budget <= 0) throw std::runtime_error("bad CPU budget");
            Search(packet, seed).run(budget, deadline, mode == 1 ? &deck : nullptr);
        } else {
            throw std::runtime_error("bad mode");
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
