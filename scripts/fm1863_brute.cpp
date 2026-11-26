// Independent small-deck oracle. Carry every physical card and enumerate
// fixed banks, reader sequences and local shape sequences directly.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <set>
#include <stdexcept>
#include <vector>

namespace {
using Deck = std::array<int, 13>;
constexpr int max_toy_length = 6;
using Counts = std::array<std::set<uint64_t>, max_toy_length + 1>;
using Cycle = std::vector<int>;
using Shape = std::vector<Cycle>;

struct Brute {
    const int n, bank_size, length;
    const bool read_anchor;
    std::vector<Shape> shapes;
    Counts patterns;
    std::vector<int> bank;
    uint64_t schedules = 0, banks = 0;

    Brute(int cards, int readers, int depth, int anchor, std::istream& in)
        : n(cards), bank_size(readers), length(depth), read_anchor(anchor) {
        if (n < 7 || n > 13 || length < 1 || length > max_toy_length || 2 * bank_size > n)
            throw std::runtime_error("bad toy size");
        int size;
        if (!(in >> size)) throw std::runtime_error("menu size missing");
        shapes.resize(size);
        for (Shape& shape : shapes) {
            int count;
            in >> count;
            shape.resize(count);
            for (Cycle& cycle : shape) {
                int width;
                in >> width;
                cycle.resize(width);
                for (int& offset : cycle) in >> offset;
            }
        }
        if (!in) throw std::runtime_error("truncated shape file");
    }

    Deck move(const Deck& before, int reader, const Shape& shape) const {
        Deck advanced{}, after{};
        for (int p = 0; p < n; ++p) advanced[p] = before[(p + 1) % n];
        after = advanced;
        int anchor = read_anchor ? reader - 1 : 0;
        for (const Cycle& cycle : shape) {
            for (size_t j = 0; j < cycle.size(); ++j) {
                int source = (anchor + cycle[j] + 2 * n) % n;
                int target = (anchor + cycle[(j + 1) % cycle.size()] + 2 * n) % n;
                after[target] = advanced[source];
            }
        }
        return after;
    }

    void sequences(const Deck& deck, Deck labels, int next, uint64_t code, int t) {
        for (int reader : bank) {
            int card = deck[reader], previous = labels[card];
            int label = previous < 0 ? next : previous;
            labels[card] = label;
            uint64_t extended = (code << 4) | label;
            patterns[t + 1].insert(extended);
            if (t + 1 == length) {
                // All of the last-step choices emit the same card.
                schedules += shapes.size();
            } else {
                for (const Shape& shape : shapes)
                    sequences(move(deck, reader, shape), labels, next + (previous < 0), extended, t + 1);
            }
            labels[card] = previous;
        }
    }

    void banks_from(int start) {
        if (static_cast<int>(bank.size()) == bank_size) {
            Deck deck{}, labels{};
            std::iota(deck.begin(), deck.begin() + n, 0);
            labels.fill(-1);
            ++banks;
            sequences(deck, labels, 0, 0, 0);
            return;
        }
        for (int p = start; p < n; ++p) {
            if (p == n - 1 && !bank.empty() && bank.front() == 0) continue;
            bank.push_back(p);
            banks_from(p + 2);
            bank.pop_back();
        }
    }

    void run() {
        banks_from(0);
        std::cout << banks << ' ' << schedules << '\n';
        for (int t = 1; t <= length; ++t) {
            std::cout << t;
            for (uint64_t code : patterns[t]) std::cout << ' ' << std::hex << code << std::dec;
            std::cout << '\n';
        }
    }
};
}  // namespace

int main(int argc, char** argv) {
    if (argc != 6) return 2;
    std::ifstream input(argv[5]);
    Brute model(std::stoi(argv[1]), std::stoi(argv[2]), std::stoi(argv[3]), std::stoi(argv[4]), input);
    model.run();
}
