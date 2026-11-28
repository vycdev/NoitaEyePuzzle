// Step 2017 uses the original bank and swap search with explicit space flags.
#define DS2017
#include "ds2017_md2014.inc"

namespace {
bool prefix_possible(const Packet& input, const Paths& paths, const Move& move, int space) {
    bool consistent;
    const Deck known = paths.anchors(input, space, consistent);
    const int forbidden = move.forbidden(space);
    if (!consistent || space == forbidden) return false;
    const auto allowed = paths.domains(input, space, forbidden);
    Mask forced = bit(space), owned = 0;
    for (int glyph = 0; glyph < Cards; ++glyph) {
        if (known[glyph] < 0) continue;
        const int slot = known[glyph];
        if (!allowed[glyph][slot]) return false;
        owned |= bit(slot);
        forced |= allowed[glyph][slot];
    }
    if (!bank_exists(forced, forbidden)) return false;

    std::array<Mask, Cards> slots{};
    Mask before;
    do {
        before = forced;
        for (int glyph = 0; glyph < Cards; ++glyph) {
            if (known[glyph] >= 0 || paths.by_glyph[glyph].empty()) continue;
            Mask common = All;
            slots[glyph] = 0;
            for (int slot = 0; slot < Cards; ++slot) {
                const Mask reads = allowed[glyph][slot];
                if ((owned & bit(slot)) || !reads || !bank_exists(forced | reads, forbidden)) continue;
                slots[glyph] |= bit(slot);
                common &= reads;
            }
            if (!slots[glyph]) return false;
            forced |= common;
        }
    } while (forced != before);

    Deck owner;
    owner.fill(-1);
    const auto augment = [&](auto&& visit, int glyph, Mask& tried) -> bool {
        for (int slot = 0; slot < Cards; ++slot) {
            const Mask choice = bit(slot);
            if (!(slots[glyph] & choice) || (tried & choice)) continue;
            tried |= choice;
            if (owner[slot] < 0 || visit(visit, owner[slot], tried)) {
                owner[slot] = glyph;
                return true;
            }
        }
        return false;
    };
    for (int glyph = 0; glyph < Cards; ++glyph) {
        if (!slots[glyph]) continue;
        Mask tried = 0;
        if (!augment(augment, glyph, tried)) return false;
    }
    return true;
}
}  // namespace

int main() {
    try {
        pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::cout << std::setprecision(12);
        std::string mode;
        while (std::cin >> mode) {
            Timer timer;
            uint64_t seed;
            std::cin >> seed >> timer.cpu_cap >> timer.deadline;
            Packet input;
            input.read();
            Deck row;
            for (int& slot : row) std::cin >> slot;
            for (int& flag : input.flags) {
                std::cin >> flag;
                if (flag < -1 || flag > 1) throw std::runtime_error("space flag");
            }
            if (!std::cin || !permutation(row)) throw std::runtime_error("space move or flags");
            const Move move(row);
            if (Cards == 83 && move.arcs.size() != 16) throw std::runtime_error("move width");
            if (mode == "probe") {
                const Paths paths(input, move);
                std::vector<int> sites;
                for (int space = 0; space < Cards; ++space)
                    if (prefix_possible(input, paths, move, space)) sites.push_back(space);
                std::cout << "probe " << timer.used() << " " << sites.size();
                for (int space : sites) std::cout << " " << space;
                std::cout << '\n';
                continue;
            }
            Deck deck;
            int site;
            for (int& glyph : deck) std::cin >> glyph;
            std::cin >> site;
            if (!std::cin || !permutation(deck) || site < 0 || site >= Cards)
                throw std::runtime_error("seed deck or space site");
            if (mode == "search") {
                RNG rng(seed);
                search(input, move, timer, rng, deck, site);
            } else if (mode == "polish") {
                polish(input, move, timer, inverse(deck), site);
            } else {
                throw std::runtime_error("expected probe, search or polish");
            }
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
