// Adapted from W144's exhaustive rotating-frame decoder.
// Enumerate identity and every legal non-original swap at the first active site.
#include <algorithm>
#include <array>
#include <ctime>
#include <iomanip>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
constexpr int size = 83;
using Sites = std::array<int, size>;
using Move = std::array<int, 2>;
using Exposure = std::array<int, 5>;

struct Ring {
    Sites phi{}, bank{}, masked{};
    std::array<Move, size> actions{};
    std::vector<std::vector<int>> bodies;
    int donor_start, donor_width;
    double cap;

    Ring() {
        int count;
        std::cin >> count >> donor_start >> donor_width >> cap;
        bodies.resize(count);
        for (auto& body : bodies) {
            int length;
            std::cin >> length;
            body.resize(length);
        }
        for (int& x : phi) std::cin >> x;
        for (int& x : bank) std::cin >> x;
        masked.fill(-1);
        for (int offset = 0; offset < 5; ++offset) {
            int site;
            std::cin >> site;
            masked.at(site) = offset;
        }
        for (auto& move : actions) std::cin >> move[0] >> move[1];
        for (auto& body : bodies) {
            for (int& card : body) std::cin >> card;
        }
        if (!std::cin || count != 9 || donor_start < 0 ||
            donor_start + donor_width > static_cast<int>(bodies[0].size()))
            throw std::runtime_error("invalid ring input");
    }

    bool legal(int site, const Move& move) const {
        int next = (site + 1) % size;
        if (next == move[0]) next = move[1];
        else if (next == move[1]) next = move[0];
        return !bank[next];
    }

    bool decode(std::string& tokens) const {
        tokens.clear();
        for (const auto& body : bodies) {
            Sites position = phi;
            Sites cards;
            for (int card = 0; card < size; ++card) cards[position[card]] = card;
            int phase = 0;
            for (int card : body) {
                int site = (position[card] + phase) % size;
                if (!bank[site]) return false;
                tokens.push_back(static_cast<char>(site));
                phase = (phase + 1) % size;
                const auto& move = actions[site];
                if (move[0] >= 0) {
                    int first = (move[0] + size - phase) % size;
                    int second = (move[1] + size - phase) % size;
                    std::swap(position[cards[first]], position[cards[second]]);
                    std::swap(cards[first], cards[second]);
                }
            }
        }
        return true;
    }

    Exposure exposure(const std::string& tokens) const {
        Exposure counts{};
        for (int i = donor_start; i < donor_start + donor_width; ++i) {
            int offset = masked[static_cast<unsigned char>(tokens[i])];
            if (offset >= 0) ++counts[offset];
        }
        return counts;
    }
};

double elapsed(std::clock_t begin) {
    return static_cast<double>(std::clock() - begin) / CLOCKS_PER_SEC;
}

void print_hex(const std::string& tokens) {
    const char* digits = "0123456789abcdef";
    for (unsigned char site : tokens) std::cout << digits[site >> 4] << digits[site & 15];
}
}

int main() {
    const auto start = std::clock();
    Ring ring;
    std::string truth, tokens;
    truth.reserve(1027);
    tokens.reserve(1027);
    if (!ring.decode(truth)) throw std::runtime_error("generating key missed the bank");
    const auto wanted = ring.exposure(truth);
    int site = 0;
    while (site < size && (!ring.bank[site] || ring.actions[site][0] < 0)) ++site;
    std::map<std::string, Move> catalogue;
    std::size_t tried = 0, covered = 0;
    bool complete = true;
    if (site < size) {
        const auto original = ring.actions[site];
        const auto visit = [&](const Move& move) {
            if (elapsed(start) >= ring.cap) {
                complete = false;
                return;
            }
            if (move == original || !ring.legal(site, move)) return;
            ring.actions[site] = move;
            ++tried;
            if (!ring.decode(tokens)) return;
            ++covered;
            if (tokens != truth) catalogue.try_emplace(tokens, move);
        };
        visit({-1, -1});
        for (int a = 0; a < size && complete; ++a)
            for (int b = a + 1; b < size && complete; ++b) visit({a, b});
    }
    std::size_t matched = 0;
    std::set<std::string> crops;
    crops.insert(truth.substr(ring.donor_start, ring.donor_width));
    for (const auto& [vector, move] : catalogue) {
        if (ring.exposure(vector) == wanted) {
            ++matched;
            crops.insert(vector.substr(ring.donor_start, ring.donor_width));
        }
    }
    std::cout << complete << ' ' << site << ' ' << tried << ' ' << covered << ' '
              << catalogue.size() << ' ' << matched << ' ' << crops.size() << ' '
              << std::setprecision(9) << elapsed(start) << '\n';
    print_hex(truth);
    std::cout << '\n';
    std::size_t retained = 0;
    for (const auto& [vector, move] : catalogue) {
        if (ring.exposure(vector) != wanted) continue;
        std::cout << move[0] << ' ' << move[1] << ' ';
        print_hex(vector);
        std::cout << '\n';
        if (++retained == 9) break;
    }
}
