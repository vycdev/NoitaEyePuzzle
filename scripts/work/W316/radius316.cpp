// The reused source's original main has an implicit return, which only applies
// to the actual program entry point. The renamed optimizer is never called.
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wreturn-type"
#define main w236_witness_main
#include "../W236/witness.cpp"
#undef main
#pragma clang diagnostic pop

#include <array>

int main() {
    int inventory, panel_count, anchor, centers;
    if (!(std::cin >> inventory >> panel_count >> anchor >> centers)) {
        return 2;
    }
    Packet packet(inventory, panel_count);
    for (int center = 0; center < centers; ++center) {
        std::vector<int> reference(inventory, 0);
        int size;
        std::cin >> size;
        for (int j = 0; j < size; ++j) {
            int glyph;
            std::cin >> glyph;
            reference.at(glyph) = 1;
        }
        if (!reference.at(anchor)) {
            return 3;
        }
        for (int glyph = 0; glyph < inventory; ++glyph) {
            if (reference[glyph] != packet.members[glyph]) {
                packet.flip(glyph);
            }
        }

        int visited = 0;
        const auto inspect = [&](std::array<int, 2> flips, int count) {
            ++visited;
            std::vector<unsigned int> phases;
            for (const auto& panel : packet.panels) {
                unsigned int mask = 0;
                for (std::size_t p = 0; p < panel.size(); ++p) {
                    if (packet.tapes[panel[p]].cost() < 32) {
                        mask |= 1U << p;
                    }
                }
                if (!mask) {
                    return;
                }
                phases.push_back(mask);
            }
            std::cout << "S " << count;
            for (int j = 0; j < count; ++j) {
                std::cout << ' ' << flips[j];
            }
            for (const auto mask : phases) {
                std::cout << ' ' << mask;
            }
            std::cout << '\n';
        };

        inspect({-1, -1}, 0);
        for (int a = 0; a < inventory; ++a) {
            if (a == anchor) {
                continue;
            }
            packet.flip(a);
            inspect({a, -1}, 1);
            packet.flip(a);
        }
        for (int a = 0; a < inventory; ++a) {
            if (a == anchor) {
                continue;
            }
            packet.flip(a);
            for (int b = a + 1; b < inventory; ++b) {
                if (b == anchor) {
                    continue;
                }
                packet.flip(b);
                inspect({a, b}, 2);
                packet.flip(b);
            }
            packet.flip(a);
        }
        std::cout << "N " << visited << '\n';
    }
}
