// Separator practice reader adapted from the physical and n-gram kernels of co2000-v1.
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
constexpr int N = 83, Letters = 27, Space = 26, Unknown = 27;
constexpr int Alphabet = 28, Context = Alphabet * Alphabet * Alphabet;
constexpr int Begin = Context - 1, Cells = 1027, Lines = 9;
constexpr int ProxySteps = 64, FullSteps = 512;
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
    int width = 16;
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
    if (key.width < 2 || key.width >= N || !permutation(key.reset) ||
        !permutation(key.push)) return false;
    int moved = 0;
    for (int p = 0; p < N; ++p) moved += key.push[p] != p;
    return moved == key.width && valid_bank(key);
}

struct Trace {
    Text sites{};
    Deck counts{};
};

Trace trace(const Packet& packet, const Key& key, int horizon) {
    // The moving frame cancels ordinary advances. Only the prescribed support changes at a space.
    Deck source{}, target{};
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
                Deck cards{};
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

class Reader {
    const Packet& packet;
    std::mt19937_64 rng;
    uint64_t proposals = 0, deck_trials = 0, sweeps = 0;
    Winner best, exact;

    int pick(int n) { return static_cast<int>(rng() % static_cast<unsigned>(n)); }
    double uniform() { return static_cast<double>(rng() >> 11) * 0x1p-53; }

    void record(const Winner& candidate) {
        if (!best.present || candidate.score.objective() > best.score.objective()) best = candidate;
        if (candidate.score.covered == packet.bounds.back() &&
            (!exact.present || candidate.score.letters > exact.score.letters)) exact = candidate;
    }

    void move_row(Key& key) {
        Deck& row = key.push;
        Deck active{};
        int k = 0;
        for (int p = 0; p < N; ++p)
            if (p != row[p]) active[k++] = p;
        int i = active[pick(k)], arm = pick(10);
        if (arm < 4) {
            int outside;
            do { outside = pick(N); } while (row[outside] != outside);
            int predecessor = static_cast<int>(std::find(row.begin(), row.end(), i) - row.begin());
            row[predecessor] = outside;
            row[outside] = row[i];
            row[i] = i;
        } else {
            std::swap(row[i], row[active[pick(k)]]);
            if (arm >= 9) std::swap(row[i], row[active[pick(k)]]);
        }
    }

    bool refit(Key& key, const Trace& path, const Mask& forced, bool keep_names) {
        int space = key.readers[Space];
        Bank selected;
        if (!choose_bank(space, key.push[mod(space - 1)], path.counts, forced, selected))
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

    struct Anchor {
        int space, missed, required;
        Mask forced;
    };

    std::vector<Anchor> anchors(const Deck& reset) {
        std::vector<Anchor> candidates;
        for (int space = 0; space < N; ++space) {
            Mask force = prelude(packet, reset, space);
            Deck weights{};
            for (int p = 0; p < N; ++p) weights[p] = force[p];
            Bank covering;
            if (!choose_bank(space, -1, weights, {}, covering))
                throw std::runtime_error("anchor bank");
            int required = std::count(force.begin(), force.end(), true);
            int overlap = 0;
            for (int p : covering) overlap += force[p];
            int missed = required - overlap;
            candidates.push_back({space, missed, required, missed ? Mask{} : force});
        }
        // Exact prelude fits first, then favor anchors missing fewer required sites.
        std::stable_sort(candidates.begin(), candidates.end(), [](const Anchor& a, const Anchor& b) {
            return a.missed == b.missed ? a.required > b.required : a.missed < b.missed;
        });
        return candidates;
    }

    Key fresh(Key key, const Anchor& anchor) {
        const int space = anchor.space;
        key.readers[Space] = space;
        for (int attempt = 0; attempt < 4096; ++attempt) {
            Deck support = identity(), targets;
            std::shuffle(support.begin(), support.end(), rng);
            targets = support;
            std::shuffle(targets.begin(), targets.begin() + key.width, rng);
            bool deranged = true;
            key.push = identity();
            for (int i = 0; i < key.width; ++i) {
                key.push[support[i]] = targets[i];
                deranged &= support[i] != targets[i];
            }
            if (!deranged || key.push[mod(space - 1)] == space) continue;
            if (refit(key, trace(packet, key, Cells), anchor.forced, false)) return key;
        }
        throw std::runtime_error("space move initialization");
    }

    bool mutate(Key& key, Trace& path, int horizon, const Mask& forced) {
        const int arm = pick(100), left = pick(Space), space = key.readers[Space];
        if (arm < 39) {
            std::swap(key.readers[left], key.readers[pick(Space)]);
            return true;
        }
        if (arm < 48) {
            key.readers[left] = pick(N);
            return valid_bank(key, forced);
        }
        if (arm < 53) return refit(key, path, forced, true);
        move_row(key);
        int moved = 0;
        for (int p = 0; p < N; ++p) moved += key.push[p] != p;
        if (moved != key.width || key.push[mod(space - 1)] == space) return false;
        path = trace(packet, key, horizon);
        if (arm >= 91 || !valid_bank(key, forced)) return refit(key, path, forced, true);
        return true;
    }

    // A fixed-deck inner pass. The proxy and its continuation always replay all nine bodies.
    Winner improve(Winner current, int count, double heat, const Mask& forced = {},
                   int horizon = Cells, bool structural = false) {
        Winner winner = current;
        Trace path = trace(packet, current.key, horizon);
        auto objective = [structural](Score value) {
            return structural ? value.covered + .035 * value.letters : value.objective();
        };
        for (int i = 0; i < count; ++i) {
            ++proposals;
            Key next = current.key;
            Trace next_path = path;
            if (!mutate(next, next_path, horizon, forced)) continue;
            const Score candidate = score(packet, next, next_path, horizon);
            if ((horizon == Cells && candidate.covered == packet.bounds.back() &&
                 winner.score.covered != packet.bounds.back()) ||
                ((horizon != Cells || winner.score.covered != packet.bounds.back() ||
                  candidate.covered == packet.bounds.back()) &&
                 candidate.objective() > winner.score.objective()))
                winner.save(next, candidate);
            double delta = objective(candidate) - objective(current.score);
            if (delta >= 0 || (heat > 0 && uniform() < std::exp(delta / heat))) {
                path = next_path;
                current.save(next, candidate);
            }
        }
        return winner;
    }

    // Preserve an annealer's current state across timer checks inside fixed-deck epochs.
    Winner fixed(Key initial, Winner warm, double start, double stop, double deadline) {
        const auto order = anchors(initial.reset);
        int viable = std::count_if(order.begin(), order.end(), [](const Anchor& a) { return a.missed == 0; });
        const int short_list = std::min(N, std::max(8, viable));
        const double span = (stop - start) / 24;
        double cpu = seconds(CLOCK_PROCESS_CPUTIME_ID);
        Winner fit = warm;
        for (int epoch = 0; cpu < stop && seconds(CLOCK_UPTIME_RAW) < deadline; ++epoch) {
            bool continuing = fit.present && (epoch % 3 == 0 || epoch % 3 == 2);
            const Anchor& anchor = order[(epoch - epoch / 3) % short_list];
            Mask forced = continuing ? Mask{} : anchor.forced;
            Key current = continuing ? fit.key : fresh(initial, anchor);
            if (continuing && epoch) {
                for (int i = 0; i < 32; ++i) {
                    Key trial = current;
                    move_row(trial);
                    if (valid(trial)) {
                        current = trial;
                        break;
                    }
                }
            }
            const bool progressive = !continuing && epoch % 2;
            const bool structural = epoch % 3 == 0;
            double opening = cpu, until = std::min(stop, cpu + span);
            int last_horizon = 0;
            Trace path;
            Score value;
            while (cpu < until && seconds(CLOCK_UPTIME_RAW) < deadline) {
                const double phase = (cpu - opening) / span;
                const std::array<int, 5> horizons{12, 24, 48, 83, Cells};
                int horizon = progressive ? horizons[std::min(4, int(phase / .14))] : Cells;
                if (horizon != last_horizon) {
                    path = trace(packet, current, horizon);
                    value = score(packet, current, path, horizon);
                    last_horizon = horizon;
                }
                const double heat = (structural ? 15 : 50) * std::pow(.015, phase);
                auto objective = [structural](Score s) {
                    return structural ? s.covered + .035 * s.letters : s.objective();
                };
                for (int i = 0; i < 128; ++i) {
                    ++proposals;
                    Key next = current;
                    Trace next_path = path;
                    if (!mutate(next, next_path, horizon, forced)) continue;
                    const Score trial = score(packet, next, next_path, horizon);
                    if (horizon == Cells &&
                        (!fit.present || trial.objective() > fit.score.objective() ||
                         (!exact.present && trial.covered == packet.bounds.back()) ||
                         (exact.present && trial.covered == packet.bounds.back() && trial.letters > exact.score.letters))) {
                        Winner found{next, trial, true};
                        record(found);
                        if (!fit.present || trial.objective() > fit.score.objective()) fit = found;
                    }
                    double delta = objective(trial) - objective(value);
                    if (delta >= 0 || uniform() < std::exp(delta / heat)) {
                        current = next;
                        path = next_path;
                        value = trial;
                    }
                }
                cpu = seconds(CLOCK_PROCESS_CPUTIME_ID);
            }
            Winner end{current, score(packet, current, trace(packet, current, Cells), Cells), true};
            record(end);
            if (!fit.present || end.score.objective() > fit.score.objective()) fit = end;
        }
        return fit;
    }

    static bool better(const Winner& a, const Winner& b) {
        return a.score.objective() > b.score.objective();
    }

public:
    Reader(const Packet& packet_, uint64_t seed) : packet(packet_), rng(seed) {}

    Winner project(Key key) {
        return Winner{key, score(packet, key, trace(packet, key, Cells), Cells), true};
    }

    Winner proxy(Key key) {
        Winner warm = project(key);
        if (refit(key, trace(packet, key, Cells), {}, true)) {
            Winner refitted = project(key);
            if (better(refitted, warm)) warm = refitted;
        }
        return improve(warm, ProxySteps, 0);
    }

    Winner full(Winner warm) {
        return improve(warm, FullSteps, 6);
    }

    void search(Key initial, double start, double budget, double deadline) {
        Winner original = fixed(initial, {}, start, start + .30 * budget, deadline);
        if (!original.present) throw std::runtime_error("deadline before initialization");
        Winner current = original, alternative = original;
        const double outer_stop = start + .65 * budget;
        double cpu = seconds(CLOCK_PROCESS_CPUTIME_ID);
        while (cpu < outer_stop && seconds(CLOCK_UPTIME_RAW) < deadline) {
            ++sweeps;
            if (sweeps % 9 == 0) current = original;
            if (sweeps % 9 == 5) current = best;
            std::vector<Winner> shortlist;
            shortlist.reserve(N * (N - 1) / 2);
            for (int i = 0; i < N; ++i) {
                for (int j = i + 1; j < N; ++j) {
                    Key swapped = current.key;
                    std::swap(swapped.reset[i], swapped.reset[j]);
                    shortlist.push_back(project(swapped));
                    ++deck_trials;
                }
            }
            const int top = 16;
            std::partial_sort(shortlist.begin(), shortlist.begin() + top, shortlist.end(), better);
            // Also try four long-range proposals, which can cross a bad intermediate swap.
            for (int i = 0; i < 4; ++i) {
                Key changed = current.key;
                int j = pick(N), k = mod(j + 1 + pick(N - 1));
                if (i < 2) {
                    int m = mod(k + 1 + pick(N - 1));
                    std::swap(changed.reset[j], changed.reset[k]);
                    std::swap(changed.reset[k], changed.reset[m]);
                } else {
                    k = std::min(N, j + 3 + pick(9));
                    std::rotate(changed.reset.begin() + j, changed.reset.begin() + j + 1,
                                changed.reset.begin() + k);
                }
                shortlist[top + i] = project(changed);
                ++deck_trials;
            }
            Winner next;
            for (int i = 0; i < top + 4; ++i) {
                Winner candidate = full(proxy(shortlist[i].key));
                record(candidate);
                if (!next.present || better(candidate, next)) next = candidate;
            }
            if (better(next, current)) {
                current = next;
            } else {
                // Accept an uphill language loss only at a controlled restart or at warm phases.
                double heat = 1.5 + 14 * std::pow(.56, double(sweeps % 9));
                double delta = next.score.objective() - current.score.objective();
                if (uniform() < std::exp(delta / heat)) current = next;
                else current = full(current);
                record(current);
            }
            if (current.key.reset != best.key.reset &&
                (alternative.key.reset == best.key.reset || better(current, alternative)))
                alternative = current;
            cpu = seconds(CLOCK_PROCESS_CPUTIME_ID);
            if (sweeps % 100 == 0)
                std::cerr << "outer " << sweeps << " cpu " << cpu - start
                          << " coverage " << best.score.covered << '\n';
        }
        // Refit the best deck and one distinct contender with the full timed reader.
        Winner leader = exact.present ? exact : best;
        Winner challenger = original.key.reset != leader.key.reset ? original : alternative;
        if (challenger.key.reset == leader.key.reset) challenger = leader;
        const bool distinct = challenger.key.reset != leader.key.reset;
        const double first_stop = distinct ? start + .85 * budget : start + budget;
        fixed(leader.key, leader, cpu, first_stop, deadline);
        cpu = seconds(CLOCK_PROCESS_CPUTIME_ID);
        if (distinct) fixed(challenger.key, challenger, cpu, start + budget, deadline);
        cpu = seconds(CLOCK_PROCESS_CPUTIME_ID);
        std::cout << "search " << cpu - start << ' ' << deck_trials << ' ' << sweeps << ' '
                  << proposals << ' ' << (seconds(CLOCK_UPTIME_RAW) >= deadline) << '\n';
        print("selected", exact.present ? exact : best, packet);
        print("ranked", best, packet);
    }

    static void print(const char* label, const Winner& winner, const Packet& packet) {
        const auto& key = winner.key;
        if (!winner.present || !valid(key)) throw std::runtime_error("invalid reader output");
        std::cout << label << ' ' << winner.score.covered << ' ' << winner.score.letters << '\n';
        auto field = [](const auto& sequence) {
            for (int x : sequence) std::cout << x << ' ';
            std::cout << '\n';
        };
        field(key.reset);
        field(key.readers);
        field(inverse(key.push));
        Text text;
        auto numerical = score(packet, key, trace(packet, key, Cells), Cells, &text);
        if (numerical.covered != winner.score.covered || numerical.letters != winner.score.letters)
            throw std::runtime_error("reader score replay");
        for (int i = 0; i < packet.bounds.back(); ++i) std::cout << text[i] << ' ';
        std::cout << '\n';
    }
};

void read_key(std::istream& input, Key& key) {
    for (int& site : key.readers) input >> site;
    Deck row;
    for (int& site : row) input >> site;
    if (!input || !permutation(row)) throw std::runtime_error("space move");
    key.push = inverse(row);
    if (!valid(key)) throw std::runtime_error("illegal practice key");
}
}  // namespace

int main(int argc, char** argv) {
    try {
        pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::cout << std::setprecision(15);
        if (argc != 2) throw std::runtime_error("expected language model path");
        const double start = seconds(CLOCK_PROCESS_CPUTIME_ID);
        std::string mode;
        Key key;
        uint64_t seed = 0;
        double budget = 0, deadline = 0;
        std::cin >> mode >> key.width >> seed >> budget >> deadline;
        for (int& glyph : key.reset) std::cin >> glyph;
        if (!std::cin || !permutation(key.reset) || key.width < 2 || key.width >= N)
            throw std::runtime_error("initial deck or move size");
        Packet packet;
        packet.read_bodies();
        packet.read_model(argv[1]);
        Reader reader(packet, seed);
        if (mode == "search") {
            if (budget <= 0 || seconds(CLOCK_UPTIME_RAW) >= deadline)
                throw std::runtime_error("search clock");
            reader.search(key, start, budget, deadline);
        } else if (mode == "decode") {
            read_key(std::cin, key);
            Reader::print("decoded", reader.project(key), packet);
        } else if (mode == "rank") {
            read_key(std::cin, key);
            Winner proxy = reader.proxy(key);
            Winner full = reader.full(proxy);
            std::cout << "rank " << proxy.score.objective() << ' ' << full.score.objective() << ' '
                      << proxy.score.covered << ' ' << full.score.covered << '\n';
        } else {
            throw std::runtime_error("mode");
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
