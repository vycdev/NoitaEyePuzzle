#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <functional>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <string>
#include <pthread.h>
#include <time.h>
#include <vector>

namespace {
constexpr int N = 83, Letters = 27, Space = 26, MinWidth = 2, MaxWidth = 35, Unknown = 27;
constexpr int Alphabet = 28, Context = Alphabet * Alphabet * Alphabet;
constexpr int Begin = Context - 1, Cells = 1027, Lines = 9;
constexpr int NoScore = -10000000;
const double UnknownScore = -std::log2(Letters);

using Deck = std::array<int, N>;
using Bank = std::array<int, Letters>;
using Mask = std::array<bool, N>;
using Text = std::array<int, Cells>;

int mod(int x) { return x < 0 ? x + N : (x >= N ? x - N : x); }

Deck identity() {
    Deck deck;
    std::iota(deck.begin(), deck.end(), 0);
    return deck;
}

bool permutation(Deck x) {
    std::sort(x.begin(), x.end());
    return x == identity();
}

double seconds(clockid_t clock) {
    timespec now{};
    if (clock_gettime(clock, &now)) throw std::runtime_error("clock");
    return now.tv_sec + now.tv_nsec / 1e9;
}

struct Key {
    Deck reset{}, push{};
    Bank readers{};
    int advance = 1;
};

struct Packet {
    Text glyphs{};
    std::array<int, Lines + 1> bounds{};
    std::array<std::vector<float>, 2> logp;
    std::array<Bank, 2> frequency{};
    Text crib{};
    Deck fixed{}, group{};
    std::vector<Deck> layouts;
    std::vector<std::vector<int>> movable;
    int crib_length = 0;

    void read_crib() {
        crib.fill(Unknown);
        std::cin >> crib_length;
        if (crib_length < 1 || crib_length > Cells) throw std::runtime_error("crib length");
        for (int line = 0; line < Lines; ++line) {
            if (crib_length > bounds[line + 1] - bounds[line]) throw std::runtime_error("crib body");
            for (int j = 0; j < crib_length; ++j) {
                int& name = crib[bounds[line] + j];
                std::cin >> name;
                if (name < 0 || name >= Letters) throw std::runtime_error("crib token");
            }
        }
        Mask used{};
        for (int& g : fixed) {
            std::cin >> g;
            if (g < -1 || g >= N || (g >= 0 && used[g])) throw std::runtime_error("fixed cards");
            if (g >= 0) used[g] = true;
        }
        int groups = 0, count = 0;
        std::cin >> groups >> count;
        if (groups < 1 || groups > Letters || count < 0 || count > 128)
            throw std::runtime_error("layout header");
        std::vector<std::vector<int>> members(groups);
        for (int g = 0; g < N; ++g) {
            std::cin >> group[g];
            if (group[g] < -1 || group[g] >= groups) throw std::runtime_error("fragment");
            if (group[g] >= 0) members[group[g]].push_back(g);
        }
        for (const auto& cards : members) {
            if (cards.empty() || std::any_of(cards.begin(), cards.end(), [&](int g) {
                return used[g];
            })) continue;
            movable.push_back(cards);
        }
        for (int i = 0; i < count; ++i) {
            Deck row;
            for (int& g : row) std::cin >> g;
            Mask present{};
            for (int slot = 0; slot < N; ++slot) {
                int g = row[slot];
                if (g < -1 || g >= N || (g >= 0 && present[g]) ||
                    (fixed[slot] >= 0 && fixed[slot] != g))
                    throw std::runtime_error("layout cards");
                if (g >= 0) present[g] = true;
            }
            layouts.push_back(row);
        }
        if (!std::cin) throw std::runtime_error("crib input");
    }

    void read_bodies(bool toy = false) {
        for (int line = 0; line < Lines; ++line) {
            int length = 0;
            std::cin >> length;
            int start = bounds[line];
            if (length <= 0 || length > Cells - start) throw std::runtime_error("body length");
            bounds[line + 1] = start + length;
            for (int i = start; i < start + length; ++i) {
                int g = -1;
                std::cin >> g;
                if (g < 0 || g >= N) throw std::runtime_error("glyph");
                glyphs[i] = g;
            }
        }
        if (!toy && bounds.back() != Cells) throw std::runtime_error("cell count");
    }

    void read_model(const char* path, int model) {
        static_assert(sizeof(float) == 4 && sizeof(int) == 4);
        std::ifstream stream(path, std::ios::binary);
        auto& table = logp[model];
        table.resize(Context * Letters);
        stream.read(reinterpret_cast<char*>(table.data()), table.size() * sizeof(float));
        stream.read(reinterpret_cast<char*>(frequency[model].data()), Letters * sizeof(int));
        if (!stream || stream.peek() != std::ifstream::traits_type::eof())
            throw std::runtime_error("model input");
    }
};

Deck inverse(const Deck& reset) {
    Deck result;
    for (int i = 0; i < N; ++i) result[reset[i]] = i;
    return result;
}

// Choose 26 vertices from the path left after removing a space and its neighbors.
bool choose_bank(int space, int forbidden, const Deck& weights, const Mask& required, Bank& bank) {
    if (forbidden == space) return false;
    constexpr int Path = N - 3;
    std::array<Bank, Path + 2> dp{};
    for (auto& row : dp) {
        row.fill(NoScore);
        row[0] = 0;
    }
    constexpr int ForcedBonus = Cells + 1;
    for (int i = 2; i <= Path + 1; ++i) {
        int site = mod(space + i);
        int value = weights[site] + (required[site] ? ForcedBonus : 0);
        for (int k = 1; k <= Space; ++k) {
            dp[i][k] = dp[i - 1][k];
            if (site != forbidden && dp[i - 2][k - 1] != NoScore)
                dp[i][k] = std::max(dp[i][k], dp[i - 2][k - 1] + value);
        }
    }
    int must = std::count(required.begin(), required.end(), true) - required[space];
    if (dp[Path + 1][Space] < must * ForcedBonus) return false;
    bank[Space] = space;
    for (int i = Path + 1, k = Space; k; --i) {
        if (dp[i][k] != dp[i - 1][k]) {
            bank[--k] = mod(space + i);
            --i;
        }
    }
    return true;
}

// A valid prelude binds each observed token to one distinct, nonadjacent site.
bool crib_prelude(const Packet& packet, const Deck& reset, Mask& required, Bank* known = nullptr) {
    const Deck at = inverse(reset);
    Bank sites;
    sites.fill(-1);
    sites[Space] = 0;
    required = {};
    required[0] = true;
    for (int line = 0; line < Lines; ++line) {
        const int start = packet.bounds[line];
        for (int t = 0; t < packet.crib_length; ++t) {
            const int token = packet.crib[start + t];
            const int site = mod(at[packet.glyphs[start + t]] - (t % N));
            if (sites[token] >= 0) {
                if (sites[token] != site) return false;
            } else {
                if (required[site] || required[mod(site - 1)] || required[mod(site + 1)]) return false;
                sites[token] = site;
                required[site] = true;
            }
            if (token == Space) break;
        }
    }
    if (known) *known = sites;
    return true;
}

bool valid_bank(const Key& key, const Mask& required = {}) {
    Mask sites{};
    for (int site : key.readers) {
        if (site < 0 || site >= N || sites[site] || sites[mod(site - 1)] || sites[mod(site + 1)])
            return false;
        sites[site] = true;
    }
    if (sites[key.push[mod(key.readers[Space] - 1)]]) return false;
    for (int p = 0; p < N; ++p)
        if (required[p] && !sites[p]) return false;
    return true;
}

int width(const Deck& push) {
    int moved = 0;
    for (int i = 0; i < N; ++i) moved += push[i] != i;
    return moved;
}

bool allowed(int moved) { return MinWidth <= moved && moved <= MaxWidth; }

bool valid(const Key& key) {
    if (key.advance < 1 || key.advance >= N || !permutation(key.reset) ||
        !permutation(key.push)) return false;
    return allowed(width(key.push)) && valid_bank(key);
}

struct Trace {
    Text sites{};
    Deck counts{};
    bool separated = true;
    Mask required{};
    Bank known{};
};

template<bool CheckSeparation = false>
Trace trace(const Packet& packet, const Key& key, int horizon, Mask seen = {}) {
    // The moving frame cancels ordinary advances. Only moved slots change at a space.
    std::array<int, N> source{}, target{};
    int k = 0;
    for (int p = 0; p < N; ++p) {
        if (key.push[p] != p) {
            source[k] = p;
            target[k++] = key.push[p];
        }
    }
    const Deck initial = inverse(key.reset);
    Trace result;
    if (!crib_prelude(packet, key.reset, result.required, &result.known))
        throw std::runtime_error("inconsistent prelude");
    for (int line = 0; line < Lines; ++line) {
        Deck deck = key.reset, at = initial;
        int start = packet.bounds[line], end = std::min(packet.bounds[line + 1], start + horizon);
        int t = 0;
        for (int i = start; i < end; ++i) {
            int site = mod(at[packet.glyphs[i]] - t);
            if constexpr (CheckSeparation) {
                if (seen[mod(site - 1)] || seen[mod(site + 1)]) {
                    result.separated = false;
                    return result;
                }
                seen[site] = true;
            }
            result.sites[i] = site;
            ++result.counts[site];
            t = mod(t + 1);
            // This trajectory is conditional on the disclosed space schedule inside
            // the crib. A wrong emitted space site is scored as a violation.
            const bool use_move = packet.crib[i] == Unknown ? site == key.readers[Space]
                                                           : packet.crib[i] == Space;
            if (use_move) {
                std::array<int, N> cards{};
                for (int j = 0; j < k; ++j) cards[j] = deck[mod(source[j] + t)];
                for (int j = 0; j < k; ++j) {
                    int to = mod(target[j] + t);
                    deck[to] = cards[j];
                    at[cards[j]] = to;
                }
            }
        }
    }
    return result;
}

struct Score {
    double letters = 0;
    int covered = 0;
    int crib_errors = 0;
    double objective() const { return letters + 7 * covered - 17.5 * crib_errors; }
};

Score score(const Packet& packet, const Key& key, const Trace& path, int horizon,
            int model, Text* text = nullptr) {
    Deck name;
    name.fill(Unknown);
    for (int a = 0; a < Letters; ++a) name[key.readers[a]] = a;
    const auto& logp = packet.logp[model];
    Score result;
    Bank crib_sites = path.known;
    Bank crib_owner;
    crib_owner.fill(-1);
    for (int a = 0; a < Letters; ++a)
        if (crib_sites[a] >= 0 && name[crib_sites[a]] < Letters)
            crib_owner[name[crib_sites[a]]] = a;
    for (int line = 0; line < Lines; ++line) {
        int start = packet.bounds[line], end = std::min(packet.bounds[line + 1], start + horizon);
        int context = Begin;
        for (int i = start; i < end; ++i) {
            int letter = name[path.sites[i]];
            const int token = packet.crib[i];
            if (token != Unknown) {
                const int site = path.sites[i];
                if (letter == Unknown || (letter == Space) != (token == Space) ||
                    (crib_sites[token] >= 0 && crib_sites[token] != site) ||
                    (crib_owner[letter] >= 0 && crib_owner[letter] != token)) {
                    ++result.crib_errors;
                } else {
                    crib_sites[token] = site;
                    crib_owner[letter] = token;
                }
            }
            if (text) (*text)[i] = letter;
            if (letter == Unknown) {
                result.letters += UnknownScore;
                context = Begin;
            } else {
                result.letters += logp[context * Letters + letter];
                ++result.covered;
                context = (context * Alphabet + letter) % Context;
            }
        }
    }
    return result;
}

struct Winner {
    Key key;
    Score score;
    bool present = false;

    void save(const Key& candidate, Score value) {
        key = candidate;
        score = value;
        present = true;
    }
};

class Search {
    const Packet& packet;
    std::mt19937_64 rng;
    std::vector<int> spaces;
    Winner ranked, covered, exact;
    std::array<Winner, MaxWidth + 1> by_size{};
    uint64_t proposals = 0, evaluations = 0, accepted = 0, epochs = 0, exact_evals = 0;
    int model = 0, best_crib = Cells;
    double cpu_start, budget, awake_deadline;
    double elapsed = 0, awake = 0;

    int pick(int n) { return static_cast<int>(rng() % static_cast<unsigned>(n)); }
    double uniform() { return static_cast<double>(rng() >> 11) * 0x1p-53; }

    void tick() {
        elapsed = seconds(CLOCK_PROCESS_CPUTIME_ID) - cpu_start;
        awake = seconds(CLOCK_UPTIME_RAW);
    }

    bool time_left(double until) const { return elapsed < until && awake < awake_deadline; }

    void move_row(Key& key, bool flexible) {
        Deck& row = key.push;
        std::array<int, N> active{};
        int count = 0;
        for (int p = 0; p < N; ++p)
            if (p != row[p]) active[count++] = p;
        const int i = active[pick(count)];
        const int arm = pick(flexible ? 13 : 10);
        if (arm < 4 || arm >= 10) {
            int outside;
            do { outside = pick(N); } while (row[outside] != outside);
            if (arm == 10) {
                // Insert a fixed slot into the edge i -> row[i].
                row[outside] = row[i];
                row[i] = outside;
            } else {
                const int predecessor = static_cast<int>(std::find(row.begin(), row.end(), i) - row.begin());
                row[predecessor] = arm == 11 ? row[i] : outside;
                if (arm != 11) row[outside] = row[i];
                row[i] = i;
            }
        } else {
            const int j = active[pick(count)];
            std::swap(row[i], row[j]);
            if (arm >= 9) std::swap(row[i], row[active[pick(count)]]);
        }
    }

    bool refit(Key& key, const Trace& path, bool keep_names) {
        const int space = key.readers[Space];
        Bank selected;
        if (!choose_bank(space, key.push[mod(space - 1)], path.counts, path.required, selected))
            return false;
        std::array<bool, Space> filled{};
        Mask free{};
        for (int i = 0; i < Space; ++i) free[selected[i]] = true;
        if (keep_names) {
            for (int a = 0; a < Space; ++a) {
                int p = key.readers[a];
                if (free[p]) {
                    filled[a] = true;
                    free[p] = false;
                }
            }
        }
        std::sort(selected.begin(), selected.begin() + Space, [&](int a, int b) {
            return path.counts[a] == path.counts[b] ? a < b : path.counts[a] > path.counts[b];
        });
        auto next = selected.begin();
        for (int a : packet.frequency[model]) {
            if (a == Space || filled[a]) continue;
            while (!free[*next]) ++next;
            key.readers[a] = *next++;
        }
        return true;
    }

    Deck random_reset() {
        Deck deck = packet.layouts[pick(static_cast<int>(packet.layouts.size()))];
        Mask used{};
        for (int g : deck)
            if (g >= 0) used[g] = true;
        std::vector<int> free;
        for (int g = 0; g < N; ++g)
            if (!used[g]) free.push_back(g);
        std::shuffle(free.begin(), free.end(), rng);
        auto item = free.begin();
        for (int& g : deck)
            if (g < 0) g = *item++;
        return deck;
    }

    bool move_reset(Key& key) {
        Deck& deck = key.reset;
        if (packet.movable.empty() || pick(4) != 0) {
            const int a = pick(N), b = pick(N);
            if (a == b || packet.fixed[a] >= 0 || packet.fixed[b] >= 0 ||
                packet.group[deck[a]] >= 0 || packet.group[deck[b]] >= 0) return false;
            std::swap(deck[a], deck[b]);
            return true;
        }
        const auto& cards = packet.movable[pick(static_cast<int>(packet.movable.size()))];
        const auto at = inverse(deck);
        const int delta = 1 + pick(N - 1);
        Mask old{}, next{};
        for (int g : cards) old[at[g]] = true;
        for (int g : cards) {
            const int destination = mod(at[g] + delta);
            if (packet.fixed[destination] >= 0 ||
                (!old[destination] && packet.group[deck[destination]] >= 0)) return false;
            next[destination] = true;
        }
        std::vector<int> displaced;
        for (int g : cards) {
            const int destination = mod(at[g] + delta);
            if (!old[destination]) displaced.push_back(deck[destination]);
            deck[destination] = g;
        }
        auto item = displaced.begin();
        for (int g : cards)
            if (!next[at[g]]) deck[at[g]] = *item++;
        return true;
    }

    Key fresh(int space, int size) {
        Key result;
        result.reset = random_reset();
        result.readers[Space] = space;
        do {
            result.push = identity();
            Deck support = identity(), images;
            std::shuffle(support.begin(), support.end(), rng);
            images = support;
            do {
                std::shuffle(images.begin(), images.begin() + size, rng);
                for (int i = 0; i < size; ++i) result.push[support[i]] = images[i];
            } while (result.push[mod(space - 1)] == space ||
                     std::inner_product(support.begin(), support.begin() + size, images.begin(),
                                        0, std::plus<>(), std::equal_to<>()));
            tick();
            if (!time_left(budget)) return result;
            if (!refit(result, trace(packet, result, Cells), false)) result.reset = random_reset();
            else return result;
        } while (true);
    }

    static bool better_coverage(Score value, const Winner& other) {
        return !other.present || value.covered > other.score.covered ||
               (value.covered == other.score.covered && value.letters > other.score.letters);
    }

    void exact_record(const Key& key, Score value, int language) {
        if (exact.present && value.letters <= exact.score.letters) return;
        exact.save(key, value);
        tick();
        if (elapsed <= budget && awake < awake_deadline) {
            std::cout << "exact " << elapsed << ' ' << language << ' ' << width(key.push) << '\n';
            print("witness", exact);
        }
    }

    void record(const Key& key, Score value, int size) {
        if (better_coverage(value, covered)) covered.save(key, value);
        if (better_coverage(value, by_size[size])) by_size[size].save(key, value);
        if (!ranked.present || value.objective() > ranked.score.objective()) ranked.save(key, value);
        best_crib = std::min(best_crib, value.crib_errors);
        if (value.covered == Cells && value.crib_errors == 0) {
            ++exact_evals;
            exact_record(key, value, model);
        }
    }

    bool alter(Key& key, int horizon, Trace& path, bool structural, int& size, bool flexible) {
        const int arm = pick(100);
        const int space = key.readers[Space];
        const int left = pick(Space);
        if (arm < 20) {
            Mask needed;
            if (!move_reset(key) || !crib_prelude(packet, key.reset, needed)) return false;
            path = trace(packet, key, horizon);
            return refit(key, path, true);
        }
        if (arm < 45) {
            std::swap(key.readers[left], key.readers[pick(Space)]);
            return true;
        }
        if (arm < 49) {
            key.readers[left] = pick(N);
            return valid_bank(key, path.required);
        }
        if (arm < 53) return refit(key, path, !structural);
        move_row(key, flexible);
        const int moves = width(key.push);
        if (!allowed(moves) || (!flexible && moves != size) || key.push[mod(space - 1)] == space)
            return false;
        size = moves;
        path = trace(packet, key, horizon);
        if (arm >= 91 || !valid_bank(key, path.required)) return refit(key, path, true);
        return true;
    }

    void epoch(Key current, int size, double span, bool progressive, bool structural, bool flexible) {
        constexpr std::array<int, 5> horizons{12, 24, 48, 83, Cells};
        ++epochs;
        const double opening = elapsed;
        const double until = std::min(budget, opening + span);
        int last_horizon = 0;
        Trace path;
        Score value;
        while (!exact.present && time_left(until)) {
            const double phase = (elapsed - opening) / span;
            const int horizon = progressive
                ? std::max(packet.crib_length, horizons[std::min(4, static_cast<int>(phase / .14))])
                : Cells;
            if (horizon != last_horizon) {
                path = trace(packet, current, horizon);
                value = score(packet, current, path, horizon, model);
                if (horizon == Cells) record(current, value, size);
                last_horizon = horizon;
            }
            const double temperature = (structural ? 15 : 50) * std::pow(.015, phase);
            auto objective = [&](Score x) {
                return structural ? x.covered + .035 * x.letters - 2.5 * x.crib_errors : x.objective();
            };
            for (int i = 0; i < 64 && !exact.present; ++i) {
                ++proposals;
                Key candidate = current;
                Trace candidate_path = path;
                int trial_size = size;
                if (!alter(candidate, horizon, candidate_path, structural, trial_size, flexible)) continue;
                ++evaluations;
                const Score trial = score(packet, candidate, candidate_path, horizon, model);
                if (horizon == Cells) record(candidate, trial, trial_size);
                const double delta = objective(trial) - objective(value);
                if (delta >= 0 || uniform() < std::exp(delta / temperature)) {
                    current = candidate;
                    path = candidate_path;
                    value = trial;
                    size = trial_size;
                    ++accepted;
                }
            }
            tick();
        }
        if (time_left(budget) && !exact.present)
            record(current, score(packet, current, trace(packet, current, Cells), Cells, model), size);
        std::cerr << "epoch " << epochs << " cpu " << elapsed << " width " << size
                  << " coverage " << (covered.present ? covered.score.covered : 0)
                  << " model " << model << " proposals " << proposals << " crib_errors " << best_crib << '\n';
    }

    void name_exact() {
        // Names never affect the trajectory, except for the distinguished space site.
        // Spend a fixed number of anneals on the first completely legal physical trajectory.
        const Key base = exact.key;
        const auto path = trace(packet, base, Cells);
        for (int language = 0; language < 2; ++language) {
            model = language;
            for (int restart = 0; restart < 12 && time_left(budget); ++restart) {
                Key current = base;
                if (restart % 3 == 1) refit(current, path, false);
                if (restart % 3 == 2) std::shuffle(current.readers.begin(), current.readers.begin() + Space, rng);
                Score value = score(packet, current, path, Cells, model);
                exact_record(current, value, model);
                for (int step = 0; step < 50000 && time_left(budget); ++step) {
                    const int a = pick(Space), b = pick(Space);
                    std::swap(current.readers[a], current.readers[b]);
                    const Score trial = score(packet, current, path, Cells, model);
                    const double delta = trial.letters - value.letters;
                    const double temperature = 90 * std::pow(.003, step / 50000.0);
                    if (delta >= 0 || uniform() < std::exp(delta / temperature)) {
                        value = trial;
                        exact_record(current, value, model);
                    } else {
                        std::swap(current.readers[a], current.readers[b]);
                    }
                    if (step % 128 == 0) tick();
                }
                tick();
            }
        }
    }

    void small_moves() {
        // All two-site transpositions and both orientations on every three-site support.
        const double until = std::min(budget, elapsed + 18);
        uint64_t checked = 0;
        auto try_move = [&](const Key& key, int size) {
            if (++checked % 256 == 0) tick();
            if (!time_left(until)) return;
            const int s = key.readers[Space];
            if (key.push[mod(s - 1)] == s) return;
            const auto path = trace<true>(packet, key, Cells);
            if (!path.separated) return;
            Key complete = key;
            if (!refit(complete, path, false)) return;
            const auto value = score(packet, complete, path, Cells, model);
            if (value.covered == Cells) record(complete, value, size);
        };
        for (int size : {2, 3}) {
            for (int s : spaces) {
                Key initial;
                initial.reset = random_reset();
                for (int a = 0; a < N && !exact.present && time_left(until); ++a) {
                    for (int b = a + 1; b < N && !exact.present && time_left(until); ++b) {
                        Key key = initial;
                        key.readers[Space] = s;
                        key.push = identity();
                        key.push[a] = b;
                        key.push[b] = a;
                        if (size == 2) {
                            try_move(key, size);
                            continue;
                        }
                        for (int c = b + 1; c < N && !exact.present && time_left(until); ++c) {
                            key.push[b] = c;
                            key.push[c] = a;
                            try_move(key, size);
                            if (!exact.present) {
                                key.push[a] = c;
                                key.push[c] = b;
                                key.push[b] = a;
                                try_move(key, size);
                            }
                            key.push[a] = b;
                            key.push[c] = c;
                        }
                    }
                }
            }
        }
        tick();
        std::cerr << "two/three-site candidates " << checked << " cpu " << elapsed << '\n';
    }

public:
    Search(const Packet& packet_, uint64_t random_seed, double start, double budget_, double deadline)
        : packet(packet_), rng(random_seed), cpu_start(start), budget(budget_), awake_deadline(deadline) {
        if (!packet.layouts.empty()) spaces.push_back(0);
        std::cout << "spaces " << spaces.size();
        for (int s : spaces) std::cout << ' ' << s;
        std::cout << '\n';
    }

    void run() {
        tick();
        small_moves();
        // A capped compatibility rung retains the archived size-16 starting prior.
        // Every width then receives a scout before the variable-width search.
        constexpr int ReferenceWidth = 16;
        for (int i = 0; i < 12 && !spaces.empty() && !exact.present && time_left(budget); ++i) {
            model = (i / 3) % 2;
            Key current = fresh(spaces[i % spaces.size()], ReferenceWidth);
            if (i % 3 == 2 && ranked.present) {
                current = i % 2 ? ranked.key : covered.key;
                for (int attempt = 0; attempt < 64; ++attempt) {
                    Key candidate = current;
                    move_row(candidate, false);
                    if (width(candidate.push) == ReferenceWidth &&
                        valid_bank(candidate, trace(packet, candidate, packet.crib_length).required)) {
                        current = candidate;
                        break;
                    }
                }
            }
            epoch(current, ReferenceWidth, 25, i % 3 == 1, i % 3 != 2, false);
        }
        for (int size = MinWidth; size <= MaxWidth && !spaces.empty() && !exact.present &&
             time_left(budget); ++size) {
            for (int s : spaces) {
                if (exact.present || !time_left(budget)) break;
                model = (size + s) % 2;
                epoch(fresh(s, size), size, 2.0 / spaces.size(), false, true, false);
            }
        }
        std::array<int, MaxWidth - MinWidth + 1> sizes{};
        std::iota(sizes.begin(), sizes.end(), MinWidth);
        for (int i = 0; !spaces.empty() && !exact.present && time_left(budget); ++i) {
            std::stable_sort(sizes.begin(), sizes.end(), [&](int a, int b) {
                const auto& left = by_size[a];
                const auto& right = by_size[b];
                return left.present && better_coverage(left.score, right);
            });
            const int size = i % 4 == 3 ? pick(static_cast<int>(sizes.size())) + MinWidth
                                       : sizes[i % 8];
            const int s = spaces[(i / 2) % spaces.size()];
            model = (i / 3) % 2;
            const bool warm = i % 4 != 3 && by_size[size].present;
            const Key current = warm ? by_size[size].key : fresh(s, size);
            epoch(current, size, 20, i % 3 == 1, i % 3 != 2, true);
        }
        if (exact.present && time_left(budget)) name_exact();
        tick();
        std::cout << "search " << elapsed << ' ' << proposals << ' ' << evaluations << ' ' << accepted
                  << ' ' << epochs << ' ' << exact_evals << ' ' << (awake >= awake_deadline) << '\n';
        std::cout << "widths";
        for (int size = MinWidth; size <= MaxWidth; ++size)
            std::cout << ' ' << (by_size[size].present ? by_size[size].score.covered : -1);
        std::cout << '\n';
        if (covered.present) print("coverage", covered);
    }

    static void print(const char* label, const Winner& row) {
        if (!row.present) throw std::runtime_error("empty search");
        const auto& key = row.key;
        if (!valid(key)) throw std::runtime_error("illegal key");
        std::cout << label << ' ' << row.score.covered << ' ' << row.score.letters << '\n';
        auto field = [](const auto& sequence) {
            for (int x : sequence) std::cout << x << ' ';
            std::cout << '\n';
        };
        field(key.reset);
        field(key.readers);
        field(inverse(key.push));
    }
};
}  // namespace

int main(int argc, char** argv) {
    try {
        pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::cout << std::setprecision(12);
        if (argc != 3) throw std::runtime_error("expected English and Finnish models");
        const double start = seconds(CLOCK_PROCESS_CPUTIME_ID);
        // Mode 0 supplies the crib, partial deck and crib-derived layout proposals.
        int mode = 0;
        Key key;
        uint64_t seed = 0;
        double budget = 0, deadline = 0;
        std::cin >> mode >> key.advance >> seed >> budget >> deadline;
        if (!std::cin || (mode != 0 && mode != -1) || key.advance != 1)
            throw std::runtime_error("mode or gauge");
        Packet packet;
        packet.read_bodies();
        packet.read_crib();
        packet.read_model(argv[1], 0);
        if (mode == 0) {
            packet.read_model(argv[2], 1);
            Search(packet, seed, start, budget, deadline).run();
        } else {
            for (int& g : key.reset) std::cin >> g;
            for (int& p : key.readers) std::cin >> p;
            Deck pull;
            for (int& p : pull) std::cin >> p;
            if (!std::cin || !permutation(pull)) throw std::runtime_error("audit move");
            key.push = inverse(pull);
            if (!valid(key) || key.readers[Space] != 0) throw std::runtime_error("audit key");
            const auto result = score(packet, key, trace(packet, key, Cells), Cells, 0);
            std::cout << "check " << result.covered << ' ' << result.crib_errors << '\n';
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
