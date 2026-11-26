// Exact card tracking for the compact Noita practice rules.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <memory>
#include <stdexcept>
#include <utility>
#include <vector>

namespace {
constexpr int cards = 83;
constexpr int lookahead = 10;
constexpr int horizon = 140;
constexpr int missing = -1;
using Mask = __uint128_t;
using Deck = std::array<uint8_t, cards>;
using Bodies = std::vector<std::vector<int>>;

enum Verdict { infeasible, feasible, capped };
enum Proof { no_proof, pair_proof, interval_proof, advance_proof, exact_search, exact_window };

Mask bit(int p) { return Mask(1) << p; }
int pop_first(Mask& m) {
    const auto low = static_cast<uint64_t>(m);
    const int p = low ? __builtin_ctzll(low) : 64 + __builtin_ctzll(static_cast<uint64_t>(m >> 64));
    m &= m - 1;
    return p;
}
int size(Mask m) {
    return __builtin_popcountll(static_cast<uint64_t>(m)) +
           __builtin_popcountll(static_cast<uint64_t>(m >> 64));
}
double now(clockid_t clock) {
    timespec ts{};
    if (clock_gettime(clock, &ts)) throw std::runtime_error("clock unavailable");
    return static_cast<double>(ts.tv_sec) + 1e-9 * ts.tv_nsec;
}

struct Deadline {
    double cpu, awake;
    bool reached() const {
        return now(CLOCK_THREAD_CPUTIME_ID) >= cpu || now(CLOCK_UPTIME_RAW) >= awake;
    }
};

struct Rule {
    const int n;
    const bool adjacent;
    const Mask all;
    bool advance = true;
    std::array<Mask, cards> neighbors{};
    std::array<std::vector<std::pair<int, int>>, cards> changes;
    // [interior guaranteed unread][equal endpoints][gap]
    Mask relation[2][2][horizon + 1]{};

    Rule(int count, bool allow_adjacent, const uint8_t* pulls)
        : n(count), adjacent(allow_adjacent), all(bit(n) - 1) {
        if (n < 7 || n > cards) throw std::invalid_argument("deck size");
        int push[cards][cards]{};
        for (int r = 0; r < n; ++r) {
            Mask used = 0;
            if (!adjacent) neighbors[r] = bit((r + 1) % n) | bit((r + n - 1) % n);
            for (int p = 0; p < n; ++p) {
                int old = pulls[r * n + p];
                if (old >= n || (used & bit(old))) throw std::invalid_argument("move");
                used |= bit(old);
                push[r][old] = p;
                if (old != (p + 1) % n) changes[r].emplace_back(old, (p + 1) % n);
            }
            advance = advance && changes[r].empty();
        }
        for (int r = 0; r < n; ++r)
            for (int old = 0; old < n; ++old)
                if (push[r][(old + r) % n] != (push[0][old] + r) % n)
                    throw std::invalid_argument("rotation symmetry unavailable");

        for (int d = 0; d < n; ++d) {
            if (neighbors[0] & bit(d)) continue;
            Mask allowed = all & ~(neighbors[0] | neighbors[d]);
            for (int unread = 0; unread <= 1; ++unread) {
                std::array<Mask, cards> forward{};
                for (int p = 0; p < n; ++p) {
                    for (Mask readers = allowed; readers;) {
                        int r = pop_first(readers);
                        if (!unread || p != r) forward[p] |= bit(push[r][p]);
                    }
                }
                Mask state = bit(push[0][0]);
                for (int gap = 1; gap <= horizon; ++gap) {
                    if (state & bit(d)) relation[unread][1][gap] |= bit(d);
                    if (state & ~bit(d)) relation[unread][0][gap] |= bit(d);
                    Mask after = 0;
                    for (Mask p = state; p;) after |= forward[pop_first(p)];
                    state = after;
                }
            }
        }
    }

    Mask rotate(Mask m, int r) const {
        return ((m << r) | (m >> (n - r))) & all;
    }
};

struct Arc { int other; Mask offsets; };
struct Node {
    int parent, glyph, scope, clock;
    std::vector<int> children;
    std::vector<Arc> arcs;
};
struct State {
    // Coordinates rotate with the common advance. Only move support changes.
    Deck card_at{}, coord_of{};
};
struct Frontier {
    std::array<int, 16> ids{};
    int count = 0;
};
struct Search {
    const Rule& rule;
    const int n, k, scopes;
    const Deadline deadline;
    std::vector<Node> nodes;
    std::vector<std::vector<int>> paths;
    std::vector<State> states;
    std::vector<Mask> domains;
    std::vector<int> sites;
    std::vector<std::array<int, cards>> names;
    std::vector<Mask> named;
    std::vector<std::pair<int, Mask>> undo;
    std::array<int, cards> glyph_frequency{};
    uint64_t visited = 0, farthest = 0;
    Frontier roots;
    bool rotation_free = true;

    Search(const Rule& r, const Bodies& bodies, int size, bool common, Deadline end)
        : rule(r), n(r.n), k(size), scopes(common ? 1 : static_cast<int>(bodies.size())),
          deadline(end), names(scopes), named(scopes) {
        for (int s = 0; s < scopes; ++s) {
            nodes.push_back({missing, missing, s, -1, {}, {}});
            names[s].fill(missing);
        }
        for (int b = 0; b < static_cast<int>(bodies.size()); ++b) {
            int scope = common ? 0 : b;
            int current = scope;
            auto& path = paths.emplace_back();
            for (int t = 0; t < static_cast<int>(bodies[b].size()); ++t) {
                int g = bodies[b][t];
                int child = missing;
                // Missing observations may hide distinct glyphs. They never merge.
                if (g != missing) {
                    ++glyph_frequency[g];
                    for (int id : nodes[current].children)
                        if (nodes[id].glyph == g) child = id;
                }
                if (child == missing) {
                    child = static_cast<int>(nodes.size());
                    nodes[current].children.push_back(child);
                    nodes.push_back({current, g, scope, t % n, {}, {}});
                }
                path.push_back(child);
                current = child;
            }
        }

        for (int b = 0; b < static_cast<int>(paths.size()); ++b) {
            auto const& path = paths[b];
            auto const& body = bodies[b];
            for (int t = 0; t < static_cast<int>(path.size()); ++t) {
                if (body[t] == missing) continue;
                bool unread = true;
                for (int u = t + 1; u < static_cast<int>(path.size()) && u <= t + lookahead; ++u) {
                    if (body[u] == missing) {
                        unread = false;
                        continue;
                    }
                    bool equal = body[u] == body[t];
                    Mask offsets = r.relation[unread][equal][u - t];
                    // Wide relations give little pruning for the per-node cost.
                    if (::size(offsets) <= n / 2) add_arc(path[t], path[u], offsets);
                    if (equal) unread = false;
                }
            }
        }

        states.resize(nodes.size());
        domains.resize(nodes.size(), r.all);
        sites.resize(nodes.size(), missing);
        for (int s = 0; s < scopes; ++s) {
            for (int p = 0; p < n; ++p) states[s].card_at[p] = states[s].coord_of[p] = p;
            for (int id : nodes[s].children) roots.ids[roots.count++] = id;
        }
        undo.reserve(nodes.size() * 12);
    }

    void add_arc(int a, int b, Mask offsets) {
        auto& edges = nodes[a].arcs;
        if (std::any_of(edges.begin(), edges.end(), [b](const Arc& edge) { return edge.other == b; }))
            return;
        edges.push_back({b, offsets});
        Mask reverse = 0;
        for (; offsets;) reverse |= bit((n - pop_first(offsets)) % n);
        nodes[b].arcs.push_back({a, reverse});
    }

    int coord(int site, int clock) const {
        const int p = site + clock;
        return p >= n ? p - n : p;
    }
    int site(int coordinate, int clock) const {
        const int p = coordinate - clock;
        return p < 0 ? p + n : p;
    }
    Mask candidates(int id, Mask allowed) const {
        auto const& node = nodes[id];
        auto const& before = states[node.parent];
        Mask result = domains[id] & allowed;
        if (node.glyph == missing) return result;
        int card = names[node.scope][node.glyph];
        if (card != missing) return result & bit(site(before.coord_of[card], node.clock));
        if (!named[node.scope]) return result;
        Mask valid = 0;
        for (; result;) {
            int r = pop_first(result);
            if (!(named[node.scope] & bit(before.card_at[coord(r, node.clock)]))) valid |= bit(r);
        }
        return valid;
    }

    bool can_complete(Mask bank, Mask blocked) const {
        const int used = size(bank);
        if (used > k) return false;
        if (rule.adjacent || n >= 3 * k || used == k || !bank) return true;
        const Mask forbidden = bank | blocked;
        Mask members = bank;
        const int at = pop_first(members);
        int run = 0, room = used;
        for (int j = 1; j <= n; ++j) {
            if (forbidden & bit((at + j) % n)) {
                room += (run + 1) / 2;
                run = 0;
            } else {
                ++run;
            }
        }
        return room >= k;
    }

    Verdict visit(Frontier ready, Mask bank = 0, Mask blocked = 0, uint64_t depth = 0) {
        if ((++visited & 127) == 1 && deadline.reached()) return capped;
        farthest = std::max(farthest, depth);
        if (!ready.count) return feasible;
        Mask allowed = size(bank) == k ? bank : rule.all & ~blocked;
        int best = -1, fewest = n + 1, best_score = -1;
        Mask choices = 0;
        for (int i = 0; i < ready.count; ++i) {
            int id = ready.ids[i];
            Mask valid = candidates(id, allowed);
            int count = size(valid);
            if (!count) return infeasible;
            auto const& node = nodes[id];
            int score = 16 * static_cast<int>(node.children.size()) + 2 * static_cast<int>(node.arcs.size());
            if (node.glyph != missing) score += std::min(25, glyph_frequency[node.glyph]);
            if (count < fewest || (count == fewest && score > best_score)) {
                best = i;
                fewest = count;
                best_score = score;
                choices = valid;
            }
        }
        int id = ready.ids[best];
        ready.ids[best] = ready.ids[--ready.count];
        auto const& node = nodes[id];
        for (int child : node.children) ready.ids[ready.count++] = child;
        // Every solution can rotate its first selected read to zero. The
        // initial frontier ordering is independent of physical coordinates.
        if (!depth && rotation_free) choices &= bit(0);
        const bool new_name = node.glyph != missing && names[node.scope][node.glyph] == missing;
        const auto& before = states[node.parent];

        // Bank reuse is a branching heuristic. New legal sites are visited too.
        std::array<Mask, 2> order{choices & bank, choices & ~bank};
        for (Mask readers : order) {
            for (; readers;) {
                int r = pop_first(readers);
                Mask next_bank = bank | bit(r);
                Mask next_blocked = blocked | rule.neighbors[r];
                if (!can_complete(next_bank, next_blocked)) continue;
                Mask next_allowed = size(next_bank) == k ? next_bank : rule.all & ~next_blocked;
                const size_t saved = undo.size();
                bool possible = true;
                for (const Arc& arc : node.arcs) {
                    Mask permitted = rule.rotate(arc.offsets, r);
                    if (sites[arc.other] != missing) {
                        if (permitted & bit(sites[arc.other])) continue;
                    } else {
                        Mask previous = domains[arc.other];
                        Mask reduced = previous & permitted;
                        if (reduced & next_allowed) {
                            if (reduced != previous) {
                                undo.emplace_back(arc.other, previous);
                                domains[arc.other] = reduced;
                            }
                            continue;
                        }
                    }
                    possible = false;
                    break;
                }
                if (possible) {
                    int card = before.card_at[coord(r, node.clock)];
                    if (new_name) {
                        names[node.scope][node.glyph] = card;
                        named[node.scope] |= bit(card);
                    }
                    State& after = states[id];
                    after = before;
                    for (auto [old, next] : rule.changes[r]) {
                        const int from = coord(old, node.clock);
                        const int to = coord(next, node.clock);
                        const int moved = before.card_at[from];
                        after.card_at[to] = moved;
                        after.coord_of[moved] = to;
                    }
                    sites[id] = r;
                    Verdict verdict = visit(ready, next_bank, next_blocked, depth + 1);
                    if (verdict != infeasible) return verdict;
                    sites[id] = missing;
                    if (new_name) {
                        names[node.scope][node.glyph] = missing;
                        named[node.scope] ^= bit(card);
                    }
                }
                while (undo.size() > saved) {
                    auto [changed, previous] = undo.back();
                    domains[changed] = previous;
                    undo.pop_back();
                }
            }
        }
        return infeasible;
    }

    void export_key(int* sequence, int* resets) const {
        if (!sequence || !resets) return;
        for (const auto& path : paths)
            for (int id : path) *sequence++ = sites[id];
        for (const auto& naming : names) {
            std::fill(resets, resets + n, missing);
            for (int g = 0; g < n; ++g)
                if (naming[g] != missing) resets[naming[g]] = g;
            int g = 0;
            for (int r = 0; r < n; ++r) {
                if (resets[r] != missing) continue;
                while (naming[g] != missing) ++g;
                resets[r] = g++;
            }
            resets += n;
        }
    }
};

bool short_proof(const Rule& rule, const Bodies& bodies, bool common, int* proof) {
    const auto count = static_cast<int>(bodies.size());
    for (int b = 0; b < count; ++b) {
        auto const& row = bodies[b];
        for (int t = 0; t < static_cast<int>(row.size()); ++t) {
            if (row[t] == missing) continue;
            bool unread = true;
            for (int u = t + 1; u < static_cast<int>(row.size()) && u - t <= horizon; ++u) {
                if (row[u] == missing) {
                    unread = false;
                    continue;
                }
                bool equal = row[t] == row[u];
                if (!rule.relation[unread][equal][u - t]) {
                    int type = rule.relation[0][equal][u - t] ? interval_proof : pair_proof;
                    const int result[] = {type, b, t, b, u, 0};
                    std::copy(result, result + 6, proof);
                    return true;
                }
                if (equal) unread = false;
            }
        }
    }
    if (common && rule.advance && !rule.adjacent) {
        std::array<std::array<std::pair<int, int>, cards>, cards> positions;
        for (auto& row : positions) row.fill({missing, missing});
        for (int b = 0; b < count; ++b) {
            for (int t = 0; t < static_cast<int>(bodies[b].size()); ++t) {
                int g = bodies[b][t];
                if (g == missing) continue;
                auto& row = positions[g];
                for (int shift : {1, rule.n - 1}) {
                    auto [m, u] = row[(t + shift) % rule.n];
                    if (m != missing) {
                        const int result[] = {advance_proof, m, u, b, t, 0};
                        std::copy(result, result + 6, proof);
                        return true;
                    }
                }
                row[t % rule.n] = {b, t};
            }
        }
    }
    return false;
}

struct Window {
    int first, last, begin, end_first, end_last, score;
};

bool window_proof(const Rule& rule, const Bodies& bodies, int k, bool common,
                  Deadline deadline, int* proof) {
    std::vector<Window> windows;
    for (int a = 0; a < static_cast<int>(bodies.size()); ++a) {
        auto const& left = bodies[a];
        for (int t = 0; t + 8 <= static_cast<int>(left.size()); ++t) {
            Mask seen = 0;
            for (int i = t; i < t + 8; ++i) if (left[i] != missing) seen |= bit(left[i]);
            int repeats = 8 - size(seen);
            if (repeats >= 4) windows.push_back({a, a, t, t + 8, t + 8, repeats});
        }
        if (!common) continue;
        for (int b = a + 1; b < static_cast<int>(bodies.size()); ++b) {
            auto const& right = bodies[b];
            int fork = 0;
            while (fork < static_cast<int>(std::min(left.size(), right.size())) &&
                   left[fork] != missing && left[fork] == right[fork]) ++fork;
            const int end_a = std::min(fork + 5, static_cast<int>(left.size()));
            const int end_b = std::min(fork + 5, static_cast<int>(right.size()));
            if (end_a < fork + 2 || end_b < fork + 2) continue;
            int t = std::max(0, fork - 2);
            Mask seen = 0;
            for (int i = t; i < end_a; ++i) if (left[i] != missing) seen |= bit(left[i]);
            for (int i = fork; i < end_b; ++i) if (right[i] != missing) seen |= bit(right[i]);
            int repeats = (end_a - t) + (end_b - fork) - size(seen);
            if (repeats >= 4) windows.push_back({a, b, t, end_a, end_b, repeats});
        }
    }
    std::stable_sort(windows.begin(), windows.end(),
                     [](const Window& a, const Window& b) { return a.score > b.score; });
    for (int i = 0; i < std::min(12, static_cast<int>(windows.size())); ++i) {
        if (deadline.reached()) break;
        auto [a, b, start, enda, endb, score] = windows[i];
        Bodies selected{{bodies[a].begin() + start, bodies[a].begin() + enda}};
        if (a != b) selected.emplace_back(bodies[b].begin() + start, bodies[b].begin() + endb);
        Deadline end{std::min(deadline.cpu, now(CLOCK_THREAD_CPUTIME_ID) + .012), deadline.awake};
        Search search(rule, selected, k, true, end);
        if (search.visit(search.roots) == infeasible && !end.reached()) {
            const int result[] = {exact_window, a, start, b, enda - 1, endb - 1};
            std::copy(result, result + 6, proof);
            return true;
        }
    }
    return false;
}
}  // namespace

extern "C" void* et_rule(int n, int adjacent, const uint8_t* moves) {
    if (n < 7 || n > cards) return nullptr;
    try { return new Rule(n, adjacent, moves); }
    catch (...) { return nullptr; }
}
extern "C" void et_free(void* rule) { delete static_cast<Rule*>(rule); }

extern "C" int et_decide(const void* input, int k, int count, const int* lengths, const int* glyphs,
                         int common, double seconds, double awake_deadline, int filters, int* proof,
                         uint64_t* stats, int* sequence, int* resets, const int* given_bank,
                         const int* given_resets) {
    try {
        const double start = now(CLOCK_THREAD_CPUTIME_ID);
        const Deadline end{start + seconds, awake_deadline};
        const auto& rule = *static_cast<const Rule*>(input);
        if (k < 1 || k > (rule.adjacent ? rule.n : rule.n / 2) || count < 1 || count > 16) return -1;
        Bodies bodies;
        for (int b = 0; b < count; ++b) {
            if (lengths[b] < 1 || lengths[b] > 1027) return -1;
            bodies.emplace_back(glyphs, glyphs + lengths[b]);
            glyphs += lengths[b];
            for (int g : bodies.back()) if (g < missing || g >= rule.n) return -1;
        }
        if (filters && short_proof(rule, bodies, common, proof))
            return end.reached() ? capped : infeasible;
        if (filters && seconds >= .08 && count >= 3) {
            Deadline window_end{start + std::min(.12, seconds * .2), awake_deadline};
            if (window_proof(rule, bodies, k, common, window_end, proof)) return infeasible;
        }
        Search search(rule, bodies, k, common, end);
        Mask bank = 0, blocked = 0;
        if (given_bank) {
            search.rotation_free = false;
            for (int i = 0; i < k; ++i) {
                int r = given_bank[i];
                if (r < 0 || r >= rule.n || ((bank | blocked) & bit(r))) return -1;
                bank |= bit(r);
                blocked |= rule.neighbors[r];
            }
        }
        if (given_resets) {
            search.rotation_free = false;
            for (int s = 0; s < search.scopes; ++s) {
                for (int r = 0; r < rule.n; ++r) {
                    int g = given_resets[s * rule.n + r];
                    if (g < 0 || g >= rule.n || search.names[s][g] != missing) return -1;
                    search.names[s][g] = r;
                    search.named[s] |= bit(r);
                }
            }
        }
        auto verdict = search.visit(search.roots, bank, blocked);
        stats[0] = search.visited;
        stats[1] = search.farthest;
        stats[2] = search.nodes.size() - search.scopes;
        if (end.reached()) return capped;
        if (verdict == infeasible) proof[0] = exact_search;
        if (verdict == feasible) search.export_key(sequence, resets);
        return verdict;
    } catch (...) {
        return -1;
    }
}
