// Exact synthetic Noita practice counter with distinct text and physical pair totals.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <sys/resource.h>
#include <unordered_map>
#include <vector>

constexpr int MAX_N = 9;
constexpr int MAX_DOSE = 256;
using Slots = std::array<int, MAX_N>;
using Plain = std::array<int8_t, MAX_DOSE>;
using State = uint64_t;
using Count = unsigned __int128;

struct Row {
    Slots pull{}, push{};
};

struct Node {
    int parent, letter_class, glyph;
    std::vector<int> children;
};

struct Work {
    int node;
    State state;
};

struct PairCount {
    Count all = 0;
    Count guarded = 0;
};

double cpu_seconds() {
    rusage usage{};
    getrusage(RUSAGE_SELF, &usage);
    return usage.ru_utime.tv_sec + usage.ru_stime.tv_sec
        + (usage.ru_utime.tv_usec + usage.ru_stime.tv_usec) / 1e6;
}

std::string decimal(Count value) {
    std::string digits;
    do {
        digits += '0' + value % 10;
        value /= 10;
    } while (value);
    std::reverse(digits.begin(), digits.end());
    return digits;
}

int site(State state, int glyph) {
    return (state >> (4 * glyph)) & 15;
}

class Census {
public:
    void run() {
        read();
        if (mode == 1) {
            short_free();
        } else {
            // Old narrow: reader zero is the identity anchor at slot zero.
            // Guarded ladder: the unordered bank is part of the supplied geometry.
            for (int mask = 1; mask < (1 << n) && !capped; ++mask) {
                if (std::popcount(static_cast<unsigned>(mask)) != a
                    || (mode == 0 && !(mask & 1))
                    || (fixed_bank && mask != fixed_bank)) {
                    continue;
                }
                set_bank(mask);
                prepare();
                if (mode == 3) {
                    try_reset(identity_reset(), 1);
                } else if (dose == 4) {
                    std::vector<int> glyphs;
                    for (const Node& node : nodes) {
                        if (std::find(glyphs.begin(), glyphs.end(), node.glyph) == glyphs.end()) {
                            glyphs.push_back(node.glyph);
                        }
                    }
                    partial_reset(glyphs, 0, 0, 0);
                } else {
                    Slots positions{};
                    std::iota(positions.begin(), positions.end(), 0);
                    do {
                        State state = 0;
                        for (int g = 0; g < n; ++g) {
                            state |= State(positions[g]) << (4 * g);
                        }
                        try_reset(state, 1);
                    } while (!capped && std::next_permutation(positions.begin(), positions.begin() + n));
                }
            }
        }
        std::cout << (capped ? "CAPPED" : "EXACT") << ' ' << steps << ' '
                  << answers.size() << ' ' << cpu_seconds() << '\n';
        for (const auto& [text, counts] : answers) {
            std::cout << text << ' ' << decimal(counts.all) << ' '
                      << decimal(counts.guarded) << '\n';
        }
    }

private:
    // 0 old narrow, 1 old free dose four, 2 guarded narrow, 3 guarded free.
    int n = 0, a = 0, dose = 0, mode = 0, fixed_bank = 0, bank_mask = 0;
    int last_dose = 0, floor_nodes = 0;
    int identity = -1, words = 0, output_cap = 0;
    bool capped = false, count_pairs = false;
    double seconds = 0;
    uint64_t steps = 0;
    std::array<Count, MAX_N + 1> factorial{};
    std::vector<Node> nodes;
    std::vector<int> dose_at;
    std::vector<Row> rows;
    Slots readers{}, at_reader{}, chosen{};
    std::vector<std::vector<uint64_t>> by_reader[MAX_N];
    std::vector<std::vector<uint64_t>> by_mask;
    std::vector<uint64_t> legal[MAX_N];
    Slots legal_size{};
    std::unordered_map<std::string, PairCount> answers;

    void read() {
        int node_count, menu_size;
        std::cin >> n >> a >> dose >> node_count >> menu_size >> seconds
                 >> output_cap >> mode >> fixed_bank >> count_pairs >> last_dose;
        if (!std::cin || n > MAX_N || last_dose > MAX_DOSE || dose > last_dose
            || a > n || node_count < 1) {
            throw std::runtime_error("invalid practice packet");
        }
        factorial[0] = 1;
        for (int k = 1; k <= n; ++k) {
            factorial[k] = k * factorial[k - 1];
        }
        nodes.resize(node_count);
        for (int i = 0; i < node_count; ++i) {
            Node& node = nodes[i];
            std::cin >> node.parent >> node.letter_class >> node.glyph;
            if (node.parent >= 0) {
                nodes[node.parent].children.push_back(i);
            }
        }
        rows.resize(menu_size);
        for (int t = 0; t < menu_size; ++t) {
            bool bare = true;
            for (int d = 0; d < n; ++d) {
                int changed;
                std::cin >> changed;
                bare &= changed == d;
                int source = (changed + 1) % n;
                rows[t].pull[d] = source;
                rows[t].push[source] = d;
            }
            if (bare) {
                identity = t;
            }
        }
        words = (menu_size + 63) / 64;
        dose_at.assign(node_count + 1, 0);
        for (int d = dose; d <= last_dose; ++d) {
            int end;
            std::cin >> end;
            if (d == dose) {
                floor_nodes = end;
            }
            dose_at[end] = d;
        }
        for (int i = 1; i <= node_count; ++i) {
            dose_at[i] = std::max(dose_at[i], dose_at[i - 1]);
        }
        for (Node& node : nodes) {
            std::erase_if(node.children, [&](int id) { return id >= floor_nodes; });
        }
    }

    State identity_reset() const {
        State state = 0;
        for (int i = 0; i < n; ++i) {
            state |= State(i) << (4 * i);
        }
        return state;
    }

    void set_bank(int mask) {
        bank_mask = mask;
        at_reader.fill(-1);
        for (int d = 0, x = 0; d < n; ++d) {
            if (mask & (1 << d)) {
                readers[x] = d;
                at_reader[d] = x++;
            }
        }
    }

    void prepare() {
        chosen.fill(-1);
        if (mode == 0) {
            if (identity < 0) {
                throw std::runtime_error("missing historical identity row");
            }
            chosen[0] = identity;
        }
        for (int x = 0; x < a; ++x) {
            by_reader[x].assign(n, std::vector<uint64_t>(words));
            legal[x].assign(words, 0);
            legal_size[x] = 0;
        }
        by_mask.assign(1 << n, std::vector<uint64_t>(words));
        for (int t = 0; t < static_cast<int>(rows.size()); ++t) {
            const Row& row = rows[t];
            const int w = t / 64;
            const uint64_t bit = uint64_t{1} << (t % 64);
            int mask = 0;
            for (int x = 0; x < a; ++x) {
                const int r = readers[x];
                mask |= 1 << row.pull[r];
                by_reader[x][row.pull[r]][w] |= bit;
                if (!(bank_mask & (1 << row.push[r]))) {
                    legal[x][w] |= bit;
                    ++legal_size[x];
                }
            }
            for (int sub = mask;; sub = (sub - 1) & mask) {
                by_mask[sub][w] |= bit;
                if (sub == 0) {
                    break;
                }
            }
        }
    }

    void partial_reset(const std::vector<int>& glyphs, size_t i, int used, State state) {
        if (capped) {
            return;
        }
        if (i == glyphs.size()) {
            try_reset(state, factorial[n - i]);
            return;
        }
        for (int location = 0; location < n; ++location) {
            if (!(used & (1 << location))) {
                partial_reset(glyphs, i + 1, used | (1 << location),
                              state | (State(location) << (4 * glyphs[i])));
            }
        }
    }

    void try_reset(State state, Count weight) {
        if (at_reader[site(state, nodes[0].glyph)] < 0) {
            return;
        }
        if (mode == 0 && dose == 4 && last_dose == 4 && nodes.size() == 4
            && nodes[0].children == std::vector<int>{1, 2}
            && nodes[1].children == std::vector<int>{3}) {
            short_narrow(state, weight);
            return;
        }
        Plain text;
        text.fill(-1);
        visit({Work{0, state}}, text, weight, state);
    }

    State update(State state, const Row& row) const {
        State next = 0;
        for (int g = 0; g < n; ++g) {
            next |= State(row.push[site(state, g)]) << (4 * g);
        }
        return next;
    }

    void record(const Plain& plain, Count all, Count guarded, int length) {
        if (length < dose) {
            throw std::runtime_error("certified floor failed on its own extension");
        }
        Slots names;
        names.fill(-1);
        int next = 0;
        if (mode == 0) {
            names[0] = next++;
        }
        std::string text(length, '-');
        for (int p = 0; p < length; ++p) {
            const int x = plain[p];
            if (x < 0) {
                throw std::runtime_error("unfilled text");
            }
            if (names[x] < 0) {
                names[x] = next++;
            }
            text[p] = '0' + names[x];
        }
        auto& counts = answers[std::move(text)];
        // Undo anonymous naming by assigning the unused names. The same
        // number of physical keys belongs to each named text in this orbit.
        counts.all += all * factorial[a - next];
        counts.guarded += guarded * factorial[a - next];
        capped = static_cast<int>(answers.size()) >= output_cap;
    }

    void leaf(const Plain& plain, Count reset_count, State reset) {
        if (!count_pairs) {
            if (dose == last_dose) {
                record(plain, 0, 0, dose);
            } else {
                Plain extension = plain;
                std::array<State, 512> states;
                extend(0, reset, extension, states);
            }
            return;
        }
        Count all = reset_count, guarded = reset_count;
        for (int x = 0; x < a; ++x) {
            const int t = chosen[x];
            if (t < 0) {
                all *= mode == 0 ? rows.size() : legal_size[x];
                guarded *= legal_size[x];
            } else if (!(legal[x][t / 64] & (uint64_t{1} << (t % 64)))) {
                guarded = 0;
            }
        }
        record(plain, all, guarded, dose);
    }

    bool over_limit() {
        if (capped || ((++steps & 1023) == 0 && cpu_seconds() >= seconds)) {
            capped = true;
        }
        return capped;
    }

    bool permits(int x, int t) const {
        return legal[x][t / 64] & (uint64_t{1} << (t % 64));
    }

    void short_narrow(State state, Count weight) {
        if (over_limit()) {
            return;
        }
        const int x0 = at_reader[site(state, nodes[0].glyph)];
        const int s1 = site(state, nodes[1].glyph);
        const int s2 = site(state, nodes[2].glyph);
        const int s3 = site(state, nodes[3].glyph);
        const auto& compatible = by_mask[(1 << s1) | (1 << s2)];
        const int start = x0 == 0 ? identity / 64 : 0;
        const int end = x0 == 0 ? start + 1 : words;
        for (int w = start; w < end; ++w) {
            uint64_t choices = compatible[w];
            if (x0 == 0) {
                choices &= uint64_t{1} << (identity % 64);
            }
            for (; choices; choices &= choices - 1) {
                const int t = 64 * w + std::countr_zero(choices);
                auto& push = rows[t].push;
                const int x1 = at_reader[push[s1]], x2 = at_reader[push[s2]];
                const int source = push[s3];
                const int used_row = x1 == 0 ? identity : x1 == x0 ? t : -1;
                Count all = weight;
                Count guarded = (permits(0, identity) && permits(x0, t)) ? weight : 0;
                for (int x = 1; x < a; ++x) {
                    if (x != x0 && x != x1) {
                        all *= rows.size();
                        guarded *= legal_size[x];
                    }
                }
                Plain plain{};
                plain[0] = x0;
                plain[1] = x1;
                plain[2] = x2;
                if (used_row >= 0) {
                    const int y = at_reader[rows[used_row].push[source]];
                    if (y >= 0) {
                        plain[3] = y;
                        record(plain, all, guarded, 4);
                    }
                } else {
                    for (int y = 0; y < a; ++y) {
                        int completions = 0, legal_completions = 0;
                        const auto& last = by_reader[y][source];
                        for (int k = 0; k < words; ++k) {
                            completions += std::popcount(last[k]);
                            legal_completions += std::popcount(last[k] & legal[x1][k]);
                        }
                        if (completions) {
                            plain[3] = y;
                            record(plain, all * completions, guarded * legal_completions, 4);
                        }
                    }
                }
            }
        }
    }

    // A complete floor-prefix assignment has at least one legal row completion.
    // Extend it in node order. Each dead end contributes its last full dose;
    // its shorter prefixes are implicit in this terminal path.
    void extend(int i, State reset, Plain& plain, std::array<State, 512>& states) {
        if (over_limit()) {
            return;
        }
        std::array<int, MAX_DOSE> new_classes;
        int added = 0;
        for (; i < static_cast<int>(nodes.size()); ++i) {
            const Node& node = nodes[i];
            State before = reset;
            if (node.parent >= 0) {
                const int x = plain[nodes[node.parent].letter_class];
                const State previous = states[node.parent];
                const int t = chosen[x];
                if (t < 0) {
                    const int source = site(previous, node.glyph);
                    const int y = plain[node.letter_class];
                    const auto& need = y >= 0 ? by_reader[y][source] : by_mask[1 << source];
                    bool extended = false;
                    for (int w = 0; w < words && !capped; ++w) {
                        for (uint64_t bits = legal[x][w] & need[w]; bits && !capped; bits &= bits - 1) {
                            chosen[x] = 64 * w + std::countr_zero(bits);
                            extend(i, reset, plain, states);
                            extended = true;
                        }
                    }
                    chosen[x] = -1;
                    if (!extended && !capped) {
                        record(plain, 0, 0, dose_at[i]);
                    }
                    break;
                }
                before = update(previous, rows[t]);
            }
            const int x = at_reader[site(before, node.glyph)];
            int8_t& name = plain[node.letter_class];
            if (x < 0 || (name >= 0 && name != x)) {
                record(plain, 0, 0, dose_at[i]);
                break;
            }
            if (name < 0) {
                new_classes[added++] = node.letter_class;
                name = x;
            }
            states[i] = before;
        }
        if (i == static_cast<int>(nodes.size())) {
            record(plain, 0, 0, last_dose);
        }
        while (added) {
            plain[new_classes[--added]] = -1;
        }
    }

    void visit(std::vector<Work> pending, Plain plain, Count weight, State reset) {
        if (over_limit()) {
            return;
        }
        std::array<std::vector<Work>, MAX_N> waiting;
        while (!pending.empty()) {
            auto [id, state] = pending.back();
            pending.pop_back();
            const Node& node = nodes[id];
            const int x = at_reader[site(state, node.glyph)];
            if (x < 0 || (plain[node.letter_class] >= 0 && plain[node.letter_class] != x)) {
                return;
            }
            plain[node.letter_class] = x;
            if (node.children.empty()) {
                continue;
            }
            const int t = chosen[x];
            if (t < 0) {
                waiting[x].push_back({id, state});
                continue;
            }
            const State after = update(state, rows[t]);
            for (auto child = node.children.rbegin(); child != node.children.rend(); ++child) {
                pending.push_back({*child, after});
            }
        }
        int picked = -1, smallest = static_cast<int>(rows.size()) + 1;
        std::vector<uint64_t> best, options;
        for (int x = 0; x < a; ++x) {
            if (waiting[x].empty()) {
                continue;
            }
            options = mode == 0 ? by_mask[0] : legal[x];
            for (auto [id, state] : waiting[x]) {
                int needed = 0;
                for (int child : nodes[id].children) {
                    const int source = site(state, nodes[child].glyph);
                    const int y = plain[nodes[child].letter_class];
                    needed |= 1 << source;
                    if (y >= 0) {
                        for (int w = 0; w < words; ++w) {
                            options[w] &= by_reader[y][source][w];
                        }
                    }
                }
                for (int w = 0; w < words; ++w) {
                    options[w] &= by_mask[needed][w];
                }
            }
            int size = 0;
            for (uint64_t bits : options) {
                size += std::popcount(bits);
            }
            if (size == 0) {
                return;
            }
            if (size < smallest) {
                smallest = size;
                picked = x;
                best.swap(options);
            }
        }
        if (picked < 0) {
            leaf(plain, weight, reset);
            return;
        }
        for (const auto& blocked : waiting) {
            pending.insert(pending.end(), blocked.begin(), blocked.end());
        }
        for (int w = 0; w < words && !capped; ++w) {
            for (uint64_t bits = best[w]; bits && !capped; bits &= bits - 1) {
                chosen[picked] = 64 * w + std::countr_zero(bits);
                visit(pending, plain, weight, reset);
            }
        }
        chosen[picked] = -1;
    }

    PairCount free_completions(int x, std::initializer_list<std::pair<int, int>> links) const {
        Slots into, from;
        into.fill(-1);
        from.fill(-1);
        int assigned = 0, outside = n - a;
        for (auto [d, s] : links) {
            if (into[d] == s) {
                continue;
            }
            if (into[d] != -1 || from[s] != -1) {
                return {};
            }
            into[d] = s;
            from[s] = d;
            ++assigned;
            outside -= !(bank_mask & (1 << d));
        }
        const int preimage = from[readers[x]];
        const Count all = factorial[n - assigned];
        const Count guarded = preimage >= 0
            ? ((bank_mask & (1 << preimage)) ? 0 : all)
            : (outside ? outside * factorial[n - assigned - 1] : 0);
        return {all, guarded};
    }

    void short_free() {
        if (dose != 4 || nodes.size() != 4 || nodes[0].children != std::vector<int>{1, 2}
            || nodes[1].children != std::vector<int>{3}) {
            throw std::runtime_error("unexpected four-node frame");
        }
        const int g0 = nodes[0].glyph, g1 = nodes[1].glyph;
        const int g2 = nodes[2].glyph, g3 = nodes[3].glyph;
        for (int mask = 1; mask < (1 << n); ++mask) {
            if (std::popcount(static_cast<unsigned>(mask)) != a || !(mask & (1 << g0))) {
                continue;
            }
            set_bank(mask);
            const int x0 = at_reader[g0];
            for (int x1 = 0; x1 < a; ++x1) {
                for (int x2 = 0; x2 < a; ++x2) {
                    if (x1 == x2) {
                        continue;
                    }
                    for (int x3 = 0; x3 < a; ++x3) {
                        PairCount count;
                        const int r1 = readers[x1], r2 = readers[x2], r3 = readers[x3];
                        for (int u = 0; u < n; ++u) {
                            if (x0 == x1) {
                                auto v = free_completions(x0, {{r1,g1},{r2,g2},{u,g3},{r3,u}});
                                count.all += v.all;
                                count.guarded += v.guarded;
                            } else {
                                auto v = free_completions(x0, {{r1,g1},{r2,g2},{u,g3}});
                                auto w = free_completions(x1, {{r3,u}});
                                count.all += v.all * w.all;
                                count.guarded += v.guarded * w.guarded;
                            }
                        }
                        if (count.all == 0) {
                            continue;
                        }
                        for (int k = 0; k < a - 1 - (x0 != x1); ++k) {
                            count.all *= factorial[n];
                            count.guarded *= (n - a) * factorial[n - 1];
                        }
                        Plain plain{};
                        plain[0] = x0;
                        plain[1] = x1;
                        plain[2] = x2;
                        plain[3] = x3;
                        record(plain, count.all, count.guarded, dose);
                        ++steps;
                    }
                }
            }
        }
    }
};

int main() {
    Census().run();
}
