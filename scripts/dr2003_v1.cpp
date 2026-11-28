#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <functional>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <optional>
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
constexpr int MaxOpening = 24, BankScale = 32;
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

int deck_distance(const Deck& a, const Deck& b) {
    return N - std::inner_product(a.begin(), a.end(), b.begin(), 0,
                                  std::plus<>(), std::equal_to<>());
}

void relocate_block(Deck& deck, int from, int to, int length) {
    if (from < to)
        std::rotate(deck.begin() + from, deck.begin() + from + length, deck.begin() + to + length);
    else
        std::rotate(deck.begin() + to, deck.begin() + from, deck.begin() + from + length);
}

std::optional<Mask> prelude(const Packet& packet, const Deck& reset, int space) {
    // Until the first visit to the space reader, the reset deck advances undisturbed.
    const auto at = inverse(reset);
    Mask required{};
    required[space] = true;
    for (int line = 0; line < Lines; ++line) {
        int t = 0;
        for (int i = packet.bounds[line]; i < packet.bounds[line + 1]; ++i) {
            int site = mod(at[packet.glyphs[i]] - t);
            if (required[mod(site - 1)] || required[mod(site + 1)]) return std::nullopt;
            required[site] = true;
            if (site == space) break;
            t = mod(t + 1);
        }
    }
    return required;
}

double opening_score(const Packet& packet, const Deck& reset, int space) {
    const Deck at = inverse(reset);
    Mask required{};
    required[space] = true;
    double score = 0;
    for (int line = 0; line < Lines; ++line) {
        int start = packet.bounds[line], end = std::min(packet.bounds[line + 1], start + MaxOpening);
        int t = 0;
        for (; start + t < end; ++t) {
            int site = mod(at[packet.glyphs[start + t]] - t);
            required[site] = true;
            if (site == space) break;
        }
        // Prefer a first hit after a few reads. A hit at the start remains legal.
        if (start + t == end) score -= 2.0;
        else score += std::min(t, 4) * .16 - std::max(0, t - 8) * .07;
    }
    for (int s = 0; s < N; ++s) {
        if (!required[s]) continue;
        score += .24;
        if (required[mod(s + 1)]) score -= 2.5;
    }
    return score;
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
    constexpr int ForcedBonus = BankScale * Cells + Letters + 1;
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

struct Opening {
    Deck deck;
    int space;
    double value;
};

class Search {
    const Packet& packet;
    const Key& seed;
    int mode;
    std::mt19937_64 rng;
    std::vector<Opening> initial, repaired;
    Winner ranked, covered, exact, pure;
    uint64_t proposals = 0, evaluations = 0, accepted = 0, epochs = 0, full = 0, exact_evals = 0;
    uint64_t deck_proposals = 0, deck_evaluations = 0, deck_accepted = 0;

    int pick(int n) { return static_cast<int>(rng() % static_cast<unsigned>(n)); }
    double uniform() { return static_cast<double>(rng() >> 11) * 0x1p-53; }

    void swap_deck(Deck& deck) {
        int i = pick(N), j = mod(i + 1 + pick(N - 1));
        std::swap(deck[i], deck[j]);
    }

    void move_deck(Deck& deck) {
        int arm = pick(100);
        if (arm < 18) {
            int length = 2 + pick(3);
            int from = pick(N - length + 1), to = from + (pick(2) ? 1 : -1) * (1 + pick(12));
            if (to >= 0 && to <= N - length) {
                relocate_block(deck, from, to, length);
                return;
            }
        }
        if (mode == 1 && arm >= 86) {
            int from = pick(N);
            if (deck[from] != seed.reset[from]) {
                std::iter_swap(deck.begin() + from, std::find(deck.begin(), deck.end(), seed.reset[from]));
                return;
            }
        }
        swap_deck(deck);
    }

    double opening_value(const Deck& deck, int space) const {
        return opening_score(packet, deck, space) -
               (mode == 1 ? .60 * deck_distance(deck, seed.reset) : 0.0);
    }

    void initialize() {
        for (int s = 0; s < N; ++s) {
            Opening current{seed.reset, s, opening_value(seed.reset, s)};
            initial.push_back(current);
            Opening best = current;
            for (int step = 0; step < 1024; ++step) {
                Opening trial = current;
                swap_deck(trial.deck);
                trial.value = opening_value(trial.deck, trial.space);
                double temperature = .8 * std::pow(.04, step / 1024.0);
                double delta = trial.value - current.value;
                if (delta >= 0 || uniform() < std::exp(delta / temperature)) current = trial;
                if (trial.value > best.value) best = trial;
            }
            repaired.push_back(best);
        }
        auto rank = [](const Opening& a, const Opening& b) {
            return a.value == b.value ? a.space < b.space : a.value > b.value;
        };
        std::sort(initial.begin(), initial.end(), rank);
        std::sort(repaired.begin(), repaired.end(), rank);
        const Opening& best = repaired.front();
        const auto required = prelude(packet, best.deck, best.space);
        Bank sites;
        bool feasible = required && choose_bank(best.space, -1, Deck{}, *required, sites);
        std::cout << "initializer " << initial.front().space << ' ' << initial.front().value << ' '
                  << best.space << ' ' << best.value << ' ' << feasible << '\n';
        print_field(best.deck);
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
            // Conjugate by a transposition to keep a derangement on 16 sites.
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

    bool refit(Key& key, const Trace& path, bool keep_names, const Mask& required = {}) {
        const int space = key.readers[Space], forbidden = key.push[mod(space - 1)];
        Deck weights{};
        for (int p = 0; p < N; ++p) weights[p] = BankScale * path.counts[p];
        if (keep_names) {
            for (int a = 0; a < Space; ++a)
                if (key.readers[a] != space) ++weights[key.readers[a]];
        }
        Bank selected;
        if (!choose_bank(space, forbidden, weights, required, selected)) return false;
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

    bool refit_deck(Key& key, const Trace& path, bool keep_names) {
        // An incompatible opening is allowed during search. The coverage score
        // still counts only reads contained in a legal bank over the whole path.
        const auto required = prelude(packet, key.reset, key.readers[Space]);
        return (required && refit(key, path, keep_names, *required)) || refit(key, path, keep_names);
    }

    Key fresh(uint64_t index) {
        const auto& menu = (index % 2 == 0 ? initial : repaired);
        const Opening& start = menu[index / 2 % menu.size()];
        const int space = start.space;
        Key result = seed;
        result.reset = start.deck;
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
        } while (!refit_deck(result, trace(packet, result, Cells), false));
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

    bool alter(Key& key, int horizon, Trace& path, bool structural, bool deck_open, bool& deck_change) {
        int arm = pick(100);
        int space = key.readers[Space];
        if (deck_open && arm < 20) {
            deck_change = true;
            ++deck_proposals;
            if (arm == 0) {
                key.readers[Space] = pick(2) == 0 ? initial[pick(8)].space : pick(N);
            } else {
                move_deck(key.reset);
            }
            path = trace(packet, key, horizon);
            return refit_deck(key, path, true);
        }
        if (!deck_open) arm = 20 + pick(80);
        int left = pick(Space);
        if (arm < 42) {
            std::swap(key.readers[left], key.readers[pick(Space)]);
            return true;
        }
        if (arm < 49) {
            key.readers[left] = pick(N);
            return valid_bank(key);
        }
        if (arm < 53) return refit(key, path, !structural);
        move_row(key);
        // Swapping images of the space move can shrink its support.
        int moves = 0;
        for (int i = 0; i < N; ++i) moves += key.push[i] != i;
        if (moves != Width || key.push[mod(space - 1)] == space) return false;
        path = trace(packet, key, horizon);
        if (arm >= 91 || !valid_bank(key)) return refit(key, path, true);
        return true;
    }

    static void print_field(const auto& sequence) {
        for (int x : sequence) std::cout << x << ' ';
        std::cout << '\n';
    }

public:
    Search(const Packet& packet_, const Key& seed_, int mode_, uint64_t random_seed)
        : packet(packet_), seed(seed_), mode(mode_), rng(random_seed) {}

    void run(double cpu_start, double budget, double awake_deadline) {
        initialize();
        constexpr std::array<int, 5> horizons{12, 24, 48, 83, Cells};
        constexpr int Slice = 64;
        const double span = budget / 24;
        double elapsed = seconds(CLOCK_PROCESS_CPUTIME_ID) - cpu_start;
        double awake = seconds(CLOCK_UPTIME_RAW);
        double next_curve = 0;
        auto curve = [&]() {
            std::cerr << "coverage " << elapsed << ' ' << covered.score.covered << ' '
                      << (exact.present ? 1 : 0) << ' ' << proposals << '\n';
        };
        uint64_t fresh_index = 0;
        while (elapsed < budget && awake < awake_deadline) {
            const double opening = elapsed;
            const uint64_t epoch = epochs++;
            const bool progressive = epoch % 3 == 1;
            const bool structural = epoch % 3 != 2;
            const bool resume = ranked.present && (epoch % 3 == 2 || epoch % 6 == 3);
            Key current = resume ? (epoch % 2 ? covered.key : ranked.key) : fresh(fresh_index++);
            if (resume && !exact.present) {
                for (int i = 0; i < 64; ++i) {
                    Key candidate = current;
                    move_row(candidate);
                    if (valid(candidate)) {
                        current = candidate;
                        break;
                    }
                }
            }
            int last_horizon = 0;
            int distance = mode == 1 ? deck_distance(current.reset, seed.reset) : 0;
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
                bool deck_open = resume || phase >= .15;
                double cooling = std::pow(.015, phase);
                const double temperature = (structural ? 15 : 50) * cooling;
                const double edit_cost = (horizon < Cells ? .32 : .18) * (structural ? 1 : 7);
                auto objective = [&](Score x, int edits) {
                    double fit = structural ? x.covered + .035 * x.letters : x.objective();
                    return fit - edit_cost * edits;
                };
                for (int i = 0; i < Slice; ++i) {
                    ++proposals;
                    Key candidate = current;
                    Trace candidate_path = path;
                    bool deck_change = false;
                    if (!alter(candidate, horizon, candidate_path, structural, deck_open, deck_change)) continue;
                    ++evaluations;
                    deck_evaluations += deck_change;
                    Score trial = score(packet, candidate, candidate_path, horizon);
                    if (horizon == Cells) record(candidate, trial);
                    int candidate_distance = mode == 1 && deck_change ?
                        deck_distance(candidate.reset, seed.reset) : distance;
                    auto delta = objective(trial, candidate_distance) - objective(value, distance);
                    double scale = deck_change ? .14 : 1.0;
                    if (delta >= 0 || uniform() < std::exp(delta / (scale * temperature))) {
                        current = candidate;
                        path = candidate_path;
                        value = trial;
                        distance = candidate_distance;
                        ++accepted;
                        deck_accepted += deck_change;
                    }
                }
                elapsed = seconds(CLOCK_PROCESS_CPUTIME_ID) - cpu_start;
                awake = seconds(CLOCK_UPTIME_RAW);
                if (elapsed >= next_curve && covered.present) {
                    curve();
                    next_curve = (std::floor(elapsed / 5) + 1) * 5;
                }
            }
            record(current, score(packet, current, trace(packet, current, Cells), Cells));
        }
        elapsed = seconds(CLOCK_PROCESS_CPUTIME_ID) - cpu_start;
        curve();
        std::cout << "search " << elapsed << ' ' << proposals << ' ' << evaluations << ' ' << accepted
                  << ' ' << epochs << ' ' << full << ' ' << exact_evals << ' '
                  << (awake >= awake_deadline) << ' ' << deck_proposals << ' ' << deck_evaluations
                  << ' ' << deck_accepted << '\n';
        print("selected", exact.present ? exact : ranked);
        print("coverage", covered);
        print("pure", pure);
    }

    static void print(const char* label, const Winner& row) {
        if (!row.present) throw std::runtime_error("empty search");
        const auto& key = row.key;
        if (!valid(key)) throw std::runtime_error("illegal key");
        std::cout << label << ' ' << row.score.covered << ' ' << row.score.letters << '\n';
        print_field(key.reset);
        print_field(key.readers);
        print_field(inverse(key.push));
    }
};

void check_deck_moves(const Packet& packet, const Key& key) {
    const auto before = trace(packet, key, Cells).sites;
    const auto required = prelude(packet, key.reset, key.readers[Space]);
    if (!required || !valid_bank(key, *required))
        throw std::runtime_error("true first-space requirements");
    int swaps = 0, blocks = 0;
    for (int i = 0; i < N; ++i) {
        for (int j = i + 1; j < N; ++j) {
            Key candidate = key;
            std::swap(candidate.reset[i], candidate.reset[j]);
            if (!valid(candidate)) throw std::runtime_error("illegal transposed deck");
            std::swap(candidate.reset[i], candidate.reset[j]);
            if (candidate.reset != key.reset) throw std::runtime_error("transposition inverse");
            ++swaps;
        }
    }
    for (int size = 2; size <= 4; ++size) {
        for (int from = 0; from <= N - size; ++from) {
            for (int to = 0; to <= N - size; ++to) {
                if (from == to) continue;
                Key candidate = key;
                relocate_block(candidate.reset, from, to, size);
                if (!valid(candidate)) throw std::runtime_error("illegal short block deck");
                relocate_block(candidate.reset, to, from, size);
                if (candidate.reset != key.reset) throw std::runtime_error("block inverse");
                ++blocks;
            }
        }
    }
    Key perturbed = key;
    std::swap(perturbed.reset[2], perturbed.reset[36]);
    relocate_block(perturbed.reset, 9, 13, 4);
    relocate_block(perturbed.reset, 77, 66, 3);
    std::swap(perturbed.reset[60], perturbed.reset[10]);
    const int displaced = deck_distance(perturbed.reset, key.reset);
    if (!valid(perturbed) || displaced == 0) throw std::runtime_error("composed perturbation");
    std::swap(perturbed.reset[60], perturbed.reset[10]);
    relocate_block(perturbed.reset, 66, 77, 3);
    relocate_block(perturbed.reset, 13, 9, 4);
    std::swap(perturbed.reset[2], perturbed.reset[36]);
    if (perturbed.reset != key.reset || trace(packet, perturbed, Cells).sites != before)
        throw std::runtime_error("repaired replay");
    std::cerr << "oracle " << swaps << ' ' << blocks << ' ' << displaced << ' '
              << std::count(required->begin(), required->end(), true) << '\n';
}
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
        // Mode -1 decodes a supplied key. Mode -2 also audits the deck moves.
        int mode = 0;
        Key key;
        uint64_t seed = 0;
        double budget = 0, deadline = 0;
        std::cin >> mode >> key.advance >> seed >> budget >> deadline;
        for (int& glyph : key.reset) std::cin >> glyph;
        if (!std::cin || (mode != -2 && mode != -1 && mode != 1 && mode != 2) || !permutation(key.reset) ||
            key.advance < 1 || key.advance >= N) throw std::runtime_error("initial deck or mode");
        // Translate a physical reset into the unit-advance coordinates used by the search.
        Deck physical = key.reset;
        for (int i = 0; i < N; ++i) key.reset[i] = physical[i * key.advance % N];
        Packet packet;
        packet.read_bodies();
        packet.read_model(argv[1]);
        if (mode >= 0) {
            Search(packet, key, mode, seed).run(start, budget, deadline);
        } else {
            for (int& site : key.readers) std::cin >> site;
            Deck row;
            for (int& site : row) std::cin >> site;
            if (!std::cin || !permutation(row)) throw std::runtime_error("space move");
            key.push = inverse(row);
            if (!valid(key)) throw std::runtime_error("invalid candidate key");
            if (mode == -2) check_deck_moves(packet, key);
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
