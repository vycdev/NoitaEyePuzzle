// Fixed-move deck fit with a second-solution check after the first witness.
#define SD_TOY
#include "sd2019_v1.cpp"

namespace {

struct Cursor {
    size_t index = 0;
    Deck chart = identity();  // Coordinate of each reset slot at the next read.
};

struct DeckFit {
    const Packet& packet;
    const Move& move;
    const Timer& timer;
    int forbidden = move.forbidden(Space);
    Deck positions{};
    std::array<std::vector<Placement>, Cards> domains;
    std::vector<Deck> solutions;
    uint64_t nodes = 0;
    bool capped = false;

    void advance(Cursor& cursor, bool space) const {
        for (int& p : cursor.chart) {
            p = wrap(p - 1);
            if (space) p = move.push[p];
        }
        ++cursor.index;
    }

    bool add_site(Mask& bank, int site) const {
        const Mask merged = bank | bit(site);
        if (merged != bank && !bank_exists(merged, forbidden)) return false;
        bank = merged;
        return true;
    }

    void walk(Mask slots, Mask bank, std::vector<Cursor> cursors) {
        if (solutions.size() == 2 || capped) return;
        if ((++nodes & 63) == 1 && timer.over()) {
            capped = true;
            return;
        }
        std::array<std::array<int, 9>, Cards> fronts{};
        std::array<int, Cards> front_counts{};
        for (size_t b = 0; b < cursors.size(); ++b) {
            auto& cursor = cursors[b];
            const auto& body = packet.bodies[b];
            while (cursor.index < body.size()) {
                const int glyph = packet.glyphs[body[cursor.index]];
                if (positions[glyph] < 0) {
                    fronts[glyph][front_counts[glyph]++] = int(b);
                    break;
                }
                const int site = cursor.chart[positions[glyph]];
                if (!add_site(bank, site)) return;
                advance(cursor, site == Space);
            }
        }
        if (slots == All) {
            solutions.push_back(inverse(positions));
            return;
        }
        int smallest = Cards + 1;
        int chosen = -1;
        std::array<Placement, Cards> choices{};
        const Mask neighbors = (next_sites(bank) | prev_sites(bank)) & ~bank;
        Mask assignable_slots = 0;
        for (int g = 0; g < Cards; ++g) {
            if (positions[g] >= 0) continue;
            std::array<Placement, Cards> live{};
            int size = 0;
            for (auto placement : domains[g]) {
                if ((slots & bit(placement.slot)) || (neighbors & placement.sites)) continue;
                Mask sites = bank | placement.sites;
                if (!partial_bank(sites, forbidden)) continue;
                bool compatible = true;
                for (int k = 0; k < front_counts[g]; ++k) {
                    const int b = fronts[g][k];
                    if (!add_site(sites, cursors[b].chart[placement.slot])) {
                        compatible = false;
                        break;
                    }
                }
                if (compatible) {
                    placement.sites = sites;
                    live[size++] = placement;
                    assignable_slots |= bit(placement.slot);
                }
            }
            if (!size) return;
            if (size < smallest || (size == smallest && front_counts[g] > front_counts[chosen])) {
                smallest = size;
                chosen = g;
                choices = live;
            }
        }
        if ((slots | assignable_slots) != All) return;
        for (int k = 0; k < smallest && !capped && solutions.size() < 2; ++k) {
            const auto placement = choices[k];
            if (!bank_exists(placement.sites, forbidden)) continue;
            positions[chosen] = placement.slot;
            walk(slots | bit(placement.slot), placement.sites, cursors);
        }
        positions[chosen] = -1;
    }

    void run() {
        if (packet.bodies.size() > 9) throw std::runtime_error("expected at most nine bodies");
        const Paths paths(packet, move);
        bool consistent;
        positions = paths.anchors(packet, Space, consistent);
        if (!consistent) return;
        Mask bank = bit(Space);
        Mask slots = 0;
        const auto allowed = paths.domains(packet, Space, forbidden);
        for (int g = 0; g < Cards; ++g) {
            if (positions[g] < 0) continue;
            if (!allowed[g][positions[g]]) return;
            slots |= bit(positions[g]);
            bank |= allowed[g][positions[g]];
        }
        if (!bank_exists(bank, forbidden)) return;
        for (int g = 0; g < Cards; ++g) {
            if (positions[g] >= 0) continue;
            for (int p = 0; p < Cards; ++p) {
                if (!(slots & bit(p)) && allowed[g][p]) domains[g].push_back({p, allowed[g][p]});
            }
            if (domains[g].empty()) return;
        }
        std::vector<Cursor> cursors(packet.bodies.size());
        for (size_t b = 0; b < cursors.size(); ++b) {
            for (int cell : packet.bodies[b]) {
                if (packet.flags[cell] < 0) break;
                advance(cursors[b], packet.flags[cell] == 1);
            }
        }
        walk(slots, bank, cursors);
    }
};
}  // namespace

int main() {
    try {
        pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        Timer timer;
        std::cin >> timer.cpu_cap >> timer.deadline;
        Packet packet;
        packet.read();
        for (int& flag : packet.flags) std::cin >> flag;
        Deck pull;
        for (int& p : pull) std::cin >> p;
        if (!std::cin || !legal_width(pull)) throw std::runtime_error("invalid fixed move input");
        Move move(pull);
        DeckFit fit{packet, move, timer, move.forbidden(Space), {}, {}, {}};
        fit.run();
        std::cout << std::setprecision(12) << timer.used() << ' ' << fit.capped << ' '
                  << fit.nodes << '\n';
        for (const auto& deck : fit.solutions) {
            for (int p : deck) std::cout << p << ' ';
            std::cout << '\n';
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
