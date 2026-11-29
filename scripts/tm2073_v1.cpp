// Puzzle reader for a space move and one additional moving letter.
#include <optional>
#include <sstream>
#include <tuple>

// Reuse the archived search and packet machinery. Its standalone entry
// point is never called, so suppress the implicit-main-return diagnostic.
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wreturn-type"
#define main archived_separator_main
#include "dr2012_v1.cpp"
#undef main
#pragma clang diagnostic pop

namespace {
constexpr int FullHorizon = 136;
constexpr double NamingReserve = 18;
constexpr int SizeMin[2] = {8, 4};
constexpr int SizeMax[2] = {16, 12};

struct Move {
    Deck push = identity(), pull = identity();
    int size = 0;

    void exchange(int a, int b) {
        size -= (push[a] != a) + (push[b] != b);
        std::swap(push[a], push[b]);
        size += (push[a] != a) + (push[b] != b);
        pull[push[a]] = a;
        pull[push[b]] = b;
    }
};

struct Hypothesis {
    std::array<Move, 2> moves;
    std::array<int, 2> sites{};
};

struct Pair {
    std::array<int, 2> sites{};
    Mask required{};
    int depth = 0, distinct = 0, single_depth = 0;
};

struct Path {
    Text sites{};
    Deck counts{}, weights{};
};

struct Fit {
    Mask bank{};
    int weighted = 0, coverage = 0, distinct = 0;
};

struct Candidate {
    Hypothesis hypothesis;
    int coverage = 0, weighted = 0;
    bool present = false;
};

class TwoMover {
    const Packet& packet;
    const Deck reset, initial;
    std::mt19937_64 rng;
    const double start, cap, deadline;
    double elapsed = 0, awake = 0;
    std::vector<Pair> pairs;
    Candidate best;
    std::vector<Candidate> pair_best;
    uint64_t proposals = 0, evaluated = 0, repairs = 0, repair_accepted = 0;
    int epochs = 0, max_prefix_coverage = 0, full_pairs = 0;
    bool exact = false, searching = false;
    Bank exact_bank{};
    Hypothesis exact_hypothesis;

    int pick(int n) { return static_cast<int>(rng() % static_cast<unsigned>(n)); }
    double uniform() { return static_cast<double>(rng() >> 11) * 0x1p-53; }

    bool tick() {
        elapsed = seconds(CLOCK_PROCESS_CPUTIME_ID) - start;
        awake = seconds(CLOCK_UPTIME_RAW);
        return elapsed < (searching ? cap - NamingReserve : cap) && awake < deadline;
    }

    static int slots(const Mask& m) { return std::count(m.begin(), m.end(), true); }

    // On the cycle cut at a mandatory site, earliest available positions give a
    // maximum-cardinality extension of the already mandatory sites.
    static bool extend(Mask& must, int space, std::array<int, 2> forbidden = {-1, -1}) {
        int count = slots(must);
        if (count > Letters) return false;
        for (int p = 0; p < N; ++p)
            if (must[p] && (must[mod(p + 1)] || p == forbidden[0] || p == forbidden[1]))
                return false;
        for (int d = 2; d <= N - 2 && count < Letters; ++d) {
            int p = mod(space + d);
            if (p != forbidden[0] && p != forbidden[1] && !must[p] &&
                !must[mod(p - 1)] && !must[mod(p + 1)]) {
                must[p] = true;
                ++count;
            }
        }
        return count == Letters;
    }

    void screen() {
        Text straight{};
        Deck single_depth{};
        for (int line = 0; line < Lines; ++line) {
            int start_line = packet.bounds[line], end = packet.bounds[line + 1];
            Mask observed{};
            for (int i = start_line; i < end; ++i) {
                int p = mod(initial[packet.glyphs[i]] - (i - start_line) % N);
                straight[i] = p;
                if (!observed[p]) {
                    observed[p] = true;
                    single_depth[p] += i - start_line + 1;
                }
            }
            for (int p = 0; p < N; ++p)
                if (!observed[p]) single_depth[p] += end - start_line;
        }
        for (int a = 0; a < N; ++a) {
            for (int b = a + 1; b < N; ++b) {
                Pair pair;
                pair.required[a] = pair.required[b] = true;
                int depth = 0;
                bool viable = !pair.required[mod(a + 1)] && !pair.required[mod(a - 1)];
                for (int line = 0; viable && line < Lines; ++line) {
                    for (int i = packet.bounds[line]; i < packet.bounds[line + 1]; ++i) {
                        int p = straight[i];
                        ++depth;
                        if (pair.required[mod(p - 1)] || pair.required[mod(p + 1)]) {
                            viable = false;
                            break;
                        }
                        pair.required[p] = true;
                        if (p == a || p == b) break;
                    }
                }
                if (!viable) continue;
                auto complete = pair.required;
                if (!extend(complete, a)) continue;
                pair.depth = depth;
                pair.distinct = slots(pair.required);
                for (auto order : {std::array<int, 2>{a, b}, std::array<int, 2>{b, a}}) {
                    pair.sites = order;
                    pair.single_depth = single_depth[order[0]];
                    pairs.push_back(pair);
                }
            }
        }
        std::stable_sort(pairs.begin(), pairs.end(), [](const Pair& a, const Pair& b) {
            return std::tuple{a.distinct, a.depth, a.single_depth} >
                   std::tuple{b.distinct, b.depth, b.single_depth};
        });
        pair_best.resize(pairs.size());
        std::cout << "pairs " << pairs.size() << '\n';
        for (const Pair& pair : pairs)
            std::cout << "pair " << pair.sites[0] << ' ' << pair.sites[1] << ' '
                      << pair.distinct << ' ' << pair.depth << '\n';
    }

    std::array<int, 2> forbidden(const Hypothesis& h) const {
        return {h.moves[0].push[mod(h.sites[0] - 1)], h.moves[1].push[mod(h.sites[1] - 1)]};
    }

    bool prelude_legal(const Hypothesis& h, const Pair& pair) const {
        auto f = forbidden(h);
        return !pair.required[f[0]] && !pair.required[f[1]];
    }

    Path trace_pair(const Hypothesis& h, int horizon) const {
        std::array<Deck, 2> source{}, target{};
        std::array<int, 2> k{};
        for (int m = 0; m < 2; ++m) {
            for (int p = 0; p < N; ++p) {
                int to = h.moves[m].push[p];
                if (to == p) continue;
                source[m][k[m]] = p;
                target[m][k[m]++] = to;
            }
        }
        Path path;
        for (int line = 0; line < Lines; ++line) {
            Deck deck = reset, at = initial;
            int offset = packet.bounds[line], end = std::min(packet.bounds[line + 1], offset + horizon);
            int t = 0;
            for (int i = offset; i < end; ++i) {
                int p = mod(at[packet.glyphs[i]] - t);
                path.sites[i] = p;
                ++path.counts[p];
                path.weights[p] += i - offset < 16 ? 6 : i - offset < 36 ? 5 : 4;
                t = mod(t + 1);
                int m = p == h.sites[0] ? 0 : p == h.sites[1] ? 1 : -1;
                if (m < 0) continue;
                std::array<int, SizeMax[0]> cards{};
                for (int j = 0; j < k[m]; ++j) cards[j] = deck[mod(source[m][j] + t)];
                for (int j = 0; j < k[m]; ++j) {
                    int to = mod(target[m][j] + t);
                    deck[to] = cards[j];
                    at[cards[j]] = to;
                }
            }
        }
        return path;
    }

    Fit fit(const Hypothesis& h, const Pair& pair, const Path& path) const {
        // Optimize a separated bank, then trim the lowest-weight optional
        // sites if the path optimum is larger than the 27-site bank.
        constexpr int Required = 8 * Cells;
        const auto f = forbidden(h);
        int space = h.sites[0];
        std::array<int, N> dp{};
        Mask selected{};
        for (int d = 2; d <= N - 2; ++d) {
            int p = mod(space + d);
            int value = path.weights[p] + (pair.required[p] ? Required : 0);
            int use = dp[d - 2] + value;
            selected[d] = p != f[0] && p != f[1] && use > dp[d - 1];
            dp[d] = selected[d] ? use : dp[d - 1];
        }
        Fit result;
        result.bank[space] = true;
        result.weighted = dp[N - 2] - (pair.distinct - 1) * Required + path.weights[space];
        for (int d = N - 2; d >= 2; --d) {
            if (selected[d]) {
                result.bank[mod(space + d)] = true;
                --d;
            }
        }
        Deck optional_sites;
        int occupied = 0, optional = 0;
        for (int p = 0; p < N; ++p) {
            if (!result.bank[p]) continue;
            ++occupied;
            result.coverage += path.counts[p];
            result.distinct += path.counts[p] != 0;
            if (!pair.required[p]) optional_sites[optional++] = p;
        }
        if (occupied > Letters) {
            int drop = occupied - Letters;
            auto last = optional_sites.begin() + optional;
            if (drop < optional)
                std::nth_element(optional_sites.begin(), optional_sites.begin() + drop, last,
                                 [&](int a, int b) { return path.weights[a] < path.weights[b]; });
            for (int i = 0; i < drop; ++i) {
                int p = optional_sites[i];
                result.bank[p] = false;
                result.coverage -= path.counts[p];
                result.distinct -= path.counts[p] != 0;
                result.weighted -= path.weights[p];
            }
        }
        return result;
    }

    bool propose_edge(Hypothesis& h, const Path& path, const Fit& fit, int horizon) {
        int i = 0, offset = 0;
        bool found = false;
        int start_line = pick(Lines);
        for (int l = 0; l < Lines && !found; ++l) {
            int line = (start_line + l) % Lines;
            offset = packet.bounds[line];
            int end = std::min(packet.bounds[line + 1], offset + horizon);
            int skip = pick(5) == 0 ? pick(4) : 0;
            for (i = offset + 1; i < end; ++i) {
                if (!fit.bank[path.sites[i]] && skip-- <= 0) {
                    found = true;
                    break;
                }
            }
        }
        if (!found) return false;
        int wanted = pick(N);
        while (!fit.bank[wanted]) wanted = pick(N);
        int limit = 0;
        for (int j = offset; j < i; ++j)
            limit += path.sites[j] == h.sites[0] || path.sites[j] == h.sites[1];
        if (!limit) return false;
        int after = pick(4) ? pick(std::min(limit, 5)) : pick(limit);
        // Undo later recorded actions for both the observed glyph and its
        // proposed reader. At the selected action, force the resulting edge.
        int t = (i - offset) % N;
        int actual = mod(path.sites[i] + t), target = mod(wanted + t);
        for (int j = i - 1; j >= offset; --j) {
            int p = path.sites[j];
            int m = p == h.sites[0] ? 0 : p == h.sites[1] ? 1 : -1;
            if (m >= 0) {
                Move& move = h.moves[m];
                int from = move.pull[mod(actual - t)], to = mod(target - t);
                if (after-- == 0) {
                    move.exchange(from, move.pull[to]);
                    return true;
                }
                actual = mod(from + t);
                target = mod(move.pull[to] + t);
            }
            t = mod(t - 1);
        }
        return false;
    }

    struct EdgeVote {
        int mover, source, target, votes;
    };

    std::vector<EdgeVote> shared_repairs(const Hypothesis& h, const Path& path,
                                         const Fit& value, int horizon) const {
        // Pool independent conflicts before testing a shared permutation edge.
        // Repeated opening cells can vote once for the same glyph and clock.
        std::array<std::array<Deck, N>, 2> votes{};
        std::array<Mask, FullHorizon> voted{};
        for (int line = 0; line < Lines; ++line) {
            const int offset = packet.bounds[line];
            const int end = std::min(packet.bounds[line + 1], offset + horizon);
            int misses = 0;
            for (int i = offset + 1; i < end && misses < 6; ++i) {
                const int g = packet.glyphs[i], clock = i - offset;
                const int site = path.sites[i];
                if (value.bank[site] || voted[clock][g]) continue;
                voted[clock][g] = true;
                ++misses;
                int t = clock % N, actual = mod(site + t);
                Deck targets;
                int size = 0;
                for (int p = 0; p < N; ++p)
                    if (value.bank[p]) targets[size++] = mod(p + t);
                int actions = 0;
                for (int j = i - 1; j >= offset && actions < 6; --j) {
                    int p = path.sites[j];
                    int m = p == h.sites[0] ? 0 : p == h.sites[1] ? 1 : -1;
                    if (m >= 0) {
                        const Move& row = h.moves[m];
                        int from = row.pull[mod(actual - t)];
                        for (int k = 0; k < size; ++k) {
                            int to = mod(targets[k] - t);
                            votes[m][from][to] += actions < 2 ? 2 : 1;
                            targets[k] = mod(row.pull[to] + t);
                        }
                        actual = mod(from + t);
                        ++actions;
                    }
                    t = mod(t - 1);
                }
            }
        }
        std::vector<EdgeVote> order;
        for (int m = 0; m < 2; ++m)
            for (int from = 0; from < N; ++from)
                for (int to = 0; to < N; ++to)
                    if (votes[m][from][to] >= 3 && h.moves[m].push[from] != to)
                        order.push_back({m, from, to, votes[m][from][to]});
        size_t kept = std::min<size_t>(64, order.size());
        std::partial_sort(order.begin(), order.begin() + kept, order.end(),
                          [](const EdgeVote& a, const EdgeVote& b) { return a.votes > b.votes; });
        order.resize(kept);
        return order;
    }

    bool scoped_widths(const Hypothesis& h, bool grow) const {
        for (int m = 0; m < 2; ++m)
            if (h.moves[m].size > SizeMax[m] || (!grow && h.moves[m].size < SizeMin[m])) return false;
        return true;
    }

    Hypothesis fresh(const Pair& pair, bool grow,
                     const std::optional<std::pair<int, Move>>& single = {}) {
        Hypothesis h;
        h.sites = pair.sites;
        if (grow) return h;
        do {
            for (int m = 0; m < 2; ++m) {
                Move& row = h.moves[m];
                row = Move{};
                if (m == 0 && single && single->first == pair.sites[0] &&
                    SizeMin[0] <= single->second.size && single->second.size <= SizeMax[0] &&
                    !pair.required[single->second.push[mod(pair.sites[0] - 1)]]) {
                    row = single->second;
                    continue;
                }
                Deck support = identity();
                int size = SizeMin[m] + pick(SizeMax[m] - SizeMin[m] + 1);
                for (int i = 0; i < size; ++i) std::swap(support[i], support[i + pick(N - i)]);
                for (int i = 1; i < size; ++i) row.exchange(support[0], support[i]);
            }
        } while (!prelude_legal(h, pair));
        return h;
    }

    void mutate_row(Move& row) {
        Deck active;
        int n = 0;
        for (int i = 0; i < N; ++i) if (row.push[i] != i) active[n++] = i;
        if (n == 0) {
            int a = pick(N);
            row.exchange(a, mod(a + 1 + pick(N - 1)));
            return;
        }
        int a = active[pick(n)], b = active[pick(n)], arm = pick(100);
        if (arm < 60) {
            int outside = pick(N);
            while (row.push[outside] != outside) outside = pick(N);
            if (arm < 40) row.exchange(row.pull[a], outside);
            if (arm < 27) row.exchange(a, outside);
            else if (arm >= 40) row.exchange(a, row.pull[a]);
        } else {
            row.exchange(a, b);
            if (arm >= 90) row.exchange(a, active[pick(n)]);
        }
    }

    bool record(int pair_index, const Hypothesis& h, const Path& path, const Fit& result) {
        Candidate& record = pair_best[pair_index];
        if (!record.present) ++full_pairs;
        if (!record.present || result.weighted > record.weighted)
            record = {h, result.coverage, result.weighted, true};
        if (!best.present || std::pair{result.coverage, result.weighted} >
                             std::pair{best.coverage, best.weighted})
            best = {h, result.coverage, result.weighted, true};
        if (result.coverage < Cells || result.distinct > Letters ||
            h.moves[0].size < SizeMin[0] || h.moves[1].size < SizeMin[1])
            return false;
        Mask required{};
        required[h.sites[0]] = required[h.sites[1]] = true;
        for (int p = 0; p < N; ++p) required[p] |= path.counts[p] != 0;
        if (!extend(required, h.sites[0], forbidden(h))) return false;
        int extra_fires = path.counts[h.sites[1]];
        if (extra_fires < 20) return false;
        exact_hypothesis = h;
        int a = 0;
        for (int p = 0; p < N; ++p)
            if (required[p] && p != h.sites[0]) exact_bank[a++] = p;
        exact_bank[Space] = h.sites[0];
        exact = true;
        return true;
    }

    void epoch(int pair_index, Hypothesis current, int horizon, double span, bool progressive, bool grow) {
        ++epochs;
        const Pair& pair = pairs[pair_index];
        const double opening = elapsed;
        auto path = trace_pair(current, horizon);
        auto value = fit(current, pair, path);
        if (horizon == FullHorizon && record(pair_index, current, path, value)) return;
        for (int pass = 0; pass < 3 && span >= 4 && tick(); ++pass) {
            const auto candidates = shared_repairs(current, path, value, horizon);
            Hypothesis best_repair = current;
            Path best_path = path;
            Fit best_fit = value;
            for (auto [m, from, to, votes] : candidates) {
                (void)votes;
                ++proposals;
                ++repairs;
                Hypothesis trial = current;
                Move& row = trial.moves[m];
                row.exchange(from, row.pull[to]);
                if (!scoped_widths(trial, grow) || !prelude_legal(trial, pair)) continue;
                ++evaluated;
                auto trial_path = trace_pair(trial, horizon);
                auto trial_fit = fit(trial, pair, trial_path);
                if (horizon == FullHorizon && record(pair_index, trial, trial_path, trial_fit)) return;
                if (trial_fit.weighted > best_fit.weighted) {
                    best_repair = trial;
                    best_path = trial_path;
                    best_fit = trial_fit;
                }
            }
            if (best_fit.weighted <= value.weighted) break;
            ++repair_accepted;
            current = best_repair;
            path = best_path;
            value = best_fit;
        }
        while (!exact && tick() && elapsed < opening + span) {
            double phase = (elapsed - opening) / span;
            int next_horizon = progressive ? (phase < .27 ? 20 : phase < .54 ? 40 :
                                              phase < .77 ? 76 : FullHorizon) : horizon;
            if (next_horizon != horizon) {
                horizon = next_horizon;
                path = trace_pair(current, horizon);
                value = fit(current, pair, path);
            }
            const double temp = (horizon <= 40 ? 36 : 62) * std::pow(.025, phase);
            for (int i = 0; i < 96 && !exact; ++i) {
                ++proposals;
                Hypothesis trial = current;
                bool repair = pick(100) < 36 && propose_edge(trial, path, value, horizon);
                if (repair) ++repairs;
                else mutate_row(trial.moves[pick(100) < 56 ? 0 : 1]);
                if (!scoped_widths(trial, grow) || !prelude_legal(trial, pair)) continue;
                ++evaluated;
                auto trial_path = trace_pair(trial, horizon);
                auto trial_fit = fit(trial, pair, trial_path);
                if (horizon == FullHorizon && record(pair_index, trial, trial_path, trial_fit)) break;
                if (horizon < FullHorizon) max_prefix_coverage = std::max(max_prefix_coverage, trial_fit.coverage);
                int delta = trial_fit.weighted - value.weighted;
                if (delta >= 0 || uniform() < std::exp(delta / temp)) {
                    current = trial;
                    path = trial_path;
                    value = trial_fit;
                    if (repair) ++repair_accepted;
                }
            }
        }
        if (!exact && horizon != FullHorizon && tick()) {
            path = trace_pair(current, FullHorizon);
            record(pair_index, current, path, fit(current, pair, path));
        }
    }

    void print_hypothesis(const char* label, const Hypothesis& h, int coverage) {
        std::cout << label << ' ' << coverage << ' ' << h.sites[0] << ' ' << h.sites[1]
                  << ' ' << h.moves[0].size << ' ' << h.moves[1].size << '\n';
        for (const Move& move : h.moves) {
            for (int p : move.pull) std::cout << p << ' ';
            std::cout << '\n';
        }
    }

    void name() {
        const Path path = trace_pair(exact_hypothesis, FullHorizon);
        Trace named_path;
        named_path.sites = path.sites;
        double best_score = -1.e100;
        int best_lang = -1;
        Bank selected{};
        Key naming{};
        for (int lang = 0; lang < 2; ++lang) {
            for (int restart = 0; restart < 12 && tick(); ++restart) {
                auto bank = exact_bank;
                if (restart % 3 == 0) {
                    std::sort(bank.begin(), bank.begin() + Space, [&](int a, int b) {
                        return std::pair{path.counts[a], -a} > std::pair{path.counts[b], -b};
                    });
                    int index = 0;
                    for (int a : packet.frequency[lang])
                        if (a != Space) naming.readers[a] = bank[index++];
                    naming.readers[Space] = bank[Space];
                } else {
                    naming.readers = best_lang == lang && restart % 3 == 1 ? selected : bank;
                    if (restart % 3 == 2 || best_lang != lang)
                        std::shuffle(naming.readers.begin(), naming.readers.begin() + Space, rng);
                }
                auto value = score(packet, naming, named_path, Cells, lang);
                for (int step = 0; step <= 50000; ++step) {
                    if (value.letters > best_score) {
                        best_score = value.letters;
                        best_lang = lang;
                        selected = naming.readers;
                    }
                    if (step % 128 == 0 && !tick()) break;
                    const int a = pick(Space), b = pick(Space);
                    std::swap(naming.readers[a], naming.readers[b]);
                    const auto trial = score(packet, naming, named_path, Cells, lang);
                    const double temp = 90 * std::pow(.003, step / 50000.0);
                    if (trial.letters >= value.letters ||
                        uniform() < std::exp((trial.letters - value.letters) / temp))
                        value = trial;
                    else std::swap(naming.readers[a], naming.readers[b]);
                }
            }
        }
        if (best_lang < 0) return;
        print_hypothesis("witness", exact_hypothesis, Cells);
        std::cout << "names " << best_lang << ' ' << best_score << ' ';
        for (int site : selected) std::cout << site << ' ';
        std::cout << '\n';
    }

public:
    TwoMover(const Packet& p, const Deck& deck, uint64_t seed, double began, double limit, double end)
        : packet(p), reset(deck), initial(inverse(deck)), rng(seed), start(began), cap(limit), deadline(end) {}

    void audit(const Hypothesis& h, const Bank& readers) {
        Mask required{};
        for (int p : readers) required[p] = true;
        auto f = forbidden(h);
        if (slots(required) != Letters || !extend(required, h.sites[0], f))
            throw std::runtime_error("illegal supplied bank");
        auto path = trace_pair(h, FullHorizon);
        Deck names;
        names.fill(Unknown);
        for (int a = 0; a < Letters; ++a) names[readers[a]] = a;
        screen();
        bool survived = std::any_of(pairs.begin(), pairs.end(),
                                    [&](const Pair& pair) { return pair.sites == h.sites; });
        std::cout << "audit " << survived << '\n';
        for (int p : path.sites) std::cout << names[p] << ' ';
        std::cout << '\n';
    }

    void run(const std::optional<std::pair<int, Move>>& single) {
        screen();
        searching = true;
        tick();
        const double left = std::max(0.0, cap - NamingReserve - elapsed);
        const double scout = std::min(1.0, .24 * left / std::max<size_t>(1, pairs.size()));
        for (int i = 0; i < static_cast<int>(pairs.size()) && !exact && tick(); ++i) {
            epoch(i, fresh(pairs[i], false, single), 20, .60 * scout, true, false);
            if (!exact && tick()) epoch(i, fresh(pairs[i], true), 20, .40 * scout, true, true);
        }
        std::vector<int> ranked(pairs.size());
        std::iota(ranked.begin(), ranked.end(), 0);
        for (int cycle = 0; !pairs.empty() && !exact && tick(); ++cycle) {
            std::stable_sort(ranked.begin(), ranked.end(), [&](int a, int b) {
                return pair_best[a].weighted > pair_best[b].weighted;
            });
            int pool = std::min(static_cast<int>(ranked.size()), 12 + cycle / 12);
            int which = cycle % 8 == 7 ? pick(static_cast<int>(ranked.size())) :
                        cycle % 8 < 4 ? cycle % std::min(4, pool) : pick(pool);
            int pair_index = ranked[which];
            bool warm = cycle % 5 != 4 && pair_best[pair_index].present;
            bool grow = cycle % 7 < 3 || (warm &&
                (pair_best[pair_index].hypothesis.moves[0].size < SizeMin[0] ||
                 pair_best[pair_index].hypothesis.moves[1].size < SizeMin[1]));
            auto initial_key = warm ? pair_best[pair_index].hypothesis :
                                      fresh(pairs[pair_index], grow, single);
            epoch(pair_index, initial_key, warm ? FullHorizon : 20,
                  warm ? 8.0 : 4.0, !warm, grow);
        }
        searching = false;
        if (exact) name();
        tick();
        if (best.present) print_hypothesis("best", best.hypothesis, best.coverage);
        for (size_t i = 0; i < pairs.size(); ++i) {
            if (pair_best[i].present)
                std::cout << "pairresult " << pairs[i].sites[0] << ' ' << pairs[i].sites[1] << ' '
                          << pair_best[i].coverage << ' ' << pair_best[i].weighted << '\n';
        }
        std::cout << "tmstats " << elapsed << ' ' << proposals << ' ' << evaluated << ' '
                  << repairs << ' ' << repair_accepted << ' ' << epochs << ' '
                  << max_prefix_coverage << ' ' << full_pairs << ' ' << exact << '\n';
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
        double start = seconds(CLOCK_PROCESS_CPUTIME_ID), cap = 0, deadline = 0;
        int mode = 0;
        uint64_t seed = 0;
        Key key;
        std::cin >> mode >> key.advance >> seed >> cap >> deadline;
        Deck physical;
        for (int& glyph : physical) std::cin >> glyph;
        if (!std::cin || (mode != 1 && mode != 3) || !permutation(physical) ||
            key.advance < 1 || key.advance >= N)
            throw std::runtime_error("initial deck or mode");
        for (int i = 0; i < N; ++i) key.reset[i] = physical[i * key.advance % N];
        Packet packet;
        packet.read_bodies();
        for (int lang = 0; lang < 2; ++lang) packet.read_model(argv[lang + 1], lang);
        TwoMover reader(packet, key.reset, seed, start, cap, deadline);
        if (mode == 3) {
            Bank readers;
            for (int& p : readers) std::cin >> p;
            for (int p : readers)
                if (p < 0 || p >= N) throw std::runtime_error("audit reader site");
            int second = -1;
            std::cin >> second;
            if (second < 0 || second >= Space) throw std::runtime_error("audit mover");
            Hypothesis h;
            h.sites = {readers[Space], readers[second]};
            for (Move& row : h.moves) {
                for (int& p : row.pull) std::cin >> p;
                if (!std::cin || !permutation(row.pull)) throw std::runtime_error("audit row");
                row.push = inverse(row.pull);
                row.size = width(row.push);
            }
            reader.audit(h, readers);
            return 0;
        }

        // Retain the archived size-16 entry path for single-mover sheets. A
        // partial one-mover candidate can warm-start its space-site branches.
        std::ostringstream old_output;
        auto* previous = std::cout.rdbuf(old_output.rdbuf());
        try {
            Search single(packet, key, seed, start, std::min(125.0, cap * .22), deadline);
            single.run(key);
        } catch (...) {
            std::cout.rdbuf(previous);
            throw;
        }
        std::cout.rdbuf(previous);
        const std::string report = old_output.str();
        std::cout << report;
        if (report.find("\nexact ") != std::string::npos) return 0;

        std::optional<std::pair<int, Move>> seed_move;
        if (auto position = report.find("\ncoverage "); position != std::string::npos) {
            std::istringstream best(report.substr(position + 1));
            std::string score_line;
            std::getline(best, score_line);
            Deck old_reset;
            Bank old_bank;
            Move row;
            for (int& p : old_reset) best >> p;
            for (int& p : old_bank) best >> p;
            for (int& p : row.pull) best >> p;
            if (!best || old_reset != key.reset) throw std::runtime_error("archived coverage key");
            row.push = inverse(row.pull);
            row.size = width(row.push);
            seed_move = std::pair{old_bank[Space], row};
        }
        std::cout << "two-mover\n";
        reader.run(seed_move);
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
