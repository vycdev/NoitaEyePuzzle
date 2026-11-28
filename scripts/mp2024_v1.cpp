// Propagate whole runs of Separator puzzle glyphs under a supplied space prefix.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <map>
#include <numeric>
#include <pthread/qos.h>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>

#ifndef MP_CARDS
#define MP_CARDS 83
#endif

namespace {
constexpr int N = MP_CARDS;
using Bits = __uint128_t;
using Row = std::array<Bits, N>;
constexpr Bits bit(int p) { return Bits{1} << p; }
constexpr Bits all = bit(N) - 1;
int count(Bits set) {
    return std::popcount(uint64_t(set)) + std::popcount(uint64_t(set >> 64));
}
int first(Bits set) {
    return uint64_t(set) ? std::countr_zero(uint64_t(set)) :
        64 + std::countr_zero(uint64_t(set >> 64));
}
bool single(Bits set) { return set && !(set & (set - 1)); }
Bits plus(Bits set, int gap) {
    return gap ? ((set << gap) & all) | (set >> (N - gap)) : set;
}
Bits minus(Bits set, int gap) { return plus(set, gap ? N - gap : 0); }
Bits near(Bits set) { return plus(set, 1) | minus(set, 1); }

double now(clockid_t clock) { return clock_gettime_nsec_np(clock) * 1e-9; }
struct Timer {
    double start = now(CLOCK_PROCESS_CPUTIME_ID), cap = 0, deadline = 0;
    double used() const { return now(CLOCK_PROCESS_CPUTIME_ID) - start; }
    bool over() const { return used() >= cap || now(CLOCK_UPTIME_RAW) >= deadline; }
};

// Bank always contains zero, so optional sites form paths and a greedy maximum is exact.
bool bank_fits(Bits required, Bits possible, int readers) {
    if ((required & ~possible) || (required & plus(required, 1))) return false;
    int size = count(required);
    if (size > readers) return false;
    Bits open = possible & ~(required | near(required));
    while (size < readers && open) {
        const Bits p = open & -open;
        open &= ~(p | (p << 1));
        ++size;
    }
    return size == readers;
}

struct Node {
    int group, glyph, parent;
    Bits reads = 0;
    Bits static_sites = all;
};
struct Group {
    int before, gap, depth;
    std::array<int, N> glyphs;
    std::map<int, int> next;
    Group(int p, int g, int d) : before(p), gap(g), depth(d) { glyphs.fill(-1); }
};
struct Problem {
    int readers = 0, low = 0, high = 0, known = 0, spaces = 0, leading = 0;
    bool inconsistent = false;
    std::vector<Group> groups{Group(-1, 0, 0)};
    std::vector<Node> nodes;
    std::vector<int> forward, observed;

    int variable(int group, int glyph) {
        if (groups[group].glyphs[glyph] >= 0) return groups[group].glyphs[glyph];
        int parent = groups[group].before;
        if (parent >= 0) parent = variable(parent, glyph);
        const int index = int(nodes.size());
        groups[group].glyphs[glyph] = index;
        nodes.push_back({group, glyph, parent});
        return index;
    }

    void read() {
        int bodies;
        std::cin >> readers >> low >> high >> bodies;
        if (!std::cin || readers < 1 || readers > N / 2 || low < 2 || high < low ||
            high > N || bodies < 1 || bodies > 100) throw std::runtime_error("invalid framing");
        for (int g = 0; g < N; ++g) variable(0, g);
        for (int body = 0; body < bodies; ++body) {
            int length, group = 0, offset = 0, previous = -1;
            std::cin >> length;
            if (!std::cin || length < 0 || length > 2000) throw std::runtime_error("invalid length");
            for (int t = 0; t < length; ++t) {
                int glyph, space;
                std::cin >> glyph >> space;
                if (!std::cin || glyph < 0 || glyph >= N || (space != 0 && space != 1))
                    throw std::runtime_error("invalid known cell");
                if (glyph == previous) inconsistent = true;
                previous = glyph;
                ++known;
                spaces += space;
                leading += (t == 0 && space);
                auto& node = nodes[variable(group, glyph)];
                node.reads |= bit(offset);
                node.static_sites &= space ? bit(offset) : all ^ bit(offset);
                offset = (offset + 1) % N;
                if (space && t + 1 < length) {
                    const int size = int(groups.size());
                    const auto [at, inserted] = groups[group].next.try_emplace(offset, size);
                    const int next_group = at->second;
                    if (inserted) groups.emplace_back(group, offset, groups[group].depth + 1);
                    group = next_group;
                    offset = 0;
                }
            }
        }
        for (int g = 0; g < int(groups.size()); ++g) {
            for (int index : groups[g].glyphs) {
                if (index < 0) continue;
                if (g) forward.push_back(index);
                auto& node = nodes[index];
                if (!node.reads) continue;
                observed.push_back(index);
                // Two offsets for this glyph inside the same interval imply two required sites.
                if (node.reads & plus(node.reads, 1)) node.static_sites = 0;
                if (!node.static_sites) inconsistent = true;
            }
        }
    }
};

struct State {
    Row push, pull;
    std::vector<Bits> sites;
    Bits bank_in = 1, bank_out = near(1), move_hint = 0;
    uint64_t revision = 0;
    bool dirty_move = true;
    explicit State(const std::vector<Node>& nodes) {
        push.fill(all);
        pull.fill(all);
        sites.reserve(nodes.size());
        for (const auto& node : nodes) sites.push_back(node.static_sites);
    }

    void restrict_sites(int index, Bits allowed) {
        if (sites[index] & ~allowed) {
            sites[index] &= allowed;
            ++revision;
        }
    }

    void restrict_arrow(Row& direct, Row& inverse, int src, Bits allowed) {
        Bits removed = direct[src] & ~allowed;
        if (!removed) return;
        direct[src] ^= removed;
        for (; removed; removed &= removed - 1) inverse[first(removed)] &= ~bit(src);
        ++revision;
        dirty_move = true;
    }

    void require_bank(Bits required) {
        if (required & ~bank_in) {
            bank_in |= required;
            bank_out |= near(required);
            ++revision;
        }
    }
    void forbid_bank(Bits banned) {
        if (banned & ~bank_out) {
            bank_out |= banned;
            ++revision;
        }
    }
};

struct Search {
    const Problem& problem;
    const Timer& timer;
    uint64_t nodes = 0, leaves = 0, branch_rejects = 0, exact_rejects = 0;
    uint64_t width_cut = 0, space_cut = 0, bank_cut = 0, slot_cut = 0;
    uint64_t max_rows = 0, max_depth = 0;
    bool capped = false, limit = false;
    std::array<uint64_t, N+1> counts{};
    std::array<uint64_t, 2*N+1> closures{};

    bool time_check() {
        if (timer.over()) capped = true;
        return capped;
    }

    bool move_rules(State& s) {
        while (s.dirty_move) {
            s.dirty_move = false;
            int forced = 0, available = N;
            for (int p = 0; p < N; ++p) {
                if (!s.push[p] || !s.pull[p]) return false;
                if (single(s.push[p])) s.restrict_arrow(s.pull, s.push, first(s.push[p]), bit(p));
                if (single(s.pull[p])) s.restrict_arrow(s.push, s.pull, first(s.pull[p]), bit(p));
                forced += !(s.push[p] & bit(p));
                available -= s.push[p] == bit(p);
            }
            if (forced > problem.high || available < problem.low) return false;
            if (forced == problem.high || available == problem.low) {
                for (int p = 0; p < N; ++p) {
                    if (s.push[p] == bit(p) || !(s.push[p] & bit(p))) continue;
                    s.restrict_arrow(s.push, s.pull, p, forced == problem.high ? bit(p) : (all ^ bit(p)));
                }
            }
        }
        return true;
    }

    Bits images(const Row& map, Bits from, Bits wanted) const {
        if (single(from)) return map[first(from)] & wanted;
        if (single(wanted)) throw std::logic_error("singleton target goes through inverse");
        Bits result = 0;
        while (from && result != wanted) {
            result |= map[first(from)] & wanted;
            from &= from - 1;
        }
        return result;
    }

    // When one endpoint is pinned, the same arrow row must support every interval.
    bool link(State& s, int child) {
        const auto& node = problem.nodes[child];
        const int gap = problem.groups[node.group].gap;
        Bits src = minus(s.sites[node.parent], gap);
        Bits dst = s.sites[child];
        if (!src || !dst) return false;
        if (single(src)) {
            const int p = first(src);
            s.restrict_arrow(s.push, s.pull, p, dst);
            dst &= s.push[p];
        }
        if (single(dst)) {
            const int p = first(dst);
            s.restrict_arrow(s.pull, s.push, p, src);
            src &= s.pull[p];
        } else if (dst) {
            dst = images(s.push, src, dst);
            if (src && dst) {
                src = single(src) ? (s.push[first(src)] & dst ? src : 0)
                                  : images(s.pull, dst, src);
            }
        }
        if (!dst || !src) return false;
        s.restrict_sites(node.parent, plus(src, gap));
        s.restrict_sites(child, dst);
        return true;
    }

    bool separated_reads(State& s) {
        if (single(s.push[N - 1])) s.forbid_bank(s.push[N - 1]);
        s.restrict_arrow(s.push, s.pull, N - 1, all ^ s.bank_in);
        if (count(s.bank_in) == problem.readers) s.forbid_bank(all ^ s.bank_in);
        if (!bank_fits(s.bank_in, all ^ s.bank_out, problem.readers) || !s.push[N - 1]) return false;
        // Count the maximum bank on the residual paths. If every remaining
        // place is needed, odd paths have a unique alternating choice.
        const Bits open = all & ~(s.bank_in | near(s.bank_in) | s.bank_out);
        Bits odd_mandatory = 0;
        int capacity = count(s.bank_in);
        for (Bits remaining = open; remaining;) {
            const int left = first(remaining);
            const Bits shifted = remaining >> left;
            const int length = first(~shifted);
            const int slots = (length + 1) / 2;
            capacity += slots;
            if (length % 2) {
                for (int k = 0; k < length; k += 2) odd_mandatory |= bit(left+k);
            }
            remaining &= ~((bit(length)-1) << left);
        }
        if (capacity == problem.readers) s.require_bank(odd_mandatory);
        for (int i : problem.observed) {
            const auto& node = problem.nodes[i];
            Bits domain = s.sites[i];
            for (Bits positions = node.reads; positions && domain; positions &= positions - 1)
                domain &= plus(all ^ s.bank_out, first(positions));
            if (!single(node.reads) && !single(domain)) {
                Bits supported = 0;
                for (Bits sites = domain; sites; sites &= sites - 1) {
                    const Bits site = sites & -sites;
                    Bits required = s.bank_in;
                    for (Bits offsets = node.reads; offsets; offsets &= offsets - 1)
                        required |= minus(site, first(offsets));
                    if (bank_fits(required, all ^ s.bank_out, problem.readers))
                        supported |= site;
                }
                domain = supported;
            }
            if (!domain) return false;
            s.restrict_sites(i, domain);
            if (single(domain)) {
                for (Bits positions = node.reads; positions; positions &= positions - 1)
                    s.require_bank(minus(domain, first(positions)));
            }
        }
        return true;
    }

    bool unique_slots(State& s) {
        for (const auto& group : problem.groups) {
            Bits owned = 0, union_sites = 0;
            int active = 0;
            for (int i : group.glyphs) {
                if (i < 0) continue;
                ++active;
                const Bits p = s.sites[i];
                if (!p || (single(p) && (owned & p))) return false;
                if (single(p)) owned |= p;
                union_sites |= p;
            }
            if (count(union_sites) < active) return false;
            if (!owned) continue;
            for (int i : group.glyphs) {
                if (i >= 0 && !single(s.sites[i])) {
                    s.restrict_sites(i, all ^ owned);
                    if (!s.sites[i]) return false;
                }
            }
        }
        return true;
    }

    bool identity_paths(State& s) {
        // Following unresolved identity arrows from a pinned read gives a
        // conditional trajectory. If it misses an earlier interval domain,
        // at least one of the assumed fixed sites must move.
        std::array<std::vector<Bits>, 9> clauses;
        s.move_hint = 0;
        for (int index : problem.observed) {
            Bits site = s.sites[index];
            if (!single(site)) continue;
            Bits fixed = 0;
            for (int i = index, length = 0; problem.nodes[i].parent >= 0 && length < 8; ++length) {
                const auto& node = problem.nodes[i];
                const int p = first(site);
                const Bits sources = s.pull[p];
                if (single(sources)) site = sources;
                else if (sources & site) fixed |= site;
                else break;
                i = node.parent;
                site = plus(site, problem.groups[node.group].gap);
                if (!(s.sites[i] & site)) {
                    if (!fixed) return false;
                    if (single(fixed)) {
                        s.restrict_arrow(s.push, s.pull, first(fixed), all ^ fixed);
                        return true;
                    }
                    clauses[count(fixed)].push_back(fixed);
                    break;
                }
                if (single(s.sites[i])) break;
            }
        }
        int lower = 0;
        for (int p = 0; p < N; ++p) lower += !(s.push[p] & bit(p));
        Bits disjoint = 0;
        for (int size = 2; size <= 8; ++size) {
            for (Bits clause : clauses[size]) {
                if (s.move_hint == 0 && size <= 4) s.move_hint = clause;
                if (!(disjoint & clause)) {
                    disjoint |= clause;
                    if (++lower > problem.high) return false;
                }
            }
        }
        return true;
    }

    bool propagate(State& s) {
        if (problem.inconsistent) { ++space_cut; return false; }
        uint64_t before;
        do {
            before = s.revision;
            if (!separated_reads(s)) { ++bank_cut; return false; }
            if (!move_rules(s)) { ++width_cut; return false; }
            for (int child : problem.forward) {
                if (!link(s, child)) { ++space_cut; return false; }
            }
            for (auto at = problem.forward.rbegin(); at != problem.forward.rend(); ++at) {
                if (!link(s, *at)) { ++space_cut; return false; }
            }
            if (!unique_slots(s)) { ++slot_cut; return false; }
            if (s.revision == before && !identity_paths(s)) { ++width_cut; return false; }
        } while (s.revision != before);
        return true;
    }

    // Given the full move, each reset site determines one trajectory. Complete the
    // prefix with distinct reset slots and one extendible bank, branching only if needed.
    struct Placement { int site; Bits reads; };
    using Options = std::array<std::vector<Placement>, N>;
    bool complete_slots(const Options& options, Bits open, Bits available, Bits bank,
                        Bits bank_possible, uint64_t& visits) {
        if (!open) return true;
        if ((++visits & 255) == 0 && time_check()) return false;
        int smallest = N + 1, glyph = -1;
        std::array<Placement, N> choices{};
        for (Bits g = open; g; g &= g - 1) {
            const int candidate = first(g);
            std::array<Placement, N> live{};
            int n = 0;
            for (const auto& entry : options[candidate]) {
                if ((available & bit(entry.site)) &&
                    bank_fits(bank | entry.reads, bank_possible, problem.readers)) live[n++] = entry;
            }
            if (!n) return false;
            if (n < smallest) {
                smallest = n;
                glyph = candidate;
                choices = live;
                if (n == 1) break;
            }
        }
        for (int k = 0; k < smallest && !capped; ++k) {
            const auto entry = choices[k];
            if (complete_slots(options, open ^ bit(glyph), available ^ bit(entry.site),
                               bank | entry.reads, bank_possible, visits)) return true;
        }
        return false;
    }

    bool prefix_witness(const State& s) {
        Options options;
        std::vector<Bits> positions(problem.nodes.size());
        const Bits allowed = all ^ s.bank_out;
        Bits active = 0;
        for (int node : problem.observed) active |= bit(problem.nodes[node].glyph);
        for (int root_site = 0; root_site < N; ++root_site) {
            Row used{};
            Bits dead = 0;
            for (int g = 0; g < N; ++g) {
                positions[g] = bit(root_site);
                if (!(s.sites[g] & positions[g])) dead |= bit(g);
            }
            for (int i : problem.forward) {
                const auto& node = problem.nodes[i];
                if (dead & bit(node.glyph)) continue;
                positions[i] = s.push[first(minus(positions[node.parent], problem.groups[node.group].gap))];
                if (!(positions[i] & s.sites[i])) dead |= bit(node.glyph);
            }
            for (int i : problem.observed) {
                const auto& node = problem.nodes[i];
                if (dead & bit(node.glyph)) continue;
                for (Bits o = node.reads; o; o &= o - 1)
                    used[node.glyph] |= minus(positions[i], first(o));
            }
            for (Bits g = active & ~dead; g; g &= g - 1) {
                const int glyph = first(g);
                if (bank_fits(s.bank_in | used[glyph], allowed, problem.readers))
                    options[glyph].push_back({root_site, used[glyph]});
            }
        }
        uint64_t visits = 0;
        return complete_slots(options, active, all, s.bank_in, allowed, visits);
    }

    void profile(const State& s, const char* label) const {
        int deepest = 0;
        for (const auto& group : problem.groups) deepest = std::max(deepest, group.depth);
        using Totals = std::array<uint64_t, 9>;
        std::vector<Totals> by_group(problem.groups.size()), by_depth(deepest + 1);
        for (size_t i = 0; i < s.sites.size(); ++i) {
            const auto& node = problem.nodes[i];
            auto& sum = by_group[node.group];
            ++sum[0];
            sum[1] += count(node.static_sites);
            sum[2] += count(s.sites[i]);
            sum[3] += single(s.sites[i]);
            sum[4] += !s.sites[i];
            sum[5] += bool(node.reads);
            sum[6] += node.reads ? count(s.sites[i]) : 0;
            sum[7] += !node.reads;
            sum[8] += !node.reads ? count(s.sites[i]) : 0;
        }
        int fixed = 0, moved = 0, arrow_values = 0;
        for (int p = 0; p < N; ++p) {
            fixed += single(s.push[p]);
            moved += !(s.push[p] & bit(p));
            arrow_values += count(s.push[p]);
        }
        std::cout << "profile " << label << ' ' << count(s.bank_in) << ' ' << count(s.bank_out)
                  << ' ' << fixed << ' ' << moved << ' ' << arrow_values << '\n';
        for (size_t index = 0; index < problem.groups.size(); ++index) {
            const auto& group = problem.groups[index];
            const auto& totals = by_group[index];
            std::cout << "group " << label << ' ' << index << ' ' << group.before << ' '
                      << group.gap << ' ' << group.depth;
            for (size_t stat = 0; stat < totals.size(); ++stat) {
                by_depth[group.depth][stat] += totals[stat];
                std::cout << ' ' << totals[stat];
            }
            std::cout << '\n';
        }
        for (int d = 0; d <= deepest; ++d) {
            std::cout << "interval " << label << ' ' << d;
            for (auto value : by_depth[d]) std::cout << ' ' << value;
            std::cout << '\n';
        }
    }

    void emit(const State& s) {
        ++leaves;
        int width = 0;
        for (int p = 0; p < N; ++p) width += s.pull[p] != bit(p);
        ++counts[width];
        std::cout << "move " << width;
        for (Bits src : s.pull) std::cout << ' ' << first(src);
        std::cout << '\n';
    }

    struct Choice { int site; bool forward; };
    Choice pick(const State& s) const {
        int best = N + 1, mark = -1;
        Choice choice{-1, true};
        std::array<int, N> out{}, in{};
        for (int i : problem.forward) {
            if (single(s.sites[i])) ++in[first(s.sites[i])];
            const auto& node = problem.nodes[i];
            if (single(s.sites[node.parent]))
                ++out[first(minus(s.sites[node.parent], problem.groups[node.group].gap))];
        }
        for (int p = 0; p < N; ++p) {
            for (bool forward : {true, false}) {
                const Bits values = (forward ? s.push : s.pull)[p];
                const int size = count(values);
                const int weight = (forward ? out : in)[p];
                if (size > 1 && (size < best || (size == best && weight > mark))) {
                    best = size;
                    mark = weight;
                    choice = {p, forward};
                }
            }
        }
        if (best > 2 && s.move_hint) {
            int smallest = N + 1;
            for (Bits hint = s.move_hint; hint; hint &= hint - 1) {
                const int p = first(hint);
                const int fanout = count(s.push[p]), fanin = count(s.pull[p]);
                if (std::min(fanin, fanout) < smallest) {
                    smallest = std::min(fanin, fanout);
                    choice = {p, fanout <= fanin};
                }
            }
        }
        return choice;
    }

    static Bits options(const State& s, Choice choice) {
        return (choice.forward ? s.push : s.pull)[choice.site];
    }

    static void narrow(State& s, Choice choice, Bits allowed) {
        s.restrict_arrow(choice.forward ? s.push : s.pull,
                         choice.forward ? s.pull : s.push, choice.site, allowed);
    }

    void walk(State s, int depth) {
        ++nodes;
        max_depth = std::max(max_depth, uint64_t(depth));
        if ((nodes & 31) == 1 && time_check()) return;
        const bool possible = propagate(s);
        if (depth == 0) profile(s, "root");
        if (!possible) {
            ++branch_rejects;
            ++closures[depth];
            return;
        }
        const Choice choice = pick(s);
        if (choice.site < 0) {
            if (prefix_witness(s)) {
                emit(s);
                limit = max_rows && leaves >= max_rows;
            } else {
                ++exact_rejects;
            }
            return;
        }
        Bits values = options(s, choice);
        auto branch = [&](Bits domain) {
            if (capped || limit) return;
            State child = s;
            narrow(child, choice, domain);
            walk(std::move(child), depth + 1);
        };
        const Bits identity = values & bit(choice.site);
        if (identity) {
            // Separating fixed versus moved first lets the exact size rule
            // propagate once over the entire nonidentity branch.
            branch(identity);
            branch(values ^ identity);
        } else {
            for (; values && !capped && !limit; values &= values - 1)
                branch(values & -values);
        }
    }

    int witness(State s, const Row& target) {
        Row destination{};
        Bits seen = 0;
        for (int p = 0; p < N; ++p) {
            if (seen & target[p]) throw std::runtime_error("duplicate move row value");
            seen |= target[p];
            destination[first(target[p])] = bit(p);
        }
        for (int depth = 0; depth <= 2*N; ++depth) {
            if (!propagate(s)) return depth;
            for (int p = 0; p < N; ++p) {
                if (!(target[p] & s.pull[p])) return depth;
            }
            const auto choice = pick(s);
            if (choice.site < 0) return prefix_witness(s) ? -1 : depth;
            const Bits wanted = (choice.forward ? destination : target)[choice.site];
            const Bits identity = options(s, choice) & bit(choice.site);
            narrow(s, choice, identity && wanted != identity ? all ^ identity : wanted);
        }
        throw std::logic_error("unfinished full-move check");
    }

    void report() const {
        std::cout << "summary " << timer.used() << ' ' << capped << ' ' << limit << ' '
                  << nodes << ' ' << leaves << ' ' << branch_rejects << ' ' << exact_rejects << ' '
                  << max_depth << ' ' << width_cut << ' ' << space_cut << ' ' << bank_cut << ' '
                  << slot_cut << "\nwidths";
        for (int w = problem.low; w <= problem.high; ++w) std::cout << ' ' << counts[w];
        std::cout << "\ndepths";
        for (auto value : closures) std::cout << ' ' << value;
        std::cout << '\n';
    }
};
}  // namespace

int main() {
    try {
        pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::cout << std::setprecision(12);
        Timer timer;
        std::string mode;
        uint64_t max_rows;
        std::cin >> mode >> timer.cap >> timer.deadline >> max_rows;
        Problem problem;
        problem.read();
        Search search{problem, timer};
        search.max_rows = max_rows;
        std::cout << "input " << problem.known << ' ' << problem.spaces << ' ' << problem.leading
                  << ' ' << problem.groups.size() << ' ' << problem.nodes.size() << ' '
                  << problem.forward.size() << '\n';
        State state(problem.nodes);
        if (mode == "search") search.walk(std::move(state), 0);
        else if (mode == "witness") {
            int probes;
            std::cin >> probes;
            for (int j = 0; j < probes; ++j) {
                Row target{};
                for (auto& p : target) {
                    int src;
                    std::cin >> src;
                    if (!std::cin || src < 0 || src >= N) throw std::runtime_error("move row");
                    p = bit(src);
                }
                const int depth = search.witness(state, target);
                std::cout << "probe " << depth << '\n';
            }
        } else throw std::runtime_error("invalid mode");
        search.report();
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
