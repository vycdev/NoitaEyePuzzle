// Search word separators with deck enumeration confined to complete schedules.
#include "fr2044_deck_limited.cpp"

namespace {

struct Layout {
    Packet packet;
    std::vector<std::vector<int>> groups, clauses, incident;
    std::vector<int> bits, group_at;

    void read() {
        int size, count_clauses;
        std::cin >> size >> count_clauses;
        groups.resize(size);
        incident.resize(size);
        bits.assign(size, -1);
        group_at.assign(packet.glyphs.size(), -1);
        for (int i = 0; i < size; ++i) {
            int n;
            std::cin >> n;
            groups[i].resize(n);
            for (int& cell : groups[i]) {
                std::cin >> cell;
                if (group_at.at(cell) >= 0) throw std::runtime_error("duplicate decision cell");
                group_at[cell] = i;
            }
        }
        for (int c = 0; c < count_clauses; ++c) {
            int n;
            std::cin >> n;
            auto& clause = clauses.emplace_back(n);
            for (int& literal : clause) {
                std::cin >> literal;
                incident.at(std::abs(literal) - 1).push_back(c);
            }
        }
    }

    void set(int i, int flag) {
        bits[i] = flag;
        for (int cell : groups[i]) packet.flags[cell] = flag;
    }

    bool possible(const std::vector<int>& clause) const {
        return std::any_of(clause.begin(), clause.end(), [&](int literal) {
            const int flag = bits[std::abs(literal) - 1];
            return flag < 0 || flag == (literal > 0);
        });
    }

    bool legal(int i) const {
        return std::all_of(incident[i].begin(), incident[i].end(),
                           [&](int c) { return possible(clauses[c]); });
    }

    void prefix(const std::string& prefix) {
        if (prefix.size() > groups.size()) throw std::runtime_error("oversized space prefix");
        for (int i = 0; i < int(groups.size()); ++i)
            set(i, i < int(prefix.size()) ? prefix[i] - '0' : -1);
    }

    std::string snapshot() const {
        std::string out;
        for (int flag : bits) out += flag < 0 ? '-' : char('0' + flag);
        return out.empty() ? "-" : out;
    }

    void gap_groups(std::vector<bool>& gaps) const {
        for (const auto& body : packet.bodies) {
            const auto at = std::find_if(body.begin(), body.end(),
                                         [&](int c) { return packet.flags[c] < 0; });
            if (at != body.end() && group_at[*at] >= 0) gaps[group_at[*at]] = true;
        }
    }
};

// Same contiguous charts, forced reset slots and separated-bank tests as the
// part of DeckFit::run before walk(). Check anchored glyphs before other domains.
bool propagates(const Packet& packet, const Move& move, int forbidden) {
    if (!bank_exists(bit(Space), forbidden)) return false;
    std::array<Deck, Cells> charts;
    std::array<std::array<int, Cells>, Cards> occurrences;
    std::array<int, Cards> use{};
    Deck anchors;
    anchors.fill(-1);
    Mask slots = 0;
    for (const auto& body : packet.bodies) {
        Deck chart = identity();
        for (int cell : body) {
            const int flag = packet.flags[cell];
            if (flag < 0) break;
            const int glyph = packet.glyphs[cell];
            if (flag) {
                const int slot = int(std::find(chart.begin(), chart.end(), Space) - chart.begin());
                if (anchors[glyph] != slot) {
                    if (anchors[glyph] >= 0 || (slots & bit(slot))) return false;
                    anchors[glyph] = slot;
                    slots |= bit(slot);
                }
            }
            charts[cell] = chart;
            occurrences[glyph][use[glyph]++] = cell;
            for (int& site : chart) {
                site = wrap(site - 1);
                if (flag) site = move.push[site];
            }
        }
    }
    const auto site_mask = [&](int glyph, int slot) {
        Mask reads = bit(Space);
        for (int k = 0; k < use[glyph]; ++k) {
            const int cell = occurrences[glyph][k];
            const int site = charts[cell][slot];
            if ((site == Space) != packet.flags[cell]) return Mask{0};
            reads |= bit(site);
        }
        return partial_bank(reads, forbidden) ? reads : Mask{0};
    };
    Mask bank = bit(Space);
    for (int glyph = 0; glyph < Cards; ++glyph) {
        if (anchors[glyph] < 0) continue;
        const Mask sites = site_mask(glyph, anchors[glyph]);
        if (!sites) return false;
        bank |= sites;
    }
    if (!bank_exists(bank, forbidden)) return false;
    for (int glyph = 0; glyph < Cards; ++glyph) {
        if (anchors[glyph] >= 0 || !use[glyph]) continue;
        int slot = 0;
        while (slot < Cards && ((slots & bit(slot)) || !site_mask(glyph, slot))) ++slot;
        if (slot == Cards) return false;
    }
    return true;
}

bool replay_deck(const Packet& packet, const Deck& deck, const Move& move, int forbidden) {
    const auto reads = trace(packet, inverse(deck), move, Space);
    if (reads.disagreements || !bank_exists(reads.occupied, forbidden)) return false;
    for (const auto& body : packet.bodies) {
        Deck current = deck;
        for (int cell : body) {
            const int site = reads.sites[cell];
            if (current[site] != packet.glyphs[cell]) return false;
            std::rotate(current.begin(), current.begin() + 1, current.end());
            if (site == Space) {
                const Deck advanced = current;
                for (int p = 0; p < Cards; ++p) current[p] = advanced[move.pull[p]];
            }
        }
    }
    return true;
}

struct ScheduleSearch {
    Layout& layout;
    const Move& move;
    const Timer& timer;
    const int forbidden, end;
    const uint64_t node_cap;
    const bool dynamic, diagnostic, audit;
    uint64_t nodes = 0, probes = 0, no_deck = 0, word_dead = 0, deck_nodes = 0;
    uint64_t leaves = 0, leaf_no_deck = 0, ambiguous = 0, unresolved = 0, compatible = 0;
    int deepest_test = 0, deepest_live = -1;
    std::string deepest_bits, accepted_bits;
    Deck accepted{};
    bool found = false, capped = false;

    ScheduleSearch(Layout& layout, const Move& move, const Timer& timer, int end,
                   uint64_t node_cap, bool dynamic, bool diagnostic, bool audit)
        : layout(layout), move(move), timer(timer), forbidden(move.forbidden(Space)), end(end),
          node_cap(node_cap), dynamic(dynamic), diagnostic(diagnostic), audit(audit) {}

    bool prop() {
        ++probes;
        if (propagates(layout.packet, move, forbidden)) return true;
        ++no_deck;
        if (audit) std::cout << "dead " << layout.snapshot() << '\n';
        return false;
    }

    bool over() {
        if (nodes >= node_cap || timer.over()) capped = true;
        return capped;
    }

    void leaf() {
        ++leaves;
        if (diagnostic) {
            ++compatible;
            return;
        }
        DeckFit fit{layout.packet, move, timer, forbidden, {}, {}, {}};
        if (!timer.over()) fit.run();
        else fit.capped = true;
        deck_nodes += fit.nodes;
        if (fit.capped) {
            ++unresolved;
            capped = true;
            return;
        }
        if (fit.solutions.empty()) {
            ++leaf_no_deck;
            if (audit) std::cout << "dead " << layout.snapshot() << '\n';
            return;
        }
        ++compatible;
        for (const auto& deck : fit.solutions)
            if (!replay_deck(layout.packet, deck, move, forbidden))
                throw std::runtime_error("independent card replay disagrees");
        if (audit) {
            std::cout << "leaf " << layout.snapshot() << ' ' << fit.solutions.size() << '\n';
            for (const auto& deck : fit.solutions) {
                std::cout << "toydeck";
                for (int glyph : deck) std::cout << ' ' << glyph;
                std::cout << '\n';
            }
        }
        if (fit.solutions.size() == 2) ++ambiguous;
        else if (!audit) {
            accepted_bits = layout.snapshot();
            accepted = fit.solutions.front();
            found = true;
        }
    }

    void search(int depth, bool validated = false) {
        if (found || over()) return;
        ++nodes;
        deepest_test = std::max(deepest_test, depth);
        if (!validated && !prop()) return;
        if (depth > deepest_live) {
            deepest_live = depth;
            deepest_bits = layout.snapshot();
        }
        if (depth == end) {
            leaf();
            return;
        }

        int chosen = -1, values = 3, smallest = 3;
        std::vector<bool> gaps;
        if (dynamic) {
            gaps.resize(layout.bits.size());
            layout.gap_groups(gaps);
        }
        for (int i = 0; i < int(layout.bits.size()); ++i) {
            if (layout.bits[i] >= 0) continue;
            if (!dynamic) {
                chosen = i;
                break;
            }
            if (timer.over()) {
                capped = true;
                return;
            }
            int live = 0;
            for (int flag : {0, 1}) {
                layout.set(i, flag);
                if (!layout.legal(i)) ++word_dead;
                else if (!gaps[i] || prop()) live |= 1 << flag;
            }
            layout.set(i, -1);
            const int size = std::popcount(static_cast<unsigned>(live));
            if (size < smallest) {
                chosen = i;
                values = live;
                smallest = size;
            }
            if (!size) return;
        }
        if (chosen < 0) throw std::runtime_error("no open decision");
        for (int flag : {0, 1}) {
            if (!(values & (1 << flag))) continue;
            layout.set(chosen, flag);
            if (dynamic || layout.legal(chosen)) search(depth + 1, dynamic);
            else ++word_dead;
            if (found || capped) break;
        }
        layout.set(chosen, -1);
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
        Deck pull, sorted;
        for (int& p : pull) std::cin >> p;
        sorted = pull;
        std::sort(sorted.begin(), sorted.end());
        if (!std::cin || sorted != identity() || !legal_width(pull))
            throw std::runtime_error("invalid supplied move");
        const Move move(pull);
        const int forbidden = move.forbidden(Space);
        layout.read();

        std::string kind, label, prefix;
        int horizon, dynamic;
        double cpu_cap;
        uint64_t node_cap;
        std::cout << std::setprecision(12);
        while (std::cin >> kind >> label >> horizon >> dynamic >> cpu_cap >> node_cap >> prefix) {
            if (prefix == "-") prefix.clear();
            layout.prefix(prefix);
            Timer timer;
            timer.deadline = deadline;
            timer.cpu_cap = cpu_cap;
            if (kind == "check") {
                // Archived rule violations are left intact for the propagation audit.
                std::cout << "check " << label << ' '
                          << propagates(layout.packet, move, forbidden)
                          << ' ' << timer.used() << std::endl;
                continue;
            }
            const bool audit = kind == "oracle";
            const bool diagnostic = kind == "subtree";
            if (!audit && !diagnostic && kind != "recover")
                throw std::runtime_error("unknown operation");
            const int depth = int(prefix.size()), size = int(layout.groups.size());
            ScheduleSearch tree{layout, move, timer, std::min(size, depth + horizon),
                                node_cap, dynamic != 0, diagnostic, audit};
            tree.deepest_test = depth;
            if (std::all_of(layout.clauses.begin(), layout.clauses.end(),
                            [&](const auto& clause) { return layout.possible(clause); }))
                tree.search(depth);
            else ++tree.word_dead;
            if (tree.found) {
                std::cout << "deck " << tree.accepted_bits;
                for (int glyph : tree.accepted) std::cout << ' ' << glyph;
                std::cout << '\n';
            }
            std::cout << "result " << label << ' ' << tree.nodes << ' ' << tree.probes << ' '
                      << tree.no_deck << ' ' << tree.word_dead << ' ' << tree.deck_nodes << ' '
                      << tree.leaves << ' ' << tree.leaf_no_deck << ' ' << tree.ambiguous << ' '
                      << tree.unresolved << ' ' << tree.compatible << ' ' << tree.deepest_test << ' '
                      << tree.deepest_live << ' ' << tree.capped << ' ' << tree.found << ' '
                      << timer.used() << ' ' << (tree.deepest_bits.empty() ? "-" : tree.deepest_bits)
                      << std::endl;
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
