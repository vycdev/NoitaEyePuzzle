// Exact move domains for overlapping known-text windows in the card puzzle.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>

using Mask = uint64_t;

static Mask bit(unsigned i) { return Mask{1} << i; }

template <class Function>
static void each(Mask mask, Function use) {
    while (mask) {
        use(std::countr_zero(mask));
        mask &= mask - 1;
    }
}

struct Move {
    Mask touched;
    uint32_t code;
    std::array<uint16_t, 4> changes;
};

struct Edge { int parent, child, letter; };

struct Triple {
    int previous;
    Mask equal_readers = 0;
    Mask different_readers = 0;
};

using Deck = std::vector<Mask>;  // glyph -> possible positions
struct Walk {
    int glyph;
    std::vector<int> nodes;  // one node before each move, plus the final read
};

struct Word {
    std::vector<int> moves;
    std::vector<Walk> occurrences;
    Mask final_sites;
};

struct RowDomain {
    std::vector<uint32_t> moves;
    Deck pull;  // new position -> possible old positions before the advance
    Deck push;
};

class Filter {
public:
    explicit Filter(std::istream& input) {
        int node_count, edge_count, triple_count, word_count;
        input >> cards >> letters >> node_count >> edge_count >> triple_count >> word_count;
        if (cards < 2 || cards > 63 || letters > cards) {
            throw std::runtime_error("unsupported deck or reader count");
        }
        all = bit(cards) - 1;
        readers.resize(letters);
        for (int& site : readers) input >> site;
        root_moves.assign(letters, Deck(cards));
        for (Deck& row : root_moves) for (Mask& old : row) input >> old;
        positions.assign(node_count, Deck(cards));
        for (Deck& node : positions) for (Mask& sites : node) input >> sites;
        edges.resize(edge_count);
        incoming.resize(letters);
        for (Edge& edge : edges) {
            input >> edge.parent >> edge.child >> edge.letter;
            incoming[edge.letter].push_back(edge);
        }
        triples.resize(letters);
        for (int i = 0; i < triple_count; ++i) {
            int current;
            Triple group;
            input >> group.previous >> current >> group.equal_readers >> group.different_readers;
            triples[current].push_back(group);
        }
        words.resize(word_count);
        for (Word& word : words) {
            int length, walks;
            input >> length >> walks >> word.final_sites;
            word.moves.resize(length);
            for (int& move : word.moves) input >> move;
            word.occurrences.resize(walks);
            for (Walk& walk : word.occurrences) {
                input >> walk.glyph;
                walk.nodes.resize(length + 1);
                for (int& node : walk.nodes) input >> node;
            }
        }
        if (!input) throw std::runtime_error("incomplete filter input");
        make_bank();
        initialize();
    }

    void run(std::ostream& output, std::ostream& retained, std::ostream& excluded) {
        std::vector<size_t> rooted;
        for (const RowDomain& row : domains) rooted.push_back(row.moves.size());
        unsigned passes = 0;
        do {
            changed = false;
            for (Deck& node : positions) if (!matching(node)) return empty(output);
            for (int letter = 0; letter < letters; ++letter) {
                if (!filter_edges(letter) || !filter_triples(letter)) return empty(output);
            }
            for (const Edge& edge : edges) if (!transport(edge)) return empty(output);
            for (const Word& word : words) if (!filter_word(word)) return empty(output);
            ++passes;
        } while (changed);

        output << "OK " << passes << ' ' << bank.size() << '\n';
        for (int letter = 0; letter < letters; ++letter) {
            const RowDomain& row = domains[letter];
            const size_t missing = exclude_rows(letter, excluded);
            output << legal_counts[letter] << ' ' << rooted[letter] << ' ' << row.moves.size()
                   << ' ' << missing << '\n';
            for (Mask old : row.pull) output << old << ' ';
            output << '\n';
            for (uint32_t index : row.moves) {
                const uint32_t code = bank[index].code;
                retained.write(reinterpret_cast<const char*>(&code), sizeof(code));
            }
        }
    }

private:
    int cards, letters;
    Mask all;
    bool changed = false;
    std::vector<int> readers;
    std::vector<Move> bank;
    std::vector<Deck> root_moves, positions;
    std::vector<Edge> edges;
    std::vector<std::vector<Edge>> incoming;
    std::vector<std::vector<Triple>> triples;
    std::vector<Word> words;
    std::vector<RowDomain> domains;
    std::vector<size_t> legal_counts;

    static void empty(std::ostream& output) { output << "EMPTY\n"; }

    int advance_from(int site) const { return site == cards - 1 ? 0 : site + 1; }
    int advanced_site(int site) const { return site == 0 ? cards - 1 : site - 1; }

    static int swapped(int site, int a, int b) {
        return site == a ? b : site == b ? a : site;
    }

    int pull(const Move& row, int site) const {
        if (!row.code) return advance_from(site);
        int a = row.code & 63, b = (row.code >> 6) & 63;
        int c = (row.code >> 12) & 63, d = row.code >> 18;
        return advance_from(swapped(swapped(site, c, d), a, b));
    }

    int push(const Move& row, int old) const {
        int site = advanced_site(old);
        if (!row.code) return site;
        int a = row.code & 63, b = (row.code >> 6) & 63;
        int c = (row.code >> 12) & 63, d = row.code >> 18;
        return swapped(swapped(site, a, b), c, d);
    }

    void add_move(int a, int b, int c, int d) {
        Move row{bit(a) | bit(b) | bit(c) | bit(d),
                 uint32_t(a | (b << 6) | (c << 12) | (d << 18)), {}};
        row.changes.fill(cards * cards);
        int i = 0;
        each(row.touched, [&](int site) { row.changes[i++] = uint16_t(site * cards + pull(row, site)); });
        bank.push_back(row);
    }

    void make_bank() {
        Move identity{};
        identity.changes.fill(cards * cards);
        bank.push_back(identity);
        for (int a = 0; a < cards; ++a) for (int b = a + 1; b < cards; ++b) {
            for (int c = b + 1; c < cards; ++c) {
                add_move(a, b, a, c);
                add_move(a, b, b, c);
                for (int d = c + 1; d < cards; ++d) {
                    add_move(a, b, c, d);
                    add_move(a, c, b, d);
                    add_move(b, c, a, d);
                }
            }
        }
    }

    void initialize() {
        Mask read_sites = 0;
        for (int site : readers) read_sites |= bit(site);
        domains.resize(letters);
        for (int letter = 0; letter < letters; ++letter) {
            RowDomain& domain = domains[letter];
            size_t legal = 0;
            Mask must_touch = 0;
            std::vector<bool> allowed(cards * cards + 1, true);
            for (int site = 0; site < cards; ++site) {
                if (!(root_moves[letter][site] & bit(advance_from(site)))) must_touch |= bit(site);
                for (int old = 0; old < cards; ++old) {
                    allowed[site * cards + old] = root_moves[letter][site] & bit(old);
                }
            }
            for (uint32_t index = 0; index < (letter == 0 ? 1 : bank.size()); ++index) {
                const Move& row = bank[index];
                if (read_sites & bit(push(row, readers[letter]))) continue;
                ++legal;
                if (fits(row, must_touch, allowed)) domain.moves.push_back(index);
            }
            legal_counts.push_back(legal);
            project(letter);
        }
    }

    static bool fits(const Move& row, Mask must_touch, const std::vector<bool>& allowed) {
        return !(must_touch & ~row.touched) && allowed[row.changes[0]] && allowed[row.changes[1]]
               && allowed[row.changes[2]] && allowed[row.changes[3]];
    }

    size_t exclude_rows(int letter, std::ostream& output) const {
        // All other eliminated moves are already ruled out by missing arcs.
        const auto& domain = domains[letter];
        Mask must_touch = 0;
        std::vector<bool> allowed(cards * cards + 1, true);
        for (int site = 0; site < cards; ++site) {
            if (!(domain.pull[site] & bit(advance_from(site)))) must_touch |= bit(site);
            for (int old = 0; old < cards; ++old) {
                allowed[site * cards + old] = domain.pull[site] & bit(old);
            }
        }
        size_t missing = 0;
        auto next = domain.moves.begin();
        for (uint32_t i = 0; i < (letter == 0 ? 1 : bank.size()); ++i) {
            if (next != domain.moves.end() && *next == i) {
                ++next;
            } else if (fits(bank[i], must_touch, allowed)) {
                output.write(reinterpret_cast<const char*>(&bank[i].code), sizeof(bank[i].code));
                ++missing;
            }
        }
        return missing;
    }

    void project(int letter) {
        RowDomain& domain = domains[letter];
        domain.pull.assign(cards, 0);
        domain.push.assign(cards, 0);
        if (domain.moves.empty()) return;
        Mask always_touched = all;
        for (uint32_t index : domain.moves) {
            const Move& move = bank[index];
            always_touched &= move.touched;
            for (uint16_t arc : move.changes) {
                if (arc == cards * cards) break;
                domain.pull[arc / cards] |= bit(arc % cards);
            }
        }
        each(all & ~always_touched, [&](int site) { domain.pull[site] |= bit(advance_from(site)); });
        for (int site = 0; site < cards; ++site) {
            each(domain.pull[site], [&](int old) { domain.push[old] |= bit(site); });
        }
    }

    template <class Predicate>
    bool retain(int letter, Predicate valid) {
        auto& domain = domains[letter].moves;
        const auto end = std::remove_if(domain.begin(), domain.end(),
                                        [&](uint32_t i) { return !valid(bank[i]); });
        if (end != domain.end()) {
            changed = true;
            domain.erase(end, domain.end());
            project(letter);
        }
        return !domain.empty();
    }

    Deck transpose(const Deck& node) const {
        Deck result(cards);
        for (int glyph = 0; glyph < cards; ++glyph) {
            each(node[glyph], [&](int site) { result[site] |= bit(glyph); });
        }
        return result;
    }

    bool filter_edges(int letter) {
        Deck supported = domains[letter].pull;
        for (const Edge& edge : incoming[letter]) {
            const Deck before = transpose(positions[edge.parent]);
            const Deck after = transpose(positions[edge.child]);
            for (int site = 0; site < cards; ++site) {
                Mask invalid = 0;
                each(supported[site], [&](int old) { if (!(before[old] & after[site])) invalid |= bit(old); });
                supported[site] &= ~invalid;
                if (!supported[site]) return false;
            }
        }
        if (supported == domains[letter].pull) return !domains[letter].moves.empty();
        Mask must_touch = 0;
        std::vector<bool> allowed(cards * cards + 1, true);
        for (int site = 0; site < cards; ++site) {
            if (!(supported[site] & bit(advance_from(site)))) must_touch |= bit(site);
            for (int old = 0; old < cards; ++old) allowed[site * cards + old] = supported[site] & bit(old);
        }
        return retain(letter, [&](const Move& move) { return fits(move, must_touch, allowed); });
    }

    bool filter_triples(int letter) {
        for (const Triple& group : triples[letter]) {
            const int first = group.previous;
            const int start = readers[first];
            const Mask possible = domains[first].push[start];
            Mask observed = 0;
            if (first != letter && !group.equal_readers && std::popcount(possible) > 1) {
                Mask incoming_positions = 0;
                each(group.different_readers, [&](int site) {
                    incoming_positions |= domains[letter].pull[site];
                });
                if ((possible & incoming_positions) == 0) continue;
            }
            const bool same = first == letter;
            if (!retain(letter, [&](const Move& move) {
                Mask choices = same ? bit(push(move, start)) : possible;
                each(group.equal_readers, [&](int site) { choices &= bit(pull(move, site)); });
                each(group.different_readers, [&](int site) { choices &= ~bit(pull(move, site)); });
                observed |= choices;
                return choices != 0;
            })) return false;
            if (!same && observed != possible &&
                !retain(first, [&](const Move& move) { return observed & bit(push(move, start)); })) return false;
        }
        return true;
    }

    static Mask reach(Mask sites, const Deck& routes) {
        Mask result = 0;
        each(sites, [&](int slot) { result |= routes[slot]; });
        return result;
    }

    static Mask swap_bits(Mask sites, unsigned a, unsigned b) {
        const Mask different = ((sites >> a) ^ (sites >> b)) & 1;
        return sites ^ ((different << a) | (different << b));
    }

    Mask push_set(const Move& move, Mask sites) const {
        sites = (sites >> 1) | ((sites & 1) << (cards - 1));
        if (!move.code) return sites;
        sites = swap_bits(sites, move.code & 63, (move.code >> 6) & 63);
        return swap_bits(sites, (move.code >> 12) & 63, move.code >> 18);
    }

    bool filter_word(const Word& word) {
        const int length = int(word.moves.size());
        Deck bounds(length + 1, all);
        bounds.front() = bit(readers[word.moves.front()]);
        bounds.back() = word.final_sites;
        for (const Walk& walk : word.occurrences) {
            for (int i = 0; i <= length; ++i) {
                if (walk.nodes[i] >= 0) bounds[i] &= positions[walk.nodes[i]][walk.glyph];
            }
        }
        Deck prefix(length + 1), suffix(length + 1);
        prefix[0] = bounds.front();
        suffix[length] = bounds.back();
        for (int i = 0; i < length; ++i) {
            prefix[i + 1] = reach(prefix[i], domains[word.moves[i]].push) & bounds[i + 1];
            if (!prefix[i + 1]) return false;
        }
        for (int i = length - 1; i >= 0; --i) {
            suffix[i] = reach(suffix[i + 1], domains[word.moves[i]].pull) & bounds[i];
        }
        for (const Walk& walk : word.occurrences) {
            for (int i = 0; i <= length; ++i) {
                if (walk.nodes[i] >= 0) narrow(positions[walk.nodes[i]][walk.glyph], prefix[i] & suffix[i]);
            }
        }

        Mask checked = 0;
        for (int first = 0; first < length; ++first) {
            const int letter = word.moves[first];
            if (checked & bit(letter)) continue;
            checked |= bit(letter);
            if (domains[letter].moves.size() <= 1) continue;
            int last = length - 1;
            while (word.moves[last] != letter) --last;
            const Mask start = prefix[first] & suffix[first];
            const Mask goal = prefix[last + 1] & suffix[last + 1];
            if (first == last) {
                if (std::popcount(start) + std::popcount(goal) > cards) continue;
                const Mask rotated = (start >> 1) | ((start & 1) << (cards - 1));
                const Mask diagonal_support = rotated & goal;
                if (std::popcount(diagonal_support) > 4) continue;
                bool fixed_support = false;
                each(diagonal_support, [&](int site) {
                    fixed_support |= domains[letter].push[advance_from(site)] == bit(site);
                });
                if (fixed_support) continue;
                if (!retain(letter, [&](const Move& move) {
                    return (diagonal_support & ~move.touched) || (push_set(move, start) & goal);
                })) return false;
                continue;
            }

            Mask invariant_path = start;
            for (int i = first; i <= last && invariant_path; ++i) {
                const Deck& routes = domains[word.moves[i]].push;
                if (word.moves[i] != letter) {
                    invariant_path = reach(invariant_path, routes);
                } else {
                    Mask next = 0;
                    each(invariant_path, [&](int old) {
                        if (std::has_single_bit(routes[old])) next |= routes[old];
                    });
                    invariant_path = next;
                }
                invariant_path &= suffix[i + 1];
            }
            if (invariant_path) continue;

            // For each value of this row, the layered walk is exact with its
            // occurrences tied. Other rows may choose independently per step.
            if (!retain(letter, [&](const Move& move) {
                Mask possible = start;
                for (int i = first; i <= last; ++i) {
                    possible = (word.moves[i] == letter ? push_set(move, possible)
                                 : reach(possible, domains[word.moves[i]].push)) & suffix[i + 1];
                    if (!possible) return false;
                }
                return true;
            })) return false;
        }
        return true;
    }

    void narrow(Mask& sites, Mask allowed) {
        const Mask next = sites & allowed;
        changed |= next != sites;
        sites = next;
    }

    bool transport(const Edge& edge) {
        const RowDomain& row = domains[edge.letter];
        Deck& before = positions[edge.parent];
        Deck& after = positions[edge.child];
        for (int glyph = 0; glyph < cards; ++glyph) {
            Mask there = 0, here = 0;
            each(before[glyph], [&](int old) { there |= row.push[old]; });
            narrow(after[glyph], there);
            each(after[glyph], [&](int site) { here |= row.pull[site]; });
            narrow(before[glyph], here);
            if (!before[glyph] || !after[glyph]) return false;
        }
        return true;
    }

    static bool augment(int glyph, const Deck& node, std::vector<int>& slots, Mask& visited) {
        Mask choices = node[glyph] & ~visited;
        while (choices) {
            const int slot = std::countr_zero(choices);
            if (!(visited & bit(slot))) {
                visited |= bit(slot);
                if (slots[slot] < 0 || augment(slots[slot], node, slots, visited)) {
                    slots[slot] = glyph;
                    return true;
                }
            }
            choices &= choices - 1;
        }
        return false;
    }

    bool matching(Deck& node) {
        // A chosen perfect matching plus alternating cycles identifies every
        // glyph/site pair belonging to at least one perfect matching.
        std::vector<int> order(cards), slots(cards, -1);
        std::iota(order.begin(), order.end(), 0);
        std::sort(order.begin(), order.end(), [&](int a, int b) {
            return std::popcount(node[a]) < std::popcount(node[b]);
        });
        for (int glyph : order) {
            Mask visited = 0;
            if (!augment(glyph, node, slots, visited)) return false;
        }
        Deck reach(cards);
        for (int site = 0; site < cards; ++site) reach[site] = node[slots[site]];
        for (int via = 0; via < cards; ++via) {
            for (int site = 0; site < cards; ++site) {
                if (reach[site] & bit(via)) reach[site] |= reach[via];
            }
        }
        for (int site = 0; site < cards; ++site) {
            Mask keep = 0;
            each(node[slots[site]], [&](int other) {
                if (reach[other] & bit(site)) keep |= bit(other);
            });
            narrow(node[slots[site]], keep);
        }
        return true;
    }
};

int main(int argc, const char* argv[]) {
    if (argc != 5) return 2;
    std::ifstream input(argv[1]);
    std::ofstream summary(argv[2]);
    std::ofstream retained(argv[3], std::ios::binary);
    std::ofstream excluded(argv[4], std::ios::binary);
    Filter(input).run(summary, retained, excluded);
    return (!summary || !retained || !excluded) ? 1 : 0;
}
