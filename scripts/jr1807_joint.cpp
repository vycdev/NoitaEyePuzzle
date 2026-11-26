// Exact shared-bank search for the Noita practice deck.
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <ctime>
#include <limits>
#include <stdexcept>
#include <vector>

namespace {
constexpr int max_cards = 83;
constexpr int max_span = 135;
constexpr int fork_span = 12;
constexpr int missing = 255;
using Deck = std::array<uint8_t, max_cards>;
using Moves = std::array<Deck, max_cards>;
using Mask = std::bitset<max_cards>;

enum Verdict { infeasible, feasible, capped };
enum Core { no_core, return_path, fork_path, search_exhausted, fork_slice };

double cpu_now() {
    timespec t{};
    if (clock_gettime(CLOCK_THREAD_CPUTIME_ID, &t) != 0)
        throw std::runtime_error("Thread CPU clock unavailable");
    return static_cast<double>(t.tv_sec) + 1e-9 * t.tv_nsec;
}

struct Rule {
    int n;
    Moves pull{}, push{};
    std::array<Mask, max_cards> forward{}, backward{};
    std::array<bool, max_span + 1> returns{};
    std::array<std::array<bool, fork_span + 1>, fork_span + 1> forks{};

    Rule(int cards, const uint8_t* actions) : n(cards) {
        if (n < 7 || n > max_cards) throw std::invalid_argument("card count");
        for (int r = 0; r < n; ++r) {
            Mask seen;
            for (int p = 0; p < n; ++p) {
                int old = actions[r * n + p];
                if (old >= n || seen[old]) throw std::invalid_argument("action permutation");
                seen.set(old);
                pull[r][p] = old;
                push[r][old] = p;
            }
        }
        for (int r = 0; r < n; ++r)
            for (int p = 0; p < n; ++p)
                if (push[r][(p + r) % n] != (push[0][p] + r) % n)
                    throw std::invalid_argument("the rotational gauge is unavailable");

        // Every feasible path lies in this relaxation. The tracked glyph
        // cannot be read at interior steps. Every reader coexists with the
        // known site 0, though other interior readers may conflict with one
        // another in this check. A missing relaxed path certifies infeasibility.
        Mask allowed;
        for (int p = 0; p < n; ++p) allowed.set(p);
        allowed.reset(1).reset(n - 1);
        for (int read = 0; read < n; ++read) {
            if (!allowed[read]) continue;
            for (int p = 0; p < n; ++p) {
                if (p == read) continue;
                int q = push[read][p];
                forward[p].set(q);
                backward[q].set(p);
            }
        }
        Mask path;
        path.set(push[0][0]);
        for (int gap = 1; gap <= max_span; ++gap) {
            returns[gap] = (path & allowed).any();
            path = advance(path, forward);
        }
        Mask at_fork;
        at_fork.set(0);
        for (int back = 1; back <= fork_span; ++back) {
            at_fork = advance(at_fork, backward);
            Mask other = at_fork;
            for (int out = 1; out <= fork_span; ++out) {
                other = advance(other, forward);
                forks[back][out] = (other & allowed).any();
            }
        }
    }

    Mask advance(const Mask& positions, const std::array<Mask, max_cards>& edges) const {
        Mask result;
        for (int p = 0; p < n; ++p)
            if (positions[p]) result |= edges[p];
        return result;
    }
};

using Bodies = std::vector<std::vector<int>>;

bool has_glyph(std::vector<int> const& body, int glyph, int begin, int end) {
    return std::find(body.begin() + begin, body.begin() + end, glyph) != body.begin() + end;
}

bool path_core(const Rule& rule, const Bodies& bodies, bool common, int* core) {
    for (int i = 0; i < static_cast<int>(bodies.size()); ++i) {
        const auto& body = bodies[i];
        std::array<int, max_cards> last;
        last.fill(-1);
        for (int p = 0; p < static_cast<int>(body.size()); ++p) {
            int label = body[p];
            int before = last[label];
            last[label] = p;
            int gap = p - before;
            if (before >= 0 && gap <= max_span && !rule.returns[gap]) {
                const std::array<int, 6> result{return_path, i, before, i, p, before};
                std::copy(result.begin(), result.end(), core);
                return true;
            }
        }
    }
    if (!common) return false;
    for (int a = 0; a < static_cast<int>(bodies.size()); ++a) {
        for (int b = a + 1; b < static_cast<int>(bodies.size()); ++b) {
            auto const& left = bodies[a];
            auto const& right = bodies[b];
            int fork = static_cast<int>(std::mismatch(left.begin(), left.end(),
                                                      right.begin(), right.end()).first - left.begin());
            int left_end = std::min(fork + fork_span + 1, static_cast<int>(left.size()));
            int right_end = std::min(fork + fork_span + 1, static_cast<int>(right.size()));
            // If either read occurs exactly at the fork clock, both that glyph
            // and the divergent read originate in the SAME pre-read deck.
            for (int p = fork; p < left_end; ++p) {
                int glyph = left[p];
                if (has_glyph(left, glyph, fork, p)) continue;
                for (int q = fork; q < right_end; ++q) {
                    if (right[q] != glyph) continue;
                    int back = p - fork;
                    int out = q - fork;
                    if ((!back && !out) || (back && out && rule.forks[back][out])) break;
                    if (!back || !out) {
                        // The first action on the other branch must be read
                        // from a different site, hence 0 is unavailable too.
                        Mask positions;
                        for (int r = 2; r < rule.n - 1; ++r) positions.set(rule.push[r][0]);
                        for (int t = 1; t < back + out; ++t)
                            positions = rule.advance(positions, rule.forward);
                        positions.reset(1).reset(rule.n - 1);
                        if (positions.any()) break;
                    }
                    const std::array<int, 6> result{fork_path, a, p, b, q, fork};
                    std::copy(result.begin(), result.end(), core);
                    return true;
                }
            }
        }
    }
    return false;
}

struct Node {
    int parent, glyph, scope;
    std::vector<int> children;
};

struct Search {
    const Rule& rule;
    const int n, k, scopes;
    const double end;
    std::vector<Node> nodes;
    std::vector<std::vector<int>> paths;
    std::vector<int> order;
    std::vector<Deck> states;
    std::vector<int> sites;
    std::vector<Deck> names;
    std::vector<Mask> named;
    std::array<int, max_cards> used{}, blocked{};
    uint64_t operations = 0;
    int occupied = 0;
    int farthest = 0;

    Search(const Rule& rule, const Bodies& bodies, int size, bool common, double deadline)
        : rule(rule), n(rule.n), k(size), scopes(common ? 1 : static_cast<int>(bodies.size())),
          end(deadline), names(scopes), named(scopes) {
        for (int s = 0; s < scopes; ++s) {
            nodes.push_back({-1, -1, s, {}});
            names[s].fill(missing);
        }
        for (int b = 0; b < static_cast<int>(bodies.size()); ++b) {
            paths.emplace_back();
            int scope = common ? 0 : b;
            int previous = scope;
            for (int glyph : bodies[b]) {
                int next = -1;
                for (int i : nodes[previous].children)
                    if (nodes[i].glyph == glyph) next = i;
                if (next < 0) {
                    next = static_cast<int>(nodes.size());
                    nodes[previous].children.push_back(next);
                    nodes.push_back({previous, glyph, scope, {}});
                }
                paths.back().push_back(next);
                previous = next;
            }
        }
        states.resize(nodes.size());
        sites.resize(nodes.size(), missing);
        std::vector<int> ready;
        for (int s = 0; s < scopes; ++s) {
            for (int p = 0; p < n; ++p) states[s][p] = p;
            ready.insert(ready.end(), nodes[s].children.begin(), nodes[s].children.end());
        }
        std::vector<Mask> seen(scopes);
        // Plan only from observed glyph reuse. Any topological order is exact.
        while (!ready.empty()) {
            int best = 0;
            int score = std::numeric_limits<int>::min();
            for (int i = 0; i < static_cast<int>(ready.size()); ++i) {
                int id = ready[i];
                int points = seen[nodes[id].scope][nodes[id].glyph] ? 64 : 0;
                points += static_cast<int>(nodes[id].children.size()) * 4;
                for (int child : nodes[id].children)
                    points += seen[nodes[id].scope][nodes[child].glyph] ? 1 : 0;
                if (points > score || (points == score && id < ready[best])) {
                    best = i;
                    score = points;
                }
            }
            int id = ready[best];
            ready[best] = ready.back();
            ready.pop_back();
            order.push_back(id);
            seen[nodes[id].scope].set(nodes[id].glyph);
            ready.insert(ready.end(), nodes[id].children.begin(), nodes[id].children.end());
        }
    }

    bool can_complete_bank() const {
        if (occupied > k) return false;
        if (n >= 3 * k || occupied == k) return true;
        auto first = std::find_if(blocked.begin(), blocked.begin() + n, [](int v) { return v != 0; });
        if (first == blocked.begin() + n) return n / 2 >= k;
        int start = static_cast<int>(first - blocked.begin());
        int room = occupied;
        int run = 0;
        for (int i = 1; i <= n; ++i) {
            int p = (start + i) % n;
            if (blocked[p] || used[p]) {
                room += (run + 1) / 2;
                run = 0;
            } else {
                ++run;
            }
        }
        return room >= k;
    }

    void set_site(int r, int delta) {
        if ((delta == 1 && !used[r]) || (delta == -1 && used[r] == 1)) occupied += delta;
        used[r] += delta;
        blocked[(r + 1) % n] += delta;
        blocked[(r + n - 1) % n] += delta;
    }

    Verdict visit(int depth) {
        ++operations;
        if ((operations & 127) == 1 && cpu_now() >= end) return capped;
        farthest = std::max(farthest, depth);
        if (depth == static_cast<int>(order.size())) return feasible;
        int id = order[depth];
        const auto& [parent, glyph, scope, children] = nodes[id];
        auto const& before = states[parent];
        int assigned = names[scope][glyph];

        auto try_reader = [&](int r) {
            if (blocked[r] || (!used[r] && occupied == k)) return infeasible;
            int card = before[r];
            if (assigned == missing && named[scope][card]) return infeasible;
            if (assigned != missing && assigned != card) return infeasible;
            set_site(r, 1);
            if (assigned == missing) {
                names[scope][glyph] = card;
                named[scope].set(card);
            }
            const auto& row = rule.pull[r];
            auto& after = states[id];
            for (int p = 0; p < n; ++p) after[p] = before[row[p]];
            sites[id] = r;
            Verdict found = can_complete_bank() ? visit(depth + 1) : infeasible;
            if (found == feasible) return found;
            if (assigned == missing) {
                names[scope][glyph] = missing;
                named[scope].reset(card);
            }
            set_site(r, -1);
            return found;
        };

        if (depth == 0) return try_reader(0);
        if (assigned != missing) {
            int r = static_cast<int>(std::find(before.begin(), before.begin() + n, assigned) - before.begin());
            return try_reader(r);
        }
        // Try existing sites first to keep the bank small while naming cards.
        for (int reuse = 1; reuse >= 0; --reuse) {
            if (!reuse && occupied == k) break;
            for (int r = 0; r < n; ++r) {
                if (static_cast<bool>(used[r]) != static_cast<bool>(reuse)) continue;
                auto result = try_reader(r);
                if (result != infeasible) return result;
            }
        }
        return infeasible;
    }

    void export_witness(int* readers, int* reset) const {
        if (!readers || !reset) return;
        int i = 0;
        for (const auto& path : paths)
            for (int node : path) readers[i++] = sites[node];
        for (int s = 0; s < scopes; ++s) {
            auto* permutation = reset + s * n;
            std::fill(permutation, permutation + n, -1);
            for (int glyph = 0; glyph < n; ++glyph)
                if (names[s][glyph] != missing) permutation[names[s][glyph]] = glyph;
            int next_glyph = 0;
            for (int r = 0; r < n; ++r) {
                if (permutation[r] >= 0) continue;
                while (names[s][next_glyph] != missing) ++next_glyph;
                permutation[r] = next_glyph++;
            }
        }
    }
};

struct Slice {
    int score, first, second, start, stop_first, stop_second;
};

bool fork_slice_core(const Rule& rule, const Bodies& bodies, int k, double end, int* core) {
    std::vector<Slice> slices;
    for (int a = 0; a < static_cast<int>(bodies.size()); ++a) {
        for (int b = a + 1; b < static_cast<int>(bodies.size()); ++b) {
            const auto& left = bodies[a];
            const auto& right = bodies[b];
            int fork = static_cast<int>(std::mismatch(left.begin(), left.end(),
                                                      right.begin(), right.end()).first - left.begin());
            int end_a = std::min(fork + 6, static_cast<int>(left.size()));
            int end_b = std::min(fork + 6, static_cast<int>(right.size()));
            if (end_a - fork < 2 || end_b - fork < 2) continue;
            int begin = std::max(0, fork - 3);
            Mask signals, in_left, in_right;
            for (int t = begin; t < end_a; ++t) signals.set(left[t]);
            for (int t = fork; t < end_a; ++t) in_left.set(left[t]);
            for (int t = fork; t < end_b; ++t) {
                signals.set(right[t]);
                in_right.set(right[t]);
            }
            int repeated = end_a - begin + end_b - fork - static_cast<int>(signals.count());
            if (repeated < 4) continue;
            int score = 4 * repeated + static_cast<int>((in_left & in_right).count());
            slices.push_back({score, a, b, begin, end_a, end_b});
        }
    }
    std::stable_sort(slices.begin(), slices.end(),
                     [](const Slice& a, const Slice& b) { return a.score > b.score; });
    for (int i = 0; i < std::min(3, static_cast<int>(slices.size())); ++i) {
        double now = cpu_now();
        if (now >= end) break;
        const auto& [score, a, b, start, end_a, end_b] = slices[i];
        Bodies snippet{
            {bodies[a].begin() + start, bodies[a].begin() + end_a},
            {bodies[b].begin() + start, bodies[b].begin() + end_b},
        };
        // A common ciphertext prefix forces a common deck at the slice start.
        // Its absolute naming and deck order are still unconstrained here.
        Search small(rule, snippet, k, true, std::min(end, now + .004));
        if (small.visit(0) == infeasible && cpu_now() < end) {
            const std::array<int, 6> result{fork_slice, a, end_a - 1, b, end_b - 1, start};
            std::copy(result.begin(), result.end(), core);
            return true;
        }
    }
    return false;
}
}

extern "C" void* jr_rule(int n, const uint8_t* pulls) {
    try { return new Rule(n, pulls); }
    catch (...) { return nullptr; }
}

extern "C" void jr_free(void* rule) { delete static_cast<Rule*>(rule); }

extern "C" int jr_check(const void* input, int k, int count, const int* lengths,
                         const uint8_t* ciphertext, int common, double seconds,
                         int* core, uint64_t* work, int* sequence, int* resets) {
    try {
        const double start = cpu_now();
        const double end = start + seconds;
        const Rule& rule = *static_cast<const Rule*>(input);
        if (count < 1 || k < 1 || 2 * k > rule.n) return -1;
        Bodies bodies;
        int offset = 0;
        for (int i = 0; i < count; ++i) {
            if (lengths[i] < 1) return -1;
            auto& message = bodies.emplace_back(ciphertext + offset, ciphertext + offset + lengths[i]);
            if (*std::max_element(message.begin(), message.end()) >= rule.n) return -1;
            offset += lengths[i];
        }
        if (path_core(rule, bodies, common, core))
            return cpu_now() < end ? infeasible : capped;
        if (common && count > 2 && seconds >= .02 &&
            fork_slice_core(rule, bodies, k, start + std::min(.012, seconds * .20), core))
            return infeasible;
        Search search(rule, bodies, k, common, end);
        auto result = search.visit(0);
        work[0] = search.operations;
        work[1] = search.farthest;
        work[2] = search.order.size();
        if (cpu_now() >= end) return capped;
        if (result == infeasible) core[0] = search_exhausted;
        if (result == feasible) search.export_witness(sequence, resets);
        return result;
    } catch (...) {
        return -1;
    }
}
