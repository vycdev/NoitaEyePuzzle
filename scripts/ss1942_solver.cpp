// Ciphertext-only hill climbing for the synthetic Noita separator puzzle.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <numeric>
#include <random>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

namespace {
constexpr int N = 83;
constexpr int A = 27;
constexpr int Space = 26;
constexpr int Hole = 27;
constexpr int B = 28;
constexpr int TableSize = B * B * B * A;
constexpr int States = B * B * B;
constexpr int Blank = States - 1;
constexpr int Width = 16;
constexpr std::array<int, 9> Lengths{98, 102, 117, 101, 136, 123, 118, 119, 113};
using Deck = std::array<int, N>;
using Sites = std::array<int, A>;
using Random = std::mt19937_64;

int wrap(int n) { return (n + N) % N; }

Deck identity() {
    Deck row;
    std::iota(row.begin(), row.end(), 0);
    return row;
}

Deck inverse(const Deck& row) {
    Deck result{};
    for (int k = 0; k < N; ++k)
        result[row[k]] = k;
    return result;
}

bool legal(const Sites& sites) {
    Deck occupied{};
    for (int p : sites) {
        if (p < 0 || p >= N || occupied[p] || occupied[wrap(p - 1)] || occupied[wrap(p + 1)])
            return false;
        occupied[p] = 1;
    }
    return true;
}

struct Key {
    Deck origin;  // Reset glyph -> absolute position.
    Sites sites;
    Deck space;   // Relative destination -> source after rotation.
};

Key read_key(std::istream& from) {
    Deck reset, space;
    Sites sites;
    for (int& g : reset)
        from >> g;
    for (int& p : sites)
        from >> p;
    for (int& q : space)
        from >> q;
    auto permutation = [](Deck deck) {
        std::sort(deck.begin(), deck.end());
        return deck == identity();
    };
    if (!from || !permutation(reset) || !permutation(space) || !legal(sites) ||
        std::inner_product(space.begin(), space.end(), identity().begin(), 0, std::plus<>(), std::not_equal_to<>()) != Width)
        throw std::runtime_error("invalid supplied key");
    return {inverse(reset), sites, space};
}

int pick(Random& rng, int n) {
    return std::uniform_int_distribution<int>(0, n - 1)(rng);
}

Key random_key(Random& rng, const Deck* supplied) {
    Deck origin = identity();
    std::shuffle(origin.begin(), origin.end(), rng);
    std::array<int, A - 1> bars;
    Deck available = identity();
    std::shuffle(available.begin(), available.begin() + (N - A - 1), rng);
    std::copy_n(available.begin(), A - 1, bars.begin());
    std::sort(bars.begin(), bars.end());
    Sites sites;
    sites[0] = pick(rng, N);
    for (int k = 1, last = -1; k < A; ++k) {
        sites[k] = wrap(sites[k - 1] + bars[k - 1] - last + 1);
        last = bars[k - 1];
    }
    std::shuffle(sites.begin(), sites.end(), rng);
    if (supplied)
        return {origin, sites, *supplied};
    Deck support = identity();
    std::shuffle(support.begin(), support.end(), rng);
    auto images = support;
    bool any_fixed;
    do {
        std::shuffle(images.begin(), images.begin() + Width, rng);
        any_fixed = std::inner_product(support.begin(), support.begin() + Width, images.begin(), 0,
                                       std::plus<>(), std::equal_to<>());
    } while (any_fixed);
    Deck space = identity();
    for (int k = 0; k < Width; ++k)
        space[support[k]] = images[k];
    return {origin, sites, space};
}

struct Observation {
    int glyph;
    int phase;
    float weight;
    float early;
};

using Weights = std::array<std::array<float, N>, N>;

struct Panel {
    std::array<std::vector<Observation>, 9> rows;
    Weights counts{};
    double total_weight = 0;

    explicit Panel(std::istream& in) {
        // Count each observed trie node once even if a shared opening crosses
        // several messages. Split its unit weight between the copies.
        std::unordered_map<std::string, int> multiplicity;
        for (int m = 0; m < int(Lengths.size()); ++m) {
            std::string prefix;
            for (int t = 0; t < Lengths[m]; ++t) {
                int g;
                if (!(in >> g) || g < 0 || g >= N)
                    throw std::runtime_error("invalid ciphertext panel");
                prefix.push_back(static_cast<char>(g));
                ++multiplicity[prefix];
                rows[m].push_back({g, t % N, 0.0f, 0.0f});
            }
        }
        int extra;
        if (in >> extra)
            throw std::runtime_error("unexpected ciphertext cell");
        for (auto& row : rows) {
            std::string prefix;
            for (int t = 0; t < int(row.size()); ++t) {
                auto& obs = row[t];
                prefix.push_back(static_cast<char>(obs.glyph));
                obs.weight = 1.0f / multiplicity.at(prefix);
                obs.early = obs.weight * (0.14f + 0.86f * std::exp(-t / 27.0f));
                counts[obs.glyph][obs.phase] += obs.early;
                total_weight += obs.weight;
            }
        }
    }
};

struct Model {
    std::vector<float> log_probability, warm_gain, exact_gain;
    std::array<float, A> prior;

    explicit Model(const std::string& path)
        : log_probability(TableSize), warm_gain(TableSize), exact_gain(TableSize) {
        std::ifstream in(path, std::ios::binary);
        in.read(reinterpret_cast<char*>(log_probability.data()), sizeof(float) * TableSize);
        if (!in || in.peek() != EOF)
            throw std::runtime_error("invalid language table");
        for (int index = 0; index < TableSize; ++index) {
            const float probability = std::exp(log_probability[index]);
            warm_gain[index] = std::log1p(83.0f * probability);
            exact_gain[index] = std::log1p(249.0f * probability);
        }
        std::copy_n(warm_gain.begin() + Blank * A, A, prior.begin());
    }
};

using Text = std::array<std::vector<int>, 9>;

struct Score {
    double value = 0;
    int covered = 0;
    int misses = 0;
    std::array<int, 9> prefix{};
    std::array<int, 9> spaces{};
};

template<bool Physical, bool Record>
Score fit(const Panel& panel, const Model& model, const Key& key, Text* decoded = nullptr) {
    Deck reads;
    reads.fill(Hole);
    for (int a = 0; a < A; ++a)
        reads[key.sites[a]] = a;
    std::array<int, Width> targets{}, sources{};
    if constexpr (Physical) {
        int size = 0;
        for (int p = 0; p < N; ++p)
            if (key.space[p] != p) {
                targets[size] = p;
                sources[size] = key.space[p];
                ++size;
            }
    }
    Deck initial{};
    if constexpr (Physical)
        initial = inverse(key.origin);
    const auto& gains = Physical ? model.exact_gain : model.warm_gain;
    Score score;
    for (int m = 0; m < int(panel.rows.size()); ++m) {
        Deck pos, at;
        if constexpr (Physical) {
            pos = key.origin;
            at = initial;
        }
        int context = Blank;
        bool intact = true;
        for (const auto& obs : panel.rows[m]) {
            const int coord = Physical ? pos[obs.glyph] : key.origin[obs.glyph];
            const int letter = reads[wrap(coord - obs.phase)];
            if (letter == Hole) {
                ++score.misses;
                intact = false;
                context = Blank;
            } else {
                const double gain = gains[context * A + letter];
                if constexpr (Physical)
                    score.value += obs.weight * (gain + (intact ? 0.33 : 0.0));
                else
                    score.value += obs.early * gain;
                context = (context % (B * B)) * B + letter;
                if constexpr (Record) {
                    ++score.covered;
                    score.prefix[m] += intact;
                    score.spaces[m] += letter == Space;
                }
                if constexpr (Physical) {
                    if (letter == Space) {
                        std::array<int, Width> moved;
                        const int phase = wrap(obs.phase + 1);
                        for (int k = 0; k < Width; ++k)
                            moved[k] = at[wrap(phase + sources[k])];
                        for (int k = 0; k < Width; ++k) {
                            const int p = wrap(phase + targets[k]);
                            at[p] = moved[k];
                            pos[moved[k]] = p;
                        }
                    }
                }
            }
            if constexpr (Record) {
                if (decoded)
                    (*decoded)[m].push_back(letter);
            }
        }
    }
    return score;
}

// Given reader sites, solve the all-different reset for the weighted unigram
// objective. Annealing subsequently restores the longer language contexts.
Deck assign_reset(const Panel& panel, const Model& model, const Sites& sites) {
    Weights costs{};
    for (int g = 0; g < N; ++g)
        for (int p = 0; p < N; ++p)
            for (int a = 0; a < A; ++a)
                costs[g][p] -= panel.counts[g][wrap(p - sites[a])] * model.prior[a];

    std::array<double, N + 1> left{}, right{};
    std::array<int, N + 1> matched{}, previous{};
    for (int i = 1; i <= N; ++i) {
        matched[0] = i;
        std::array<double, N + 1> margin;
        margin.fill(std::numeric_limits<double>::infinity());
        std::array<bool, N + 1> used{};
        int next = 0;
        do {
            used[next] = true;
            const int row = matched[next];
            double delta = std::numeric_limits<double>::infinity();
            int col = 0;
            for (int j = 1; j <= N; ++j) {
                if (used[j])
                    continue;
                const double cost = costs[row - 1][j - 1] - left[row] - right[j];
                if (cost < margin[j]) {
                    margin[j] = cost;
                    previous[j] = next;
                }
                if (margin[j] < delta) {
                    delta = margin[j];
                    col = j;
                }
            }
            for (int j = 0; j <= N; ++j) {
                if (used[j]) {
                    left[matched[j]] += delta;
                    right[j] -= delta;
                } else {
                    margin[j] -= delta;
                }
            }
            next = col;
        } while (matched[next] != 0);
        do {
            const int old = previous[next];
            matched[next] = matched[old];
            next = old;
        } while (next);
    }
    Deck origin{};
    for (int col = 1; col <= N; ++col)
        origin[matched[col] - 1] = col - 1;
    return origin;
}

bool propose(const Panel& panel, Key& key, Random& rng, bool physical, bool supplied) {
    const int move = pick(rng, 100);
    if (move < 11) {
        // On the opening, target the progressive equation for a random glyph
        // and a proposed reader. The full score decides whether to keep it.
        const auto& line = panel.rows[pick(rng, panel.rows.size())];
        const auto& cell = line[pick(rng, 32)];
        const int target = wrap(cell.phase + key.sites[pick(rng, A)]);
        const int other = std::find(key.origin.begin(), key.origin.end(), target) - key.origin.begin();
        if (cell.glyph == other)
            return false;
        std::swap(key.origin[cell.glyph], key.origin[other]);
        return true;
    }
    if (move < 53 || (!physical && move < 58)) {
        const int a = pick(rng, N), b = pick(rng, N);
        if (a == b)
            return false;
        std::swap(key.origin[a], key.origin[b]);
        return true;
    }
    if (move < 66) {
        const int a = pick(rng, A), b = pick(rng, A);
        if (a == b)
            return false;
        std::swap(key.sites[a], key.sites[b]);
        return true;
    }
    if (move < 86 || !physical) {
        const int a = pick(rng, A);
        const int target = pick(rng, 2) ? pick(rng, N) :
            wrap(key.sites[a] + (pick(rng, 2) ? 1 : -1));
        if (target == key.sites[a])
            return false;
        key.sites[a] = target;
        return legal(key.sites);
    }
    if (supplied) {
        const int shift = 1 + pick(rng, N - 1);
        for (int& p : key.origin)
            p = wrap(p + shift);
        for (int& p : key.sites)
            p = wrap(p + shift);
        return true;
    }
    std::array<int, Width> support;
    int size = 0;
    for (int p = 0; p < N; ++p)
        if (key.space[p] != p)
            support[size++] = p;
    const int a = support[pick(rng, Width)];
    if (move < 94) {
        const int b = support[pick(rng, Width)];
        if (a == b || key.space[b] == a || key.space[a] == b)
            return false;
        std::swap(key.space[a], key.space[b]);
    } else {
        const int b = pick(rng, N);
        if (key.space[b] != b)
            return false;
        const int source = key.space[a];
        const int predecessor = std::find(key.space.begin(), key.space.end(), a) - key.space.begin();
        key.space[a] = a;
        key.space[b] = source;
        key.space[predecessor] = b;
    }
    return true;
}

double cpu() { return double(std::clock()) / CLOCKS_PER_SEC; }

struct Candidate {
    Key key;
    double value = -1;
    int language = 0;
};

struct Counts {
    uint64_t attempts = 0, evaluations = 0, accepted = 0, episodes = 0;
};

template<bool Physical>
Candidate climb(const Panel& panel, const Model& model, Key key, int language, Random& rng,
                bool supplied, double stop, int limit, Counts& stats, Candidate* replayable = nullptr) {
    const auto initial = fit<Physical, false>(panel, model, key);
    double current = initial.value;
    if (replayable && initial.misses == 0 && current > replayable->value)
        *replayable = {key, current, language};
    ++stats.evaluations;
    ++stats.episodes;
    Candidate best{key, current, language};
    std::uniform_real_distribution<double> unit;
    const double high = Physical ? 5.0 : 2.8;
    const double low = Physical ? 0.16 : 0.09;
    for (int step = 0; step < limit; ++step) {
        if ((step & 127) == 0 && cpu() >= stop)
            break;
        Key trial = key;
        ++stats.attempts;
        if (!propose(panel, trial, rng, Physical, supplied))
            continue;
        const auto score = fit<Physical, false>(panel, model, trial);
        const double value = score.value;
        ++stats.evaluations;
        if (replayable && score.misses == 0 && value > replayable->value)
            *replayable = {trial, value, language};
        const double change = value - current;
        const double temperature = high + (low - high) * double(step) / (limit - 1);
        if (change >= 0 || unit(rng) < std::exp(change / temperature)) {
            key = trial;
            current = value;
            ++stats.accepted;
            if (value > best.value)
                best = {key, value, language};
        }
    }
    return best;
}

struct Search {
    Candidate best, replayable;
    std::array<Candidate, 2> warm_best, exact_best;
    std::array<Counts, 2> warm, exact;
    double cpu_seconds = 0;
};

Search solve(const Panel& panel, const std::array<Model, 2>& models, const Deck* supplied,
             double budget, uint64_t seed) {
    const double started = cpu();
    Random rng(seed);
    Search search;
    for (int lang = 0; lang < 2; ++lang) {
        const auto& lm = models[lang];
        const double warm_stop = cpu() + budget * 0.11;
        std::vector<Candidate> starts;
        while (cpu() < warm_stop) {
            auto key = random_key(rng, supplied);
            if (!starts.empty() && starts.size() % 2 == 1)
                key.sites = starts.back().key.sites;
            key.origin = assign_reset(panel, lm, key.sites);
            const auto trial = climb<false>(panel, lm, key, lang, rng, supplied, warm_stop,
                                           18000, search.warm[lang]);
            if (trial.value > search.warm_best[lang].value)
                search.warm_best[lang] = trial;
            starts.push_back(trial);
        }
        const double stop = std::min(started + budget - 0.01, cpu() + budget * 0.387);
        std::sort(starts.begin(), starts.end(), [](const auto& a, const auto& b) {
            return a.value > b.value;
        });
        const auto num_warm = std::min(int(starts.size()), 32);
        uint64_t trial = 0;
        while (cpu() < stop) {
            auto key = random_key(rng, supplied);
            if (trial < static_cast<uint64_t>(num_warm) || (trial % 4 == 1 && num_warm > 0)) {
                const auto& warm = starts[trial < static_cast<uint64_t>(num_warm) ? trial : pick(rng, num_warm)].key;
                key.origin = warm.origin;
                key.sites = warm.sites;
            } else if (trial % 4 != 0 && search.exact_best[lang].value >= 0) {
                key = search.exact_best[lang].key;
                for (int k = 0; k < 24; ++k) {
                    auto proposal = key;
                    if (propose(panel, proposal, rng, true, supplied))
                        key = proposal;
                }
            }
            ++trial;
            const auto result = climb<true>(panel, lm, key, lang, rng, supplied, stop,
                                            (trial % 3 == 0 ? 55000 : 22000), search.exact[lang],
                                            &search.replayable);
            if (result.value > search.exact_best[lang].value)
                search.exact_best[lang] = result;
        }
        if (search.exact_best[lang].value > search.best.value)
            search.best = search.exact_best[lang];
    }
    search.cpu_seconds = cpu() - started;
    return search;
}

template<typename T>
void array_json(const T& values) {
    std::cout << "[";
    const char* comma = "";
    for (const auto& value : values) {
        std::cout << comma << value;
        comma = ",";
    }
    std::cout << "]";
}

void counts_json(const Counts& stats) {
    std::cout << "{\"attempts\":" << stats.attempts << ",\"objectives\":" << stats.evaluations
              << ",\"accepted\":" << stats.accepted << ",\"episodes\":" << stats.episodes << "}";
}

void key_json(const Key& key) {
    std::cout << "{\"reset\":";
    array_json(inverse(key.origin));
    std::cout << ",\"sites\":";
    array_json(key.sites);
    std::cout << ",\"space\":";
    array_json(key.space);
    std::cout << "}";
}

void candidate_json(const Panel& panel, const Model& model, const Candidate& candidate, bool exact) {
    Text decoded;
    const auto score = exact ? fit<true, true>(panel, model, candidate.key, &decoded)
                             : fit<false, true>(panel, model, candidate.key, &decoded);
    std::cout << "{\"score\":" << score.value << ",\"score_per_node\":" << score.value / panel.total_weight
              << ",\"language\":\"" << (candidate.language == 0 ? "en" : "fi") << "\",\"key\":";
    key_json(candidate.key);
    std::cout << ",\"covered\":" << score.covered << ",\"prefix\":";
    array_json(score.prefix);
    std::cout << ",\"spaces\":";
    array_json(score.spaces);
    std::cout << ",\"decoded\":[";
    const char* comma = "";
    for (const auto& row : decoded) {
        std::cout << comma;
        array_json(row);
        comma = ",";
    }
    std::cout << "]}";
}
}  // namespace

int main(int argc, char** argv) {
    try {
        if (argc < 6)
            throw std::runtime_error("expected rung, glyph packet, two language models and output mode");
        const std::string rung = argv[1];
        std::ifstream ciphertext(argv[2]);
        const Panel panel(ciphertext);
        const std::array<Model, 2> models{Model(argv[3]), Model(argv[4])};
        const double started = cpu();
        std::cout << std::setprecision(12);
        if (rung == "a") {
            std::ifstream file(argv[5]);
            const auto key = read_key(file);
            const int lang = fit<true, false>(panel, models[0], key).value <
                             fit<true, false>(panel, models[1], key).value;
            std::cout << "{\"selected\":";
            candidate_json(panel, models[lang], {key, 0.0, lang}, true);
            std::cout << ",\"cpu_seconds\":" << cpu() - started << "}\n";
            return 0;
        }
        if ((rung != "c" || argc != 7) && (rung != "b" || argc != 8))
            throw std::runtime_error("expected budget, seed and, for rung b only, the space move");
        const double budget = std::stod(argv[5]);
        if (budget < 0.2)
            throw std::runtime_error("CPU budget too short");
        const auto seed = std::stoull(argv[6]);
        Deck supplied;
        if (rung == "b") {
            std::ifstream row(argv[7]);
            for (int& p : supplied)
                row >> p;
            const auto original = identity();
            auto ordered = supplied;
            std::sort(ordered.begin(), ordered.end());
            if (!row || ordered != original || std::inner_product(
                    supplied.begin(), supplied.end(), original.begin(), 0,
                    std::plus<>(), std::not_equal_to<>()) != Width)
                throw std::runtime_error("invalid supplied space row");
        }
        const auto search = solve(panel, models, rung == "b" ? &supplied : nullptr, budget, seed);
        std::cout << "{\"selected\":";
        const auto& chosen = search.replayable.value >= 0 ? search.replayable : search.best;
        candidate_json(panel, models[chosen.language], chosen, true);
        std::cout << ",\"best_score\":" << search.best.value / panel.total_weight;
        std::cout << ",\"language_fits\":[";
        for (int lang = 0; lang < 2; ++lang) {
            if (lang)
                std::cout << ",";
            std::cout << "{\"warm_best\":";
            candidate_json(panel, models[lang], search.warm_best[lang], false);
            std::cout << ",\"physical_best\":";
            candidate_json(panel, models[lang], search.exact_best[lang], true);
            std::cout << ",\"warm_counts\":";
            counts_json(search.warm[lang]);
            std::cout << ",\"physical_counts\":";
            counts_json(search.exact[lang]);
            std::cout << "}";
        }
        std::cout << "],\"cpu_seconds\":" << search.cpu_seconds << "}\n";
    } catch (const std::exception& error) {
        std::cerr << error.what() << "\n";
        return 1;
    }
}
