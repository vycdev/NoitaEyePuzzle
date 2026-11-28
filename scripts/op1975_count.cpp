// Count opening patterns for the Noita puzzle under the pairwise coordinate rules.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <tuple>
#include <utility>
#include <vector>

using Mask = uint64_t;
using Count = unsigned __int128;
constexpr int MAX_NODES = 40;
constexpr int MAX_DECK = 83;
using Counts = std::array<Count, MAX_NODES + 1>;

int pop(Mask mask) { return std::popcount(mask); }
int first(Mask mask) { return std::countr_zero(mask); }
Mask bit(int i) { return Mask(1) << i; }

std::string decimal(Count value) {
    std::string result;
    do {
        result += char('0' + value % 10);
        value /= 10;
    } while (value);
    std::reverse(result.begin(), result.end());
    return result;
}

Count parse_count(const std::string& value) {
    Count result = 0;
    for (char c : value) {
        if (c < '0' || c > '9') throw std::runtime_error("Invalid counting argument");
        result = result * 10 + (c - '0');
    }
    return result;
}

double now() {
    timespec clock{};
#ifdef __APPLE__
    clock_gettime(CLOCK_UPTIME_RAW, &clock);
#else
    clock_gettime(CLOCK_MONOTONIC, &clock);
#endif
    return clock.tv_sec + clock.tv_nsec * 1e-9;
}

struct Deadline {
    double limit;
    uint64_t calls = 0;
    void check() {
        if ((++calls & 4095) == 0 && now() >= limit)
            throw std::runtime_error("AWAKE_CAP");
    }
};

struct Pair {
    int left, right;
};
struct Rule {
    Pair first, second;
    bool exclusive = false;
};

struct Graph {
    Mask live = 0;
    int size = 0;
    std::array<Mask, MAX_NODES> neighbors{};
    std::vector<Rule> rules;

    void edge(int left, int right) {
        assert(left != right);
        neighbors[left] |= bit(right);
        neighbors[right] |= bit(left);
    }

    bool merge(Pair p) {
        const auto [a, b] = p;
        if (a == b) return true;
        assert((live & bit(a)) && (live & bit(b)));
        if (neighbors[a] & bit(b)) return false;
        live ^= bit(b);
        for (Mask other = neighbors[b] & live; other; other &= other - 1) {
            int i = first(other);
            neighbors[i] ^= bit(b);
            edge(a, i);
        }
        for (auto& rule : rules)
            for (auto* pair : {&rule.first, &rule.second}) {
                if (pair->left == b) pair->left = a;
                if (pair->right == b) pair->right = a;
            }
        return true;
    }

    int status(Pair p) const {
        if (p.left == p.right) return 1;
        return (neighbors[p.left] & bit(p.right)) ? -1 : 0;
    }
};

class Counter {
    int alphabet;
    Deadline& clock;
public:
    Counter(int alphabet, Deadline& clock) : alphabet(alphabet), clock(clock) {}

    Counts operator()(const Graph& input) {
        clock.check();
        if (!input.rules.empty()) {
            Graph g = input;
            const auto r = g.rules.back();
            g.rules.pop_back();
            const int a = g.status(r.first), b = g.status(r.second);
            if (r.exclusive) {
                if (a == -1 || b == -1) return (*this)(g);
                if (a == 1 && b == 1) return {};
                if (a == 1 || b == 1) {
                    const auto p = a == 1 ? r.second : r.first;
                    g.edge(p.left, p.right);
                    return (*this)(g);
                }
                Graph different = g;
                different.edge(r.first.left, r.first.right);
                auto result = (*this)(different);
                g.edge(r.second.left, r.second.right);
                if (g.merge(r.first)) {
                    const auto same = (*this)(g);
                    for (int i = 0; i <= alphabet; ++i) result[i] += same[i];
                }
                return result;
            }
            if (a && b) return a == b ? (*this)(g) : Counts{};
            if (a == -1 || b == -1) {
                auto p = a ? r.second : r.first;
                g.edge(p.left, p.right);
                return (*this)(g);
            }
            if (a == 1 || b == 1)
                return g.merge(a ? r.second : r.first) ? (*this)(g) : Counts{};

            Graph different = g;
            different.edge(r.first.left, r.first.right);
            different.edge(r.second.left, r.second.right);
            auto result = (*this)(different);
            auto p = r.second;
            if (p.left == r.first.right) p.left = r.first.left;
            if (p.right == r.first.right) p.right = r.first.left;
            if (g.merge(r.first) && g.merge(p)) {
                const auto same = (*this)(g);
                for (int i = 0; i <= alphabet; ++i) result[i] += same[i];
            }
            return result;
        }
        return polynomial(input, input.live);
    }

    Counts polynomial(const Graph& graph, Mask live) {
        clock.check();
        std::array<int, MAX_NODES> peeled{};
        int length = 0;
        Counts result{};
        while (live) {
            int best_degree = MAX_NODES;
            Pair split{-1, -1};
            int simplicial = -1;
            for (Mask left = live; left; left &= left - 1) {
                int v = first(left);
                Mask adjacent = graph.neighbors[v] & live;
                int degree = pop(adjacent);
                if (degree < 2) {
                    best_degree = degree;
                    simplicial = v;
                    break;
                }
                if (degree >= best_degree) continue;
                Pair missing{-1, -1};
                for (Mask scan = adjacent; scan; scan &= scan - 1) {
                    int w = first(scan);
                    Mask nonneighbors = (scan & (scan - 1)) & ~graph.neighbors[w];
                    if (nonneighbors) {
                        missing = {w, first(nonneighbors)};
                        break;
                    }
                }
                best_degree = degree;
                if (missing.left == -1) {
                    simplicial = v;
                    break;
                }
                split = missing;
            }
            if (simplicial < 0) {
                Graph different = graph;
                different.live = live;
                different.edge(split.left, split.right);
                result = polynomial(different, live);
                Graph same = graph;
                same.live = live;
                if (!same.merge(split)) throw std::logic_error("Split pair already unequal");
                const auto contracted = polynomial(same, same.live);
                for (int i = 0; i <= alphabet; ++i) result[i] += contracted[i];
                break;
            }
            if (best_degree >= alphabet) return {};
            peeled[length++] = best_degree;
            live ^= bit(simplicial);
        }
        if (!live) result[0] = 1;
        int max_classes = std::min(pop(live), alphabet);
        while (length) {
            const int degree = peeled[--length];
            max_classes = std::min(max_classes + 1, alphabet);
            for (int b = max_classes; b > 0; --b)
                result[b] = result[b] * std::max(0, b - degree) + result[b - 1];
            result[0] = 0;
        }
        return result;
    }
};

struct Node {
    int parent, t, glyph;
};
struct Transition {
    Mask spaces;
    std::array<int, 2> costs;
    int children;
    std::array<int, 2> child;
};
struct Component {
    Count offsets = 0;
    Count adjacent = 0;
    Mask vertices = 0;
    int history = -1;
};
struct GlyphGroup {
    int history, pin = -1;
};
struct Board {
    Graph graph;
    std::array<int, MAX_NODES> vertex;
    bool valid = true;
};

class Sheet {
    static constexpr int HISTORY_COUNT = 1 << 12;
    std::vector<unsigned> group_stamp =
        std::vector<unsigned>(HISTORY_COUNT * MAX_DECK);
    std::vector<uint8_t> group_ids = std::vector<uint8_t>(HISTORY_COUNT * MAX_DECK);
    unsigned stamp = 0;
    Count deck_mask = 0;

    int wrap(int delta) const {
        return delta < 0 ? delta + deck : delta;
    }
    Count rotate(Count mask, int shift) const {
        return ((mask << shift) | (mask >> (deck - shift))) & deck_mask;
    }
public:
    int deck, alphabet, n, root;
    std::vector<Node> nodes;
    std::vector<std::vector<Transition>> states;

    explicit Sheet(std::istream& in) {
        int state_count;
        in >> deck >> alphabet >> n >> state_count >> root;
        if (!in || n < 1 || n > MAX_NODES || deck < 3 || deck > MAX_DECK ||
            alphabet < 1 || alphabet > MAX_NODES)
            throw std::runtime_error("Invalid sheet header");
        deck_mask = (Count(1) << deck) - 1;
        for (int i = 0; i < n; ++i) {
            Node node;
            in >> node.parent >> node.t >> node.glyph;
            nodes.push_back(node);
        }
        for (int i = 0; i < state_count; ++i) {
            int count;
            in >> count;
            auto& edges = states.emplace_back();
            for (int j = 0; j < count; ++j) {
                Transition edge{};
                in >> edge.spaces >> edge.costs[0] >> edge.costs[1] >> edge.children;
                for (int k = 0; k < edge.children; ++k) in >> edge.child[k];
                edges.push_back(edge);
            }
        }
        if (!in) throw std::runtime_error("Incomplete sheet");
    }

    Board board(Mask spaces) {
        ++stamp;
        Board out;
        auto& graph = out.graph;
        std::array<int, MAX_NODES> histories{}, groups{};
        std::array<GlyphGroup, MAX_NODES> g{};
        std::array<Component, MAX_NODES + 1> comp{};
        std::array<int, MAX_NODES> offsets{};
        std::array<int, MAX_DECK> pinned_vertices;
        pinned_vertices.fill(-1);
        std::array<int, MAX_NODES> pinned_histories{};
        std::array<Count, MAX_NODES> pinned_clocks{};
        int group_count = 0, pin_count = 0;
        comp[0].offsets = 1; // space is the fixed origin, even if unobserved
        for (int i = 0; i < n; ++i) {
            auto [parent, t, glyph] = nodes[i];
            int history = parent < 0 ? 0 : histories[parent];
            if (parent >= 0 && (spaces & bit(parent))) history |= 1 << (t - 1);
            histories[i] = history;
            const int key = history * MAX_DECK + glyph;
            if (group_stamp[key] != stamp) {
                group_stamp[key] = stamp;
                group_ids[key] = group_count;
                g[group_count++].history = history;
            }
            groups[i] = group_ids[key];
            if (spaces & bit(i)) {
                auto& group = g[groups[i]];
                if (group.pin >= 0 && group.pin != t) {
                    out.valid = false;
                    return out;
                }
                if (group.pin < 0) {
                    int k = 0;
                    while (k < pin_count && pinned_histories[k] != history) ++k;
                    if (k == pin_count) pinned_histories[pin_count++] = history;
                    pinned_clocks[k] |= Count(1) << t;
                    group.pin = t;
                }
            }
        }
        // For an unpinned component, each clock names a distinct coordinate.
        // Iterate in prefix-node order so vertex order is also first occurrence order.
        std::array<int, MAX_NODES> last_time, last_vertex{};
        last_time.fill(-1);
        for (int i = 0; i < n; ++i) {
            out.vertex[i] = -1;
            if (spaces & bit(i)) continue;
            const int j = groups[i], t = nodes[i].t;
            const auto group = g[j];
            const int c = group.pin >= 0 ? 0 : j + 1;
            const int offset = wrap((c == 0 ? group.pin : 0) - t);
            int prior = c == 0 ? pinned_vertices[offset] :
                        last_time[j] == t ? last_vertex[j] : -1;
            if (c == 0 && offset == 0) {
                out.valid = false;
                return out;
            }
            if (prior >= 0) {
                out.vertex[i] = prior;
                continue;
            }
            const int vertex = graph.size++;
            out.vertex[i] = vertex;
            offsets[vertex] = offset;
            if (c == 0) {
                pinned_vertices[offset] = vertex;
            } else {
                last_time[j] = t;
                last_vertex[j] = vertex;
                comp[c].history = group.history;
            }
            comp[c].offsets |= Count(1) << offset;
            comp[c].vertices |= bit(vertex);
        }
        graph.live = bit(graph.size) - 1;
        for (int i = 0; i <= group_count; ++i) {
            auto& c = comp[i];
            if (!c.vertices) continue;
            c.adjacent = rotate(c.offsets, 1) | rotate(c.offsets, deck - 1);
            if (c.adjacent & c.offsets) {
                out.valid = false;
                return out;
            }
            for (Mask v = c.vertices; v; v &= v - 1)
                graph.neighbors[first(v)] = c.vertices ^ bit(first(v));
        }
        for (int i = 0; i <= group_count; ++i) {
            const auto& a = comp[i];
            if (!a.vertices) continue;
            for (int j = i + 1; j <= group_count; ++j) {
                const auto& b = comp[j];
                if (!b.vertices) continue;
                Count forbidden = 0;
                if (i == 0) {
                    for (int h = 0; h < pin_count; ++h)
                        if (pinned_histories[h] == b.history) forbidden = pinned_clocks[h];
                } else if (a.history == b.history) {
                    forbidden = 1;
                }
                if (i != 0 && pop(a.vertices) == 1 && pop(b.vertices) == 1) {
                    if (forbidden && offsets[first(a.vertices)] == offsets[first(b.vertices)])
                        graph.edge(first(a.vertices), first(b.vertices));
                    continue;
                }
                std::array<int, MAX_DECK> seen;
                std::vector<int> shifts;
                const bool paired = pop(a.vertices) > 1 && pop(b.vertices) > 1;
                if (paired) seen.fill(-1);
                for (Mask u = a.vertices; u; u &= u - 1) {
                    int left = first(u);
                    for (Mask v = b.vertices; v; v &= v - 1) {
                        int right = first(v), shift = wrap(offsets[left] - offsets[right]);
                        const Count translated = rotate(b.offsets, shift);
                        if (((forbidden >> shift) & 1) ||
                            (a.adjacent & translated) ||
                            (i == 0 && (translated & 1))) {
                            graph.edge(left, right);
                        } else if (paired) {
                            int& earlier = seen[shift];
                            if (earlier < 0) {
                                earlier = left * MAX_NODES + right;
                                shifts.push_back(shift);
                            } else {
                                graph.rules.push_back({{earlier / MAX_NODES, earlier % MAX_NODES},
                                                       {left, right}});
                            }
                        }
                    }
                }
                // A shared ordinary class selects one translation for the
                // whole component pair. A second shift cannot also be true.
                for (size_t x = 0; x < shifts.size(); ++x) {
                    const int first_pair = seen[shifts[x]];
                    const Pair p{first_pair / MAX_NODES, first_pair % MAX_NODES};
                    for (size_t y = x + 1; y < shifts.size(); ++y) {
                        const int second_pair = seen[shifts[y]];
                        const Pair q{second_pair / MAX_NODES, second_pair % MAX_NODES};
                        if (p.left != q.left && p.right != q.right)
                            graph.rules.push_back({p, q, true});
                    }
                }
            }
        }
        return out;
    }
};

bool fix(Graph& graph, const std::vector<int>& prefix) {
    std::array<int, MAX_NODES> known{};
    int classes = 0;
    for (int i = 0; i < int(prefix.size()); ++i) {
        int color = prefix[i];
        if (color == classes) {
            for (int j = 0; j < classes; ++j) graph.edge(i, known[j]);
            known[classes++] = i;
        } else if (color < 0 || color > classes || !graph.merge({known[color], i})) {
            return false;
        }
    }
    return true;
}

bool valid_graph(const Graph& graph, const std::vector<int>& values) {
    for (int i = 0; i < int(values.size()); ++i) {
        for (Mask left = graph.neighbors[i] & (bit(i) - 1); left; left &= left - 1)
            if (values[i] == values[first(left)]) return false;
    }
    for (const auto& r : graph.rules) {
        if (r.first.left >= int(values.size()) || r.first.right >= int(values.size()) ||
            r.second.left >= int(values.size()) || r.second.right >= int(values.size())) continue;
        const bool a = values[r.first.left] == values[r.first.right];
        const bool b = values[r.second.left] == values[r.second.right];
        if (r.exclusive ? a && b : a != b) return false;
    }
    return true;
}

std::vector<int> canonical_values(const Board& board, const std::vector<int>& values) {
    std::map<int, int> canon;
    std::vector<int> result(board.graph.size, -1);
    for (int i = 0; i < int(values.size()); ++i) {
        int vertex = board.vertex[i];
        if (vertex < 0) continue;
        auto [it, inserted] = canon.emplace(values[i], int(canon.size()));
        if (result[vertex] != -1 && result[vertex] != it->second) return {};
        result[vertex] = it->second;
    }
    return result;
}

Count inner_rank(const Graph& graph, const std::vector<int>& values, int target, Counter& count) {
    Count earlier = 0;
    std::vector<int> prefix;
    for (int value : values) {
        prefix.push_back(-1);
        for (int cand = 0; cand < value; ++cand) {
            prefix.back() = cand;
            Graph restricted = graph;
            if (fix(restricted, prefix)) earlier += count(restricted)[target];
        }
        prefix.back() = value;
    }
    return earlier;
}

struct Key {
    int cost, letters;
    bool operator<(const Key& other) const {
        return std::tie(cost, letters) < std::tie(other.cost, other.letters);
    }
};
using Hist = std::map<Key, Counts>;
using Index = std::map<Key, std::vector<Mask>>;

class Census {
    Sheet& sheet;
    Deadline& clock;
    Counter count;
    std::string index_path;
    std::vector<int> truth;
    Mask truth_mask = 0;
    struct Next {
        int state;
        const Next* tail;
    };
public:
    std::array<Hist, 2> hist;
    std::array<Hist, 2> earlier;
    std::array<Index, 2> index;
    uint64_t schedules = 0, nonzero = 0;
    bool found_truth = false, truth_valid = false;
    std::array<int, 2> truth_costs{};
    int truth_b = 0, truth_l = 0;
    std::array<Count, 2> within{};

    Census(Sheet& sheet, Deadline& clock, std::string index_path, std::vector<int> truth)
        : sheet(sheet), clock(clock), count(sheet.alphabet, clock),
          index_path(std::move(index_path)), truth(std::move(truth)) {
        for (int i = 0; i < int(this->truth.size()); ++i)
            if (this->truth[i] < 0) truth_mask |= bit(i);
    }

    void add(Mask spaces, const std::array<int, 2>& costs) {
        clock.check();
        auto board = sheet.board(spaces);
        auto counts = board.valid ? count(board.graph) : Counts{};
        const int letters = sheet.n - pop(spaces);
        if (!truth.empty() && spaces == truth_mask) {
            found_truth = true;
            truth_costs = costs;
            truth_l = letters;
            const auto vals = board.valid ? canonical_values(board, truth) : std::vector<int>{};
            truth_valid = board.valid && int(vals.size()) == board.graph.size &&
                          valid_graph(board.graph, vals);
            if (truth_valid) {
                truth_b = vals.empty() ? 0 : *std::max_element(vals.begin(), vals.end()) + 1;
                truth_valid = truth_b <= sheet.alphabet && counts[truth_b] != 0;
                if (truth_valid) {
                    Count rank = inner_rank(board.graph, vals, truth_b, count);
                    for (int a = 0; a < 2; ++a)
                        within[a] = earlier[a][{costs[a], letters}][truth_b] + rank;
                }
            }
        }
        ++schedules;
        if (std::none_of(counts.begin(), counts.end(), [](Count v) { return v != 0; })) return;
        ++nonzero;
        for (int a = 0; a < 2; ++a) {
            Key key{costs[a], letters};
            auto& bin = hist[a][key];
            for (int b = 0; b <= sheet.alphabet; ++b) bin[b] += counts[b];
            if (!truth.empty() && !found_truth) {
                auto& before = earlier[a][key];
                for (int b = 0; b <= sheet.alphabet; ++b) before[b] += counts[b];
            }
            if (!index_path.empty()) index[a][key].push_back(spaces);
        }
    }

    void visit(const Next* next, Mask spaces, const std::array<int, 2>& costs) {
        if (!next) {
            add(spaces, costs);
            return;
        }
        for (const auto& edge : sheet.states[next->state]) {
            std::array<int, 2> total{costs[0] + edge.costs[0], costs[1] + edge.costs[1]};
            const auto* tail = next->tail;
            Next second{edge.child[1], tail};
            Next first_child{edge.child[0], edge.children == 2 ? &second : tail};
            visit(edge.children ? &first_child : tail, spaces | edge.spaces, total);
        }
    }

    void run() {
        Next root{sheet.root, nullptr};
        try {
            visit(&root, 0, {0, 0});
            std::cout << "EXACT\n";
        } catch (const std::runtime_error& error) {
            if (std::string(error.what()) != "AWAKE_CAP") throw;
            std::cout << "CAPPED\n";
            index_path.clear();
        }
        std::cout << "S " << schedules << ' ' << nonzero << '\n';
        std::cout << "T " << found_truth << ' ' << truth_valid << ' ' << truth_l << ' '
                  << truth_b << ' ' << truth_costs[0] << ' ' << truth_costs[1] << ' '
                  << decimal(within[0]) << ' ' << decimal(within[1]) << '\n';
        for (int a = 0; a < 2; ++a) {
            for (const auto& [key, counts] : hist[a])
                for (int b = 0; b <= sheet.alphabet; ++b)
                    if (counts[b]) std::cout << "H " << a << ' ' << key.cost << ' '
                        << key.letters << ' ' << b << ' ' << decimal(counts[b]) << '\n';
            if (index_path.empty()) continue;
            std::ofstream file(index_path + "." + std::to_string(a), std::ios::binary);
            uint64_t start = 0;
            for (const auto& [key, masks] : index[a]) {
                std::cout << "I " << a << ' ' << key.cost << ' ' << key.letters
                          << ' ' << start << ' ' << masks.size() << '\n';
                file.write(reinterpret_cast<const char*>(masks.data()), masks.size() * sizeof(Mask));
                start += masks.size();
            }
            if (!file) throw std::runtime_error("Could not write schedule index");
        }
    }
};

class Stream {
    Sheet& sheet;
    Counter count;
    Deadline& clock;
    int target;
    Count skip;
    uint64_t limit;
    int line_count = 0;

    void values(const Board& board, std::vector<int>& pattern, int classes) {
        clock.check();
        if (!limit) return;
        const auto& graph = board.graph;
        if (int(pattern.size()) == graph.size) {
            if (classes != target) return;
            if (skip) { --skip; return; }
            --limit;
            ++line_count;
            for (int i = 0; i < sheet.n; ++i) {
                const int v = board.vertex[i];
                std::cout << (v < 0 ? -1 : pattern[v]) << (i + 1 == sheet.n ? '\n' : ' ');
            }
            if (line_count % 64 == 0) std::cout.flush();
            return;
        }
        pattern.push_back(-1);
        for (int label = 0; limit && label <= classes && label < target; ++label) {
            const int new_classes = std::max(classes, label + 1);
            if (new_classes + graph.size - int(pattern.size()) < target) continue;
            pattern.back() = label;
            if (!valid_graph(graph, pattern)) continue;
            if (skip) {
                Graph partial = graph;
                const Count children = fix(partial, pattern) ? count(partial)[target] : 0;
                if (children <= skip) { skip -= children; continue; }
            }
            values(board, pattern, new_classes);
        }
        pattern.pop_back();
    }

public:
    Stream(Sheet& sheet, Deadline& clock, int target, Count skip, uint64_t limit)
        : sheet(sheet), count(sheet.alphabet, clock), clock(clock),
          target(target), skip(skip), limit(limit) {}
    void run(std::istream& masks, uint64_t schedules) {
        for (uint64_t i = 0; limit && i < schedules; ++i) {
            clock.check();
            Mask spaces;
            if (!masks.read(reinterpret_cast<char*>(&spaces), sizeof(spaces)))
                throw std::runtime_error("Truncated schedule index");
            auto board = sheet.board(spaces);
            if (!board.valid) throw std::logic_error("Invalid schedule in index");
            Count size = count(board.graph)[target];
            if (skip >= size) { skip -= size; continue; }
            std::vector<int> pattern;
            values(board, pattern, 0);
        }
        if (limit) throw std::logic_error("Schedule index and pattern count disagree");
    }
};

int main(int argc, char** argv) {
    try {
        if (argc < 3) throw std::runtime_error("Expected an input path");
        const std::string mode = argv[1];
        std::ifstream input(argv[2]);
        Sheet sheet(input);
        if (mode == "census" || mode == "check") {
            if (argc != 6) throw std::runtime_error("Expected deadline, truth flag and index");
            Deadline clock{std::stod(argv[3])};
            std::vector<int> truth;
            if (std::string(argv[4]) == "truth") {
                truth.resize(sheet.n);
                for (auto& v : truth) input >> v;
                if (!input) throw std::runtime_error("Missing practice pattern");
            }
            if (mode == "check") {
                Mask spaces = 0;
                for (int i = 0; i < sheet.n; ++i)
                    if (truth.at(i) < 0) spaces |= bit(i);
                auto board = sheet.board(spaces);
                auto vals = board.valid ? canonical_values(board, truth) : std::vector<int>{};
                std::cout << (board.valid && int(vals.size()) == board.graph.size &&
                              valid_graph(board.graph, vals)) << '\n';
            } else {
                Census census(sheet, clock, std::string(argv[5]) == "-" ? "" : argv[5], truth);
                census.run();
            }
        } else if (mode == "stream") {
            if (argc != 10) throw std::runtime_error("Expected stream range");
            Deadline clock{std::stod(argv[3])};
            std::ifstream masks(argv[4], std::ios::binary);
            masks.seekg(std::stoull(argv[5]) * sizeof(Mask));
            Stream stream(sheet, clock, std::stoi(argv[7]), parse_count(argv[8]), std::stoull(argv[9]));
            stream.run(masks, std::stoull(argv[6]));
        } else throw std::runtime_error("Unknown mode");
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
