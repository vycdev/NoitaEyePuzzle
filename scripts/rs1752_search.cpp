// Shared rows and open reset positions for synthetic L1249 practice decks.
#include <algorithm>
#include <array>
#include <bit>
#include <limits>
#include <memory>
#include <chrono>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <type_traits>
#include <vector>
#include <arm_neon.h>

namespace {
constexpr int max_cards = 83;
constexpr int max_messages = 9;
using Mask = unsigned __int128;
using Clock = std::chrono::steady_clock;
Mask bit(int i) { return Mask{1} << i; }

struct Cap {};
struct Budget {
    double cpu, awake;
    std::clock_t start_cpu = std::clock();
    Clock::time_point start_awake = Clock::now();
    double elapsed() const { return double(std::clock() - start_cpu) / CLOCKS_PER_SEC; }
    void check() const {
        if (elapsed() >= cpu ||
            Clock::now() - start_awake >= std::chrono::duration<double>(awake))
            throw Cap{};
    }
};

struct Node {
    int glyph = -1;
    std::vector<int> children;
    int crib = -1;
};
struct Input {
    int n{}, a{}, m{};
    std::vector<int> sites;
    std::array<int,max_cards> reader{};
    std::vector<Node> tree{Node{}};
    bool impossible = false;

    explicit Input(const char* path) {
        std::ifstream in(path);
        if (!(in >> n >> a >> m) || n < 3 || n > max_cards || a < 1 || a >= n ||
            m < 1 || m > max_messages)
            throw std::runtime_error("invalid practice deck dimensions");
        reader.fill(-1);
        for (int x = 0; x < a; ++x) {
            int i = -1;
            if (!(in >> i) || i < 0 || i >= n || reader[i] != -1)
                throw std::runtime_error("invalid reader");
            sites.push_back(i);
            reader[i] = x;
        }
        if (reader[(sites[0] + n - 1) % n] != -1)
            throw std::runtime_error("row zero identity must park the emitted glyph in a hole");

        for (int line = 0; line < m; ++line) {
            int length = 0, parent = 0, last = -1;
            if (!(in >> length) || length < 1)
                throw std::runtime_error("invalid passage length");
            for (int j = 0; j < length; ++j) {
                int glyph = -1;
                if (!(in >> glyph) || glyph < 0 || glyph >= n)
                    throw std::runtime_error("invalid glyph");
                int crib = -1;
                if (!(in >> crib) || crib < -1 || crib >= a)
                    throw std::runtime_error("invalid supplied letter");
                impossible |= glyph == last;
                last = glyph;
                int child = -1;
                for (int id : tree[parent].children)
                    if (tree[id].glyph == glyph) child = id;
                if (child == -1) {
                    child = int(tree.size());
                    tree[parent].children.push_back(child);
                    tree.push_back(Node{glyph, {}});
                }
                if (crib >= 0) {
                    impossible |= tree[child].crib >= 0 && tree[child].crib != crib;
                    tree[child].crib = crib;
                }
                parent = child;
            }
        }
    }
};

struct Move {
    std::array<uint8_t,4> src{}, dst{};
    int width = 0;
    Mask reads = 0;
    uint8x16_t table{};
};

using Deck = uint8x16_t;
using WideDeck = std::array<uint8_t,max_cards>;

template<class D> D reset(const std::vector<uint8_t>& names) {
    D positions{};
    for (int i = 0; i < int(names.size()); ++i) positions[names[i]] = uint8_t(i);
    return positions;
}

template<class D> D advance(const D& position, const Move& move, int n) {
    if constexpr (std::is_same_v<D,Deck>) {
        return vqtbl1q_u8(move.table, position);
    } else {
        D result{};
        for (int g = 0; g < n; ++g) {
            uint8_t at = position[g] ? position[g] - 1 : n - 1;
            for (int i = 0; i < move.width; ++i) {
                if (at == move.src[i]) {
                    at = move.dst[i];
                    break;
                }
            }
            result[g] = at;
        }
        return result;
    }
}

std::vector<Move> catalogue(const Input& in, int x, const Budget& budget) {
    const int n = in.n;
    const int prev = (in.sites[x] + n - 1) % n;
    std::vector<Move> moves;
    int attempts = 0;
    auto add = [&](std::array<uint8_t,4> src, std::array<uint8_t,4> dst, int width) {
        if ((++attempts & 4095) == 0) budget.check();
        int target = prev;
        for (int i = 0; i < width; ++i)
            if (src[i] == prev) target = dst[i];
        if (in.reader[target] != -1) return;
        Move move{src, dst, width};
        // An unchanged rotated slot i comes from input position i+1.
        for (int site : in.sites) move.reads |= bit((site + 1) % n);
        for (int i = 0; i < width; ++i) move.reads &= ~bit((src[i] + 1) % n);
        for (int i = 0; i < width; ++i)
            if (in.reader[dst[i]] >= 0) move.reads |= bit((src[i] + 1) % n);
        if (n <= 16) {
            std::array<uint8_t,16> table{};
            for (int i = 0; i < n; ++i) table[i] = i ? i - 1 : n - 1;
            for (int i = 0; i < width; ++i) table[(src[i] + 1) % n] = dst[i];
            move.table = vld1q_u8(table.data());
        }
        moves.push_back(move);
    };

    add({}, {}, 0);
    if (x == 0) return moves;
    for (uint8_t i = 0; i < n; ++i)
        for (uint8_t j = i + 1; j < n; ++j)
            for (uint8_t k = j + 1; k < n; ++k) {
                add({j, k, i}, {i, j, k}, 3);
                add({k, i, j}, {i, j, k}, 3);
                for (uint8_t l = k + 1; l < n; ++l) {
                    add({j, i, l, k}, {i, j, k, l}, 4);
                    add({k, l, i, j}, {i, j, k, l}, 4);
                    add({l, k, j, i}, {i, j, k, l}, 4);
                }
            }
    return moves;
}

constexpr uint32_t found_key = uint32_t{1} << 31;

int first(Mask m) {
    if (uint64_t(m)) return std::countr_zero(uint64_t(m));
    return 64 + std::countr_zero(uint64_t(m >> 64));
}

template<class Function> void each_position(Mask mask, Function apply) {
    while (mask) {
        int at = first(mask);
        apply(at);
        mask &= mask - 1;
    }
}

template<class D> struct OpenPath {
    D places; // maps reset positions to current positions
    int node;
    uint32_t rows = 0;
    Mask names = 0;
};

template<class D> struct Ready {
    D places; // maps glyph names to current positions
    int node, letter = -1;
    Mask required = 0;
    uint32_t rows = 0;
    Mask names = 0;
};

template<class Path> struct Frontier {
    std::array<Path,max_messages> paths;
    int size = 0;

    Frontier() = default;
    Frontier(const Frontier& other) : size(other.size) {
        std::copy_n(other.paths.begin(), size, paths.begin());
    }
    void append(const Path& path) { paths[size++] = path; }
    Path remove(int i) {
        auto saved = paths[i];
        paths[i] = paths[--size];
        return saved;
    }
};

template<class M, size_t Capacity> struct PositionDomains {
    std::array<M,Capacity> slots;
    M taken = 0;

    bool limit(int glyph, Mask allowed) {
        slots[glyph] &= allowed;
        return slots[glyph] != 0;
    }
};

// A deterministic failing prefix explains itself using only the move rows it
// traversed and the reset positions of the glyphs it actually read.
struct Nogood {
    std::array<uint32_t,5> choices{};
    std::array<uint8_t,5> letters{};
    std::array<uint8_t,8> glyphs{}, reset_places{};
    int width = 0, name_width = 0;
    uint32_t rows{};
};

struct Learning {
    static constexpr size_t bucket_count = 65536;
    struct Bucket { std::array<Nogood,2> items{}; unsigned next = 0; };
    std::vector<Bucket> buckets{bucket_count};
    uint64_t learned = 0, hits = 0;

    Bucket& bucket(int letter, int row) {
        return buckets[(uint32_t(letter) * 0x9e3779b9u + uint32_t(row)) & (bucket_count-1)];
    }
    void save(int recent, uint32_t rows, Mask names, const int* choice, const uint8_t* reset_places) {
        int row_count = std::popcount(rows);
        int name_count = std::popcount(uint64_t(names)) + std::popcount(uint64_t(names >> 64));
        if (recent < 0 || !(rows & (1u << recent)) || row_count > 5 || name_count > 8) return;
        auto& candidates = bucket(recent, choice[recent]);
        Nogood& entry = candidates.items[candidates.next++ % candidates.items.size()];
        entry = {};
        entry.rows = rows;
        for (uint32_t rem = rows; rem; rem &= rem-1) {
            int x = std::countr_zero(rem);
            entry.letters[entry.width] = x;
            entry.choices[entry.width++] = choice[x];
        }
        each_position(names, [&](int g) {
            entry.glyphs[entry.name_width] = g;
            entry.reset_places[entry.name_width++] = reset_places[g];
        });
        ++learned;
    }
    uint32_t lookup(int letter, int row, const int* choice, const uint8_t* reset_places) {
        for (const auto& entry : bucket(letter, row).items) {
            if (!entry.width) continue;
            bool same = true;
            for (int i = 0; i < entry.width; ++i)
                if (choice[entry.letters[i]] != int(entry.choices[i])) { same = false; break; }
            if (!same) continue;
            for (int i = 0; i < entry.name_width; ++i)
                if (reset_places[entry.glyphs[i]] != entry.reset_places[i]) { same = false; break; }
            if (same) {
                ++hits;
                return entry.rows;
            }
        }
        return 0;
    }
};

template<class D> class Search {
    static constexpr bool narrow_deck = std::is_same_v<D,Deck>;
    using DomainMask = std::conditional_t<narrow_deck,uint16_t,Mask>;
    using ResetDomains = PositionDomains<DomainMask,narrow_deck ? 16 : max_cards>;
    const Input& in;
    const Budget& budget;
    std::ofstream solution;
    std::vector<std::vector<Move>> bank;
    std::vector<std::vector<unsigned>> permitted;
    std::array<int,max_cards> choice{};
    std::array<uint8_t,max_cards> reset_places{}, reset_names{};
    std::array<uint64_t,max_cards> splits{}, row_trials{}, eliminated{};
    Learning learning;
    uint64_t open_nodes = 0, known_nodes = 0, keys = 0, rejects = 0;
    uint64_t reset_splits = 0, backjumps = 0, proven_deck_roots = 0;
    bool use_learning;
    const Mask all;
    Mask reads = 0;
    static constexpr uint64_t output_bytes = 64ULL * 1024 * 1024;

    Mask pull_back(const D& places, Mask slots) const {
        Mask result = 0;
        if constexpr (std::is_same_v<D,Deck>) {
            alignas(16) uint8_t at[16];
            vst1q_u8(at, places);
            for (int i = 0; i < in.n; ++i)
                if (slots & bit(at[i])) result |= bit(i);
        } else {
            for (int i = 0; i < in.n; ++i)
                if (slots & bit(places[i])) result |= bit(i);
        }
        return result;
    }

    Mask push_forward(const D& places, Mask slots) const {
        Mask result = 0;
        if constexpr (std::is_same_v<D,Deck>) {
            alignas(16) uint8_t at[16];
            vst1q_u8(at, places);
            each_position(slots, [&](int i){ result |= bit(at[i]); });
        } else {
            each_position(slots, [&](int i){ result |= bit(places[i]); });
        }
        return result;
    }

    // Unit all-different propagation. Matching checks are unnecessary for
    // correctness: every emitted key completes a bijection at a leaf.
    bool close(ResetDomains& domains) const {
        while (true) {
            bool changed = false;
            Mask singles = 0;
            for (int g = 0; g < in.n; ++g) {
                Mask m = domains.slots[g];
                if (!m) return false;
                if (m & (m-1)) continue;
                if (singles & m) return false;
                singles |= m;
            }
            changed |= singles != domains.taken;
            domains.taken = DomainMask(singles);
            for (int g = 0; g < in.n; ++g) {
                auto& m = domains.slots[g];
                if (m & (m-1)) {
                    Mask next = m & ~singles;
                    changed |= next != m;
                    m = DomainMask(next);
                }
            }
            if (!changed) return true;
        }
    }

    static bool filled(Mask m) { return !(m & (m-1)); }

    Mask target(const Node& node) const {
        return node.crib < 0 ? reads : bit(in.sites[node.crib]);
    }

    void count_tick(uint64_t& counter) {
        if ((++counter & 2047) == 0) budget.check();
    }

    void save_rows(int x) {
        while (x < in.a && choice[x] >= 0) ++x;
        if (x < in.a) {
            for (unsigned i : permitted[x]) {
                choice[x] = i;
                save_rows(x+1);
            }
            choice[x] = -1;
            return;
        }
        if ((keys & 255) == 0) budget.check();
        if ((keys+1) * (in.n + sizeof(uint32_t)*in.a) > output_bytes) throw Cap{};
        solution.write(reinterpret_cast<const char*>(reset_names.data()), in.n);
        for (int x = 0; x < in.a; ++x) {
            uint32_t index = choice[x];
            solution.write(reinterpret_cast<const char*>(&index), sizeof(index));
        }
        ++keys;
    }

    void finish_reset(ResetDomains domains) {
        count_tick(open_nodes);
        if (!close(domains)) return;
        if (domains.taken == all) {
            for (int g = 0; g < in.n; ++g) reset_names[first(domains.slots[g])] = g;
            save_rows(0);
            return;
        }
        int selected = -1;
        for (int g = 0; g < in.n; ++g) {
            Mask slot = domains.slots[g];
            if ((slot & (slot-1)) && (selected == -1 || slot_count(slot) < slot_count(domains.slots[selected])))
                selected = g;
        }
        each_position(domains.slots[selected], [&](int i){
            auto branch = domains;
            branch.slots[selected] = bit(i);
            finish_reset(branch);
        });
    }

    int slot_count(Mask m) const {
        return std::popcount(uint64_t(m)) + std::popcount(uint64_t(m >> 64));
    }

    uint32_t fail(const Ready<D>& path, int glyph, int recent) {
        ++rejects;
        if (use_learning && path.names != all && slot_count(path.names | bit(glyph)) + 2 <= in.n)
            learning.save(recent, path.rows, path.names | bit(glyph), choice.data(), reset_places.data());
        return path.rows;
    }

    // Once all names are forced by observed deck facts, use direct indexed
    // transitions. Return row dependencies for conflict-directed backjumping.
    uint32_t known(Frontier<Ready<D>> frontier, int depth, int recent) {
        count_tick(known_nodes);
        if (depth == in.a-1) {
            while (frontier.size) {
                auto path = frontier.remove(frontier.size-1);
                const auto& node = in.tree[path.node];
                int x = in.reader[path.places[node.glyph]];
                if (x < 0 || (node.crib >= 0 && x != node.crib)) return fail(path, node.glyph, recent);
                if (node.children.empty()) continue;
                D after = advance(path.places, bank[x][choice[x]], in.n);
                for (int child : node.children)
                    frontier.append({after, child, -1, 0, path.rows | (x ? 1u << x : 0),
                                     path.names | bit(node.glyph)});
            }
            save_rows(0);
            return found_key;
        }
        constexpr int length = std::is_same_v<D,Deck> ? 16 : max_cards;
        std::array<Mask,length> required{};
        std::array<uint32_t,length> evidence{};
        std::array<int,length> viable{};
        std::array<bool,length> hinted{};
        std::array<bool,length> child_crib{};
        for (int i = 0; i < frontier.size;) {
            auto& path = frontier.paths[i];
            const auto& node = in.tree[path.node];
            if (path.letter < 0) {
                int x = in.reader[path.places[node.glyph]];
                if (x < 0 || (node.crib >= 0 && x != node.crib)) return fail(path, node.glyph, recent);
                path.letter = x;
                if (choice[x] < 0)
                    for (int child : node.children)
                        path.required |= bit(path.places[in.tree[child].glyph]);
            }
            int x = path.letter;
            if (node.children.empty() || choice[x] >= 0) {
                auto ready = frontier.remove(i);
                if (!node.children.empty()) {
                    D after = advance(ready.places, bank[x][choice[x]], in.n);
                    for (int child : node.children)
                        frontier.append({after, child, -1, 0, ready.rows | (x ? 1u << x : 0),
                                         ready.names | bit(node.glyph)});
                }
                continue;
            }
            required[x] |= path.required;
            evidence[x] |= path.rows;
            hinted[x] = true;
            for (int child : node.children) child_crib[x] |= in.tree[child].crib >= 0;
            ++i;
        }
        if (!frontier.size) {
            save_rows(0);
            return found_key;
        }

        // Count survivors by a lookup on the intersection of reader preimages.
        int selected = -1;
        for (int x = 1; x < in.a; ++x) {
            if (!hinted[x]) continue;
            if constexpr (std::is_same_v<D,Deck>) {
                if (in.n <= 11) {
                    viable[x] = counts[x][uint16_t(required[x])];
                } else {
                    viable[x] = int(permitted[x].size()) / (1 + slot_count(required[x]));
                }
            } else {
                viable[x] = int(permitted[x].size()) / (1 + slot_count(required[x]));
            }
            if (selected < 0 || int64_t(viable[x])*bank[selected].size() <
                    int64_t(viable[selected])*bank[x].size() ||
                    (viable[x] == viable[selected] && bank[x].size() < bank[selected].size()))
                selected = x;
        }
        ++splits[selected];
        uint32_t combined = evidence[selected];
        auto try_row = [&](unsigned index) -> bool {
            const auto& row = bank[selected][index];
            if ((row.reads & required[selected]) != required[selected]) return false;
            if ((++row_trials[selected] & 32767) == 0) budget.check();
            if (child_crib[selected]) {
                for (int i = 0; i < frontier.size; ++i) {
                    const auto& path = frontier.paths[i];
                    if (path.letter != selected) continue;
                    auto after = advance(path.places, row, in.n);
                    for (int child : in.tree[path.node].children) {
                        const auto& next = in.tree[child];
                        if (next.crib >= 0 && after[next.glyph] != in.sites[next.crib]) {
                            ++eliminated[selected];
                            return false;
                        }
                    }
                }
            }
            choice[selected] = index;
            uint32_t outcome = use_learning ?
                learning.lookup(selected, index, choice.data(), reset_places.data()) : 0;
            if (!outcome) outcome = known(frontier, depth+1, selected);
            if (outcome != found_key && !(outcome & (1u << selected))) {
                ++backjumps;
                combined = outcome;
                return true;
            }
            combined |= outcome;
            return false;
        };
        if (in.n <= 11) {
            const auto& candidates = allowed[selected][uint16_t(required[selected])];
            for (unsigned index : candidates)
                if (try_row(index)) break;
        } else {
            for (unsigned index : permitted[selected]) {
                if ((index & 32767) == 0) budget.check();
                if (try_row(index)) break;
            }
        }
        choice[selected] = -1;
        return (combined & found_key) ? found_key : combined & ~(1u << selected);
    }

    bool supports(const Frontier<OpenPath<D>>& frontier, ResetDomains& domains,
                  int letter, const Move& row) const {
        // Keep the triggering reader facts fixed while accumulating next-read
        // restrictions from all paths using this candidate row.
        const auto before = domains;
        for (int i = 0; i < frontier.size; ++i) {
            const auto& path = frontier.paths[i];
            const auto& node = in.tree[path.node];
            Mask domain = before.slots[node.glyph];
            if (!filled(domain) || in.reader[path.places[first(domain)]] != letter) continue;
            auto after = advance(path.places, row, in.n);
            for (int child : node.children) {
                const auto& next = in.tree[child];
                Mask prior = domains.slots[next.glyph], kept = 0;
                const Mask legal = target(next);
                each_position(prior, [&](int slot){
                    if (legal & bit(after[slot])) kept |= bit(slot);
                });
                if (!domains.limit(next.glyph, kept)) return false;
            }
        }
        return true;
    }

    void open(Frontier<OpenPath<D>> frontier, ResetDomains domains, int depth) {
        count_tick(open_nodes);
        if (!close(domains)) { ++rejects; return; }
        if (!frontier.size) { finish_reset(domains); return; }

        // First constrain all current reads in the shared reset permutation.
        for (int i = 0; i < frontier.size; ++i) {
            auto& path = frontier.paths[i];
            const auto& node = in.tree[path.node];
            if (!domains.limit(node.glyph, pull_back(path.places, target(node)))) {
                ++rejects;
                return;
            }
        }
        if (!close(domains)) { ++rejects; return; }
        if (domains.taken == all) {
            Frontier<Ready<D>> fixed;
            D positions{};
            for (int g = 0; g < in.n; ++g) {
                reset_places[g] = first(domains.slots[g]);
                reset_names[reset_places[g]] = g;
            }
            if constexpr (std::is_same_v<D,Deck>) {
                alignas(16) uint8_t slots[16]{};
                std::copy_n(reset_places.data(), in.n, slots);
                positions = vld1q_u8(slots);
            } else {
                for (int g = 0; g < in.n; ++g) positions[g] = reset_places[g];
            }
            for (int i = 0; i < frontier.size; ++i) {
                auto& path = frontier.paths[i];
                D actual{};
                if constexpr (std::is_same_v<D,Deck>) {
                    actual = vqtbl1q_u8(path.places, positions);
                } else {
                    for (int g = 0; g < in.n; ++g) actual[g] = path.places[reset_places[g]];
                }
                fixed.append({actual, path.node, -1, 0, path.rows, path.names});
            }
            ++proven_deck_roots;
            known(fixed, depth, -1);
            return;
        }

        for (int i = 0; i < frontier.size;) {
            auto& path = frontier.paths[i];
            const auto& node = in.tree[path.node];
            const Mask where = domains.slots[node.glyph];
            if (node.children.empty()) {
                frontier.remove(i);
                continue;
            }
            int x = filled(where) ? in.reader[path.places[first(where)]] : -1;
            if (x >= 0 && choice[x] >= 0) {
                auto after = advance(path.places, bank[x][choice[x]], in.n);
                uint32_t rows = path.rows | (x ? 1u << x : 0);
                Mask names = path.names | bit(node.glyph);
                frontier.remove(i);
                for (int child : node.children) frontier.append({after, child, rows, names});
                // Restart propagation before processing newly exposed reads.
                open(frontier, domains, depth);
                return;
            }
            ++i;
        }
        if (!frontier.size) { finish_reset(domains); return; }

        std::array<int,narrow_deck ? 16 : max_cards> ready_count{};
        std::array<int,narrow_deck ? 16 : max_cards> forced_children{};
        int glyph = -1;
        for (int i = 0; i < frontier.size; ++i) {
            const auto& path = frontier.paths[i];
            const int g = in.tree[path.node].glyph;
            Mask m = domains.slots[g];
            if (filled(m)) {
                int x = in.reader[path.places[first(m)]];
                if (x < 0) throw std::runtime_error("inconsistent open read");
                ++ready_count[x];
                for (int child : in.tree[path.node].children)
                    forced_children[x] += in.tree[child].crib >= 0 ||
                        filled(domains.slots[in.tree[child].glyph]);
            } else if (glyph < 0 || slot_count(m) < slot_count(domains.slots[glyph])) {
                glyph = g;
            }
        }
        int selected = -1;
        int estimate = 0;
        for (int x = 1; x < in.a; ++x) {
            if (!ready_count[x]) continue;
            int width = int(permitted[x].size()) / (1 + ready_count[x] + 3*forced_children[x]);
            if (selected < 0 || width < estimate) {
                selected = x;
                estimate = width;
            }
        }
        // A wide row with only one weak observation is deferred until a
        // bounded reader fact makes its test sharper. Strongly constrained
        // rows still lead the search before the reset is fixed.
        if (selected > 0 && (glyph < 0 || estimate <= 8 || forced_children[selected])) {
            ++splits[selected];
            for (unsigned index : permitted[selected]) {
                if ((++row_trials[selected] & 32767) == 0) budget.check();
                auto next_domains = domains;
                if (!supports(frontier, next_domains, selected, bank[selected][index])) {
                    ++eliminated[selected];
                    continue;
                }
                choice[selected] = index;
                open(frontier, next_domains, depth+1);
            }
            choice[selected] = -1;
            return;
        }
        if (glyph < 0) throw std::runtime_error("no accessible row or open reset fact");
        ++reset_splits;
        each_position(domains.slots[glyph], [&](int i){
            auto branch = domains;
            branch.slots[glyph] = bit(i);
            open(frontier, branch, depth);
        });
    }

    std::vector<std::vector<int>> counts;
    std::vector<std::vector<std::vector<unsigned>>> allowed;
    uint64_t prefix_sweeps = 0;

    void make_lookup() {
        if (in.n > 11) return;
        const size_t size = size_t{1} << in.n;
        for (int x = 0; x < in.a; ++x) {
            counts.emplace_back(size);
            allowed.emplace_back(size);
            for (unsigned i : permitted[x]) {
                uint16_t reads = uint16_t(bank[x][i].reads);
                for (uint16_t subset = reads;; subset = (subset-1)&reads) {
                    allowed.back()[subset].push_back(i);
                    ++counts.back()[subset];
                    if (!subset) break;
                }
            }
        }
    }

    int destination(const Move& move, int old) const {
        if constexpr (std::is_same_v<D,Deck>) {
            return move.table[old];
        } else {
            int rotated = old ? old-1 : in.n-1;
            for (int i = 0; i < move.width; ++i)
                if (move.src[i] == rotated) return move.dst[i];
            return rotated;
        }
    }

    // Supplied prefixes add exact occurrence constraints. Intersect forward
    // and reverse positional supports before branching on any reset fact.
    bool propagate_supplied(ResetDomains& reset) {
        std::vector<std::tuple<int,int,int>> edges;
        std::vector<ResetDomains> states(in.tree.size());
        std::vector<int> active{0};
        states[0] = reset;
        for (size_t i = 0; i < active.size(); ++i) {
            int from = active[i];
            if (from && in.tree[from].crib < 0) continue;
            for (int child : in.tree[from].children) {
                const auto& node = in.tree[child];
                states[child].slots.fill(all);
                states[child].slots[node.glyph] = target(node);
                if (from) edges.emplace_back(from, child, in.tree[from].crib);
                active.push_back(child);
            }
        }
        if (edges.empty()) {
            // Read constraints on first tokens are handled by open().
            return true;
        }
        bool changed;
        do {
            ++prefix_sweeps;
            budget.check();
            changed = false;
            for (int child : in.tree[0].children) {
                for (int g = 0; g < in.n; ++g) {
                    Mask joint = states[0].slots[g] & states[child].slots[g];
                    if (!joint) return false;
                    changed |= states[0].slots[g] != joint || states[child].slots[g] != joint;
                    states[0].slots[g] = states[child].slots[g] = joint;
                }
            }
            std::vector<std::array<Mask,max_cards>> pushes(in.a), pulls(in.a);
            for (int x = 0; x < in.a; ++x) {
                auto& candidates = permitted[x];
                const auto kept = std::remove_if(candidates.begin(), candidates.end(), [&](unsigned i){
                    if ((i & 2047) == 0) budget.check();
                    const auto& row = bank[x][i];
                    for (auto [from, to, letter] : edges) {
                        if (letter != x) continue;
                        for (int g = 0; g < in.n; ++g) {
                            Mask here = states[from].slots[g], there = states[to].slots[g];
                            if (here == all || there == all) continue;
                            bool possible = false;
                            each_position(here, [&](int slot) {
                                possible |= bool(there & bit(destination(row, slot)));
                            });
                            if (!possible) return true;
                        }
                    }
                    for (int slot = 0; slot < in.n; ++slot) {
                        int next = destination(row, slot);
                        pushes[x][slot] |= bit(next);
                        pulls[x][next] |= bit(slot);
                    }
                    return false;
                });
                changed |= kept != candidates.end();
                candidates.erase(kept, candidates.end());
                if (candidates.empty()) return false;
            }
            auto narrow = [&](DomainMask& old, const auto& relation, Mask from) {
                if (from == all) return true;
                Mask image = 0;
                each_position(from, [&](int slot){ image |= relation[slot]; });
                Mask keep = old & image;
                changed |= keep != old;
                old = keep;
                return keep != 0;
            };
            for (auto [from, to, x] : edges)
                for (int g = 0; g < in.n; ++g)
                    if (!narrow(states[to].slots[g], pushes[x], states[from].slots[g])) return false;
            for (auto i = edges.rbegin(); i != edges.rend(); ++i) {
                auto [from, to, x] = *i;
                for (int g = 0; g < in.n; ++g)
                    if (!narrow(states[from].slots[g], pulls[x], states[to].slots[g])) return false;
            }
            for (int i : active) {
                Mask prev = states[i].taken;
                if (!close(states[i])) return false;
                changed |= states[i].taken != prev;
            }
        } while (changed);
        reset = states[0];
        return true;
    }

public:
    Search(const Input& input, const Budget& timer, const char* output, bool learn)
        : in(input), budget(timer), solution(output, std::ios::binary), use_learning(learn),
          all(bit(in.n)-1) {
        solution.exceptions(std::ios::badbit | std::ios::failbit);
        choice.fill(-1);
        choice[0] = 0;
        for (int site : in.sites) reads |= bit(site);
    }

    void run(const char* stats) {
        std::string status = "COMPLETE", cap = "-";
        try {
            if (!in.impossible) {
                uint64_t total = 0;
                const uint64_t n = in.n, h = n - in.a;
                const uint64_t fixed = 1 + 2*(n-1)*(n-2)*(n-3)/6 + 3*(n-1)*(n-2)*(n-3)*(n-4)/24;
                for (int x = 1; x < in.a; ++x) {
                    bool parked = in.reader[(in.sites[x]+in.n-1)%in.n] < 0;
                    total += parked*fixed + (h-parked)*((n-2)+(n-2)*(n-3)/2);
                }
                if (total * sizeof(Move) > 384ULL * 1024 * 1024) {
                    cap = "catalogue_memory";
                    throw Cap{};
                }
                for (int x = 0; x < in.a; ++x) {
                    bank.push_back(catalogue(in, x, budget));
                    permitted.emplace_back();
                    for (unsigned row = 0; row < bank.back().size(); ++row)
                        permitted.back().push_back(row);
                }
                Frontier<OpenPath<D>> frontier;
                D identity{};
                if constexpr (std::is_same_v<D,Deck>) {
                    alignas(16) uint8_t slots[16]{};
                    for (int i = 0; i < in.n; ++i) slots[i] = i;
                    identity = vld1q_u8(slots);
                } else {
                    for (int i = 0; i < in.n; ++i) identity[i] = i;
                }
                for (int root : in.tree[0].children) frontier.append({identity, root});
                ResetDomains domains;
                domains.slots.fill(all);
                if (propagate_supplied(domains)) {
                    int fixed_rows = 0;
                    for (int x = 1; x < in.a; ++x) {
                        if (permitted[x].size() != 1) continue;
                        choice[x] = permitted[x][0];
                        ++fixed_rows;
                    }
                    make_lookup();
                    open(frontier, domains, fixed_rows);
                }
            }
        } catch (const Cap&) {
            status = "CAPPED";
            if (cap == "-") {
                if ((keys+1)*(in.n+sizeof(uint32_t)*in.a) > output_bytes) cap = "output";
                else cap = budget.elapsed() >= budget.cpu ? "cpu" : "awake";
            }
        }
        solution.close();
        std::ofstream out(stats);
        out.precision(10);
        out << status << ' ' << cap << ' ' << budget.elapsed() << ' ' << keys << ' '
            << open_nodes << ' ' << known_nodes << ' ' << rejects << ' ' << reset_splits
            << ' ' << proven_deck_roots << ' ' << learning.learned << ' ' << learning.hits
            << ' ' << backjumps << ' ' << prefix_sweeps << '\n';
        for (const auto& entries : {splits, row_trials, eliminated}) {
            for (int x = 0; x < in.a; ++x) out << entries[x] << ' ';
            out << '\n';
        }
        for (const auto& candidates : permitted) out << candidates.size() << ' ';
        out << '\n';
    }
};
} // namespace

int main(int argc, char** argv) {
    try {
        if (argc != 7)
            throw std::runtime_error("input keys stats cpu awake learn|plain");
        Budget budget{std::stod(argv[4]), std::stod(argv[5])};
        Input input(argv[1]);
        bool learn = std::string(argv[6]) == "learn";
        if (!learn && std::string(argv[6]) != "plain")
            throw std::runtime_error("invalid learning mode");
        if (input.n <= 16)
            Search<Deck>(input, budget, argv[2], learn).run(argv[3]);
        else
            Search<WideDeck>(input, budget, argv[2], learn).run(argv[3]);
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
