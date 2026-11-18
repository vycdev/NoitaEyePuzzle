// Exhaustively compare toy move sets against raw permutations, and check the
// projected path predicates against explicit position sets.
#include <cassert>
#define MB1405_AUDIT
#include "mb1405_decode.cpp"

template<class Mask> void audit() {
    constexpr int cards = 7, alphabet = 3;
    Solver<Mask> solver;
    solver.n = cards;
    solver.a = alphabet;
    solver.full = (Mask(1) << cards) - 1;
    std::mt19937 random(1405007);
    std::vector<MoveRow> universe;
    std::vector<int> perm(cards);
    std::iota(perm.begin(), perm.end(), 0);
    do {
        try { universe.push_back(solver.pack_bank_row(perm)); }
        catch (const std::runtime_error&) {}
    } while (std::next_permutation(perm.begin(), perm.end()));
    assert(universe.size() == 176);

    MoveDomains<Mask> domains;
    domains.build(cards, alphabet);
    domains.restrict_bank(2, {universe.begin(), universe.begin() + 80});
    for (int fixture = 0; fixture < 400; ++fixture) {
        const int letter = fixture % 2 + 1;
        std::array<Mask, cards> forward{};
        const MoveRow preserved = universe[random() % universe.size()];
        for (int r = 0; r < cards; ++r) {
            forward[r] = random() & solver.full;
            if (fixture % 4 == 0) forward[r] |= Mask(1) << ((r + 1) % cards);
            if (fixture % 4 == 1) forward[r] |= Mask(1) << ((preserved[r] + 1) % cards);
        }
        const auto end = letter == 1 ? universe.end() : universe.begin() + 80;
        std::set<uint32_t> expected, actual;
        for (auto it = universe.begin(); it != end; ++it) {
            bool fits = true;
            for (int r = 0; r < cards; ++r) fits &= bool(forward[r] & (Mask(1) << (((*it)[r] + 1) % cards)));
            if (fits) expected.insert(it->code);
        }
        domains.sync(letter, forward.data(), true);
        domains.for_each_supported_row(letter, [&](MoveRow row) {
            assert(actual.insert(row.code).second);
        });
        assert(expected == actual && actual.size() == domains.count(letter));
    }

    solver.links = {{3, 1, 4}, {4, 2, 5}, {5, 1, 6}};
    solver.d.assign(2 * cards * 7, solver.full);
    typename Solver<Mask>::RepeatWindow window{{2, 1, 0}, 3};
    for (int fixture = 0; fixture < 400; ++fixture) {
        const MoveRow row = universe[random() % universe.size()];
        const auto arcs = solver.row_arcs(row);
        const Mask old_sites = random() & solver.full;
        const Mask new_sites = random() & solver.full;
        bool pair_ok = false;
        for (int r = 0; r < cards; ++r) {
            if ((new_sites & (Mask(1) << r)) && (old_sites & (Mask(1) << ((row[r] + 1) % cards)))) pair_ok = true;
        }
        assert(pair_ok == solver.supports_pair({old_sites, new_sites, new_sites & solver.retreat_mask(old_sites)}, arcs));

        typename Solver<Mask>::GlyphWindow query;
        query.window = &window;
        for (unsigned i = 0; i <= window.length; ++i) query.positions[i] = random() & solver.full;
        std::array<std::set<int>, cards> middle;
        for (int r = 0; r < cards; ++r) solver.d[solver.ix(2, r, true)] = 0;
        for (int r = 0; r < cards; ++r) {
            const Mask row_domain = random() & solver.full;
            solver.d[solver.ix(2, r)] = row_domain;
            for (int y = 0; y < cards; ++y) if (row_domain & (Mask(1) << y)) {
                solver.d[solver.ix(2, y, true)] |= Mask(1) << r;
                middle[r].insert(y);
            }
        }
        bool window_ok = false;
        for (int r = 0; r < cards; ++r) if (query.positions[0] & (Mask(1) << r)) {
            const int s = (row[r] + 1) % cards;
            if (!(query.positions[1] & (Mask(1) << s))) continue;
            for (int t : middle[s]) {
                if (!(query.positions[2] & (Mask(1) << t))) continue;
                const int u = (row[t] + 1) % cards;
                if (query.positions[3] & (Mask(1) << u)) window_ok = true;
            }
        }
        assert(window_ok == solver.supports_window(query, arcs, 1));
    }
}

int main() {
    audit<uint32_t>();
    audit<WideMask>();
    std::cout << "800 exhaustive move-domain comparisons; 800 direct pair and window comparisons\n";
}
