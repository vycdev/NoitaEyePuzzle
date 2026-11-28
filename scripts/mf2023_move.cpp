// Search the space move from space-pinned paper glyphs before placing a deck.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <pthread/qos.h>
#include <stdexcept>
#include <string>
#include <vector>

#ifndef MF_CARDS
#define MF_CARDS 83
#endif

namespace {
constexpr int N = MF_CARDS;
using Mask = __uint128_t;
using Row = std::array<int, N>;
constexpr Mask All = (Mask{1} << N) - 1;
constexpr Mask bit(int p) { return Mask{1} << p; }
int wrap(int p) { return p < 0 ? p + N : p >= N ? p - N : p; }
int count(Mask s) {
    return __builtin_popcountll(uint64_t(s)) + __builtin_popcountll(uint64_t(s >> 64));
}
int first(Mask s) {
    return uint64_t(s) ? __builtin_ctzll(uint64_t(s)) : 64 + __builtin_ctzll(uint64_t(s >> 64));
}
Mask next(Mask s) { return ((s << 1) & All) | (s >> (N - 1)); }
Mask prev(Mask s) { return (s >> 1) | ((s & 1) << (N - 1)); }

bool bank_fits(Mask used, int readers, int forbidden) {
    if (count(used) > readers || (used & next(used)) ||
        (forbidden >= 0 && (used & bit(forbidden)))) return false;
    Mask free = All & ~(used | next(used) | prev(used));
    if (forbidden >= 0) free &= ~bit(forbidden);
    if (free == All) return readers <= N / 2;
    const int cut = first(All ^ free);
    int capacity = count(used);
    for (int k = 1; k < N && capacity < readers; ++k) {
        if (free & bit(wrap(cut + k))) {
            ++capacity;
            ++k;
        }
    }
    return capacity >= readers;
}

double seconds(clockid_t clock) { return clock_gettime_nsec_np(clock) * 1e-9; }

struct Timer {
    double start = seconds(CLOCK_PROCESS_CPUTIME_ID), cap = 0, deadline = 0;
    double used() const { return seconds(CLOCK_PROCESS_CPUTIME_ID) - start; }
    bool over() const { return used() >= cap || seconds(CLOCK_UPTIME_RAW) >= deadline; }
};

struct Edge {
    int left, right, gap;
};

struct Observation {
    int offset, space;
};

struct Segment {
    std::vector<Observation> observations;
    std::vector<int> outgoing, incoming;
    std::array<Mask, N> reads{};
    Mask possible = 0;
    int reset_glyph = -1;
};

struct Problem {
    int readers = 0, low = 0, high = 0;
    std::vector<Segment> segments;
    std::vector<Edge> edges;
    std::vector<int> pinned_segments;
    int pinned = 0, observed = 0, known = 0, spaces = 0, leading = 0;

    void read() {
        int bodies;
        std::cin >> readers >> low >> high >> bodies;
        if (!std::cin || readers < 1 || readers > N / 2 || low < 2 ||
            high < low || high > N || bodies < 1 || bodies > 100)
            throw std::runtime_error("invalid search framing");
        struct Cell {
            int glyph, flag;
        };
        std::vector<std::vector<Cell>> rows(bodies);
        Mask landmarks = 0;
        for (auto& row : rows) {
            int length;
            std::cin >> length;
            if (!std::cin || length < 0 || length > 2000) throw std::runtime_error("invalid length");
            for (int t = 0; t < length; ++t) {
                Cell cell{};
                std::cin >> cell.glyph >> cell.flag;
                if (!std::cin || cell.glyph < 0 || cell.glyph >= N ||
                    (cell.flag != 0 && cell.flag != 1)) throw std::runtime_error("invalid prefix");
                row.push_back(cell);
                ++known;
                spaces += cell.flag;
                if (cell.flag) landmarks |= bit(cell.glyph);
            }
            if (!row.empty()) leading += row[0].flag;
        }
        for (; landmarks; landmarks &= landmarks - 1) {
            int glyph = first(landmarks);
            int reset = int(segments.size());
            segments.emplace_back();
            segments.back().reset_glyph = glyph;
            ++pinned;
            for (const auto& row : rows) {
                auto last = std::find_if(row.rbegin(), row.rend(),
                                         [=](Cell cell) { return cell.glyph == glyph; });
                if (last == row.rend()) continue;
                int current = reset;
                int offset = 0;
                for (auto at = row.begin(); at != last.base(); ++at, ++offset) {
                    if (at->glyph == glyph) {
                        ++observed;
                        segments[current].observations.push_back({offset % N, at->flag});
                    }
                    if (at->flag && at + 1 != last.base()) {
                        const int child = int(segments.size());
                        const int edge = int(edges.size());
                        segments.emplace_back();
                        edges.push_back({current, child, (offset + 1) % N});
                        segments[current].outgoing.push_back(edge);
                        segments[child].incoming.push_back(edge);
                        current = child;
                        offset = -1;
                    }
                }
            }
        }
        for (int i = 0; i < int(segments.size()); ++i) {
            auto& segment = segments[i];
            for (int p = 0; p < N; ++p) {
                Mask used = 1;
                bool ok = true;
                for (const auto& [offset, space] : segment.observations) {
                    const int site = wrap(p - offset);
                    if ((site == 0) != space) {
                        ok = false;
                        break;
                    }
                    used |= bit(site);
                }
                if (ok && bank_fits(used, readers, -1)) {
                    segment.possible |= bit(p);
                    segment.reads[p] = used;
                }
            }
            if (segment.possible != All) pinned_segments.push_back(i);
        }
    }
};

struct Move {
    Row push{}, pull{};
    Mask unused_sources = All, unused_targets = All, moving = 0, fixed = 0;

    Move() {
        push.fill(-1);
        pull.fill(-1);
    }

    void set(int src, int dst) {
        push[src] = dst;
        pull[dst] = src;
        unused_sources ^= bit(src);
        unused_targets ^= bit(dst);
        if (src == dst) fixed |= bit(src);
        else moving |= bit(src) | bit(dst);
    }

    int width() const { return count(moving); }
};

struct Choice {
    Mask values = 0;
    int site = -1;
    bool source = true;
};

struct Search {
    const Problem& problem;
    const Timer& timer;
    std::vector<int> coordinates, queue;
    std::vector<Mask> live;
    Mask bank = 1, reset_slots = 0;
    uint64_t nodes = 0, rejected = 0, leaves = 0;
    std::array<uint64_t, N + 1> by_width{}, closed_depth{};
    uint64_t max_rows = 0;
    bool capped = false, row_limit = false;

    Search(const Problem& problem_, const Timer& timer_)
        : problem(problem_), timer(timer_), coordinates(problem.segments.size()),
          live(problem.segments.size()) {
        queue.reserve(problem.segments.size());
    }

    bool place(int i, int p, int forbidden) {
        if (coordinates[i] >= 0) return coordinates[i] == p;
        const auto& segment = problem.segments[i];
        if (!(segment.possible & bit(p))) return false;
        if (segment.reset_glyph >= 0) {
            if (reset_slots & bit(p)) return false;
            reset_slots |= bit(p);
        }
        const Mask union_bank = bank | segment.reads[p];
        if (union_bank != bank && !bank_fits(union_bank, problem.readers, forbidden))
            return false;
        bank = union_bank;
        coordinates[i] = p;
        queue.push_back(i);
        return true;
    }

    Mask domain(int i, int forbidden) {
        if (coordinates[i] >= 0) return bit(coordinates[i]);
        if (live[i]) return live[i];
        const auto& segment = problem.segments[i];
        if (segment.possible == All && segment.observations.empty()) return All;
        const Mask clash = (next(bank) | prev(bank)) & ~bank;
        Mask result = 0;
        for (Mask p = segment.possible; p; p &= p - 1) {
            const int s = first(p);
            const Mask reads = segment.reads[s];
            if (segment.reset_glyph >= 0 && (reset_slots & bit(s))) continue;
            if (!(reads & clash) && (forbidden < 0 || !(reads & bit(forbidden))) &&
                count(bank | reads) <= problem.readers) result |= bit(s);
        }
        live[i] = result;
        return result;
    }

    bool analyze(const Move& move, Choice& choice) {
        if (move.width() > problem.high || N - count(move.fixed) < problem.low) return false;
        const int forbidden = move.push[N - 1];
        if (!bank_fits(1, problem.readers, forbidden)) return false;
        std::fill(coordinates.begin(), coordinates.end(), -1);
        queue.clear();
        bank = 1;
        reset_slots = 0;
        for (int i : problem.pinned_segments) {
            const Mask options = problem.segments[i].possible;
            if (!options || (!(options & (options - 1)) && !place(i, first(options), forbidden)))
                return false;
        }
        for (size_t q = 0; q < queue.size(); ++q) {
            const int i = queue[q];
            const int p = coordinates[i];
            for (int k : problem.segments[i].outgoing) {
                const auto& edge = problem.edges[k];
                const int dest = move.push[wrap(p - edge.gap)];
                if (dest >= 0 && !place(edge.right, dest, forbidden)) return false;
            }
            for (int k : problem.segments[i].incoming) {
                const auto& edge = problem.edges[k];
                const int src = move.pull[p];
                if (src >= 0 && !place(edge.left, wrap(src + edge.gap), forbidden)) return false;
            }
        }

        if (!move.unused_sources) return true;
        std::fill(live.begin(), live.end(), 0);
        std::array<Mask, N> forward{}, backward{};
        Mask from = 0, to = 0;
        auto limit = [](std::array<Mask, N>& limits, Mask& active, int at, Mask allowed) {
            if (active & bit(at)) limits[at] &= allowed;
            else {
                active |= bit(at);
                limits[at] = allowed;
            }
        };
        if (forbidden < 0) limit(forward, from, N - 1, All ^ bank);
        for (int i : queue) {
            const int p = coordinates[i];
            for (int k : problem.segments[i].outgoing) {
                const auto& edge = problem.edges[k];
                const int src = wrap(p - edge.gap);
                if (move.push[src] < 0)
                    limit(forward, from, src, domain(edge.right, forbidden));
            }
            for (int k : problem.segments[i].incoming) {
                if (move.pull[p] >= 0) continue;
                const auto& edge = problem.edges[k];
                const Mask sites = domain(edge.left, forbidden);
                const Mask sources = edge.gap ? (sites >> edge.gap) |
                    ((sites << (N - edge.gap)) & All) : sites;
                limit(backward, to, p, sources);
            }
        }
        auto allowed = [&](int p, Mask possible) {
            if (move.width() == problem.high) {
                if (move.moving & bit(p)) possible &= move.moving;
                else possible &= bit(p);
            }
            if (N - count(move.fixed) == problem.low) possible &= ~bit(p);
            return possible;
        };
        int smallest = N + 1;
        auto offer = [&](int p, Mask values, bool source) {
            const int size = count(values);
            if (size < smallest) {
                smallest = size;
                choice = {values, p, source};
            }
        };
        for (Mask s = from; s; s &= s - 1) {
            const int src = first(s);
            Mask targets = allowed(src, forward[src] & move.unused_targets);
            for (Mask t = targets & to; t; t &= t - 1) {
                const int dst = first(t);
                if (!(backward[dst] & bit(src))) targets ^= bit(dst);
            }
            if (!targets) return false;
            offer(src, targets, true);
        }
        for (Mask t = to; t; t &= t - 1) {
            const int dst = first(t);
            Mask sources = allowed(dst, backward[dst] & move.unused_sources);
            for (Mask s = sources & from; s; s &= s - 1) {
                const int src = first(s);
                if (!(forward[src] & bit(dst))) sources ^= bit(src);
            }
            if (!sources) return false;
            offer(dst, sources, false);
        }
        if (choice.site < 0) {
            const int src = first(move.unused_sources);
            const Mask targets = allowed(src, move.unused_targets);
            if (!targets) return false;
            choice = {targets, src, true};
        }
        return true;
    }

    void emit(const Move& move) {
        ++leaves;
        ++by_width[move.width()];
        std::cout << "move " << move.width();
        for (int p : move.pull) std::cout << ' ' << p;
        std::cout << '\n';
    }

    void walk(Move move, int depth) {
        ++nodes;
        if ((nodes & 127) == 1 && timer.over()) capped = true;
        if (capped || row_limit) return;
        Choice choice;
        if (!analyze(move, choice)) {
            ++rejected;
            ++closed_depth[depth];
            return;
        }
        if (choice.site < 0) {
            emit(move);
            row_limit = max_rows && leaves >= max_rows;
            return;
        }
        auto branch = [&](int site) {
            Move child = move;
            if (choice.source) child.set(choice.site, site);
            else child.set(site, choice.site);
            walk(child, depth + 1);
        };
        if (choice.values & bit(choice.site)) branch(choice.site);
        for (Mask tries = choice.values & ~bit(choice.site); tries && !capped && !row_limit;
             tries &= tries - 1) branch(first(tries));
    }

    int witness(const Row& target) {
        Row push{};
        for (int p = 0; p < N; ++p) push[target[p]] = p;
        Move move;
        for (int depth = 0; depth <= N; ++depth) {
            Choice choice;
            if (!analyze(move, choice)) return depth;
            if (choice.site < 0) return -1;
            const int site = choice.source ? push[choice.site] : target[choice.site];
            if (!(choice.values & bit(site))) return depth + 1;
            if (choice.source) move.set(choice.site, site);
            else move.set(site, choice.site);
        }
        throw std::logic_error("incomplete witness walk");
    }

    void report() {
        std::cout << "summary " << timer.used() << ' ' << capped << ' ' << row_limit << ' '
                  << nodes << ' ' << rejected << ' ' << leaves << '\n';
        std::cout << "widths";
        for (int w = problem.low; w <= problem.high; ++w) std::cout << ' ' << by_width[w];
        std::cout << "\ndepths";
        for (uint64_t count : closed_depth) std::cout << ' ' << count;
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
        Search search(problem, timer);
        search.max_rows = max_rows;
        std::cout << "input " << problem.known << ' ' << problem.spaces << ' ' << problem.leading
                  << ' ' << problem.pinned << ' ' << problem.observed << ' '
                  << problem.segments.size() << ' ' << problem.edges.size() << '\n';
        if (mode == "search") {
            search.walk(Move{}, 0);
        } else if (mode == "probe") {
            int probes;
            std::cin >> probes;
            for (int j = 0; j < probes; ++j) {
                Row row;
                Mask seen = 0;
                for (int& p : row) {
                    std::cin >> p;
                    if (!std::cin || p < 0 || p >= N || (seen & bit(p)))
                        throw std::runtime_error("invalid move row");
                    seen |= bit(p);
                }
                std::cout << "probe " << search.witness(row) << '\n';
            }
        } else {
            throw std::runtime_error("invalid search mode");
        }
        search.report();
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
