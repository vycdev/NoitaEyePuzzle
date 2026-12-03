#pragma once
#include <array>
#include <bitset>
#include <iostream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

constexpr int chart_size = 83;
using Domain = std::bitset<chart_size>;
using Domains = std::array<Domain, chart_size>;
using Key = std::array<int, chart_size>;

struct Window {
    std::vector<int> glyphs;
    std::string source;
};

struct Input {
    std::string mode;
    bool omission;
    double seconds;
    std::vector<std::string> units;
    std::vector<int> capacity;
    std::vector<Window> windows;
    std::vector<std::pair<int, int>> forbidden;
};

Input read_input() {
    Input input;
    int model, unit_count, letter_count, window_count, query_count;
    if (!(std::cin >> input.mode >> model >> input.seconds >> unit_count
                  >> letter_count >> window_count >> query_count)) {
        throw std::runtime_error("Missing input header");
    }
    input.omission = model == 1;
    input.units.resize(unit_count);
    input.capacity.resize(letter_count);
    input.windows.resize(window_count);
    for (auto& unit : input.units) std::cin >> unit;
    for (int& cap : input.capacity) std::cin >> cap;
    for (auto& window : input.windows) {
        int count;
        std::cin >> count >> window.source;
        window.glyphs.resize(count);
        for (auto& glyph : window.glyphs) std::cin >> glyph;
    }
    input.forbidden.resize(query_count);
    for (auto& query : input.forbidden) std::cin >> query.first >> query.second;
    if (!std::cin) throw std::runtime_error("Incomplete packet");
    return input;
}

struct Timeout {};
inline void print_key(const Key& key) {
    std::cout << '[';
    for (int i = 0; i < chart_size; ++i) {
        if (i) std::cout << ',';
        std::cout << key[i];
    }
    std::cout << ']';
}

