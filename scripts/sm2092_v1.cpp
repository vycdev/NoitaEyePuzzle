// Synthetic two-mover puzzle. The wire contains no planted names or answer key.
#include <ctime>
#include <iomanip>
#include <iostream>
#include <set>
#include <stdexcept>
#include <string>
#include <tuple>

#include "sm2092_seed.hpp"

namespace sm2092 {
constexpr int MinSize = 4, MaxSize = 12;
constexpr int NoScore = std::numeric_limits<int>::max() / 4;

double clock_seconds(clockid_t id) {
    timespec value{};
    if (clock_gettime(id, &value)) throw std::runtime_error("clock unavailable");
    return double(value.tv_sec) + double(value.tv_nsec) / 1e9;
}

struct Timer {
    double start = clock_seconds(CLOCK_PROCESS_CPUTIME_ID);
    double budget = 0, deadline = 0;
    double cpu() const { return clock_seconds(CLOCK_PROCESS_CPUTIME_ID) - start; }
    bool expired() const { return cpu() >= budget || clock_seconds(CLOCK_UPTIME_RAW) >= deadline; }
};

struct Candidate {
    Row push;
    int score, depth;
};

bool better(const Candidate& a, const Candidate& b) {
    return std::tuple{a.score, -a.depth, a.push} < std::tuple{b.score, -b.depth, b.push};
}

using Pools = std::array<std::vector<Candidate>, MaxSize + 1>;

void print_row(const Row& row, int n) {
    for (int i = 0; i < n; ++i) std::cout << ' ' << row[i];
    std::cout << '\n';
}

bool permutation(const Row& row, int n) {
    Mask seen = 0;
    for (int i = 0; i < n; ++i) {
        if (row[i] < 0 || row[i] >= n || (seen & bit(row[i]))) return false;
        seen |= bit(row[i]);
    }
    return true;
}

Row random_move(const Input& in, int size, std::mt19937_64& rng) {
    std::vector<int> nodes(in.n);
    std::iota(nodes.begin(), nodes.end(), 0);
    for (;;) {
        std::shuffle(nodes.begin(), nodes.end(), rng);
        std::vector<int> dest(nodes.begin(), nodes.begin() + size);
        do {
            std::shuffle(dest.begin(), dest.end(), rng);
        } while ([&] {
            for (int i = 0; i < size; ++i) if (nodes[i] == dest[i]) return true;
            return false;
        }());
        auto result = identity();
        for (int i = 0; i < size; ++i) result[nodes[i]] = dest[i];
        const int landing = result[in.wrap(in.extra - 1)];
        if (!in.anchor(landing)) return result;
    }
}

Pools seeds(const Input& in, const Row& deck, char arm, int supplied_size, const Timer& timer) {
    constexpr int PoolSize = 8;
    const int max_size = std::min(in.n, MaxSize);
    Pools pools;
    std::array<std::set<Row>, MaxSize + 1> seen;
    auto offer = [&](const Row& push, int size, int depth) {
        if (!seen[size].insert(push).second) return;
        const int score = in.value(deck, push);
        if (score == NoScore) return;
        auto& pool = pools[size];
        pool.push_back({push, score, depth});
        std::sort(pool.begin(), pool.end(), better);
        if (int(pool.size()) > PoolSize) pool.pop_back();
    };
    if (arm == 'R' || arm == 'T') {
        const int lo = arm == 'T' ? supplied_size : MinSize;
        const int hi = arm == 'T' ? supplied_size : max_size;
        for (int i = 0; i < (arm == 'T' ? 72 : PoolSize); ++i) {
            for (int size = lo; size <= hi; ++size) {
                std::mt19937_64 rng(in.seed + 65537U * size + 1000003U * i);
                const auto push = random_move(in, size, rng);
                // Retain the same total number of random seeds in both arms.
                auto& pool = pools[size];
                if (seen[size].insert(push).second)
                    pool.push_back({push, in.value(deck, push), 0});
            }
        }
        return pools;
    }

    const auto ev = localize(in, deck);
    std::cout << "residual " << ev.shadow_score << ' ' << ev.residual_cells << ' '
              << ev.early_residuals << ' ' << ev.windows_used << ' ' << count(ev.prefix) << ' '
              << ev.clean << '\n';
    const auto order = source_order(in, ev);
    std::mt19937_64 rng(in.seed ^ 0x2092);
    const int last = in.wrap(in.extra - 1);
    auto empty = initial(in, ev);
    if (!ev.clean) empty.used = ev.preferred;
    for (int size = MinSize; size <= max_size; ++size) {
        for (int i = 0; i < 12; ++i) {
            Row push;
            if (complete(in, ev, empty, size, order, i, rng, push) && !in.anchor(push[last]))
                offer(push, size, 0);
        }
        if (pools[size].empty()) offer(random_move(in, size, rng), size, 0);
    }
    if (!ev.clean) return pools;

    const double seed_deadline = std::min(timer.budget * 0.50, timer.cpu() + 180);
    const auto seed_expired = [&] { return timer.expired() || timer.cpu() >= seed_deadline; };
    const auto harvest = [&](const std::vector<State>& beam, int depth, bool terminal) {
        if (seed_expired()) return;
        std::array<std::vector<const State*>, MaxSize + 1> strata;
        for (const auto& state : beam) strata[count(state.moved)].push_back(&state);
        for (auto& states : strata) {
            const int picks = std::min(int(states.size()), terminal ? 12 : 3);
            std::partial_sort(states.begin(), states.begin() + picks, states.end(),
                              [](const State* a, const State* b) { return PrefixBeam::better(*a, *b); });
            for (int i = 0; i < picks; ++i) {
                const auto& state = *states[i];
                for (int size = std::max(MinSize, count(state.moved)); size <= max_size; ++size) {
                    Row push;
                    for (int variant = 0; variant < (terminal ? 3 : 1); ++variant)
                        if (complete(in, ev, state, size, order, variant, rng, push))
                            offer(push, size, depth);
                }
            }
        }
    };
    const auto zero = [&] {
        return std::any_of(pools.begin(), pools.end(),
                           [](const auto& pool) { return !pool.empty() && pool[0].score == 0; });
    };
    struct Config { int cap, order, lookahead; float sparsity, prior; };
    for (const auto& cfg : {Config{256, 0, 3, 3.2F, 0.6F}, Config{1024, 1, 3, 1.5F, 1.0F},
                            Config{4096, 0, 6, 2.25F, 0.35F}, Config{8192, 1, 0, 3.3F, 0.0F}}) {
        if (seed_expired() || zero()) break;
        PrefixBeam beam{in, ev, cfg.cap, max_size, cfg.lookahead, cfg.sparsity, cfg.prior,
                        [&] { return seed_expired() || zero(); }};
        const int depth = beam.run(cfg.order, harvest);
        std::cout << "beam " << cfg.cap << ' ' << cfg.order << ' ' << depth << '\n';
    }
    return pools;
}

Candidate descend(const Input& in, const Row& deck, Candidate current, int sweeps,
                  const Timer& timer, uint64_t& evaluations, int& accepted) {
    const int emitted = in.wrap(in.extra - 1);
    for (int iteration = 0; iteration < sweeps && current.score && !timer.expired(); ++iteration) {
        Candidate best = current;
        const auto& row = current.push;
        const auto reverse = inverse(row, in.n);
        for (int a = 0; a < in.n - 1 && !timer.expired(); ++a) {
            for (int b = a + 1; b < in.n; ++b) {
                const bool active_a = row[a] != a, active_b = row[b] != b;
                Row trial = row;
                if (active_a && active_b) {
                    if (row[a] == b || row[b] == a) continue;
                    std::swap(trial[a], trial[b]);
                } else if (active_a || active_b) {
                    const int old = active_a ? a : b, fresh = active_a ? b : a;
                    trial[reverse[old]] = fresh;
                    trial[fresh] = row[old];
                    trial[old] = old;
                } else {
                    continue;
                }
                if (in.anchor(trial[emitted])) continue;
                const int score = in.value(deck, trial);
                ++evaluations;
                if (score < best.score) best = {trial, score, current.depth};
                if (score == 0) break;
            }
            if (best.score == 0) break;
        }
        if (best.score >= current.score) break;
        ++accepted;
        current = best;
    }
    return current;
}

void search(const Input& in, const Row& deck, char arm, int supplied_size, const Timer& timer) {
    auto pools = seeds(in, deck, arm, supplied_size, timer);
    std::vector<Candidate> tasks;
    int first_wave = 0;
    for (int size = MinSize; size <= MaxSize; ++size) {
        auto& rows = pools[size];
        if (rows.empty()) continue;
        ++first_wave;
        std::sort(rows.begin(), rows.end(), better);
        const auto& first = rows.front();
        std::cout << "seed " << size << ' ' << first.score << ' ' << first.depth << ' ' << rows.size();
        print_row(first.push, in.n);
    }

    // Alternate widths by scout rank so every available width gets an exact
    // local descent before deeper restarts. A verified zero can stop early.
    for (size_t rank = 0; rank < 72; ++rank) {
        std::vector<Candidate> wave;
        for (const auto& rows : pools)
            if (rank < rows.size()) wave.push_back(rows[rank]);
        std::sort(wave.begin(), wave.end(), better);
        tasks.insert(tasks.end(), wave.begin(), wave.end());
    }
    if (tasks.empty()) throw std::runtime_error("no seed moves");
    Candidate best = tasks.front();
    int started = 0, accepted = 0;
    uint64_t evaluations = 0;
    for (const auto& candidate : tasks) {
        if (timer.expired() || (best.score == 0 && started >= first_wave)) break;
        ++started;
        Candidate result = descend(in, deck, candidate, 18, timer, evaluations, accepted);
        if (better(result, best)) best = result;
    }
    std::cout << "final " << best.score << ' ' << best.depth << ' ' << started << ' '
              << accepted << ' ' << evaluations << ' ' << timer.expired();
    print_row(best.push, in.n);
}

void audit(const Input& in, const Row& deck) {
    const auto ev = localize(in, deck);
    std::cout << "residual " << ev.shadow_score << ' ' << ev.residual_cells << ' '
              << ev.early_residuals << ' ' << ev.windows_used << ' ' << count(ev.prefix) << ' '
              << ev.clean << '\n';
    std::cout << "bank";
    for (int p = 0; p < in.n; ++p)
        if (ev.preferred & bit(p)) std::cout << ' ' << p;
    std::cout << '\n';
    Row push = identity();
    while (std::cin >> push[0]) {
        for (int i = 1; i < in.n; ++i) std::cin >> push[i];
        if (!std::cin || !permutation(push, in.n)) throw std::runtime_error("audit move");
        std::cout << "audit " << in.value(deck, push);
        for (size_t b = 0; b + 1 < in.bounds.size(); ++b) {
            const auto& w = ev.windows[b];
            Mask space = 0, extra = 1;
            for (int d = 0; d < std::min(w.length, Horizon); ++d) {
                const int site = position(in, w.start[in.glyphs[w.begin + d]], d, space, extra, push);
                if (site == in.space) space |= bit(d + 1);
                if (site == in.extra) extra |= bit(d + 1);
                std::cout << ' ' << site;
            }
            std::cout << " -1";
        }
        std::cout << '\n';
    }
}
} // namespace sm2092

int main() {
    using namespace sm2092;
    try {
        Timer timer;
        char arm;
        int size, bodies;
        Input in{};
        if (!(std::cin >> arm >> timer.budget >> timer.deadline >> in.seed >> size
                       >> in.n >> in.readers >> in.word >> bodies >> in.space >> in.extra) ||
            in.n < 4 || in.n > Cards || bodies < 1 || bodies > Bodies ||
            (arm != 'S' && arm != 'R' && arm != 'T' && arm != 'A') ||
            (arm == 'T' && (size < MinSize || size > std::min(in.n, MaxSize))) ||
            in.space < 0 || in.space >= in.n || in.extra < 0 || in.extra >= in.n || in.space == in.extra ||
            in.readers < 2 || in.readers > in.n / 2 || in.word < 1 || in.word >= 254)
            throw std::runtime_error("bad packet header");
        Row deck = identity(), pull = identity();
        for (int i = 0; i < in.n; ++i) std::cin >> deck[i];
        for (int i = 0; i < in.n; ++i) std::cin >> pull[i];
        if (!permutation(deck, in.n) || !permutation(pull, in.n))
            throw std::runtime_error("bad deck or space move");
        in.space_push = inverse(pull, in.n);
        in.bounds.push_back(0);
        for (int b = 0; b < bodies; ++b) {
            int length, glyph;
            if (!(std::cin >> length) || length < 1 || length > 1027) throw std::runtime_error("body length");
            for (int t = 0; t < length; ++t) {
                if (!(std::cin >> glyph) || glyph < 0 || glyph >= in.n) throw std::runtime_error("glyph");
                in.glyphs.push_back(glyph);
            }
            in.bounds.push_back(int(in.glyphs.size()));
        }
        if (arm == 'A') audit(in, deck);
        else search(in, deck, arm, size, timer);
        std::cout << "cpu " << std::setprecision(9) << timer.cpu() << '\n';
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
