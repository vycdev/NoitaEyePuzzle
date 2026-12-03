// Literal within-body tetragram scoring for every candidate and name assignment.
#include <array>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
constexpr int sites = 83;

int digit(char c) {
    return c <= '9' ? c - '0' : c - 'a' + 10;
}

double seconds() {
    return static_cast<double>(std::clock()) / CLOCKS_PER_SEC;
}
}

int main(int argc, char** argv) {
    if (argc != 2) throw std::runtime_error("expected a binary language table");
    const double begun = seconds();
    int alphabet, candidates, assignments, bodies;
    std::cin >> alphabet >> candidates >> assignments >> bodies;
    std::vector<int> positions;
    int total = 0;
    for (int body = 0; body < bodies; ++body) {
        int length;
        std::cin >> length;
        for (int i = 0; i + 3 < length; ++i) positions.push_back(total + i);
        total += length;
    }

    std::array<int, sites> masked;
    for (int& value : masked) std::cin >> value;
    std::vector<std::array<unsigned char, sites>> mappings(assignments);
    for (auto& mapping : mappings) {
        for (unsigned char& name : mapping) {
            int value;
            std::cin >> value;
            name = static_cast<unsigned char>(value);
        }
    }
    std::vector<std::vector<unsigned char>> vectors(candidates, std::vector<unsigned char>(total));
    std::vector<std::vector<bool>> window_masks(candidates, std::vector<bool>(positions.size(), false));
    std::vector<bool> common(positions.size(), true);
    for (int candidate = 0; candidate < candidates; ++candidate) {
        std::string hex;
        std::cin >> hex;
        if (hex.size() != 2 * static_cast<std::size_t>(total)) throw std::runtime_error("incorrect body length");
        auto& vector = vectors[candidate];
        for (int i = 0; i < total; ++i) {
            vector[i] = static_cast<unsigned char>(16 * digit(hex[2 * i]) + digit(hex[2 * i + 1]));
        }
        for (std::size_t w = 0; w < positions.size(); ++w) {
            int p = positions[w];
            bool use = masked[vector[p]] + masked[vector[p + 1]] + masked[vector[p + 2]] + masked[vector[p + 3]] <= 1;
            window_masks[candidate][w] = use;
            common[w] = common[w] && use;
        }
    }
    if (!std::cin) throw std::runtime_error("truncated packet");
    std::vector<double> weights(alphabet * alphabet * alphabet * alphabet);
    std::ifstream language_table(argv[1], std::ios::binary);
    language_table.read(reinterpret_cast<char*>(weights.data()), sizeof(double) * weights.size());
    if (!language_table) throw std::runtime_error("truncated language table");

    int common_count = 0;
    for (bool valid : common) common_count += valid;
    int finished = 0;
    for (int candidate = 0; candidate < candidates; ++candidate) {
        if (seconds() - begun >= 60.0) break;
        const auto& vector = vectors[candidate];
        const auto& valid = window_masks[candidate];
        int partial_count = 0;
        for (bool use : valid) partial_count += use;
        for (const auto& mapping : mappings) {
            double partial_sum = 0.0, full_sum = 0.0, common_sum = 0.0;
            for (std::size_t w = 0; w < positions.size(); ++w) {
                int p = positions[w];
                int value = ((mapping[vector[p]] * alphabet + mapping[vector[p + 1]]) * alphabet +
                             mapping[vector[p + 2]]) * alphabet + mapping[vector[p + 3]];
                double weight = weights[value];
                full_sum += weight;
                if (valid[w]) partial_sum += weight;
                if (common[w]) common_sum += weight;
            }
            const double absent = std::numeric_limits<double>::quiet_NaN();
            const std::array<double, 3> means{
                partial_count ? partial_sum / partial_count : absent,
                full_sum / positions.size(),
                common_count ? common_sum / common_count : absent,
            };
            std::cout.write(reinterpret_cast<const char*>(means.data()), sizeof(double) * means.size());
        }
        ++finished;
    }
    std::cerr << finished << ' ' << candidates << ' ' << common_count << ' ' << seconds() - begun << '\n';
}
