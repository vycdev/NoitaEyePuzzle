// Exhaust the historical one-action, equal-activity fibre.
// The deck lives in a co-rotating frame. Physical rotation is replayed in Python.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
constexpr int size = 83;
constexpr double cpu_limit = 90.0;
using Positions = std::array<int, size>;

struct Move {
    int first, second;
};

struct Witness {
    int site;
    Move move;
};

struct Ring {
    Positions initial, bank;
    std::array<Move, size> actions;
    std::vector<std::vector<int>> bodies;

    Ring() {
        int body_count;
        std::cin >> body_count;
        if (body_count != 9) throw std::runtime_error("expected nine reset bodies");
        bodies.resize(body_count);
        for (auto& body : bodies) {
            int length;
            std::cin >> length;
            body.resize(length);
        }
        for (int& position : initial) std::cin >> position;
        for (int& reader : bank) std::cin >> reader;
        for (auto& action : actions) std::cin >> action.first >> action.second;
        for (auto& body : bodies) {
            for (int& card : body) std::cin >> card;
        }
        if (!std::cin) throw std::runtime_error("truncated packet");
    }

    bool legal_swap(int site, int first, int second) const {
        int after_rotation = (site + 1) % size;
        if (after_rotation == first) after_rotation = second;
        else if (after_rotation == second) after_rotation = first;
        return !bank[after_rotation];
    }

    bool decode(std::string& tokens) const {
        tokens.clear();
        for (const auto& body : bodies) {
            Positions position = initial;
            Positions cards;
            for (int card = 0; card < size; ++card) cards[position[card]] = card;
            int phase = 0;
            for (int card : body) {
                int site = (position[card] + phase) % size;
                if (!bank[site]) return false;
                tokens.push_back(static_cast<char>(site));
                phase = (phase + 1) % size;
                auto move = actions[site];
                if (move.first >= 0) {
                    int first = (move.first + size - phase) % size;
                    int second = (move.second + size - phase) % size;
                    std::swap(position[cards[first]], position[cards[second]]);
                    std::swap(cards[first], cards[second]);
                }
            }
        }
        return true;
    }
};

double seconds_since(std::clock_t begin) {
    return static_cast<double>(std::clock() - begin) / CLOCKS_PER_SEC;
}

void print_hex(const std::string& tokens) {
    const char* digits = "0123456789abcdef";
    for (unsigned char site : tokens) std::cout << digits[site >> 4] << digits[site & 15];
}
}

int main() {
    const auto begin = std::clock();
    Ring ring;
    std::string planted, tokens;
    if (!ring.decode(planted)) throw std::runtime_error("planted key missed the bank");
    std::map<std::string, Witness> catalogue;
    std::uint64_t tested = 0;
    std::uint64_t covered = 0;
    bool capped = false;
    for (int site = 0; site < size && !capped; ++site) {
        const Move original = ring.actions[site];
        // Changing an inactive action alone would raise the total active count.
        if (!ring.bank[site] || original.first < 0) continue;
        for (int first = 0; first < size && !capped; ++first) {
            for (int second = first + 1; second < size; ++second) {
                if (seconds_since(begin) >= cpu_limit) {
                    capped = true;
                    break;
                }
                if ((first == original.first && second == original.second) ||
                    !ring.legal_swap(site, first, second)) continue;
                ring.actions[site] = {first, second};
                ++tested;
                if (!ring.decode(tokens)) continue;
                ++covered;
                if (tokens != planted) catalogue.try_emplace(tokens, Witness{site, {first, second}});
            }
        }
        ring.actions[site] = original;
    }
    std::cout << !capped << ' ' << tested << ' ' << covered << ' ' << catalogue.size() << ' '
              << seconds_since(begin) << '\n';
    print_hex(planted);
    std::cout << '\n';
    for (const auto& [vector, witness] : catalogue) {
        std::cout << witness.site << ' ' << witness.move.first << ' ' << witness.move.second << ' ';
        print_hex(vector);
        std::cout << '\n';
    }
}
