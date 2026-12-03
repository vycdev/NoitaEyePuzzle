#pragma once

#include "../W075/chart_native.hpp"

#include <array>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>

constexpr int choice_limit = 36;
constexpr int row_limit = 4;
constexpr int chart_limit = 9;
using Column = std::array<int, row_limit>;

struct Packet {
    int labels, rows, maps, choices, charts;
    double seconds;
    Maps directed;
    Column supplied;

    Packet() {
        int has_anchor, has_fixed;
        if (!(std::cin >> labels >> rows >> maps >> seconds >> has_anchor >> has_fixed)) {
            throw std::runtime_error("missing packet header");
        }
        assert(1 <= labels && labels <= max_alphabet);
        assert(3 <= rows && rows <= row_limit);
        assert(rows * rows <= maps && maps <= choice_limit / 2);
        choices = 2 * maps;
        charts = 2 * rows + 1;
        directed.resize(choices);
        for (int i = 0; i < maps; ++i) {
            int length;
            std::cin >> length;
            for (int j = 0, x, y; j < length; ++j) {
                std::cin >> x >> y;
                assert(0 <= x && x < labels && 0 <= y && y < labels);
                directed[2 * i].emplace_back(x, y);
                directed[2 * i + 1].emplace_back(y, x);
            }
        }
        supplied.fill(-1);
        if (has_anchor) {
            for (int row = 0; row < rows; ++row) std::cin >> supplied[row];
        }
        if (has_fixed) {
            // Fixed trials are sent as a full placement after the anchor.
            assert(has_anchor);
            forced.resize(rows);
            for (int missing = 0; missing < rows; ++missing) {
                forced[missing].fill(-1);
                for (int row = 0; row < rows; ++row) {
                    if (row != missing) std::cin >> forced[missing][row];
                }
            }
        }
        assert(std::cin);
    }

    std::vector<Column> forced;
    int full() const { return rows; }
    int column(int missing) const { return rows + 1 + missing; }
};

inline Mask map_bit(int choice) { return Mask{1} << (choice / 2); }

inline Mask column_mask(const Column &column) {
    Mask result = 0;
    for (int value : column) {
        if (value >= 0) result |= map_bit(value);
    }
    return result;
}

inline void print_column(std::ostream &out, const Column &column, int rows) {
    out << '[';
    for (int row = 0; row < rows; ++row) {
        if (row) out << ',';
        out << column[row];
    }
    out << ']';
}

struct Candidate {
    Column column;
    Mask ids;

    explicit Candidate(Column value) : column(value), ids(column_mask(value)) {}
};

inline std::uint64_t candidate_code(const Candidate &candidate) {
    std::uint64_t code = 0;
    for (int choice : candidate.column) code = 37 * code + choice + 1;
    return code;
}

inline void print_charts(const std::vector<std::vector<int>> &charts) {
    std::cout << '[';
    for (std::size_t chart = 0; chart < charts.size(); ++chart) {
        if (chart) std::cout << ',';
        std::cout << '[';
        for (std::size_t label = 0; label < charts[chart].size(); ++label) {
            if (label) std::cout << ',';
            std::cout << charts[chart][label];
        }
        std::cout << ']';
    }
    std::cout << ']';
}
