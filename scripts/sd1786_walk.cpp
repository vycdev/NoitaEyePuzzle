// Exact physical path search for a few unresolved L1249 practice moves.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <utility>

namespace {
constexpr int Cards = 83, Letters = 27, Messages = 9;
using Mask = __uint128_t;
using Sites = std::array<int, Cards>;
using Move = std::array<int, 4>;
constexpr Move identity{0, 0, 0, 0};

Mask bit(int slot) { return Mask(1) << slot; }
double cpu() {
    timespec time{};
    clock_gettime(CLOCK_THREAD_CPUTIME_ID, &time);
    return time.tv_sec + time.tv_nsec * 1e-9;
}

Move pack(Sites row) {
    int d = Cards - 1;
    while (d > 0 && row[d] == d) --d;
    if (d == 0) return identity;
    const int c = std::find(row.begin(), row.end(), d) - row.begin();
    std::swap(row[c], row[d]);
    int a = 0, b;
    while (row[a] == a) ++a;
    b = row[a];
    return {a, b, c, d};
}

Sites unpack(const Move& move) {
    Sites row{};
    for (int i = 0; i < Cards; ++i) row[i] = i;
    std::swap(row[move[0]], row[move[1]]);
    std::swap(row[move[2]], row[move[3]]);
    return row;
}

struct Path {
    int time = 0, offset = 0, waiting = -1;
    std::array<uint8_t, Cards> deck{}, locations{};

    void swap_sites(int left, int right) {
        left = (offset + left) % Cards;
        right = (offset + right) % Cards;
        std::swap(deck[left], deck[right]);
        locations[deck[left]] = left;
        locations[deck[right]] = right;
    }

    void update(const Move& move) {
        offset = (offset + 1) % Cards;
        if (move[3] == 0) return;
        swap_sites(move[0], move[1]);
        swap_sites(move[2], move[3]);
    }
};

struct Search {
    const int *lengths, *cipher, *crib, *readers, *preferred_q;
    std::array<int, Messages> starts{};
    Sites read_at{}, q{};
    std::array<Move, Letters> model{}, preferred{};
    std::array<std::array<Mask, Cards>, Letters> destinations{};
    std::array<Mask, Cards> names{};
    std::array<bool, Letters> fixed{};
    Mask banks = 0;
    double deadline;
    uint64_t nodes = 0, rows = 0, resets = 0;
    bool capped = false;

    bool tick() {
        if ((++nodes & 4095) == 0 && cpu() >= deadline) capped = true;
        return capped;
    }

    bool advance(Path& path, int message) {
        const int start = starts[message];
        while (path.time < lengths[message]) {
            const int cell = start + path.time;
            const int at = (path.locations[cipher[cell]] - path.offset + Cards) % Cards;
            const int x = read_at[at];
            if (x < 0 || (crib[cell] >= 0 && crib[cell] != x)) return false;
            if (path.time + 1 == lengths[message]) {
                path.time++;
                break;
            }
            if (!fixed[x]) {
                path.waiting = x;
                return true;
            }
            path.update(model[x]);
            path.time++;
        }
        path.waiting = -1;
        return true;
    }

    bool solve(std::array<Path, Messages> paths, int last = -1) {
        if (tick()) return false;
        for (int m = 0; m < Messages; ++m) {
            if (last < 0 || paths[m].waiting == last)
                if (!advance(paths[m], m)) return false;
        }
        std::array<int, Letters> visits{};
        for (const auto& path : paths)
            if (path.waiting >= 0) ++visits[path.waiting];
        if (std::all_of(paths.begin(), paths.end(), [](const Path& path) { return path.waiting < 0; })) {
            // Rows never used by an observed transition can be completed
            // independently. Keep a legal row in their original domains.
            for (int x = 0; x < Letters; ++x) {
                if (fixed[x]) continue;
                if (!enumerate(x, destinations[x], [&](const Move& move) {
                        model[x] = move;
                        return true;
                    })) return false;
            }
            return true;
        }
        int x = -1;
        std::array<Mask, Cards> allowed{};
        int best = -1;
        for (int letter = 0; letter < Letters; ++letter) {
            if (!visits[letter]) continue;
            auto next = destinations[letter];
            for (int m = 0; m < Messages; ++m) {
                const auto& path = paths[m];
                if (path.waiting != letter) continue;
                const int cell = starts[m] + path.time + 1;
                const int before = (path.locations[cipher[cell]] - path.offset + Cards - 1) % Cards;
                next[before] &= crib[cell] >= 0 ? bit(readers[crib[cell]]) : banks;
            }
            if (std::any_of(next.begin(), next.end(), [](Mask mask) { return !mask; })) return false;
            int forced = 0;
            for (int i = 0; i < Cards; ++i)
                forced += !(next[i] & bit(i));
            if (forced > 4) return false;
            const int strength = forced * (Messages + 1) + visits[letter];
            if (strength > best) {
                best = strength;
                x = letter;
                allowed = next;
            }
        }
        fixed[x] = true;
        const bool found = enumerate(x, allowed, [&](const Move& move) {
            model[x] = move;
            return solve(paths, x);
        });
        fixed[x] = false;
        return found;
    }

    template<class Visit> bool enumerate(int letter, const std::array<Mask, Cards>& allowed, Visit visit) {
        Mask mandatory = 0;
        std::array<std::array<bool, Cards>, Cards> edge{};
        for (int i = 0; i < Cards; ++i) {
            if (!(allowed[i] & bit(i))) mandatory |= bit(i);
            for (int j = 0; j < Cards; ++j) edge[i][j] = (allowed[i] & bit(j)) != 0;
        }
        const auto initial = unpack(preferred[letter]);
        bool preferred_ok = true;
        for (int dest = 0; dest < Cards; ++dest) preferred_ok &= edge[initial[dest]][dest];
        if (preferred_ok) {
            ++rows;
            if (visit(preferred[letter])) return true;
            if (capped) return false;
        }
        if (!mandatory && (!preferred_ok || preferred[letter] != identity)) {
            ++rows;
            if (visit(identity)) return true;
            if (capped) return false;
        }
        auto choose = [&](int remaining, Mask covered, int last) {
            const Mask outstanding = mandatory & ~covered;
            const int count = __builtin_popcountll(uint64_t(outstanding))
                              + __builtin_popcountll(uint64_t(outstanding >> 64));
            return count <= remaining && (outstanding & (bit(last) - 1)) == 0;
        };
        auto candidate = [&](const Move& move) {
            if (preferred_ok && move == preferred[letter]) return false;
            ++rows;
            return visit(move);
        };
        for (int a = 0; a < Cards - 2; ++a) {
            const auto A = bit(a);
            if (!choose(3, A, a)) continue;
            for (int b = a+1; b < Cards - 1; ++b) {
                const auto AB = A | bit(b);
                if (!choose(2, AB, b)) continue;
                for (int c = b+1; c < Cards; ++c) {
                    const auto ABC = AB | bit(c);
                    if (!choose(1, ABC, c)) continue;
                    if (!(mandatory & ~ABC)) {
                        if (edge[b][a] && edge[c][b] && edge[a][c] && candidate({a,b,b,c})) return true;
                        if (edge[c][a] && edge[a][b] && edge[b][c] && candidate({a,b,a,c})) return true;
                    }
                    for (int d = c+1; d < Cards; ++d) {
                        if (tick()) return false;
                        if (mandatory & ~(ABC | bit(d))) continue;
                        if (edge[b][a] && edge[a][b] && edge[d][c] && edge[c][d] && candidate({a,b,c,d})) return true;
                        if (edge[c][a] && edge[a][c] && edge[d][b] && edge[b][d] && candidate({a,c,b,d})) return true;
                        if (edge[d][a] && edge[a][d] && edge[c][b] && edge[b][c] && candidate({b,c,a,d})) return true;
                        if (capped) return false;
                    }
                }
            }
        }
        return false;
    }

    bool reset(Mask used) {
        if (tick()) return false;
        int slot = -1, size = Cards + 1;
        for (int i = 0; i < Cards; ++i) {
            if (q[i] >= 0) continue;
            const Mask candidates = names[i] & ~used;
            const int count = __builtin_popcountll(uint64_t(candidates))
                              + __builtin_popcountll(uint64_t(candidates >> 64));
            if (count < size) {
                slot = i;
                size = count;
            }
        }
        if (slot < 0) {
            ++resets;
            Path initial;
            for (int i = 0; i < Cards; ++i) {
                initial.deck[i] = q[i];
                initial.locations[q[i]] = i;
            }
            std::array<Path, Messages> paths;
            paths.fill(initial);
            return solve(paths);
        }
        const Mask allowed = names[slot] & ~used;
        for (int pos = -1; pos < Cards; ++pos) {
            const int g = pos < 0 ? preferred_q[slot] : pos;
            if (pos == preferred_q[slot] || !(allowed & bit(g))) continue;
            q[slot] = g;
            if (reset(used | bit(g))) return true;
            q[slot] = -1;
            if (capped) return false;
        }
        return false;
    }
};
} // namespace

extern "C" int sd1786_walk(const int* lengths, const int* cipher, const int* crib,
                          const int* readers, const int* rows, const int* free_flags,
                          const int* preferred_q, const uint64_t* domains, double seconds,
                          int* output, uint64_t* stats) {
    Search s{};
    s.lengths = lengths;
    s.cipher = cipher;
    s.crib = crib;
    s.readers = readers;
    s.preferred_q = preferred_q;
    s.deadline = cpu() + seconds;
    for (int m = 1; m < Messages; ++m) s.starts[m] = s.starts[m-1] + lengths[m-1];
    s.q.fill(-1);
    s.read_at.fill(-1);
    Sites row{};
    for (int x = 0; x < Letters; ++x) {
        s.read_at[readers[x]] = x;
        s.banks |= bit(readers[x]);
        s.fixed[x] = !free_flags[x];
        std::copy_n(rows + x * Cards, Cards, row.begin());
        s.preferred[x] = s.model[x] = pack(row);
        for (int dest = 0; dest < Cards; ++dest) {
            const int offset = 2 * (x * Cards + dest);
            const Mask options = Mask(domains[offset+1]) << 64 | domains[offset];
            for (int raw = 0; raw < Cards; ++raw)
                if (options & bit((raw + 1) % Cards)) s.destinations[x][raw] |= bit(dest);
        }
    }
    for (int y = 0; y < Cards; ++y) {
        const int offset = 2 * (Letters * Cards + y);
        s.names[y] = Mask(domains[offset+1]) << 64 | domains[offset];
    }
    const bool valid = s.reset(0);
    stats[0] = s.nodes;
    stats[1] = s.rows;
    stats[2] = s.resets;
    if (!valid) return s.capped ? 0 : -1;
    std::copy(s.q.begin(), s.q.end(), output);
    output += Cards;
    for (const auto& move : s.model) {
        row = unpack(move);
        std::copy(row.begin(), row.end(), output);
        output += Cards;
    }
    return 1;
}
