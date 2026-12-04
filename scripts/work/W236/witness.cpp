#include <bit>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <iostream>
#include <random>
#include <stdexcept>
#include <vector>

struct Occurrence {
    std::size_t tape;
    std::size_t position;
};

struct Tape {
    std::vector<int> counts;
    std::uint64_t plus = 0;
    std::uint64_t minus;
    std::uint64_t illegal = 0;

    explicit Tape(std::size_t size)
        : counts(size), minus((std::uint64_t{1} << size) - 1) {}

    void change(std::size_t position, int increment) {
        const auto mask = std::uint64_t{1} << position;
        counts[position] += increment;
        const int count = counts[position];
        plus = (plus & ~mask) | (count == 2 ? mask : 0);
        minus = (minus & ~mask) | (count == 0 ? mask : 0);
        illegal = (illegal & ~mask) | (count == 3 ? mask : 0);
    }

    int cost() const {
        auto remaining = plus | minus;
        int repeats = 0;
        bool have_previous = false;
        bool previous = false;
        while (remaining) {
            const auto cell = remaining & (0 - remaining);
            const bool positive = (cell & plus) != 0;
            repeats += have_previous && previous == positive;
            previous = positive;
            have_previous = true;
            remaining &= remaining - 1;
        }
        const int defects = std::popcount(illegal) + std::max(0, repeats - 1);
        return 32 * defects + (repeats > 0);
    }
};

struct Packet {
    std::vector<std::vector<std::size_t>> panels;
    std::vector<Tape> tapes;
    std::vector<std::vector<Occurrence>> occurrences;
    std::vector<int> members;

    explicit Packet(int inventory, int panel_count)
        : panels(panel_count), occurrences(inventory), members(inventory) {
        for (auto& panel : panels) {
            int alternatives;
            std::cin >> alternatives;
            for (int p = 0; p < alternatives; ++p) {
                std::size_t count;
                std::cin >> count;
                if (count >= 64) {
                    throw std::invalid_argument("too many triplets for the bit mask");
                }
                panel.push_back(tapes.size());
                tapes.emplace_back(count);
                for (std::size_t position = 0; position < count; ++position) {
                    for (int index = 0; index < 3; ++index) {
                        int glyph;
                        std::cin >> glyph;
                        occurrences.at(glyph).push_back({panel.back(), position});
                    }
                }
            }
        }
    }

    void flip(int glyph) {
        members[glyph] ^= 1;
        const int delta = members[glyph] ? 1 : -1;
        for (const auto& cell : occurrences[glyph]) {
            tapes[cell.tape].change(cell.position, delta);
        }
    }

    int cost() const {
        int total = 0;
        for (const auto& panel : panels) {
            int best = tapes[panel.front()].cost();
            for (auto tape : panel) {
                best = std::min(best, tapes[tape].cost());
            }
            total += best;
        }
        return total;
    }
};

int main() {
    int inventory, panel_count, anchor, restarts, moves;
    std::uint64_t seed;
    if (!(std::cin >> inventory >> panel_count >> anchor >> restarts >> moves >> seed)) {
        return 2;
    }
    Packet packet(inventory, panel_count);
    std::mt19937_64 random(seed);
    std::uniform_real_distribution<double> unit(0.0, 1.0);
    std::uniform_int_distribution<int> glyph_other_than_anchor(0, inventory - 2);
    packet.flip(anchor);
    int best = packet.cost();
    auto best_members = packet.members;
    long long proposals = 0;
    const auto retain = [&](int cost) {
        if (cost < best) {
            best = cost;
            best_members = packet.members;
        }
    };

    for (int restart = 0; restart < restarts && best >= 32; ++restart) {
        for (int glyph = 0; glyph < inventory; ++glyph) {
            if (glyph != anchor && packet.members[glyph] != (unit(random) < 1.0 / 3.0)) {
                packet.flip(glyph);
            }
        }
        int current = packet.cost();
        retain(current);
        for (int move = 0; move < moves && best >= 32; ++move) {
            int glyph = glyph_other_than_anchor(random);
            glyph += glyph >= anchor;
            packet.flip(glyph);
            const int candidate = packet.cost();
            const int difference = candidate - current;
            const double fraction = static_cast<double>(move) / moves;
            const double temperature = 42.0 * std::pow(0.025, fraction);
            if (difference <= 0 || unit(random) < std::exp(-difference / temperature)) {
                current = candidate;
                retain(current);
            } else {
                packet.flip(glyph);
            }
            ++proposals;
        }
    }
    std::cout << best << ' ' << proposals;
    for (int glyph = 0; glyph < inventory; ++glyph) {
        if (best_members[glyph]) {
            std::cout << ' ' << glyph;
        }
    }
    std::cout << '\n';
}
