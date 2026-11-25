// Complete ciphertext-only search for synthetic L1249 practice decks.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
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
};
struct Input {
    int n{}, a{}, m{};
    std::vector<int> sites;
    std::array<int,max_cards> reader{};
    std::vector<Node> tree{Node{}};
    bool adjacent_repeat = false;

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
                adjacent_repeat |= glyph == last;
                last = glyph;
                int child = -1;
                for (int id : tree[parent].children)
                    if (tree[id].glyph == glyph) child = id;
                if (child == -1) {
                    child = int(tree.size());
                    tree[parent].children.push_back(child);
                    tree.push_back(Node{glyph, {}});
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

template<class D> struct Pending {
    D deck;
    int node;
    int letter;
    Mask required;
};

template<class D> struct Frontier {
    std::array<Pending<D>,max_messages> data;
    int size = 0;

    Frontier() = default;
    Frontier(const Frontier& other) : size(other.size) {
        std::copy_n(other.data.begin(), size, data.begin());
    }
    void append(int node, const D& deck) { data[size++] = {deck, node, -1, 0}; }
    Pending<D> remove(int i) {
        auto saved = data[i];
        data[i] = data[--size];
        return saved;
    }
};

template<class D> class Search {
    const Input& in;
    const Budget& budget;
    std::ofstream solution;
    const bool joint;
    std::vector<std::vector<Move>> bank;
    std::vector<uint8_t> names;
    std::array<int,max_cards> choice{};
    std::vector<uint64_t> depths;
    uint64_t reset_count = 0, resets_finished = 0, nodes = 0, keys = 0, rejects = 0, tested_rows = 0;

    static constexpr uint64_t output_bytes = 256ULL * 1024 * 1024;

    void save(int x) {
        if (x < in.a) {
            if (choice[x] >= 0) {
                save(x + 1);
            } else {
                for (int i = 0; i < int(bank[x].size()); ++i) {
                    choice[x] = i;
                    save(x + 1);
                }
                choice[x] = -1;
            }
            return;
        }
        if ((keys & 255) == 0) budget.check();
        const uint64_t bytes = in.n + in.a * sizeof(uint32_t);
        if ((keys + 1) * bytes > output_bytes) throw Cap{};
        solution.write(reinterpret_cast<const char*>(names.data()), in.n);
        for (int letter = 0; letter < in.a; ++letter) {
            uint32_t index = choice[letter];
            solution.write(reinterpret_cast<const char*>(&index), sizeof(index));
        }
        ++keys;
    }

    void visit(Frontier<D> frontier, int depth) {
        ++depths[depth];
        if ((++nodes & 2047) == 0) budget.check();
        if (depth == in.a - 1) {
            while (frontier.size) {
                auto ready = frontier.remove(frontier.size - 1);
                const auto& node = in.tree[ready.node];
                int x = in.reader[ready.deck[node.glyph]];
                if (x < 0) {
                    ++rejects;
                    return;
                }
                if (node.children.empty()) continue;
                D deck = advance(ready.deck, bank[x][choice[x]], in.n);
                for (int child : node.children) frontier.append(child, deck);
            }
            save(0);
            return;
        }
        // Resolve all currently evaluable paths. An open row is shared by every
        // ready occurrence, including different messages branching at one prefix.
        std::array<Mask,std::is_same_v<D,Deck> ? 16 : max_cards> requires_by_letter{};
        int selected = -1, selected_rank = -1;
        for (int i = 0; i < frontier.size;) {
            auto& ready = frontier.data[i];
            const auto& node = in.tree[ready.node];
            if (ready.letter < 0) {
                int x = in.reader[ready.deck[node.glyph]];
                if (x < 0) {
                    ++rejects;
                    return;
                }
                ready.letter = x;
                if (choice[x] < 0)
                    for (int child : node.children)
                        ready.required |= bit(ready.deck[in.tree[child].glyph]);
            }
            int x = ready.letter;
            if (node.children.empty() || choice[x] >= 0) {
                auto done = frontier.remove(i);
                if (!node.children.empty()) {
                    D deck = advance(done.deck, bank[x][choice[x]], in.n);
                    for (int child : node.children) frontier.append(child, deck);
                }
                continue;
            }
            if (!joint) {
                selected = x;
                requires_by_letter[x] = ready.required;
                break;
            }
            requires_by_letter[x] |= ready.required;
            ++i;
        }
        if (!frontier.size) {
            save(0);
            return;
        }
        if (joint) {
            for (int i = 0; i < frontier.size; ++i) {
                int x = frontier.data[i].letter;
                Mask req = requires_by_letter[x];
                int observations = __builtin_popcountll(uint64_t(req))
                    + __builtin_popcountll(uint64_t(req >> 64));
                int rank = int(bank[x].size()) / (1 + observations);
                if (selected < 0 || rank < selected_rank) {
                    selected = x;
                    selected_rank = rank;
                }
            }
        }
        const Mask req = requires_by_letter[selected];
        const auto& rows = bank[selected];
        for (int i = 0; i < int(rows.size()); ++i) {
            if ((++tested_rows & 65535) == 0) budget.check();
            if ((rows[i].reads & req) != req) continue;
            choice[selected] = i;
            visit(frontier, depth + 1);
        }
        choice[selected] = -1;
    }

public:
    Search(const Input& input, const Budget& timer, const char* output, bool use_joint)
        : in(input), budget(timer), solution(output, std::ios::binary), joint(use_joint),
          names(in.n), depths(in.a + 1) {
        solution.exceptions(std::ios::badbit | std::ios::failbit);
        choice.fill(-1);
        choice[0] = 0;
    }

    void run(const char* stats, const std::string& probe = "", const char* truth_path = nullptr) {
        std::string status = "COMPLETE";
        std::string cap = "-";
        try {
            if (!in.adjacent_repeat) {
                uint64_t row_bytes = 0;
                const int n = in.n, h = n - in.a;
                const uint64_t fixed = 1 + 2ULL * (n-1)*(n-2)*(n-3)/6
                    + 3ULL * (n-1)*(n-2)*(n-3)*(n-4)/24;
                for (int x = 0; x < in.a; ++x) {
                    const bool in_hole = in.reader[(in.sites[x] + n - 1) % n] == -1;
                    uint64_t count = x ? fixed * in_hole + (h - in_hole) *
                        ((n-2) + (n-2)*(n-3)/2) : 1;
                    row_bytes += count * sizeof(Move);
                }
                if (row_bytes > 384ULL * 1024 * 1024) {
                    cap = "catalogue_memory";
                    throw Cap{};
                }
                for (int x = 0; x < in.a; ++x) {
                    bank.push_back(catalogue(in, x, budget));
                    if (bank.back().empty()) throw std::runtime_error("empty legal-row bank");
                }
                int depth = 0;
                if (!probe.empty()) {
                    std::ifstream truth(truth_path);
                    if (probe == "names") {
                        for (auto& g : names) {
                            int value;
                            truth >> value;
                            if (!truth || value < 0 || value >= n)
                                throw std::runtime_error("bad diagnostic reset");
                            g = uint8_t(value);
                        }
                    } else if (probe == "rows") {
                        for (int x = 0; x < in.a; ++x) {
                            truth >> choice[x];
                            if (!truth || choice[x] < 0 || choice[x] >= int(bank[x].size()))
                                throw std::runtime_error("bad diagnostic row");
                        }
                        depth = in.a - 1;
                    } else {
                        throw std::runtime_error("unknown diagnostic mode");
                    }
                }
                if (probe != "names")
                    for (int i = 0; i < n; ++i) names[i] = i;
                do {
                    if ((reset_count & 2047) == 0) budget.check();
                    D deck = reset<D>(names);
                    bool admissible = true;
                    for (int node : in.tree[0].children)
                        admissible &= in.reader[deck[in.tree[node].glyph]] >= 0;
                    if (!admissible) continue;
                    ++reset_count;
                    Frontier<D> frontier;
                    for (int node : in.tree[0].children) frontier.append(node, deck);
                    visit(frontier, depth);
                    ++resets_finished;
                } while (probe != "names" && std::next_permutation(names.begin(), names.end()));
            }
        } catch (const Cap&) {
            status = "CAPPED";
            if (cap == "-") {
                cap = (keys + 1) * (in.n + in.a * sizeof(uint32_t)) > output_bytes
                    ? "output" : "time";
            }
        }
        solution.close();
        std::ofstream out(stats);
        out.precision(10);
        out << status << ' ' << cap << ' ' << budget.elapsed() << ' ' << reset_count << ' '
            << nodes << ' ' << rejects << ' ' << tested_rows << ' ' << keys << ' '
            << in.tree.size() - 1 << ' ' << resets_finished << '\n';
        for (uint64_t count : depths) out << count << ' ';
        out << '\n';
        for (const auto& rows : bank) out << rows.size() << ' ';
        out << '\n';
    }
};
} // namespace

int main(int argc, char** argv) {
    try {
        if (argc != 7 && argc != 9)
            throw std::runtime_error("input keys stats cpu awake joint|serial [names|rows truth]");
        Budget budget{std::stod(argv[4]), std::stod(argv[5])};
        Input input(argv[1]);
        bool joint = std::string(argv[6]) == "joint";
        if (!joint && std::string(argv[6]) != "serial")
            throw std::runtime_error("unknown search order");
        std::string probe = argc == 9 ? argv[7] : "";
        const char* truth = argc == 9 ? argv[8] : nullptr;
        if (input.n <= 16)
            Search<Deck>(input, budget, argv[2], joint).run(argv[3], probe, truth);
        else
            Search<WideDeck>(input, budget, argv[2], joint).run(argv[3], probe, truth);
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
