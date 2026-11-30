// Necessary conditions for a Separator opening with the move size withheld.
#include <array>
#include <bitset>
#include <cstdint>
#include <vector>

namespace {
constexpr int MaxCards = 83;
constexpr int MaxReaders = 27;
constexpr int MaxDepth = 270;

struct Observation {
    int letter;
    int offset;
    int glyph;
};

struct Board {
    int before;
    int shift;
    int first = -1;
};

struct Readers {
    int n;
    std::array<int, MaxReaders> parent;
    std::array<int, MaxReaders> distance{};

    explicit Readers(int cards, int count) : n(cards) {
        for (int a = 0; a < count; ++a) {
            parent[a] = a;
        }
    }

    int wrap(int p) const {
        p %= n;
        return p < 0 ? p + n : p;
    }

    // distance[a] is the site of a minus the site of its parent.
    int root(int a) {
        if (parent[a] != a) {
            int b = parent[a];
            parent[a] = root(b);
            distance[a] = wrap(distance[a] + distance[b]);
        }
        return parent[a];
    }

    bool equate(int a, int x, int b, int y) {
        int ra = root(a);
        int rb = root(b);
        int delta = wrap(distance[a] + x - distance[b] - y);
        if (ra == rb) {
            return delta == 0;
        }
        parent[rb] = ra;
        distance[rb] = delta;
        return true;
    }
};

struct Support {
    std::bitset<MaxCards> moved;
    std::bitset<MaxCards> fixed;
    std::array<int8_t, MaxCards> source{};
    std::array<int8_t, MaxCards> target{};
};
}  // namespace

extern "C" int bf2107_refute(int n, int count, int low, int high, int separated, int depth,
                             const int16_t* parents, const uint8_t* glyphs,
                             const uint8_t* labels) {
    if (n < 2 || n > MaxCards || count < 2 || count > MaxReaders || count > n ||
        low < 0 || high > n || low > high || depth < 0 || depth > MaxDepth) {
        return -1;
    }

    Readers readers(n, count);
    const int space = count - 1;
    std::array<Board, MaxDepth + 1> boards;
    std::array<Observation, MaxDepth> observations;
    std::array<int, MaxDepth> next;
    std::array<int, MaxDepth> after;
    std::array<int, MaxDepth> offset_after;
    std::array<bool, MaxReaders> present{};
    present[space] = true;
    boards[0] = Board{-1, 0};
    int board_count = 1;

    for (int i = 0; i < depth; ++i) {
        int parent = parents[i];
        int letter = labels[i];
        if (parent < -1 || parent >= i || letter >= count || glyphs[i] >= n) {
            return -1;
        }
        int board = parent == -1 ? 0 : after[parent];
        int offset = parent == -1 ? 0 : offset_after[parent];
        observations[i] = Observation{letter, offset, glyphs[i]};
        next[i] = boards[board].first;
        boards[board].first = i;
        present[letter] = true;
        if (letter == space) {
            after[i] = board_count;
            offset_after[i] = 0;
            boards[board_count++] = Board{board, offset + 1};
        } else {
            after[i] = board;
            offset_after[i] = offset + 1;
        }
    }

    // All claims on one board are reads from the same permutation, with known
    // rotation offsets. A repeated glyph gives a modular site difference.
    for (int board = 0; board < board_count; ++board) {
        std::array<int, MaxCards> first{};
        for (int i = boards[board].first; i != -1; i = next[i]) {
            const auto a = observations[i];
            if (int seen = first[a.glyph]) {
                const auto b = observations[seen - 1];
                if (!readers.equate(a.letter, a.offset, b.letter, b.offset)) {
                    return 1;
                }
            } else {
                first[a.glyph] = i + 1;
            }
        }
    }

    std::array<int, MaxReaders> component;
    for (int a = 0; a < count; ++a) {
        component[a] = readers.root(a);
    }
    for (int a = 0; a < count; ++a) {
        if (!present[a]) {
            continue;
        }
        for (int b = 0; b < a; ++b) {
            if (present[b] && component[a] == component[b]) {
                int difference = readers.wrap(readers.distance[a] - readers.distance[b]);
                if (difference == 0 || (separated && (difference == 1 || difference == n - 1))) {
                    return 2;
                }
            }
        }
    }

    std::array<int, MaxDepth> coordinate;
    for (int board = 0; board < board_count; ++board) {
        std::array<std::array<int, MaxCards>, MaxReaders> used{};
        for (int i = boards[board].first; i != -1; i = next[i]) {
            const auto a = observations[i];
            int at = readers.wrap(readers.distance[a.letter] + a.offset);
            coordinate[i] = at;
            int& glyph = used[component[a.letter]][at];
            if (glyph != 0 && glyph != a.glyph + 1) {
                return 3;
            }
            glyph = a.glyph + 1;
        }
    }

    // Within a component the unknown origin cancels. A single shared move
    // must respect all source/destination equations in that coordinate frame.
    // Each component gives a separate necessary bound on the same support.
    std::array<Support, MaxReaders> support{};
    for (int board = 1; board < board_count; ++board) {
        const auto edge = boards[board];
        for (int i = edge.first; i != -1; i = next[i]) {
            const auto a = observations[i];
            int root = component[a.letter];
            auto& s = support[root];
            int dest = coordinate[i];
            for (int j = boards[edge.before].first; j != -1; j = next[j]) {
                const auto b = observations[j];
                if (root != component[b.letter]) {
                    continue;
                }
                int src = readers.wrap(coordinate[j] - edge.shift);
                if (a.glyph == b.glyph) {
                    if ((s.source[dest] && s.source[dest] != src + 1) ||
                        (s.target[src] && s.target[src] != dest + 1)) {
                        return 4;
                    }
                    s.source[dest] = src + 1;
                    s.target[src] = dest + 1;
                    if (src == dest) {
                        s.fixed.set(src);
                    } else {
                        s.moved.set(src);
                        s.moved.set(dest);
                    }
                } else if (src == dest) {
                    s.moved.set(src);
                }
            }
        }
    }

    for (int a = 0; a < count; ++a) {
        if (component[a] != a) {
            continue;
        }
        const auto& s = support[a];
        if ((s.moved & s.fixed).any() || s.moved.count() > static_cast<unsigned>(high) ||
            s.fixed.count() > static_cast<unsigned>(n - low)) {
            return 5;
        }
    }
    return 0;
}
