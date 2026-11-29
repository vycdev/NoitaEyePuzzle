// Portfolio reader for a space move and one additional moving letter.
#include <optional>
#include <unordered_set>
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
constexpr int SearchWidth = 16;
constexpr int SitePortfolio = 64;
constexpr int PrefixWidth = 6;
constexpr int FirstHorizon = 24;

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

struct Prefix {
    int covered = 0;
    std::array<int, 3> conflicts{-1, -1, -1};
};

struct PrefixBranch {
    Hypothesis hypothesis;
    int depth = 0, score = 0;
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
    std::array<int, N> site_rank{};
    std::vector<std::vector<PrefixBranch>> prefixes;
    std::vector<std::unordered_set<uint64_t>> expanded;
    std::vector<int> active_pairs, prefix_turns, full_turns, pair_coverage;
    std::vector<int> timeline;
    Text starts{}, clocks{};
    uint64_t prefix_trials = 0, equal_prefix_alternatives = 0;
    int completed_roles = 0, reversed_only = 0, full_without_roles = 0;
    uint64_t proposals = 0, evaluated = 0, repairs = 0, repair_accepted = 0;
    int epochs = 0, max_prefix_coverage = 0, full_pairs = 0;
    bool exact = false, searching = false;
    std::vector<std::pair<Hypothesis, Bank>> witnesses;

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
                pair.sites = {a, b};
                pair.single_depth = std::max(single_depth[a], single_depth[b]);
                pairs.push_back(pair);
            }
        }
        std::stable_sort(pairs.begin(), pairs.end(), [](const Pair& a, const Pair& b) {
            return std::tuple{a.distinct, a.depth, a.single_depth} >
                   std::tuple{b.distinct, b.depth, b.single_depth};
        });
        int count = 0;
        for (const Pair& pair : pairs)
            for (int p : pair.sites)
                if (!site_rank[p]) site_rank[p] = ++count;
        for (int i = 0; i < static_cast<int>(pairs.size()); ++i) {
            const auto& p = pairs[i].sites;
            if (std::min(site_rank[p[0]], site_rank[p[1]]) <= SitePortfolio)
                active_pairs.push_back(i);
        }
        for (int t = 0; t < FullHorizon; ++t)
            for (int line = 0; line < Lines; ++line) {
                int offset = packet.bounds[line], i = offset + t;
                if (i >= packet.bounds[line + 1]) continue;
                timeline.push_back(i);
                starts[i] = offset;
                clocks[i] = t;
            }
        pair_best.resize(pairs.size());
        prefixes.resize(pairs.size());
        expanded.resize(pairs.size());
        prefix_turns.resize(pairs.size());
        full_turns.resize(pairs.size());
        pair_coverage.resize(pairs.size());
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
                std::array<int, SearchWidth> cards{};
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

    static bool within_search_width(const Hypothesis& h) {
        return h.moves[0].size <= SearchWidth && h.moves[1].size <= SearchWidth;
    }

    Hypothesis fresh(const Pair& pair, bool sparse,
                     const std::optional<std::pair<int, Move>>& single = {}) {
        Hypothesis h;
        h.sites = pair.sites;
        if (sparse) return h;
        do {
            for (int m = 0; m < 2; ++m) {
                Move& row = h.moves[m];
                row = Move{};
                if (single && single->first == pair.sites[m] &&
                    single->second.size <= SearchWidth &&
                    !pair.required[single->second.push[mod(pair.sites[m] - 1)]]) {
                    row = single->second;
                    continue;
                }
                Deck support = identity();
                int size = 4 + pick(SearchWidth - 3);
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

    // Fill a role's missing width using a cycle on untouched fixed points.
    // A read depends only on the source edges traversed by its observed card.
    std::array<Mask, 2> used_sources(const Hypothesis& h, const Path& path) const {
        std::array<Mask, 2> used{};
        for (int i = 0; i < Cells; ++i) {
            int t = clocks[i] % N, pos = mod(path.sites[i] + t);
            for (int j = i - 1; j >= starts[i]; --j) {
                int p = path.sites[j];
                int m = p == h.sites[0] ? 0 : p == h.sites[1] ? 1 : -1;
                if (m >= 0) {
                    int from = h.moves[m].pull[mod(pos - t)];
                    used[m][from] = true;
                    pos = mod(from + t);
                }
                t = mod(t - 1);
            }
        }
        for (int m = 0; m < 2; ++m) used[m][mod(h.sites[m] - 1)] = true;
        return used;
    }

    static bool complete_row(Move& row, const Mask& used, int role) {
        if (row.size > SizeMax[role]) return false;
        if (row.size >= SizeMin[role]) return true;
        int needed = SizeMin[role] - row.size;
        int fixed = -1;
        if (needed == 1) {
            for (int p = 0; p < N; ++p)
                if (!used[p] && row.push[p] != p) {
                    fixed = p;
                    break;
                }
            if (fixed < 0) needed = 2;
        }
        if (row.size + needed > SizeMax[role]) return false;
        Deck options;
        int count = 0;
        for (int p = 0; p < N; ++p)
            if (!used[p] && row.push[p] == p) options[count++] = p;
        if (count < needed) return false;
        if (fixed >= 0) row.exchange(fixed, options[0]);
        else
            for (int i = 1; i < needed; ++i) row.exchange(options[0], options[i]);
        return true;
    }

    bool physical_replay(const Hypothesis& h, const Path& path) const {
        for (int line = 0; line < Lines; ++line) {
            Deck deck = reset;
            for (int i = packet.bounds[line]; i < packet.bounds[line + 1]; ++i) {
                int p = path.sites[i];
                if (deck[p] != packet.glyphs[i]) return false;
                std::rotate(deck.begin(), deck.begin() + 1, deck.end());
                int mover = p == h.sites[0] ? 0 : p == h.sites[1] ? 1 : -1;
                if (mover < 0) continue;
                Deck prior = deck;
                for (int j = 0; j < N; ++j) deck[j] = prior[h.moves[mover].pull[j]];
            }
        }
        return true;
    }

    bool record(int pair_index, const Hypothesis& h, const Path& path, const Fit& result) {
        Candidate& incumbent = pair_best[pair_index];
        pair_coverage[pair_index] = std::max(pair_coverage[pair_index], result.coverage);
        if (!incumbent.present) ++full_pairs;
        if (!incumbent.present || result.weighted > incumbent.weighted)
            incumbent = {h, result.coverage, result.weighted, true};
        if (!best.present || std::pair{result.coverage, result.weighted} >
                             std::pair{best.coverage, best.weighted})
            best = {h, result.coverage, result.weighted, true};
        if (result.coverage < Cells || result.distinct > Letters) return false;
        Mask required{};
        required[h.sites[0]] = required[h.sites[1]] = true;
        for (int p = 0; p < N; ++p) required[p] |= path.counts[p] != 0;
        if (!extend(required, h.sites[0], forbidden(h))) return false;

        const bool needs_completion = std::min(h.moves[0].size, h.moves[1].size) < SizeMin[0];
        const auto used = needs_completion ? used_sources(h, path) : std::array<Mask, 2>{};
        for (int first = 0; first < 2; ++first) {
            Hypothesis oriented = h;
            if (first) {
                std::swap(oriented.sites[0], oriented.sites[1]);
                std::swap(oriented.moves[0], oriented.moves[1]);
            }
            if (path.counts[oriented.sites[1]] < 20 ||
                !complete_row(oriented.moves[0], used[first], 0) ||
                !complete_row(oriented.moves[1], used[1 - first], 1) ||
                !physical_replay(oriented, path))
                continue;
            Bank bank;
            int a = 0;
            for (int p = 0; p < N; ++p)
                if (required[p] && p != oriented.sites[0]) bank[a++] = p;
            bank[Space] = oriented.sites[0];
            witnesses.emplace_back(oriented, bank);
        }
        completed_roles = static_cast<int>(witnesses.size());
        reversed_only += completed_roles == 1 && witnesses.front().first.sites[0] == h.sites[1];
        full_without_roles += completed_roles == 0;
        return exact = completed_roles != 0;
    }

    void epoch(int pair_index, Hypothesis current, int horizon, double span, bool progressive) {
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
                if (!within_search_width(trial) || !prelude_legal(trial, pair)) continue;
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
                else mutate_row(trial.moves[pick(2)]);
                if (!within_search_width(trial) || !prelude_legal(trial, pair)) continue;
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

    Prefix prefix(const Hypothesis& h, const Pair& pair, const Path& path, int horizon) const {
        auto blocked = forbidden(h);
        auto must = pair.required;
        Deck owner;
        owner.fill(-1);
        Prefix result;
        int distinct = pair.distinct;
        for (int i : timeline) {
            if (clocks[i] >= horizon) break;
            int p = path.sites[i], a = mod(p - 1), b = mod(p + 1);
            if (p == blocked[0] || p == blocked[1] || must[a] || must[b] || (!must[p] && distinct == Letters)) {
                result.conflicts = {i, owner[a], owner[b]};
                break;
            }
            if (owner[p] < 0) owner[p] = i;
            distinct += !must[p];
            must[p] = true;
            ++result.covered;
        }
        return result;
    }

    static uint64_t fingerprint(const Hypothesis& h) {
        uint64_t key = 14695981039346656037ULL;
        for (const Move& row : h.moves)
            for (int p : row.push) key = (key ^ static_cast<unsigned>(p)) * 1099511628211ULL;
        return key;
    }

    void prefix_epoch(int pair_index) {
        ++prefix_turns[pair_index];
        const Pair& pair = pairs[pair_index];
        auto& branches = prefixes[pair_index];
        if (branches.empty()) {
            Hypothesis h = fresh(pair, prefix_turns[pair_index] == 1);
            branches.push_back({h, 0, 0});
        }
        int selected = prefix_turns[pair_index] % 4 == 0 ?
                       pick(static_cast<int>(branches.size())) : 0;
        const auto parent = branches[selected];
        branches.erase(branches.begin() + selected);
        expanded[pair_index].insert(fingerprint(parent.hypothesis));
        const auto& h = parent.hypothesis;
        const int last_clock = parent.depth ? clocks[timeline[parent.depth - 1]] : 0;
        const int horizon = std::min(FullHorizon, std::max(FirstHorizon, last_clock + 8));
        const auto path = trace_pair(h, horizon);
        const auto pre = prefix(h, pair, path, horizon);
        const auto value = fit(h, pair, path);
        if (horizon == FullHorizon && record(pair_index, h, path, value)) return;
        if (pre.conflicts[0] < 0) {
            if (horizon < FullHorizon) branches.insert(branches.begin(), {h, pre.covered, value.weighted});
            return;
        }

        // Branch on edits to the observed card or its conflicting neighbor.
        // Keep equal-prefix alternatives as separate rows for later clocks.
        std::array<Mask, 2> visited{};
        std::vector<std::pair<int, int>> edits;
        for (int i : pre.conflicts) {
            if (i < 0) continue;
            int t = clocks[i] % N, pos = mod(path.sites[i] + t), taken = 0;
            for (int j = i - 1; j >= starts[i] && taken < 8; --j) {
                int p = path.sites[j];
                int m = p == h.sites[0] ? 0 : p == h.sites[1] ? 1 : -1;
                if (m >= 0) {
                    int from = h.moves[m].pull[mod(pos - t)];
                    if (!visited[m][from]) {
                        visited[m][from] = true;
                        edits.emplace_back(m, from);
                        ++taken;
                    }
                    pos = mod(from + t);
                }
                t = mod(t - 1);
            }
        }
        for (auto [m, from] : edits) {
            for (int to = 0; to < N; ++to) {
                if (to == h.moves[m].push[from]) continue;
                Hypothesis trial = h;
                Move& row = trial.moves[m];
                row.exchange(from, row.pull[to]);
                if (!within_search_width(trial) || !prelude_legal(trial, pair)) continue;
                ++prefix_trials;
                auto trial_path = trace_pair(trial, horizon);
                const auto next = prefix(trial, pair, trial_path, horizon);
                if (next.covered < pre.covered || (!branches.empty() && branches.size() == PrefixWidth &&
                   next.covered < branches.back().depth)) continue;
                const auto candidate_fit = fit(trial, pair, trial_path);
                if (horizon == FullHorizon && record(pair_index, trial, trial_path, candidate_fit)) return;
                const int support = trial.moves[0].size + trial.moves[1].size;
                const int score = candidate_fit.weighted - 9 * support;
                auto slot = std::lower_bound(branches.begin(), branches.end(),
                    std::pair{next.covered, score}, [](const PrefixBranch& a, const auto& b) {
                        return std::pair{a.depth, a.score} > b;
                    });
                if (slot == branches.end() && branches.size() == PrefixWidth) continue;
                const uint64_t key = fingerprint(trial);
                if (expanded[pair_index].contains(key) ||
                    std::any_of(branches.begin(), branches.end(), [&](const PrefixBranch& branch) {
                        return fingerprint(branch.hypothesis) == key;
                    })) continue;
                if (next.covered == pre.covered &&
                    std::all_of(timeline.begin(), timeline.begin() + pre.covered,
                                [&](int i) { return trial_path.sites[i] == path.sites[i]; }))
                    ++equal_prefix_alternatives;
                branches.insert(slot, {trial, next.covered, score});
                if (branches.size() > PrefixWidth) branches.pop_back();
            }
            if (!tick()) return;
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
        struct Naming {
            Path path;
            Trace trace{};
            std::array<Bank, 2> best{};
            std::array<double, 2> score{-1.e100, -1.e100};
        };
        std::vector<Naming> attempts(witnesses.size());
        for (size_t role = 0; role < attempts.size(); ++role) {
            auto& attempt = attempts[role];
            attempt.path = trace_pair(witnesses[role].first, FullHorizon);
            attempt.trace.sites = attempt.path.sites;
        }
        double best_score = -1.e100;
        int best_role = -1, best_lang = -1;
        for (int restart = 0; restart < 12 && tick(); ++restart) {
            for (size_t role = 0; role < attempts.size(); ++role) {
                auto& attempt = attempts[role];
                for (int lang = 0; lang < 2 && tick(); ++lang) {
                    auto bank = witnesses[role].second;
                    Key naming{};
                    if (restart % 3 == 0) {
                        std::sort(bank.begin(), bank.begin() + Space, [&](int a, int b) {
                            return std::pair{attempt.path.counts[a], -a} >
                                   std::pair{attempt.path.counts[b], -b};
                        });
                        int index = 0;
                        for (int a : packet.frequency[lang])
                            if (a != Space) naming.readers[a] = bank[index++];
                        naming.readers[Space] = bank[Space];
                    } else {
                        naming.readers = restart % 3 == 1 ? attempt.best[lang] : bank;
                        if (restart % 3 == 2)
                            std::shuffle(naming.readers.begin(), naming.readers.begin() + Space, rng);
                    }
                    auto value = score(packet, naming, attempt.trace, Cells, lang);
                    for (int step = 0; step <= 50000; ++step) {
                        if (value.letters > attempt.score[lang]) {
                            attempt.score[lang] = value.letters;
                            attempt.best[lang] = naming.readers;
                        }
                        if (value.letters > best_score) {
                            best_score = value.letters;
                            best_lang = lang;
                            best_role = static_cast<int>(role);
                        }
                        if (step % 128 == 0 && !tick()) break;
                        const int a = pick(Space), b = pick(Space);
                        std::swap(naming.readers[a], naming.readers[b]);
                        const auto trial = score(packet, naming, attempt.trace, Cells, lang);
                        const double temp = 90 * std::pow(.003, step / 50000.0);
                        if (trial.letters >= value.letters ||
                            uniform() < std::exp((trial.letters - value.letters) / temp))
                            value = trial;
                        else std::swap(naming.readers[a], naming.readers[b]);
                    }
                }
            }
        }
        if (best_role < 0) return;
        const auto& h = witnesses[best_role].first;
        print_hypothesis("witness", h, Cells);
        std::cout << "names " << best_lang << ' ' << best_score << ' ';
        for (int site : attempts[best_role].best[best_lang]) std::cout << site << ' ';
        std::cout << '\n';
    }

    void print_portfolio() const {
        std::cout << "portfolio " << SitePortfolio << ' ' << active_pairs.size();
        for (int rank : site_rank) std::cout << ' ' << rank;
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
                                    [&](const Pair& pair) {
                                        return pair.sites[0] == std::min(h.sites[0], h.sites[1]) &&
                                               pair.sites[1] == std::max(h.sites[0], h.sites[1]);
                                    });
        std::cout << "audit " << survived << '\n';
        for (int p : path.sites) std::cout << names[p] << ' ';
        std::cout << '\n';
    }

    void audit_completion(const Hypothesis& h) {
        screen();
        auto match = std::find_if(pairs.begin(), pairs.end(), [&](const Pair& pair) {
            return pair.sites[0] == std::min(h.sites[0], h.sites[1]) &&
                   pair.sites[1] == std::max(h.sites[0], h.sites[1]);
        });
        if (match == pairs.end() || !within_search_width(h) || !prelude_legal(h, *match))
            throw std::runtime_error("illegal completion audit input");
        const auto path = trace_pair(h, FullHorizon);
        record(static_cast<int>(match - pairs.begin()), h, path, fit(h, *match, path));
        std::cout << "completion " << witnesses.size();
        for (const auto& [candidate, bank] : witnesses) {
            (void)bank;
            std::cout << ' ' << candidate.sites[0] << ' ' << candidate.sites[1]
                      << ' ' << candidate.moves[0].size << ' ' << candidate.moves[1].size;
        }
        std::cout << '\n';
    }

    void opening_only() {
        screen();
        print_portfolio();
    }

    void run(const std::optional<std::pair<int, Move>>& single) {
        screen();
        print_portfolio();
        searching = true;
        tick();
        const double left = std::max(0.0, cap - NamingReserve - elapsed);
        const double scout = std::min(.60, .27 * left / std::max<size_t>(1, active_pairs.size()));
        for (int i : active_pairs) {
            if (exact || !tick()) break;
            prefix_epoch(i);
            if (!exact && tick()) prefix_epoch(i);
            if (!exact && tick()) epoch(i, fresh(pairs[i], false, single), 20, .65 * scout, true);
            if (!exact && tick()) epoch(i, fresh(pairs[i], true), 20, .35 * scout, true);
        }
        auto ranked = active_pairs;
        for (int cycle = 0; !ranked.empty() && !exact && tick(); ++cycle) {
            const bool use_prefix = cycle % 8 == 0 || cycle % 8 == 3;
            const bool explore = cycle % 8 == 7;
            auto priority = [&](int i) {
                if (use_prefix) {
                    int depth = prefixes[i].empty() ? 0 : prefixes[i].front().depth;
                    return 7 * depth - 5 * prefix_turns[i];
                }
                if (explore) return -full_turns[i];
                const auto& v = pair_best[i];
                return 4 * v.coverage + v.weighted - 90 * full_turns[i];
            };
            const int i = *std::max_element(ranked.begin(), ranked.end(),
                [&](int a, int b) { return priority(a) < priority(b); });
            if (use_prefix) {
                for (int trial = 0; trial < 12 && !exact && tick(); ++trial) prefix_epoch(i);
                if (!exact && !prefixes[i].empty() && tick())
                    epoch(i, prefixes[i].front().hypothesis, FullHorizon, 2.5, false);
            } else {
                const int turn = ++full_turns[i];
                bool warm = turn % 4 != 0 && pair_best[i].present;
                Hypothesis initial_key = warm ? pair_best[i].hypothesis :
                                         fresh(pairs[i], turn % 8 == 4, single);
                epoch(i, initial_key, warm ? FullHorizon : 20,
                      warm ? 6.0 : 3.0, !warm);
            }
        }
        searching = false;
        if (exact) name();
        tick();
        if (best.present) print_hypothesis("best", best.hypothesis, best.coverage);
        for (size_t i = 0; i < pairs.size(); ++i) {
            if (pair_best[i].present)
                std::cout << "pairresult " << pairs[i].sites[0] << ' ' << pairs[i].sites[1] << ' '
                          << pair_coverage[i] << ' ' << pair_best[i].weighted << '\n';
        }
        std::cout << "portstats " << prefix_trials << ' ' << equal_prefix_alternatives << ' '
                  << completed_roles << ' ' << reversed_only << ' ' << full_without_roles << '\n';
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
        if (!std::cin || (mode < 1 || mode > 4) || !permutation(physical) ||
            key.advance < 1 || key.advance >= N)
            throw std::runtime_error("initial deck or mode");
        for (int i = 0; i < N; ++i) key.reset[i] = physical[i * key.advance % N];
        Packet packet;
        packet.read_bodies();
        for (int lang = 0; lang < 2; ++lang) packet.read_model(argv[lang + 1], lang);
        TwoMover reader(packet, key.reset, seed, start, cap, deadline);
        if (mode == 2) {
            reader.opening_only();
            return 0;
        }
        if (mode == 3 || mode == 4) {
            Bank readers{};
            Hypothesis h;
            if (mode == 4) {
                for (int& p : h.sites) {
                    std::cin >> p;
                    if (p < 0 || p >= N) throw std::runtime_error("audit mover site");
                }
            } else {
                for (int& p : readers) std::cin >> p;
                for (int p : readers)
                    if (p < 0 || p >= N) throw std::runtime_error("audit reader site");
                int second = -1;
                std::cin >> second;
                if (second < 0 || second >= Space) throw std::runtime_error("audit mover");
                h.sites = {readers[Space], readers[second]};
            }
            for (Move& row : h.moves) {
                for (int& p : row.pull) std::cin >> p;
                if (!std::cin || !permutation(row.pull)) throw std::runtime_error("audit row");
                row.push = inverse(row.pull);
                row.size = width(row.push);
            }
            if (mode == 3) reader.audit(h, readers);
            else reader.audit_completion(h);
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
