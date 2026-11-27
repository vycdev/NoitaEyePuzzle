// Independent exhaustive projection for the small Noita practice controls.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <string>
#include <sys/resource.h>
#include <unordered_map>
#include <unordered_set>
#include <vector>

using Deck = std::array<int, 8>;
using Text = std::array<int8_t, 256>;
using Bits = std::array<uint64_t, 16>;

struct Node {
    int cls;
    int glyph;
    std::vector<int> children;
};

struct Pending {
    int node;
    int deck;
};

double cpu_seconds() {
    struct rusage timing{};
    getrusage(RUSAGE_SELF, &timing);
    return timing.ru_utime.tv_sec + timing.ru_stime.tv_sec
        + (timing.ru_utime.tv_usec + timing.ru_stime.tv_usec) / 1e6;
}

class Census {
public:
    void run() {
        read();
        initialize();
        for (int mask = 1; mask < (1 << n); mask++) {
            if (!(mask & 1) || std::popcount(static_cast<unsigned>(mask)) != a) {
                continue;
            }
            for (int d = 0, x = 0; d < n; d++) {
                if (mask & (1 << d)) {
                    readers[x++] = d;
                }
            }
            do {
                configure_readers();
                search_resets();
            } while (fixed && !capped && std::next_permutation(readers.begin()+1,
                                                              readers.begin()+a));
            if (capped) {
                break;
            }
        }
        std::cout << (capped ? "CAPPED" : "EXACT") << ' ' << steps << ' '
                  << answers.size() << ' ' << cpu_seconds() << ' ' << decimal(keys) << '\n';
        for (const std::string& text : answers) {
            std::cout << text << '\n';
        }
    }

private:
    void search_resets() {
        for (int q = 0; q < static_cast<int>(decks.size()); q++) {
            int first = reader_for_slot[positions[q][nodes[0].glyph]];
            if (first < 0 || (fixed && first != fixed_text[nodes[0].cls])) {
                continue;
            }
            Text plain;
            plain.fill(-1);
            visit({Pending{0, q}}, plain);
            if (capped) {
                break;
            }
        }
    }

    static std::string decimal(unsigned __int128 value) {
        std::string digits;
        do {
            digits.push_back(static_cast<char>('0' + value % 10));
            value /= 10;
        } while (value);
        std::reverse(digits.begin(), digits.end());
        return digits;
    }

    int n = 0;
    int a = 0;
    int dose = 0;
    int bit_words = 0;
    int identity_row = -1;
    double limit = 0;
    uint64_t steps = 0;
    bool capped = false;
    bool fixed = false;
    Text fixed_text{};
    unsigned __int128 keys = 0;
    std::array<std::array<Bits, 8>, 8> allowed_by_reader{};
    int projection_cap = 0;
    std::vector<Node> nodes;
    std::vector<Deck> decks;
    std::vector<Deck> positions;
    std::vector<Deck> rows;
    std::vector<uint16_t> transitions;
    Deck readers{};
    Deck reader_for_slot{};
    Deck chosen_move{};
    std::array<Bits, 256> allowed_by_mask{};
    std::unordered_set<std::string> answers;

    uint32_t packed(const Deck& deck) const {
        uint32_t code = 0;
        for (int i = 0; i < n; i++) {
            code |= static_cast<uint32_t>(deck[i]) << (3 * i);
        }
        return code;
    }

    void read() {
        int node_count = 0;
        int menu_size = 0;
        std::cin >> n >> a >> dose >> node_count >> menu_size >> limit >> projection_cap >> fixed;
        nodes.resize(node_count);
        for (int i = 0; i < node_count; i++) {
            int parent;
            std::cin >> parent >> nodes[i].cls >> nodes[i].glyph;
            if (parent >= 0) {
                nodes[parent].children.push_back(i);
            }
        }
        rows.resize(menu_size);
        for (int t = 0; t < menu_size; t++) {
            bool identity = true;
            for (int d = 0; d < n; d++) {
                std::cin >> rows[t][d];
                identity = identity && rows[t][d] == d;
            }
            if (identity) {
                identity_row = t;
            }
        }
        bit_words = (menu_size + 63) / 64;
        if (fixed) {
            for (int i = 0; i < dose; i++) {
                int name;
                std::cin >> name;
                fixed_text[i] = static_cast<int8_t>(name);
            }
        }
    }

    void initialize() {
        Deck permutation{};
        for (int i = 0; i < n; i++) {
            permutation[i] = i;
        }
        std::unordered_map<uint32_t, uint16_t> id;
        do {
            id[packed(permutation)] = static_cast<uint16_t>(decks.size());
            decks.push_back(permutation);
            Deck inverse{};
            for (int d = 0; d < n; d++) {
                inverse[permutation[d]] = d;
            }
            positions.push_back(inverse);
        } while (std::next_permutation(permutation.begin(), permutation.begin() + n));
        transitions.reserve(decks.size() * rows.size());
        for (const Deck& deck : decks) {
            for (const Deck& row : rows) {
                Deck result{};
                for (int d = 0; d < n; d++) {
                    result[d] = deck[(row[d] + 1) % n];
                }
                transitions.push_back(id.at(packed(result)));
            }
        }
    }

    void configure_readers() {
        reader_for_slot.fill(-1);
        chosen_move.fill(-1);
        chosen_move[0] = identity_row;
        for (int x = 0; x < a; x++) {
            reader_for_slot[readers[x]] = x;
        }
        for (auto& queries : allowed_by_reader) {
            for (Bits& query : queries) {
                query.fill(0);
            }
        }
        for (Bits& bits : allowed_by_mask) {
            bits.fill(0);
        }
        for (int t = 0; t < static_cast<int>(rows.size()); t++) {
            int reachable = 0;
            for (int x = 0; x < a; x++) {
                int source = rows[t][readers[x]];
                reachable |= 1 << source;
                allowed_by_reader[x][source][t / 64] |= uint64_t{1} << (t % 64);
            }
            for (int sub = reachable;; sub = (sub - 1) & reachable) {
                allowed_by_mask[sub][t / 64] |= uint64_t{1} << (t % 64);
                if (sub == 0) {
                    break;
                }
            }
        }
    }

    int next_deck(int deck, int row_id) const {
        return transitions[static_cast<size_t>(deck) * rows.size() + row_id];
    }

    void record(const Text& plain) {
        if (fixed) {
            unsigned __int128 completions = 1;
            for (int x = 0; x < a; x++) {
                if (chosen_move[x] < 0) {
                    completions *= rows.size();
                }
            }
            keys += completions;
            return;
        }
        Deck names;
        names.fill(-1);
        names[0] = 0;
        std::string canonical(dose, '-');
        for (int p = 0, next = 1; p < dose; p++) {
            int x = plain[p];
            if (names[x] < 0) {
                names[x] = next++;
            }
            canonical[p] = static_cast<char>('0' + names[x]);
        }
        answers.insert(std::move(canonical));
        capped = static_cast<int>(answers.size()) >= projection_cap;
    }

    void visit(std::vector<Pending> pending, Text plain) {
        if (capped || ((++steps & 2047) == 0 && cpu_seconds() >= limit)) {
            capped = true;
            return;
        }
        std::array<std::vector<Pending>, 8> waiting;
        while (!pending.empty()) {
            auto [id, deck] = pending.back();
            pending.pop_back();
            const Node& node = nodes[id];
            int x = reader_for_slot[positions[deck][node.glyph]];
            if (x < 0 || (fixed && fixed_text[node.cls] != x)
                || (plain[node.cls] >= 0 && plain[node.cls] != x)) {
                return;
            }
            plain[node.cls] = static_cast<int8_t>(x);
            if (node.children.empty()) {
                continue;
            }
            if (chosen_move[x] < 0) {
                waiting[x].push_back({id, deck});
                continue;
            }
            int state = next_deck(deck, chosen_move[x]);
            for (auto child = node.children.rbegin(); child != node.children.rend(); ++child) {
                pending.push_back({*child, state});
            }
        }
        int smallest = static_cast<int>(rows.size()) + 1;
        int picked = -1;
        Bits best{};
        for (int x = 1; x < a; x++) {
            if (waiting[x].empty()) {
                continue;
            }
            Bits options = allowed_by_mask[0];
            for (auto [id, deck] : waiting[x]) {
                int needed = 0;
                for (int j : nodes[id].children) {
                    int source = (positions[deck][nodes[j].glyph] + n - 1) % n;
                    needed |= 1 << source;
                    const int cls = nodes[j].cls;
                    const int name = fixed ? fixed_text[cls] : plain[cls];
                    if (name >= 0) {
                        const Bits& constraint = allowed_by_reader[name][source];
                        for (int w = 0; w < bit_words; w++) {
                            options[w] &= constraint[w];
                        }
                    }
                }
                for (int w = 0; w < bit_words; w++) {
                    options[w] &= allowed_by_mask[needed][w];
                }
            }
            int size = 0;
            for (int w = 0; w < bit_words; w++) {
                size += std::popcount(options[w]);
            }
            if (size == 0) {
                return;
            }
            if (size < smallest) {
                smallest = size;
                picked = x;
                best = options;
            }
        }
        if (picked < 0) {
            record(plain);
            return;
        }
        // A blocked node is reprocessed inside the child, after its row is set.
        for (const auto& blocked : waiting) {
            pending.insert(pending.end(), blocked.begin(), blocked.end());
        }
        for (int w = 0; w < bit_words; w++) {
            for (uint64_t word = best[w]; word; word &= word - 1) {
                chosen_move[picked] = w * 64 + std::countr_zero(word);
                visit(pending, plain);
                if (capped) {
                    break;
                }
            }
            if (capped) {
                break;
            }
        }
        chosen_move[picked] = -1;
    }
};

int main() {
    Census search;
    search.run();
    return 0;
}
