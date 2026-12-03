#pragma once

#include "model.hpp"

#include <span>

constexpr std::array<Edge, 6> square_pairs{{{0, 1}, {0, 2}, {0, 3}, {1, 2}, {1, 3}, {2, 3}}};
using Index = std::array<int, 4>;
using SupportLists = std::array<std::vector<Candidate>, 4>;

class PairTable {
    int width = 0;
    std::array<std::vector<Mask>, 2> data;

public:
    void reset(int left_count, int right_count) {
        width = (right_count + 63) / 64;
        for (auto &row : data) row.assign(left_count * width, 0);
    }

    void mark(int a, int b, bool square) {
        int position = a * width + b / 64;
        Mask bit = Mask{1} << (b % 64);
        data[0][position] |= bit;
        if (square) data[1][position] |= bit;
    }

    std::span<const Mask> partners(int index, bool require_square) const {
        return std::span(data[require_square]).subspan(index * width, width);
    }
};

using PairTables = std::array<PairTable, 6>;

template <typename Visitor>
bool visit_joins(const PairTables &pair, int left_size, unsigned required, Visitor visit) {
    auto neighbors = [&](int edge, int value) {
        return pair[edge].partners(value, (required >> edge) & 1);
    };
    for (int a = 0; a < left_size; ++a) {
        auto after_a = neighbors(0, a);
        auto ac = neighbors(1, a);
        auto ad = neighbors(2, a);
        for (int bw = 0; bw < int(after_a.size()); ++bw) {
            for (Mask b_set = after_a[bw]; b_set;) {
                int b = bw * 64 + take_first(b_set);
                auto bc = neighbors(3, b);
                auto bd = neighbors(4, b);
                for (int cw = 0; cw < int(ac.size()); ++cw) {
                    for (Mask c_set = ac[cw] & bc[cw]; c_set;) {
                        int c = cw * 64 + take_first(c_set);
                        auto cd = neighbors(5, c);
                        for (int dw = 0; dw < int(cd.size()); ++dw) {
                            for (Mask ds = ad[dw] & bd[dw] & cd[dw]; ds;) {
                                if (visit(Index{a, b, c, dw * 64 + take_first(ds)})) return true;
                            }
                        }
                    }
                }
            }
        }
    }
    return false;
}

inline Index join_halves(const PairTables &pair, int left_size, unsigned required) {
    Index result{-1, -1, -1, -1};
    visit_joins(pair, left_size, required, [&](const Index &value) {
        result = value;
        return true;
    });
    return result;
}

class Catalog {
    const int choices;
    std::vector<Mask> table;

    Mask &at(int a, int b, int c) { return table[(a * choices + b) * choices + c]; }

public:
    Catalog(int n, const std::string &filename) : choices(n), table(n * n * n) {
        std::ifstream bytes(filename, std::ios::binary);
        if (!bytes) throw std::runtime_error("missing audited catalog");
        for (int a = 0; a < n; ++a) {
            for (int b = 0; b < n; ++b) {
                if (map_bit(a) == map_bit(b)) continue;
                for (int c = a + 1; c < n; ++c) {
                    if ((map_bit(a) | map_bit(b)) & map_bit(c)) continue;
                    for (int d = 0; d < n; ++d) {
                        if ((map_bit(a) | map_bit(b) | map_bit(c)) & map_bit(d)) continue;
                        const int cell = bytes.get();
                        if (cell != 0 && cell != 1) throw std::runtime_error("invalid catalog");
                        if (!cell) continue;
                        at(a, b, c) |= Mask{1} << d;
                        at(c, d, a) |= Mask{1} << b;
                    }
                }
            }
        }
        if (bytes.get() != std::char_traits<char>::eof()) throw std::runtime_error("extra catalog bytes");
    }

    Mask next(int a, int b, int c) const { return table[(a * choices + b) * choices + c]; }

    bool test(int a, int b, int c, int d) const { return next(a, b, c) & (Mask{1} << d); }
};

inline std::vector<Candidate> square_support(const Packet &input, const Catalog &catalog,
                                              const Column &key) {
    std::vector<int> active;
    for (int row = 0; row < input.rows; ++row) {
        if (key[row] >= 0) active.push_back(row);
    }
    std::vector<Candidate> candidates;
    const Mask occupied = column_mask(key);
    const int row0 = active[0], row1 = active[1];
    const int row2 = active.size() == 3 ? active[2] : -1;
    Column column;
    column.fill(-1);
    for (int a = 0; a < input.choices; ++a) {
        if (map_bit(a) & occupied) continue;
        column[row0] = a;
        for (Mask partners = catalog.next(key[row0], key[row1], a); partners;) {
            int b = take_first(partners);
            if (map_bit(b) & occupied) continue;
            column[row1] = b;
            if (row2 < 0) {
                candidates.emplace_back(column);
                continue;
            }
            Mask ends = catalog.next(key[row0], key[row2], a) &
                        catalog.next(key[row1], key[row2], b);
            while (ends) {
                int c = take_first(ends);
                if (map_bit(c) & occupied) continue;
                column[row2] = c;
                candidates.emplace_back(column);
            }
        }
    }
    return candidates;
}

inline bool cross_square(const Packet &input, const Catalog &catalog, const Candidate &a,
                         const Candidate &b, int first, int second) {
    if (input.rows != 4) return true;
    Index shared{};
    int count = 0;
    for (int row = 0; row < 4; ++row) {
        if (row != first && row != second && a.column[row] >= 0 && b.column[row] >= 0) {
            shared[count++] = row;
        }
    }
    if (count < 2) return true;
    const int r = shared[0], s = shared[1];
    return catalog.test(a.column[r], a.column[s], b.column[r], b.column[s]);
}

