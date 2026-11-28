// Bounded chronological search over the spaces in a practice puzzle sheet.
#include "fr2044_deck_limited.cpp"

namespace {

constexpr uint64_t FitCap = 100000;
constexpr uint64_t SubtreeCap = 2000000;

struct Check {
    unsigned witnesses;
    bool capped;
    uint64_t deck_nodes;
};

struct Layout {
    Packet packet;
    std::vector<std::vector<int>> groups;
    std::vector<std::vector<int>> clauses;
    std::vector<std::vector<int>> ending;
    std::vector<int> bits;

    void read() {
        int size, count_clauses;
        std::cin >> size >> count_clauses;
        groups.resize(size);
        ending.resize(size);
        bits.assign(size, -1);
        for (auto& group : groups) {
            int n;
            std::cin >> n;
            group.resize(n);
            for (int& cell : group) std::cin >> cell;
        }
        for (int c = 0; c < count_clauses; ++c) {
            int n;
            std::cin >> n;
            std::vector<int> clause(n);
            int last = -1;
            for (int& literal : clause) {
                std::cin >> literal;
                last = std::max(last, std::abs(literal) - 1);
            }
            ending.at(last).push_back(c);
            clauses.push_back(std::move(clause));
        }
    }

    void set(int i, int flag) {
        bits[i] = flag;
        for (int cell : groups[i]) packet.flags[cell] = flag;
    }

    bool legal(int i) const {
        for (int c : ending[i]) {
            const auto& clause = clauses[c];
            if (std::none_of(clause.begin(), clause.end(), [&](int literal) {
                    return bits[std::abs(literal) - 1] == (literal > 0);
                })) return false;
        }
        return true;
    }

    void prefix(const std::string& prefix) {
        if (prefix.size() > groups.size()) throw std::runtime_error("oversized space prefix");
        for (int i = 0; i < int(groups.size()); ++i)
            set(i, i < int(prefix.size()) ? prefix[i] - '0' : -1);
    }
};

Check probe(const Packet& packet, const Move& move, const Timer& timer) {
    DeckFit fit{packet, move, timer, move.forbidden(Space), {}, {}, {}};
    fit.node_cap = FitCap;
    fit.run();
    return {static_cast<unsigned>(fit.solutions.size()), fit.capped, fit.nodes};
}

struct Subtree {
    Layout& layout;
    const Move& move;
    const Timer& timer;
    int last;
    uint64_t nodes = 0;
    uint64_t deck_nodes = 0;
    uint64_t dead = 0;
    uint64_t fit_caps = 0;
    uint64_t leaves = 0;
    uint64_t unresolved_leaves = 0;
    int deepest_test = 0;
    int deepest_live = -1;
    bool capped = false;

    void search(int depth) {
        if (capped) return;
        if (nodes == SubtreeCap || timer.over()) {
            capped = true;
            return;
        }
        ++nodes;
        deepest_test = std::max(deepest_test, depth);
        const auto result = probe(layout.packet, move, timer);
        deck_nodes += result.deck_nodes;
        fit_caps += result.capped;
        if (!result.witnesses && !result.capped) {
            ++dead;
            return;
        }
        deepest_live = std::max(deepest_live, depth);
        if (depth == last) {
            leaves += result.witnesses > 0;
            unresolved_leaves += result.capped && !result.witnesses;
            return;
        }
        for (int flag : {0, 1}) {
            layout.set(depth, flag);
            if (layout.legal(depth)) search(depth + 1);
            if (capped) break;
        }
        layout.set(depth, -1);
    }
};

}  // namespace

int main() {
    try {
        pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        double deadline;
        std::cin >> deadline;
        Layout layout;
        layout.packet.read();
        Deck pull;
        for (int& p : pull) std::cin >> p;
        if (!std::cin || !legal_width(pull)) throw std::runtime_error("invalid supplied move");
        const Move move(pull);
        layout.read();

        std::string kind, label, prefix;
        int horizon;
        while (std::cin >> kind >> label >> horizon >> prefix) {
            if (prefix == "-") prefix.clear();
            layout.prefix(prefix);
            Timer timer;
            timer.deadline = deadline;
            timer.cpu_cap = kind == "check" ? 60 : 20;
            if (kind == "check") {
                const auto result = probe(layout.packet, move, timer);
                std::cout << label << ' ' << result.witnesses << ' ' << result.capped << ' '
                          << result.deck_nodes << ' ' << std::setprecision(12) << timer.used()
                          << std::endl;
            } else if (kind == "subtree") {
                int last = std::min(int(layout.groups.size()), int(prefix.size()) + horizon);
                Subtree tree{layout, move, timer, last};
                tree.search(int(prefix.size()));
                std::cout << label << ' ' << tree.nodes << ' ' << tree.deck_nodes << ' '
                          << tree.dead << ' ' << tree.fit_caps << ' ' << tree.leaves << ' '
                          << tree.unresolved_leaves << ' ' << tree.deepest_test << ' '
                          << tree.deepest_live << ' ' << tree.capped << ' '
                          << std::setprecision(12) << timer.used() << std::endl;
            } else {
                throw std::runtime_error("unknown operation");
            }
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
