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
constexpr int N = 83, Letters = 27, Space = 26, Width = 16, Unknown = 27;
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
    std::vector<float> logp = std::vector<float>(Context * Letters);
    Bank frequency{};

    void read_bodies() {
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
        if (bounds.back() != Cells) throw std::runtime_error("cell count");
    }

    void read_model(const char* path) {
        static_assert(sizeof(float) == 4 && sizeof(int) == 4);
        std::ifstream stream(path, std::ios::binary);
        stream.read(reinterpret_cast<char*>(logp.data()), logp.size() * sizeof(float));
        stream.read(reinterpret_cast<char*>(frequency.data()), frequency.size() * sizeof(int));
        if (!stream || stream.peek() != std::ifstream::traits_type::eof())
            throw std::runtime_error("model input");
    }
};

Deck inverse(const Deck& reset) {
    Deck result;
    for (int i = 0; i < N; ++i) result[reset[i]] = i;
    return result;
}

Mask prelude(const Packet& packet, const Deck& reset, int space) {
    // The first visit to the space reader cannot be affected by the space move.
    const auto at = inverse(reset);
    Mask required{};
    required[space] = true;
    for (int line = 0; line < Lines; ++line) {
        int t = 0;
        for (int i = packet.bounds[line]; i < packet.bounds[line + 1]; ++i) {
            int site = mod(at[packet.glyphs[i]] - t);
            required[site] = true;
            if (site == space) break;
            t = mod(t + 1);
        }
    }
    return required;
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

bool valid(const Key& key) {
    if (key.advance < 1 || key.advance >= N || !permutation(key.reset) ||
        !permutation(key.push)) return false;
    int moved = 0;
    for (int p = 0; p < N; ++p) moved += key.push[p] != p;
    return moved == Width && valid_bank(key);
}

struct Trace {
    Text sites{};
    Deck counts{};
};

Trace trace(const Packet& packet, const Key& key, int horizon) {
    // The moving frame cancels ordinary advances. Only 16 slots change at a space.
    std::array<int, Width> source{}, target{};
    int k = 0;
    for (int p = 0; p < N; ++p) {
        if (key.push[p] != p) {
            source[k] = p;
            target[k++] = key.push[p];
        }
    }
    const Deck initial = inverse(key.reset);
    Trace result;
    for (int line = 0; line < Lines; ++line) {
        Deck deck = key.reset, at = initial;
        int start = packet.bounds[line], end = std::min(packet.bounds[line + 1], start + horizon);
        int t = 0;
        for (int i = start; i < end; ++i) {
            int site = mod(at[packet.glyphs[i]] - t);
            result.sites[i] = site;
            ++result.counts[site];
            t = mod(t + 1);
            if (site == key.readers[Space]) {
                std::array<int, Width> cards{};
                for (int j = 0; j < Width; ++j) cards[j] = deck[mod(source[j] + t)];
                for (int j = 0; j < Width; ++j) {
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
    double objective() const { return letters + 7 * covered; }
};

Score score(const Packet& packet, const Key& key, const Trace& path, int horizon, Text* text = nullptr) {
    Deck name;
    name.fill(Unknown);
    for (int a = 0; a < Letters; ++a) name[key.readers[a]] = a;
    Score result;
    for (int line = 0; line < Lines; ++line) {
        int start = packet.bounds[line], end = std::min(packet.bounds[line + 1], start + horizon);
        int context = Begin;
        for (int i = start; i < end; ++i) {
            int letter = name[path.sites[i]];
            if (text) (*text)[i] = letter;
            if (letter == Unknown) {
                result.letters += UnknownScore;
                context = Begin;
            } else {
                result.letters += packet.logp[context * Letters + letter];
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
    int mode;
    std::mt19937_64 rng;
    std::array<Mask, N> forces{};
    std::vector<int> spaces;
    Winner ranked, covered, exact, pure;
    uint64_t proposals = 0, evaluations = 0, accepted = 0, epochs = 0, full = 0, exact_evals = 0;
    int possible = 0;

    int pick(int n) { return static_cast<int>(rng() % static_cast<unsigned>(n)); }
    double uniform() { return static_cast<double>(rng() >> 11) * 0x1p-53; }

    void swap_deck(Key& key) {
        int i = pick(N), j = mod(i + 1 + pick(N - 1));
        std::swap(key.reset[i], key.reset[j]);
    }

    void move_row(Key& key) {
        Deck& row = key.push;
        std::array<int, Width> active{};
        int k = 0;
        for (int p = 0; p < N; ++p)
            if (p != row[p]) active[k++] = p;
        int i = active[pick(Width)];
        int arm = pick(10);
        if (arm < 4) {
            int outside;
            do { outside = pick(N); } while (row[outside] != outside);
            // Conjugate by a transposition to move the support and keep a derangement.
            int predecessor = static_cast<int>(std::find(row.begin(), row.end(), i) - row.begin());
            row[predecessor] = outside;
            row[outside] = row[i];
            row[i] = i;
        } else {
            int j = active[pick(Width)];
            std::swap(row[i], row[j]);
            if (arm >= 9) std::swap(row[i], row[active[pick(Width)]]);
        }
    }

    bool refit(Key& key, const Trace& path, bool keep_names) {
        const int space = key.readers[Space];
        Bank selected;
        if (!choose_bank(space, key.push[mod(space - 1)], path.counts, forces[space], selected))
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
        for (int a : packet.frequency) {
            if (a == Space || filled[a]) continue;
            while (!free[*next]) ++next;
            key.readers[a] = *next++;
        }
        return true;
    }

    Key fresh(const Key& initial, uint64_t epoch) {
        int space = spaces[epoch % spaces.size()];
        Key result = initial;
        if (mode == 2) std::shuffle(result.reset.begin(), result.reset.end(), rng);
        if (mode == 1 && ranked.present && epoch % 3 != 0) {
            result.reset = ranked.key.reset;
            for (int i = 0; i < 1 + static_cast<int>(epoch % 8); ++i) swap_deck(result);
        }
        result.readers[Space] = space;
        do {
            result.push = identity();
            Deck support = identity(), images;
            std::shuffle(support.begin(), support.end(), rng);
            images = support;
            do {
                std::shuffle(images.begin(), images.begin() + Width, rng);
                for (int i = 0; i < Width; ++i) result.push[support[i]] = images[i];
            } while (result.push[mod(space - 1)] == space ||
                     std::inner_product(support.begin(), support.begin() + Width, images.begin(),
                                        0, std::plus<>(), std::equal_to<>()));
        } while (!refit(result, trace(packet, result, Cells), false));
        return result;
    }

    void record(const Key& key, Score value) {
        ++full;
        if (!pure.present || value.letters > pure.score.letters) pure.save(key, value);
        if (!covered.present || value.covered > covered.score.covered ||
            (value.covered == covered.score.covered && value.letters > covered.score.letters))
            covered.save(key, value);
        if (!ranked.present || value.objective() > ranked.score.objective()) ranked.save(key, value);
        if (value.covered == Cells) {
            ++exact_evals;
            if (!exact.present || value.letters > exact.score.letters) exact.save(key, value);
        }
    }

    bool alter(Key& key, int horizon, Trace& path, bool structural) {
        int arm = pick(100);
        int space = key.readers[Space];
        if (mode && arm < 14) {
            if (mode == 2 && pick(32) == 0) {
                space = spaces[pick(static_cast<int>(spaces.size()))];
                key.readers[Space] = space;
                path = trace(packet, key, horizon);
                return refit(key, path, false);
            }
            swap_deck(key);
            path = trace(packet, key, horizon);
            return true;
        }
        int left = pick(Space);
        if (arm < (mode ? 42 : 33)) {
            std::swap(key.readers[left], key.readers[pick(Space)]);
            return true;
        }
        if (arm < 49) {
            key.readers[left] = pick(N);
            return valid_bank(key, forces[space]);
        }
        if (arm < 53) return refit(key, path, !structural);
        move_row(key);
        // Two swapped images can shrink the moved support. Keep it exactly 16.
        int moves = 0;
        for (int i = 0; i < N; ++i) moves += key.push[i] != i;
        if (moves != Width || key.push[mod(space - 1)] == space) return false;
        path = trace(packet, key, horizon);
        if (arm >= 91 || !valid_bank(key, forces[space])) return refit(key, path, true);
        return true;
    }

public:
    Search(const Packet& packet_, const Key& seed, int mode_, uint64_t random_seed)
        : packet(packet_), mode(mode_), rng(random_seed) {
        std::vector<std::pair<int, int>> order;
        for (int s = 0; s < N; ++s) {
            Mask required = prelude(packet, seed.reset, s);
            Bank sample;
            if (!mode && choose_bank(s, -1, Deck{}, required, sample)) {
                forces[s] = required;
                order.emplace_back(-std::count(required.begin(), required.end(), true), s);
            }
        }
        std::sort(order.begin(), order.end());
        for (auto [count, s] : order) {
            (void)count;
            spaces.push_back(s);
        }
        possible = static_cast<int>(spaces.size());
        if (spaces.empty()) {
            spaces.resize(N);
            std::iota(spaces.begin(), spaces.end(), 0);
            std::shuffle(spaces.begin(), spaces.end(), rng);
        }
        std::cout << "spaces " << possible;
        for (int i = 0; i < possible; ++i) std::cout << ' ' << spaces[i];
        std::cout << '\n';
    }

    void run(const Key& initial, double cpu_start, double budget, double awake_deadline) {
        constexpr std::array<int, 5> horizons{12, 24, 48, 83, Cells};
        constexpr int Slice = 64;
        const double span = budget / 24;
        double elapsed = seconds(CLOCK_PROCESS_CPUTIME_ID) - cpu_start;
        double awake = seconds(CLOCK_UPTIME_RAW);
        while (elapsed < budget && awake < awake_deadline) {
            const double opening = elapsed;
            const uint64_t epoch = epochs++;
            const bool progressive = epoch % 3 == 1;
            const bool structural = epoch % 3 != 2;
            Key current = fresh(initial, epoch);
            if (ranked.present && epoch % 3 == 2) {
                current = epoch % 2 || !covered.present ? ranked.key : covered.key;
                for (int i = 0; i < 64; ++i) {
                    Key candidate = current;
                    move_row(candidate);
                    if (valid(candidate) && valid_bank(candidate, forces[candidate.readers[Space]])) {
                        current = candidate;
                        break;
                    }
                }
            }
            int last_horizon = 0;
            Trace path;
            Score value;
            while (elapsed < std::min(budget, opening + span) && awake < awake_deadline) {
                double phase = (elapsed - opening) / span;
                int horizon = progressive ? horizons[std::min(4, static_cast<int>(phase / .14))] : Cells;
                if (horizon != last_horizon) {
                    path = trace(packet, current, horizon);
                    value = score(packet, current, path, horizon);
                    if (horizon == Cells) record(current, value);
                    last_horizon = horizon;
                }
                double cooling = std::pow(.015, phase);
                const double temperature = (structural ? 15 : 50) * cooling;
                auto objective = [&](Score x) {
                    return structural ? x.covered + .035 * x.letters : x.objective();
                };
                for (int i = 0; i < Slice; ++i) {
                    ++proposals;
                    Key candidate = current;
                    Trace candidate_path = path;
                    if (!alter(candidate, horizon, candidate_path, structural)) continue;
                    ++evaluations;
                    Score trial = score(packet, candidate, candidate_path, horizon);
                    if (horizon == Cells) record(candidate, trial);
                    auto delta = objective(trial) - objective(value);
                    if (delta >= 0 || uniform() < std::exp(delta / temperature)) {
                        current = candidate;
                        path = candidate_path;
                        value = trial;
                        ++accepted;
                    }
                }
                elapsed = seconds(CLOCK_PROCESS_CPUTIME_ID) - cpu_start;
                awake = seconds(CLOCK_UPTIME_RAW);
            }
            record(current, score(packet, current, trace(packet, current, Cells), Cells));
            std::cerr << "epoch " << epochs << " cpu " << elapsed << " coverage "
                      << covered.score.covered << " proposals " << proposals << '\n';
        }
        elapsed = seconds(CLOCK_PROCESS_CPUTIME_ID) - cpu_start;
        std::cout << "search " << elapsed << ' ' << proposals << ' ' << evaluations << ' ' << accepted
                  << ' ' << epochs << ' ' << full << ' ' << exact_evals << ' ' << (awake >= awake_deadline) << '\n';
        print("selected", exact.present ? exact : ranked);
        print("coverage", covered);
        print("pure", pure);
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
        if (argc != 2) throw std::runtime_error("expected language model path");
        const double start = seconds(CLOCK_PROCESS_CPUTIME_ID);
        // Input: mode advance RNG seed CPU budget awake deadline, reset, nine bodies, model.
        // Mode -1 adds the supplied readers and destination-to-source space row at the end.
        int mode = 0;
        Key key;
        uint64_t seed = 0;
        double budget = 0, deadline = 0;
        std::cin >> mode >> key.advance >> seed >> budget >> deadline;
        for (int& glyph : key.reset) std::cin >> glyph;
        if (!std::cin || mode < -1 || mode > 2 || !permutation(key.reset) ||
            key.advance < 1 || key.advance >= N) throw std::runtime_error("initial deck or mode");
        // Translate a physical reset into the unit-advance coordinates used by the search.
        Deck physical = key.reset;
        for (int i = 0; i < N; ++i) key.reset[i] = physical[i * key.advance % N];
        Packet packet;
        packet.read_bodies();
        packet.read_model(argv[1]);
        if (mode >= 0) {
            Search(packet, key, mode, seed).run(key, start, budget, deadline);
        } else {
            for (int& site : key.readers) std::cin >> site;
            Deck row;
            for (int& site : row) std::cin >> site;
            if (!std::cin || !permutation(row)) throw std::runtime_error("space move");
            key.push = inverse(row);
            if (!valid(key)) throw std::runtime_error("invalid candidate key");
            Text text;
            const auto result = score(packet, key, trace(packet, key, Cells), Cells, &text);
            std::cout << "decode " << result.covered << ' ' << result.letters << '\n';
            for (int letter : text) std::cout << letter << ' ';
            std::cout << '\n';
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
