// Necessary short-return and nonreturn constraints for small L1249 puzzles.
// Use the frozen input reader and legal row catalogue; leave its search untouched.
#define main rowshare_1752_main
#include "rs1752_search.cpp"
#undef main

namespace {
constexpr int max_pair_states = 110; // 11 * 10

struct Projection {
    // [read class][destination] -> possible predecessor pair positions
    std::array<std::array<Mask, max_pair_states>,3> predecessor{};
    std::array<Mask,3> sources{};
};

struct PairPositions {
    int n, count = 0;
    std::array<std::array<int,11>,11> index{};
    std::array<std::array<int,2>,max_pair_states> slots{};

    explicit PairPositions(int n) : n(n) {
        for (int p = 0; p < n; ++p)
            for (int q = 0; q < n; ++q)
                if (p != q) {
                    index[p][q] = count;
                    slots[count++] = {p, q};
                }
    }

    void add(Projection& graph, int reader, const Move& row) const {
        alignas(16) uint8_t dest[16];
        vst1q_u8(dest, row.table);
        for (int state = 0; state < count; ++state) {
            const auto [p, q] = slots[state];
            const int read = p == reader ? 0 : q == reader ? 1 : 2;
            graph.predecessor[read][index[dest[p]][dest[q]]] |= bit(state);
            graph.sources[read] |= bit(state);
        }
    }
};

struct StartPairs {
    const Input& in;
    const PairPositions& pairs;
    std::array<std::array<Mask,11>,11> allowed{};
    std::array<Mask,11> domains{};

    bool choose(Mask remaining) {
        if (!remaining) return true;
        int glyph = -1, size = pairs.n + 1;
        each_position(remaining, [&](int g) {
            const auto avail = domains[g];
            const int count = std::popcount(uint64_t(avail));
            if (count < size) { size = count; glyph = g; }
        });
        if (!size) return false;
        Mask opts = domains[glyph];
        while (opts) {
            const int slot = first(opts);
            opts &= opts - 1;
            auto snapshot = domains;
            each_position(remaining & ~bit(glyph), [&](int g) {
                Mask kept = 0;
                each_position(domains[g] & ~bit(slot), [&](int dst) {
                    if (allowed[glyph][g] & bit(pairs.index[slot][dst])) kept |= bit(dst);
                });
                domains[g] = kept;
            });
            if (choose(remaining & ~bit(glyph))) return true;
            domains = snapshot;
        }
        return false;
    }

    bool possible(const Projection& graph) {
        std::vector<Mask> states(in.tree.size());
        const Mask all_pairs = bit(pairs.count) - 1;
        for (int g = 0; g < in.n; ++g) domains[g] = bit(in.n) - 1;
        for (int g = 0; g < in.n; ++g) {
            for (int h = g + 1; h < in.n; ++h) {
                // One transition is shared across all continuations from a
                // common ciphertext prefix. Intersect their requirements before
                // taking the inverse image. Different edges relax unpinned rows.
                for (int j = int(in.tree.size()) - 1; j > 0; --j) {
                    const auto& node = in.tree[j];
                    Mask children = all_pairs;
                    for (int child : node.children) children &= states[child];
                    const int read = node.glyph == g ? 0 : node.glyph == h ? 1 : 2;
                    if (children == all_pairs) {
                        states[j] = graph.sources[read];
                        continue;
                    }
                    Mask preimage = 0;
                    while (children && preimage != graph.sources[read]) {
                        preimage |= graph.predecessor[read][first(children)];
                        children &= children - 1;
                    }
                    states[j] = preimage;
                }
                Mask root = all_pairs;
                for (int child : in.tree[0].children) root &= states[child];
                if (!root) return false;
                allowed[g][h] = root;
                Mask reverse = 0, gslots = 0, hslots = 0;
                each_position(root, [&](int state) {
                    const auto [p, q] = pairs.slots[state];
                    reverse |= bit(pairs.index[q][p]);
                    gslots |= bit(p);
                    hslots |= bit(q);
                });
                allowed[h][g] = reverse;
                domains[g] &= gslots;
                domains[h] &= hslots;
            }
        }
        return choose(bit(in.n) - 1);
    }
};
} // namespace

int main(int argc, char** argv) {
    try {
        if (argc != 3) throw std::runtime_error("input letter");
        const Budget budget{240, 600};
        const Input in(argv[1]);
        const int letter = std::stoi(argv[2]);
        if (in.n > 11 || letter < 0 || letter >= in.a)
            throw std::runtime_error("only small-deck zero-supplied projections are supported");
        for (const auto& node : in.tree)
            if (node.crib >= 0) throw std::runtime_error("expected zero supplied letters");
        const PairPositions pairs(in.n);
        Projection base;
        for (int x = 0; x < in.a; ++x)
            if (x != letter)
                for (const auto& row : catalogue(in, x, budget))
                    pairs.add(base, in.sites[x], row);
        const auto bank = catalogue(in, letter, budget);
        for (size_t j = 0; j < bank.size(); ++j) {
            budget.check();
            auto graph = base;
            pairs.add(graph, in.sites[letter], bank[j]);
            if (!in.impossible && StartPairs{in, pairs}.possible(graph))
                std::cout << j << '\n';
        }
    } catch (const Cap&) {
        std::cerr << "projection cap\n";
        return 2;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
