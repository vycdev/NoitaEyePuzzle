// The step 2019 fixed-move prefix search, with earlier full-body replay checks.
#define SD_TOY
#include "sd2019_v1.cpp"

namespace {
struct Cursor {
    int index = 0;
    Deck chart = identity();  // Current coordinate of each reset slot.
};

struct FixedDeck {
    const Packet& packet;
    const Move& move;
    const Timer& timer;
    int forbidden = move.forbidden(Space);
    Deck deck{};
    std::array<std::vector<Placement>, Cards> domains;
    uint64_t nodes = 0, leaves = 0, suffix_rejections = 0;
    bool interrupted = false;
    Winner winner;
    double first_legal = -1;

    FixedDeck(const Packet& input, const Move& supplied, const Timer& clock)
        : packet(input), move(supplied), timer(clock) {}

    bool add_site(Mask& bank, int site) const {
        const Mask merged = bank | bit(site);
        if (merged != bank && !bank_exists(merged, forbidden)) return false;
        bank = merged;
        return true;
    }

    void advance(Cursor& cursor, bool space) const {
        for (int& p : cursor.chart) {
            p = wrap(p - 1);
            if (space) p = move.push[p];
        }
        ++cursor.index;
    }

    void walk(Mask slots, Mask bank, std::vector<Cursor> cursors) {
        ++nodes;
        if ((nodes & 63) == 1 && timer.over()) interrupted = true;
        if (interrupted) return;
        std::array<std::array<int, 9>, Cards> fronts{};
        std::array<int, Cards> front_counts{};
        for (int b = 0; b < int(cursors.size()); ++b) {
            auto& cursor = cursors[b];
            const auto& body = packet.bodies[b];
            while (cursor.index < int(body.size())) {
                const int glyph = packet.glyphs[body[cursor.index]];
                if (deck[glyph] < 0) {
                    fronts[glyph][front_counts[glyph]++] = b;
                    break;
                }
                const int site = cursor.chart[deck[glyph]];
                if (!add_site(bank, site)) {
                    ++suffix_rejections;
                    return;
                }
                advance(cursor, site == Space);
            }
        }
        if (slots == All) {
            ++leaves;
            const auto fit = evaluate(packet, move, Space, trace(packet, deck, move, Space));
            if (fit.match < 0) throw std::logic_error("suffix search yielded an invalid deck");
            if (first_legal < 0) first_legal = timer.used();
            winner.update(deck, move, Space, fit);
            return;
        }
        int smallest = Cards + 1, chosen = -1, best_front = -1;
        std::array<Placement, Cards> options{};
        const Mask near_bank = (next_sites(bank) | prev_sites(bank)) & ~bank;
        for (int g = 0; g < Cards; ++g) {
            if (deck[g] >= 0) continue;
            std::array<Placement, Cards> live{};
            int size = 0;
            for (auto p : domains[g]) {
                if ((slots & bit(p.slot)) || (near_bank & p.sites)) continue;
                Mask sites = bank | p.sites;
                if (!partial_bank(sites, forbidden)) continue;
                bool ok = true;
                for (int k = 0; k < front_counts[g]; ++k) {
                    const int b = fronts[g][k];
                    if (!add_site(sites, cursors[b].chart[p.slot])) {
                        ok = false;
                        break;
                    }
                }
                if (ok) {
                    p.sites = sites;
                    live[size++] = p;
                }
            }
            if (!size) return;
            if (size < smallest || (size == smallest && front_counts[g] > best_front)) {
                smallest = size;
                chosen = g;
                best_front = front_counts[g];
                options = live;
            }
        }
        for (int k = 0; k < smallest && !interrupted; ++k) {
            const auto p = options[k];
            if (!bank_exists(p.sites, forbidden)) continue;
            deck[chosen] = p.slot;
            walk(slots | bit(p.slot), p.sites, cursors);
        }
        deck[chosen] = -1;
    }

    void run() {
        if (packet.bodies.size() > 9) throw std::runtime_error("expected at most nine bodies");
        Paths paths(packet, move);
        bool consistent;
        deck = paths.anchors(packet, Space, consistent);
        if (!consistent) return;
        Mask bank = bit(Space), slots = 0;
        const auto allowed = paths.domains(packet, Space, forbidden);
        for (int g = 0; g < Cards; ++g) {
            if (deck[g] >= 0) {
                if (!allowed[g][deck[g]]) return;
                slots |= bit(deck[g]);
                bank |= allowed[g][deck[g]];
            }
        }
        if (!bank_exists(bank, forbidden)) return;
        for (int g = 0; g < Cards; ++g) {
            if (deck[g] >= 0) continue;
            for (int p = 0; p < Cards; ++p) {
                if (!(slots & bit(p)) && allowed[g][p])
                    domains[g].push_back({p, allowed[g][p]});
            }
            if (domains[g].empty()) return;
        }
        std::vector<Cursor> cursors(packet.bodies.size());
        for (size_t b = 0; b < packet.bodies.size(); ++b) {
            auto& cursor = cursors[b];
            for (int cell : packet.bodies[b]) {
                if (packet.flags[cell] < 0) break;
                advance(cursor, packet.flags[cell] == 1);
            }
        }
        walk(slots, bank, cursors);
    }
};

void row(const Deck& values) {
    for (int p : values) std::cout << ' ' << p;
    std::cout << '\n';
}
}  // namespace

int main() {
    try {
        pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        Timer timer;
        uint64_t seed;
        std::string mode;
        std::cin >> mode >> seed >> timer.cpu_cap >> timer.deadline;
        Packet packet;
        packet.read();
        for (int& flag : packet.flags) std::cin >> flag;
        Deck pull;
        for (int& p : pull) std::cin >> p;
        if (!std::cin || !legal_width(pull)) throw std::runtime_error("invalid fixed move input");
        const Move move(pull);
        RNG rng(seed);
        Winner winner;
        uint64_t leaves = 0, nodes = 0, bad = 0;
        bool cap = false;
        double first_legal = -1;
        if (mode == "prefix") {
            Search search{packet, timer, rng};
            const auto anchor = search.evidence.fit(pull);
            const Paths paths(packet, move);
            const auto guessed = search.complete_greedy(move, paths, anchor, identity());
            const auto reads = trace(packet, guessed, move, Space, true);
            search.inspect(guessed, move, evaluate(packet, move, Space, reads));
            Allowed all;
            all.fill(All);
            const PrefixDecks setup{packet, move, timer, paths, all, UINT64_MAX};
            auto exact = setup;
            nodes = exact.run(anchor, identity(), [&](const Deck& deck) {
                ++leaves;
                const auto reads = trace(packet, deck, move, Space);
                search.inspect(deck, move, evaluate(packet, move, Space, reads));
            });
            winner = search.winner;
            first_legal = search.legal_at;
            cap = timer.over();
        } else if (mode == "suffix") {
            FixedDeck search(packet, move, timer);
            search.run();
            winner = search.winner;
            first_legal = search.first_legal;
            leaves = search.leaves;
            nodes = search.nodes;
            bad = search.suffix_rejections;
            cap = search.interrupted;
        } else {
            throw std::runtime_error("unknown fixed move mode");
        }
        std::cout << std::setprecision(12) << "summary " << timer.used() << ' ' << cap << ' '
                  << nodes << ' ' << leaves << ' ' << bad << ' ' << first_legal << '\n';
        std::cout << "score " << winner.score.match << ' ' << winner.score.guidance << ' '
                  << winner.score.raw << ' ' << winner.score.wrong_flags << '\n';
        if (winner.score.guidance != Fitness{}.guidance) {
            std::cout << "deck";
            row(inverse(winner.deck));
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
