// Enumerate anchored memberships through Hamming distance three.
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wreturn-type"
#define main w236_witness_main
#include "../W236/witness.cpp"
#undef main
#pragma clang diagnostic pop

#include <array>

namespace {
void enumerate(Packet& packet, const std::vector<int>& movable, std::size_t next,
               int assigned, int distance, std::array<int, 3>& flips, int& checks) {
    if (assigned == distance) {
        ++checks;
        std::vector<unsigned int> masks;
        for (const auto& panel : packet.panels) {
            unsigned int mask = 0;
            for (std::size_t i = 0; i < panel.size(); ++i) {
                if (packet.tapes[panel[i]].cost() < 32) {
                    mask |= 1U << i;
                }
            }
            if (!mask) {
                return;
            }
            masks.push_back(mask);
        }
        std::cout << "S " << distance;
        for (int i = 0; i < distance; ++i) {
            std::cout << ' ' << flips[i];
        }
        for (const auto mask : masks) {
            std::cout << ' ' << mask;
        }
        std::cout << '\n';
        return;
    }
    const auto needed = static_cast<std::size_t>(distance - assigned);
    for (std::size_t i = next; i + needed <= movable.size(); ++i) {
        const auto glyph = movable[i];
        flips[assigned] = glyph;
        packet.flip(glyph);
        enumerate(packet, movable, i + 1, assigned + 1, distance, flips, checks);
        packet.flip(glyph);
    }
}
}  // namespace

int main() {
    int inventory, panels, anchor, centers;
    if (!(std::cin >> inventory >> panels >> anchor >> centers)) {
        return 2;
    }
    Packet packet(inventory, panels);
    std::vector<int> movable;
    for (int g = 0; g < inventory; ++g) {
        if (g != anchor) {
            movable.push_back(g);
        }
    }
    for (int center = 0; center < centers; ++center) {
        int size;
        std::cin >> size;
        std::vector<int> membership(inventory, 0);
        for (int i = 0; i < size; ++i) {
            int glyph;
            std::cin >> glyph;
            membership.at(glyph) = 1;
        }
        if (!membership.at(anchor)) {
            return 3;
        }
        for (int g = 0; g < inventory; ++g) {
            if (packet.members[g] != membership[g]) {
                packet.flip(g);
            }
        }
        int checks = 0;
        std::array<int, 3> flips{};
        for (int distance = 0; distance <= 3; ++distance) {
            enumerate(packet, movable, 0, 0, distance, flips, checks);
        }
        std::cout << "N " << checks << '\n';
    }
}
