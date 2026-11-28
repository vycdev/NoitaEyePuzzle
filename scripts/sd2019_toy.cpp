// Exhaustive keys and physical-array oracle for the joint puzzle constraints.
#define SD_TOY
#include "sd2019_v1.cpp"

#include <map>

namespace {
using KeyPair = std::pair<Deck, Deck>;

std::vector<Mask> banks(const Deck& pull) {
    std::vector<Mask> result;
    for (Mask bank = 1; bank <= All; bank += 2) {
        if (count(bank) != Readers) continue;
        bool legal = true;
        for (int p = 0; p < Cards; ++p) {
            if (!(bank & bit(p))) continue;
            if ((bank & bit((p + 1) % Cards)) || (pull[p] + 1) % Cards == Space) legal = false;
        }
        if (legal) result.push_back(bank);
    }
    return result;
}

void advance(Deck& physical, const Deck& pull, bool space) {
    Deck next;
    for (int p = 0; p < Cards; ++p) next[p] = physical[((space ? pull[p] : p) + 1) % Cards];
    physical = next;
}

int replay_brute(const Packet& packet, const Deck& physical, const Deck& pull,
                 const std::vector<Mask>& reader_banks) {
    int answer = -1;
    for (Mask bank : reader_banks) {
        bool valid = true;
        Sites sites{};
        for (const auto& body : packet.bodies) {
            Deck state = physical;
            for (int cell : body) {
                int read_at = -1;
                for (int p = 0; p < Cards; ++p)
                    if ((bank & bit(p)) && state[p] == packet.glyphs[cell]) read_at = p;
                const bool space = read_at == Space;
                const int flag = packet.flags[cell];
                if (read_at < 0 || (flag >= 0 && space != bool(flag))) {
                    valid = false;
                    break;
                }
                sites[cell] = read_at;
                advance(state, pull, space);
            }
            if (!valid) break;
        }
        if (!valid) continue;
        int hits = 0;
        for (auto [a, b] : packet.edges) hits += sites[a] == sites[b];
        if (answer >= 0 && answer != hits) throw std::runtime_error("Unstable exact score");
        answer = hits;
    }
    return answer;
}

Packet make_case(const Deck& physical, const Deck& pull, Mask bank, int test, RNG& rng) {
    Packet packet;
    std::vector<int> sites;
    for (int p = 0; p < Cards; ++p) if (bank & bit(p)) sites.push_back(p);
    for (int i = 0; i < 3; ++i) {
        Deck state = physical;
        auto& body = packet.bodies.emplace_back();
        for (int t = 0; t < 7; ++t) {
            const int site = sites[draw(rng, Readers)];
            body.push_back(int(packet.glyphs.size()));
            packet.glyphs.push_back(state[site]);
            packet.flags.push_back(t < 4 + i ? site == Space : -1);
            advance(state, pull, site == Space);
        }
    }
    packet.edges = {{1, 8}, {4, 10}, {3, 14}, {10, 17}, {7, 18}};
    if (test % 3 == 1) packet.flags[11] ^= 1;
    if (test % 3 == 2) packet.glyphs[19] = (packet.glyphs[19] + 1) % Cards;
    return packet;
}

void test(RNG& rng, const Timer& timer, int index) {
    constexpr int Free = Cards == 6 ? 6 : 5;
    const auto order = identity();
    Deck physical = order;
    std::shuffle(physical.begin(), physical.begin() + Free, rng);
    Deck true_move;
    std::vector<Mask> true_banks;
    do {
        Deck slots = order;
        std::shuffle(slots.begin(), slots.begin() + 6, rng);
        const int size = 2 + index % 4;
        Deck row = random_move(size, rng);
        // Relabel its moved sites onto the first six toy coordinates.
        std::vector<int> moved;
        for (int p = 0; p < Cards; ++p) if (row[p] != p) moved.push_back(p);
        true_move = order;
        for (int j = 0; j < size; ++j) {
            const auto image = std::find(moved.begin(), moved.end(), row[moved[j]]);
            true_move[slots[j]] = slots[image - moved.begin()];
        }
        true_banks = banks(true_move);
    } while (true_banks.empty());
    const Packet packet = make_case(physical, true_move, true_banks.front(), index, rng);
    const Evidence evidence(packet);
    Allowed restrictions;
    for (int g = 0; g < Cards; ++g) restrictions[g] = g < Free ? (Mask{1} << Free) - 1 : bit(g);
    const std::vector<int> move_sites{0, 1, 2, 3, 4, 5};
    std::map<KeyPair, int> exact;
    uint64_t moves = 0, nodes = 0;
    if (!small_moves(move_sites, 5, [&](const Deck& pull, int) {
        if (timer.over()) return false;
        ++moves;
        const Move move(pull);
        const Paths paths(packet, move);
        const auto anchors = evidence.fit(pull);
        bool consistent;
        const auto reference = paths.anchors(packet, Space, consistent);
        if (consistent != !anchors.conflicts || (consistent && reference != anchors.positions))
            throw std::runtime_error("Backward space path mismatch");
        PrefixDecks solver{packet, move, timer, paths, restrictions, UINT64_MAX};
        nodes += solver.run(anchors, order, [&](const auto& candidate) {
            const auto normal = trace(packet, candidate, move, Space);
            const auto forced = trace(packet, candidate, move, Space, true);
            const auto fit = evaluate(packet, move, Space, normal);
            if (normal.sites != forced.sites || fit.match != evaluate(packet, move, Space, forced).match)
                throw std::runtime_error("Prefix-legal leaf trace mismatch");
            if (fit.match >= 0 && !exact.emplace(KeyPair{inverse(candidate), pull}, fit.match).second)
                throw std::runtime_error("Duplicate pruned candidate");
        });
        return true;
    })) throw std::runtime_error("Toy deadline");

    uint64_t compared = 0, legal = 0;
    Deck trial = order;
    do {
        Deck pull = order;
        do {
            const int size = width(pull);
            if (size < 2 || size > 5) continue;
            if (++compared % 4096 == 0 && timer.over()) throw std::runtime_error("Brute deadline");
            const int score = replay_brute(packet, trial, pull, banks(pull));
            auto found = exact.find(KeyPair{trial, pull});
            if ((score >= 0) != (found != exact.end()) || (score >= 0 && score != found->second))
                throw std::runtime_error("Exhaustive joint key mismatch");
            legal += score >= 0;
        } while (std::next_permutation(pull.begin(), pull.begin() + 6));
    } while (std::next_permutation(trial.begin(), trial.begin() + Free));
    if (legal != exact.size() || (index % 3 == 0 && !exact.contains({physical, true_move})))
        throw std::runtime_error("Missing planted or extra candidate");
    std::cout << index << ' ' << moves << ' ' << compared << ' ' << legal << ' ' << nodes << '\n';
}
}  // namespace

int main() {
    try {
        pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
        Timer timer;
        std::cin >> timer.deadline;
        timer.cpu_cap = 120;
        RNG rng(201900 + Cards);
        for (int i = 0; i < 6; ++i) test(rng, timer, i);
        std::cout << "cpu " << timer.used() << '\n';
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
