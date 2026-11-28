// Root-only Separator puzzle refuter derived from mp2024-v1.
// Each body supplies a contiguous known prefix. Unread tails never enter the
// interval graph, so any legal completion must satisfy this relaxation.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <map>
#include <pthread/qos.h>
#include <stdexcept>
#include <string>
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
    std::string input_conflict;
    int conflict_body = -1, conflict_clock = -1;
    std::vector<Group> groups{Group(-1, 0, 0)};
    std::vector<Node> nodes;
    struct Cell { int body, clock, index, offset, space; };
    std::vector<int> forward, observed;
    std::vector<Cell> cells;

    void fail_input(const char* reason, int body, int clock) {
        if (!input_conflict.empty()) return;
        input_conflict = reason;
        conflict_body = body;
        conflict_clock = clock;
    }

    int variable(int group, int glyph) {
        if (groups[group].glyphs[glyph] >= 0) return groups[group].glyphs[glyph];
        int parent = groups[group].before;
        if (parent >= 0) parent = variable(parent, glyph);
        const int index = int(nodes.size());
        groups[group].glyphs[glyph] = index;
        nodes.push_back({group, glyph, parent});
        return index;
    }

    void read(bool explain) {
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
                if (glyph == previous) fail_input("no_double", body, t);
                previous = glyph;
                ++known;
                spaces += space;
                leading += (t == 0 && space);
                const int index = variable(group, glyph);
                auto& node = nodes[index];
                if (explain) cells.push_back({body, t, index, offset, space});
                node.reads |= bit(offset);
                node.static_sites &= space ? bit(offset) : all ^ bit(offset);
                if (!node.static_sites) fail_input("space_anchor", body, t);
                if (node.reads & plus(node.reads, 1)) fail_input("bank_adjacent_reads", body, t);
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
            }
        }
    }
};

struct State {
    Row push, pull;
    std::vector<Bits> sites;
    Bits bank_in = 1, bank_out = near(1);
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
    const char* reason = "survives";
    const char* slot_kind = "";
    int group_id = -1, glyph_one = -1, glyph_two = -1, pinned_site = -1;
    int domain_union_size = -1, active_in_group = -1;
    int rounds = 0;

    bool fail(const char* rule) {
        reason = rule;
        return false;
    }

    bool move_rules(State& s) {
        while (s.dirty_move) {
            s.dirty_move = false;
            int forced = 0, available = N;
            for (int p = 0; p < N; ++p) {
                if (!s.push[p] || !s.pull[p]) return fail("move_permutation");
                if (single(s.push[p])) s.restrict_arrow(s.pull, s.push, first(s.push[p]), bit(p));
                if (single(s.pull[p])) s.restrict_arrow(s.push, s.pull, first(s.pull[p]), bit(p));
                forced += !(s.push[p] & bit(p));
                available -= s.push[p] == bit(p);
            }
            if (forced > problem.high || available < problem.low) return fail("move_width");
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
        if (!s.push[N - 1]) return fail("space_successor");
        if (!bank_fits(s.bank_in, all ^ s.bank_out, problem.readers)) return fail("bank");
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
            if (!domain) return fail("bank");
            s.restrict_sites(i, domain);
            if (single(domain)) {
                for (Bits positions = node.reads; positions; positions &= positions - 1)
                    s.require_bank(minus(domain, first(positions)));
            }
        }
        return true;
    }

    bool unique_slots(State& s) {
        for (int g = 0; g < int(problem.groups.size()); ++g) {
            const auto& group = problem.groups[g];
            Bits owned = 0, union_sites = 0;
            int active = 0;
            for (int i : group.glyphs) {
                if (i < 0) continue;
                ++active;
                const Bits p = s.sites[i];
                if (!p || (single(p) && (owned & p))) {
                    group_id = g;
                    glyph_one = problem.nodes[i].glyph;
                    slot_kind = p ? "duplicate_singleton" : "empty_domain";
                    if (p) {
                        pinned_site = first(p);
                        for (int j : group.glyphs) {
                            if (j != i && j >= 0 && s.sites[j] == p) {
                                glyph_two = problem.nodes[j].glyph;
                                break;
                            }
                        }
                    }
                    return fail("slot");
                }
                if (single(p)) owned |= p;
                union_sites |= p;
            }
            if (count(union_sites) < active) {
                group_id = g;
                slot_kind = "union_deficit";
                domain_union_size = count(union_sites);
                active_in_group = active;
                return fail("slot");
            }
            if (!owned) continue;
            for (int i : group.glyphs) {
                if (i >= 0 && !single(s.sites[i])) {
                    s.restrict_sites(i, all ^ owned);
                    if (!s.sites[i]) {
                        group_id = g;
                        glyph_one = problem.nodes[i].glyph;
                        slot_kind = "no_unowned_slot";
                        return fail("slot");
                    }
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
                if (!(disjoint & clause)) {
                    disjoint |= clause;
                    if (++lower > problem.high) return false;
                }
            }
        }
        return true;
    }

    bool propagate(State& s) {
        if (!problem.input_conflict.empty()) return fail(problem.input_conflict.c_str());
        uint64_t before;
        do {
            if (timer.over()) return fail("cap");
            ++rounds;
            before = s.revision;
            if (!separated_reads(s) || !move_rules(s)) return false;
            for (int child : problem.forward) {
                if (!link(s, child)) return fail("space_transition");
            }
            for (auto at = problem.forward.rbegin(); at != problem.forward.rend(); ++at) {
                if (!link(s, *at)) return fail("space_transition");
            }
            if (!unique_slots(s)) return false;
            if (s.revision == before && !identity_paths(s)) return fail("move_paths");
        } while (s.revision != before);
        return true;
    }

    void explain(const State& state) const {
        if (problem.conflict_body >= 0)
            std::cout << "input_cell " << problem.conflict_body << ' ' << problem.conflict_clock << '\n';
        if (group_id < 0) return;
        std::cout << "slot " << slot_kind << ' ' << group_id << ' ' << glyph_one << ' '
                  << glyph_two << ' ' << pinned_site << ' ' << domain_union_size << ' '
                  << active_in_group << '\n';
        const auto& group = problem.groups[group_id];
        std::cout << "path";
        std::vector<int> gaps;
        for (int g = group_id; g > 0; g = problem.groups[g].before)
            gaps.push_back(problem.groups[g].gap);
        for (auto at = gaps.rbegin(); at != gaps.rend(); ++at) std::cout << ' ' << *at;
        std::cout << '\n';
        for (int i : group.glyphs) {
            if (i < 0) continue;
            std::cout << "domain " << problem.nodes[i].glyph;
            for (Bits sites = state.sites[i]; sites; sites &= sites - 1)
                std::cout << ' ' << first(sites);
            std::cout << '\n';
        }
        for (const auto& cell : problem.cells) {
            const auto& node = problem.nodes[cell.index];
            if (node.group == group_id || node.glyph == glyph_one || node.glyph == glyph_two)
                std::cout << "cell " << cell.body << ' ' << cell.clock << ' ' << node.group << ' '
                          << node.glyph << ' ' << cell.offset << ' ' << cell.space << '\n';
        }
    }
};
}  // namespace

int main() {
    try {
        pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::cout << std::setprecision(12);
        std::string mode;
        while (std::cin >> mode) {
            Timer timer;
            std::cin >> timer.cap >> timer.deadline;
            if (mode != "root" && mode != "explain") throw std::runtime_error("invalid mode");
            Problem problem;
            problem.read(mode == "explain");
            State state(problem.nodes);
            Search search{problem, timer};
            const bool survives = search.propagate(state);
            const bool capped = timer.over();
            std::cout << "root " << (capped ? "cap" : search.reason) << ' ' << timer.used()
                      << ' ' << problem.known << ' ' << problem.spaces << ' '
                      << problem.groups.size() << ' ' << search.rounds << '\n';
            if (!capped && !survives && mode == "explain") search.explain(state);
        }
        if (!std::cin.eof()) throw std::runtime_error("root input");
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
