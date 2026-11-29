// Whole-message, edge-at-a-time search for the Separator practice puzzle.
#include "dh2050_replay.hpp"

#include <bit>
#include <ctime>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>

namespace {

constexpr int Bodies = 9;
constexpr int Unknown = -1;
using Bits = __uint128_t;

double seconds(clockid_t clock) {
    timespec t{};
    if (clock_gettime(clock, &t)) throw std::runtime_error("clock");
    return static_cast<double>(t.tv_sec) + 1e-9 * t.tv_nsec;
}

int count(Bits x) {
    return std::popcount(static_cast<uint64_t>(x)) + std::popcount(static_cast<uint64_t>(x >> 64));
}

template<int N, int Readers>
class Search {
    using Row = dh2050::Slots<N>;
    using Witness = dh2050::Replay<N, Readers, Bodies>;
    static constexpr Bits All = (Bits{1} << N) - 1;

    struct Body {
        int next = 0, spaces = 0;
    };
    struct State {
        std::array<Body, Bodies> body{};
        Bits bank = 1;  // Bank bits are relative to the supplied space site.
        int depth = 0, known = 0;
    };
    struct Frontier {
        int body = -1, site = -1, source = -1, shift = 0;
        bool last_edge = false, hole = false, space = false, nonspace = false;
    };
    struct Choice {
        int source = -1;
        int size = 0;
        std::array<std::pair<int, int>, N> targets{};
    };
    struct Deepest {
        State state;
        Row row{};
        int assigned = 0, support = 0;
    };

    Row reset{}, origin{}, push{}, pull{}, truth{};
    std::array<std::vector<int>, Bodies> bodies, phases, spaces_at, oracle_spaces;
    Deepest deepest{}, capped{};
    Bits moved = 0;
    int space, predecessor, maximum, assigned = 0, total = 0;
    double start, cpu_limit, deadline;
    std::string mode;
    uint64_t nodes = 0, seen_cells = 0, candidates = 0, weak_cuts = 0, bank_cuts = 0;
    uint64_t support_cuts = 0, hole_forks = 0;
    int maximum_spaces = 0;
    bool stopped = false;
    std::string reason = "exhausted";

    static int wrap(int x) { return dh2050::wrap<N>(x); }
    static Bits slot(int s) { return Bits{1} << s; }
    Bits bank_bit(int site) const { return slot(wrap(site - space)); }

    Bits forbidden() const {
        return push[predecessor] < 0 ? 0 : bank_bit(push[predecessor]);
    }
    static Bits available(Bits bank, Bits forbidden_bit) {
        const Bits neighbors = (bank << 1) | (bank >> 1) | ((bank & 1) << (N - 1));
        return All & ~(bank | neighbors | forbidden_bit);
    }
    static bool extendible(Bits bank, Bits forbidden_bit) {
        if (bank & forbidden_bit) return false;
        int need = Readers - count(bank);
        if (need <= 0) return need == 0;
        Bits free = available(bank, forbidden_bit);
        if (count(free) >= 2 * need - 1) return true;
        // The required space site removes both ends of the wraparound edge.
        while (free) {
            if (--need == 0) return true;
            const Bits first = free & -free;
            free &= ~(first | (first << 1));
        }
        return false;
    }
    bool add_site(Bits& bank, int site, Bits forbidden_bit) const {
        const Bits bit = bank_bit(site);
        if (bit & bank) return !(bit & forbidden_bit);
        if (!(bit & available(bank, forbidden_bit))) return false;
        bank |= bit;
        return extendible(bank, forbidden_bit);
    }
    double cpu() const { return seconds(CLOCK_PROCESS_CPUTIME_ID) - start; }

    bool expired() {
        if (stopped) return true;
        if (seconds(CLOCK_UPTIME_RAW) >= deadline) reason = "awake_cap";
        else if (cpu() >= cpu_limit) reason = "cpu_cap";
        else return false;
        return stopped = true;
    }

    int edge(const Row& direction, int p) const {
        if (direction[p] >= 0) return direction[p];
        if (!(moved & slot(p)) && count(moved) == maximum) return p;
        return Unknown;
    }

    Frontier inspect(const State& state, int b) {
        const Body& cursor = state.body[b];
        const int clock = cursor.next % N;
        const int p = origin[bodies[b][cursor.next]];
        const auto& log = phases[b];
        Frontier result{.body = b, .hole = p < 0};
        if (p >= 0) {
            int position = p;
            for (int i = 0; i < cursor.spaces; ++i) {
                const int source = wrap(position - log[i]);
                const int target = edge(push, source);
                if (target < 0) {
                    result.source = source;
                    result.last_edge = i + 1 == cursor.spaces;
                    result.shift = log[i] - clock;
                    return result;
                }
                position = wrap(target + log[i]);
            }
            result.site = wrap(position - clock);
            return result;
        }

        // A missing glyph can read a space only if the slot at the space
        // site came from a hole. An unresolved inverse edge leaves it open.
        int position = wrap(space + clock);
        for (int i = cursor.spaces - 1; i >= 0 && position >= 0; --i) {
            const int source = edge(pull, wrap(position - log[i]));
            position = source < 0 ? Unknown : wrap(source + log[i]);
        }
        result.space = position < 0 || reset[position] < 0;

        // No assignment of glyphs to holes is made here. A hole whose
        // path is still unresolved may end at an eligible nonspace site.
        const Bits bank = state.bank;
        const Bits banned = forbidden();
        const Bits allowed = ((bank | available(bank, banned)) & ~banned) & ~Bits{1};
        for (int h = 0; h < N && !result.nonspace; ++h) {
            if (reset[h] >= 0) continue;
            position = h;
            for (int i = 0; i < cursor.spaces && position >= 0; ++i) {
                const int target = edge(push, wrap(position - log[i]));
                position = target < 0 ? Unknown : wrap(target + log[i]);
            }
            result.nonspace = position < 0 || (bank_bit(wrap(position - clock)) & allowed);
        }
        return result;
    }

    void advance(State& state, int b, bool is_space, bool known) {
        Body& cursor = state.body[b];
        if (is_space) {
            spaces_at[b][cursor.spaces] = cursor.next;
            phases[b][cursor.spaces++] = (cursor.next + 1) % N;
        }
        ++cursor.next;
        ++state.depth;
        state.known += known;
        ++seen_cells;
        if (state.depth > deepest.state.depth) {
            deepest = {state, push, assigned, count(moved)};
            maximum_spaces = 0;
            for (const auto& item : state.body) maximum_spaces += item.spaces;
        }
    }

    bool usable(int source, int target, Bits bank) const {
        if (pull[target] >= 0 || (source == target && (moved & slot(source)))) return false;
        if (source != target && count(moved | slot(source) | slot(target)) > maximum) return false;
        return source != predecessor || !(bank & bank_bit(target));
    }

    Choice choices(int source, const std::array<Frontier, Bodies>& frontiers, Bits bank) const {
        Choice result{.source = source};
        for (int target = 0; target < N; ++target) {
            if (!usable(source, target, bank)) continue;
            Bits required = bank;
            const Bits banned = source == predecessor ? bank_bit(target) : forbidden();
            if (source == predecessor && !extendible(bank, banned)) continue;
            bool ok = true;
            for (const Frontier& cell : frontiers) {
                if (cell.source == source && cell.last_edge
                    && !add_site(required, wrap(target + cell.shift), banned)) {
                    ok = false;
                    break;
                }
            }
            if (!ok) continue;
            const int additions = count(required & ~bank);
            const int cost = target == source ? -1 : 3 * additions + count((slot(source) | slot(target)) & ~moved);
            result.targets[result.size++] = {cost, target};
        }
        return result;
    }

    template<class Next>
    void assign(int source, int target, Next&& next) {
        const Bits before = moved;
        push[source] = target;
        pull[target] = source;
        ++assigned;
        if (source != target) moved |= slot(source) | slot(target);
        next();
        --assigned;
        push[source] = pull[target] = Unknown;
        moved = before;
    }

    bool weak_complete(const State& state) {
        const dh2050::Move<N> move(push);
        const Bits banned = forbidden();
        const Bits possible = (state.bank | available(state.bank, banned)) & ~banned;
        for (int b = 0; b < Bodies; ++b) {
            dh2050::Motion<N> motion;
            int next_space = 0;
            for (int t = 0; t < static_cast<int>(bodies[b].size()); ++t) {
                const bool is_space = next_space < state.body[b].spaces && spaces_at[b][next_space] == t;
                if (origin[bodies[b][t]] < 0) {
                    const int phase = t % N;
                    const int space_origin = motion.origin_at[wrap(space + phase)];
                    if (is_space) {
                        if (reset[space_origin] >= 0) return false;
                    } else {
                        bool any = false;
                        for (int h = 0; h < N && !any; ++h) {
                            if (reset[h] >= 0) continue;
                            const int site = wrap(motion.position_of[h] - phase);
                            any = site != space && (bank_bit(site) & possible);
                        }
                        if (!any) return false;
                    }
                }
                if (is_space) move.apply(motion, phases[b][next_space++]);
            }
        }
        return true;
    }

    bool exact_toy() {
        std::vector<typename Witness::Cell> cells;
        for (int t = 0; static_cast<int>(cells.size()) < total; ++t) {
            for (int b = 0; b < Bodies; ++b) {
                if (t < static_cast<int>(bodies[b].size())) cells.push_back({b, t % N, bodies[b][t]});
            }
        }
        Witness check(cells, reset, push, space, false, UINT64_MAX);
        return check.run(reset, [](const Row&, const auto&, int) { return true; },
                         [&] { return expired(); });
    }

    void emit(const State& state) {
        if (count(moved) < 2 || !extendible(state.bank, forbidden())) return;
        if (!weak_complete(state) || (mode == "toy" && !exact_toy())) {
            ++weak_cuts;
            return;
        }
        if (expired()) {
            capped = {state, push, assigned, count(moved)};
            return;
        }
        ++candidates;
        std::cout << "move " << cpu();
        for (int p : pull) std::cout << ' ' << p;
        std::cout << std::endl;
        if (mode == "search") {
            double new_limit = 0;
            if (!(std::cin >> new_limit) || new_limit <= 0) {
                reason = "controller_stop";
                stopped = true;
            } else cpu_limit = new_limit;
        } else if (mode == "oracle") {
            reason = "oracle_witness";
            stopped = true;
        } else if (mode == "first") {
            reason = "first_witness";
            stopped = true;
        }
    }

    template<class Next>
    void branch(Choice& choice, const State& state, Next&& next) {
        const auto end = choice.targets.begin() + choice.size;
        std::sort(choice.targets.begin(), end);
        for (int i = 0; i < choice.size; ++i) {
            const int target = choice.targets[i].second;
            if (mode == "oracle") {
                if (target != truth[choice.source]) continue;
                std::cout << "oracle_edge " << state.depth << ' ' << choice.source << ' ' << target
                          << ' ' << (i + 1) << ' ' << choice.size << '\n';
            }
            assign(choice.source, target, next);
            if (stopped) return;
        }
    }

    bool tick(const State& state) {
        if (++nodes % 256 || !expired()) return false;
        capped = {state, push, assigned, count(moved)};
        return true;
    }

    void finish_move(const State& state) {
        if (tick(state)) return;
        if (assigned == N) {
            emit(state);
            return;
        }
        int source = Unknown;
        for (int p = 0; p < N; ++p) {
            if (push[p] >= 0) continue;
            source = p;
            if (moved & slot(p)) break;
        }
        auto choice = choices(source, {}, state.bank);
        branch(choice, state, [&] { finish_move(state); });
    }

    void visit(State state) {
        if (tick(state)) return;
        while (state.depth < total && !stopped) {
            std::array<Frontier, Bodies> frontiers{};
            int early = Unknown, hole = Unknown;
            for (int b = 0; b < Bodies; ++b) {
                if (state.body[b].next == static_cast<int>(bodies[b].size())) continue;
                frontiers[b] = inspect(state, b);
                const auto& cell = frontiers[b];
                if (cell.source >= 0) continue;
                if (cell.hole && !cell.space && !cell.nonspace) {
                    ++weak_cuts;
                    return;
                }
                if (cell.hole && cell.space && cell.nonspace) {
                    if (hole < 0 || state.body[b].next < state.body[hole].next) hole = b;
                    continue;
                }
                const bool current_space = cell.hole ? cell.space : cell.site == space;
                if (mode == "oracle" && current_space != oracle_spaces[b][state.body[b].next]) {
                    ++bank_cuts;
                    return;
                }
                if (!cell.hole) {
                    Bits required = state.bank;
                    if (!add_site(required, cell.site, forbidden())) {
                        ++bank_cuts;
                        return;
                    }
                }
                if (early < 0 || state.body[b].next < state.body[early].next) early = b;
            }

            if (early >= 0) {
                const auto& cell = frontiers[early];
                if (!cell.hole) state.bank |= bank_bit(cell.site);
                advance(state, early, cell.hole ? cell.space : cell.site == space, !cell.hole);
                continue;
            }

            Choice best;
            Bits considered = 0;
            std::array<int, Bodies> ordered{};
            std::iota(ordered.begin(), ordered.end(), 0);
            std::sort(ordered.begin(), ordered.end(), [&](int a, int b) {
                return std::pair(state.body[a].next, a) < std::pair(state.body[b].next, b);
            });
            for (int b : ordered) {
                const auto& cell = frontiers[b];
                if (cell.source < 0 || (considered & slot(cell.source))) continue;
                considered |= slot(cell.source);
                Choice choice = choices(cell.source, frontiers, state.bank);
                if (!choice.size) {
                    ++support_cuts;
                    return;
                }
                if (best.source < 0 || choice.size < best.size) best = choice;
            }
            if (best.source >= 0) {
                branch(best, state, [&] { visit(state); });
            } else {
                if (hole < 0) throw std::runtime_error("no replay frontier");
                ++hole_forks;
                const bool replay_space = mode == "oracle" && oracle_spaces[hole][state.body[hole].next];
                if (!replay_space) {
                    State nonspace = state;
                    advance(nonspace, hole, false, false);
                    visit(nonspace);
                }
                if (!stopped && (replay_space || mode != "oracle")) {
                    advance(state, hole, true, false);
                    visit(state);
                }
            }
            return;
        }
        if (!stopped) finish_move(state);
    }

public:
    Search(std::string mode_, double start_, int space_, int maximum_, double budget, double end)
        : space(space_), predecessor(wrap(space - 1)), maximum(maximum_), start(start_),
          cpu_limit(budget), deadline(end), mode(std::move(mode_)) {
        if (space < 0 || space >= N || maximum < 2 || maximum > N) throw std::runtime_error("framing");
        push.fill(Unknown);
        pull.fill(Unknown);
        origin.fill(Unknown);
        deepest.row = push;
        capped.row = push;
        for (int p = 0; p < N; ++p) {
            std::cin >> reset[p];
            if (reset[p] < -1 || reset[p] >= N || (reset[p] >= 0 && origin[reset[p]] >= 0))
                throw std::runtime_error("deck");
            if (reset[p] >= 0) origin[reset[p]] = p;
        }
        for (int b = 0; b < Bodies; ++b) {
            int length = 0;
            std::cin >> length;
            if (length < 0 || length > 1027) throw std::runtime_error("body length");
            total += length;
            bodies[b].resize(length);
            phases[b].resize(length);
            spaces_at[b].resize(length);
            for (int& g : bodies[b]) {
                std::cin >> g;
                if (g < 0 || g >= N) throw std::runtime_error("glyph");
            }
        }
        if (mode == "oracle") {
            for (int& target : truth) std::cin >> target;
            for (int b = 0; b < Bodies; ++b) {
                oracle_spaces[b].resize(bodies[b].size());
                for (int& flag : oracle_spaces[b]) std::cin >> flag;
            }
        }
        if (!std::cin) throw std::runtime_error("incomplete packet");
    }

    void run() {
        if (!expired()) visit({});
        std::cout << "stats " << reason << ' ' << cpu() << ' ' << nodes << ' ' << seen_cells << ' '
                  << candidates << ' ' << weak_cuts << ' ' << bank_cuts << ' ' << support_cuts << ' '
                  << hole_forks << ' ' << deepest.state.depth << ' ' << deepest.state.known << ' '
                  << deepest.assigned << ' ' << deepest.support << ' ' << maximum_spaces << '\n';
        std::cout << "depths";
        for (const auto& cursor : deepest.state.body) std::cout << ' ' << cursor.next;
        std::cout << "\nedges";
        for (int target : deepest.row) std::cout << ' ' << target;
        std::cout << "\ncap " << capped.state.depth << ' ' << capped.state.known << ' '
                  << capped.assigned << ' ' << capped.support;
        for (const auto& cursor : capped.state.body) std::cout << ' ' << cursor.next;
        std::cout << "\ncap_edges";
        for (int target : capped.row) std::cout << ' ' << target;
        std::cout << std::endl;
    }
};

template<int N, int Readers>
void run(const std::string& mode, double start, int space, int maximum, double budget, double end) {
    Search<N, Readers>(mode, start, space, maximum, budget, end).run();
}

}  // namespace

int main(int argc, char** argv) {
    try {
        const double start = seconds(CLOCK_PROCESS_CPUTIME_ID);
        if (argc != 2) throw std::runtime_error("expected search, first, toy, or oracle");
        const std::string mode = argv[1];
        if (mode != "search" && mode != "first" && mode != "toy" && mode != "oracle")
            throw std::runtime_error("mode");
        int n, space, maximum;
        double budget, end;
        if (!(std::cin >> n >> space >> maximum >> budget >> end)) throw std::runtime_error("header");
        switch (n) {
            case 13: run<13, 4>(mode, start, space, maximum, budget, end); break;
            case 14: run<14, 4>(mode, start, space, maximum, budget, end); break;
            case 15: run<15, 4>(mode, start, space, maximum, budget, end); break;
            case 16: run<16, 4>(mode, start, space, maximum, budget, end); break;
            case 17: run<17, 4>(mode, start, space, maximum, budget, end); break;
            case 83: run<83, 27>(mode, start, space, maximum, budget, end); break;
            default: throw std::runtime_error("deck size");
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
