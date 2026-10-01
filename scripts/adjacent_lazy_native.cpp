// Fixed-prior literal port of adjacent_lazy_decoder.LazySearch (C++17).
// Inference accepts only the public ASCII instance. No plant truth or JSON.
#include <algorithm>
#include <array>
#include <cstdint>
#include <deque>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>

struct Mask {
    std::uint64_t lo = 0, hi = 0;
    static Mask bit(int p) {
        return p < 64 ? Mask{std::uint64_t(1) << p, 0}
                      : Mask{0, std::uint64_t(1) << (p - 64)};
    }
    bool has(int p) const { return bool((*this & bit(p))); }
    explicit operator bool() const { return lo || hi; }
    int count() const {
        int out = 0;
        for (auto word : {lo, hi}) while (word) { word &= word - 1; ++out; }
        return out;
    }
    friend Mask operator&(Mask a, Mask b) { return {a.lo & b.lo, a.hi & b.hi}; }
    friend Mask operator|(Mask a, Mask b) { return {a.lo | b.lo, a.hi | b.hi}; }
    friend Mask operator~(Mask a) { return {~a.lo, ~a.hi}; }
    friend bool operator==(Mask a, Mask b) { return a.lo == b.lo && a.hi == b.hi; }
    friend bool operator!=(Mask a, Mask b) { return !(a == b); }
    Mask& operator|=(Mask other) { return *this = *this | other; }
    Mask& operator&=(Mask other) { return *this = *this & other; }
};

struct Node {
    int parent = -1, card = -1;
    // Insertion order is the Python dictionary order, not card-label order.
    std::vector<std::pair<int, int>> children;
};
struct Spec { int message_a, start_a, message_b, start_b, length; };
struct Input {
    int n = 0;
    bool normalize = false;
    std::uint64_t node_limit = 0;
    long long solution_limit = 1;
    std::vector<int> allowed;
    std::vector<std::string> names;
    std::vector<std::vector<int>> cipher;
    std::vector<Spec> specs;
};

void require(bool condition, const std::string& message) {
    if (!condition) throw std::runtime_error(message);
}
void tag(const std::string& expected) {
    std::string found;
    require(bool(std::cin >> found) && found == expected, "Expected " + expected);
}
Input read_input() {
    Input in;
    tag("N"); std::cin >> in.n;
    require(in.n >= 2 && in.n <= 83, "N must be in 2..83");
    tag("Q"); int count; std::cin >> count;
    require(count >= 0 && count <= in.n, "Invalid Q count");
    for (int i = 0, p; i < count; ++i) {
        std::cin >> p; require(p >= 0 && p < in.n, "Q rank outside N");
        in.allowed.push_back(p);
    }
    std::sort(in.allowed.begin(), in.allowed.end());
    require(std::adjacent_find(in.allowed.begin(), in.allowed.end()) == in.allowed.end(), "Duplicate Q rank");
    tag("H"); int head; std::cin >> head;
    require(head == 0 || head == 1, "Invalid head policy"); in.normalize = head;
    tag("L"); std::cin >> in.node_limit >> in.solution_limit;
    require(in.solution_limit == -1 || in.solution_limit > 0, "Invalid solution limit");
    tag("M"); std::cin >> count;
    // Ready Hall enumeration is exponential in the number of streams.
    require(count >= 1 && count <= 16, "Stream count must be in 1..16");
    std::set<std::string> names;
    for (int i = 0; i < count; ++i) {
        std::string name; int length;
        std::cin >> name >> length;
        require(length >= 0 && length <= 100000, "Invalid stream length");
        require(names.insert(name).second, "Duplicate stream name");
        in.names.push_back(name); in.cipher.emplace_back();
        for (int j = 0, c; j < length; ++j) {
            std::cin >> c; require(c >= 0 && c < in.n, "Cipher label outside N");
            in.cipher.back().push_back(c);
        }
    }
    tag("W"); std::cin >> count;
    require(count >= 0 && count <= 100000, "Invalid window count");
    for (int i = 0; i < count; ++i) {
        Spec s{};
        std::cin >> s.message_a >> s.start_a >> s.message_b >> s.start_b >> s.length;
        require(s.message_a >= 0 && s.message_a < int(in.cipher.size()) &&
                s.message_b >= 0 && s.message_b < int(in.cipher.size()) &&
                s.start_a >= 0 && s.start_b >= 0 && s.length >= 0 &&
                s.length <= int(in.cipher[s.message_a].size()) - s.start_a &&
                s.length <= int(in.cipher[s.message_b].size()) - s.start_b,
                "Window outside stream");
        in.specs.push_back(s);
    }
    tag("END"); require(!std::cin.fail(), "Incomplete input");
    std::string extra; require(!(std::cin >> extra), "Unexpected trailing input");
    return in;
}

struct State {
    std::vector<int> assigned, inverse;
    std::map<int, std::vector<int>> frontier;
    // Domains are heap-backed; depth83 does not allocate large stack arrays.
    std::vector<Mask> domains;
    Mask used;
};
struct Solution { std::vector<int> order, unobserved; Mask used; };

class Search {
public:
    Input in;
    std::vector<Node> nodes;
    std::vector<std::vector<int>> paths;
    std::vector<int> classes, degree;
    std::vector<std::vector<int>> class_nodes, incident;
    std::vector<std::tuple<int, int, bool>> relations;
    std::vector<Mask> image_bits;
    State initial;
    int anchor = -1;
    std::map<std::string, std::uint64_t> stats;
    std::vector<Solution> solutions;
    std::string stop = "none";
    bool exhausted = false;

    explicit Search(Input input) : in(std::move(input)) {
        for (const auto& name : {"search_nodes", "assigned_card_branches", "singleton_card_assignments",
             "processed_trie_edges", "domain_reductions", "pruned_states", "maximum_assigned_cards",
             "maximum_frontier", "hall_reductions", "hall_rejections", "ready_class_reductions",
             "return_domain_reductions", "terminal_permutations_checked"}) stats[name] = 0;
        nodes.emplace_back();
        for (const auto& seq : in.cipher) {
            paths.emplace_back(); int at = 0;
            for (int c : seq) {
                int child = -1;
                for (auto edge : nodes[at].children) if (edge.first == c) { child = edge.second; break; }
                if (child < 0) {
                    child = int(nodes.size()); nodes[at].children.emplace_back(c, child);
                    Node node; node.parent = at; node.card = c; nodes.push_back(std::move(node));
                }
                at = child; paths.back().push_back(at);
            }
        }
        std::vector<int> parent(nodes.size());
        for (int i = 0; i < int(parent.size()); ++i) parent[i] = i;
        auto find = [&parent](int x) {
            while (x != parent[x]) { parent[x] = parent[parent[x]]; x = parent[x]; }
            return x;
        };
        for (auto s : in.specs) for (int k = 0; k < s.length; ++k) {
            int a = find(paths[s.message_a][s.start_a+k]);
            int b = find(paths[s.message_b][s.start_b+k]); parent[a] = b;
        }
        std::set<int> roots;
        for (int i = 1; i < int(nodes.size()); ++i) roots.insert(find(i));
        std::map<int, int> indices;
        for (int root : roots) indices[root] = int(indices.size());
        classes.push_back(-1);
        for (int i = 1; i < int(nodes.size()); ++i) classes.push_back(indices.at(find(i)));
        Mask prior;
        for (int p : in.allowed) prior |= Mask::bit(p);
        initial.domains.assign(roots.size(), prior); class_nodes.resize(roots.size());
        for (int i = 1; i < int(nodes.size()); ++i) {
            int cls = classes[i]; class_nodes[cls].push_back(i);
            if (nodes[i].parent) initial.domains[cls] &= ~Mask::bit(1);
        }
        std::set<std::tuple<int, int, bool>> rels;
        for (int m = 0; m < int(in.cipher.size()); ++m) {
            const auto& seq = in.cipher[m];
            for (int i = 2; i < int(seq.size()); ++i)
                rels.emplace(classes[paths[m][i-1]], classes[paths[m][i]], seq[i] == seq[i-2]);
        }
        relations.assign(rels.begin(), rels.end()); incident.resize(roots.size());
        for (int i = 0; i < int(relations.size()); ++i) {
            int a = std::get<0>(relations[i]), b = std::get<1>(relations[i]);
            incident[a].push_back(i); if (a != b) incident[b].push_back(i);
        }
        for (int p = 0; p < in.n; ++p)
            image_bits.push_back(p == 1 ? Mask{} : Mask::bit(p == 0 ? 0 : in.n+1-p));
        degree.assign(in.n, 0);
        for (int i = 1; i < int(nodes.size()); ++i)
            degree[nodes[i].card] += int(incident[classes[i]].size()+class_nodes[classes[i]].size());
        initial.assigned.assign(in.n, -1); initial.inverse.assign(in.n, -1);
        std::vector<int> tokens;
        for (int i = 0; i < in.n; ++i) tokens.push_back(i);
        if (in.normalize) {
            require(nodes[0].children.size() == 1, "Common-first policy requires one root edge");
            int first = nodes[0].children[0].second, cls = classes[first];
            require(class_nodes[cls] == std::vector<int>{first} && incident[cls].empty(),
                    "Normalized first rank must be independent");
            anchor = nodes[first].card;
            initial.assigned[anchor] = 0; initial.inverse[0] = anchor;
            tokens = rotate_swap(tokens, 0);
            for (auto edge : nodes[first].children) initial.frontier[edge.second] = tokens;
        } else for (auto edge : nodes[0].children) initial.frontier[edge.second] = tokens;
    }

    std::vector<int> mask_values(Mask mask) const {
        std::vector<int> out;
        for (int p = 0; p < in.n; ++p) if (mask.has(p)) out.push_back(p);
        return out;
    }
    Mask image(Mask mask) const {
        Mask out; for (int p = 0; p < in.n; ++p) if (mask.has(p)) out |= image_bits[p];
        return out;
    }
    static std::vector<int> rotate_swap(const std::vector<int>& tokens, int p) {
        std::vector<int> moved; moved.reserve(tokens.size());
        moved.insert(moved.end(), tokens.begin()+p, tokens.end());
        moved.insert(moved.end(), tokens.begin(), tokens.begin()+p);
        std::swap(moved[0], moved[1]); return moved;
    }
    bool propagate(std::vector<Mask>& domains, int changed = -1) {
        for (Mask d : domains) if (!d) return false;
        std::deque<int> queue;
        std::vector<unsigned char> pending(relations.size(), 0);
        auto enqueue = [&](int at) { if (!pending[at]) { queue.push_back(at); pending[at] = 1; } };
        if (changed < 0) for (int i = 0; i < int(relations.size()); ++i) enqueue(i);
        else for (int at : incident[changed]) enqueue(at);
        while (!queue.empty()) {
            int at = queue.front(); queue.pop_front(); pending[at] = 0;
            auto [a, b, repeat] = relations[at]; Mask da = domains[a], db = domains[b], na = da, nb = db;
            if (a == b) {
                Mask fixed;
                for (int p = 0; p < in.n; ++p)
                    if (da.has(p) && p != 1 && (p == 0 ? 0 : in.n+1-p) == p) fixed |= Mask::bit(p);
                na = repeat ? da & fixed : da & ~fixed; nb = na;
            } else if (repeat) { na = da & image(db); nb = db & image(da); }
            else { if (db.count() == 1) na &= ~image(db); if (da.count() == 1) nb &= ~image(da); }
            if (!na || !nb) return false;
            // dict(((a,na),(b,nb))) updates a before b; same-class key once.
            for (auto update : std::vector<std::pair<int, Mask>>{{a, na}, {b, nb}}) {
                if (update.first == b && a == b && update.second == domains[a]) continue;
                if (domains[update.first] != update.second) {
                    domains[update.first] = update.second; ++stats["domain_reductions"];
                    for (int other : incident[update.first]) enqueue(other);
                }
            }
        }
        return true;
    }
    bool set_rank(State& s, int cls, int rank) {
        Mask bit = Mask::bit(rank);
        if (!(s.domains[cls] & bit)) return false;
        s.used |= bit;
        if (s.domains[cls] != bit) { s.domains[cls] = bit; if (!propagate(s.domains, cls)) return false; }
        return true;
    }
    bool settle(State& s) {
        while (true) {
            auto ready = std::find_if(s.frontier.begin(), s.frontier.end(), [&](const auto& item) {
                return s.assigned[nodes[item.first].card] >= 0;
            });
            if (ready == s.frontier.end()) return true;
            int at = ready->first, token = s.assigned[nodes[at].card];
            auto tokens = std::move(ready->second); s.frontier.erase(ready);
            int rank = int(std::find(tokens.begin(), tokens.end(), token)-tokens.begin());
            if (!set_rank(s, classes[at], rank)) return false;
            auto next = rotate_swap(tokens, rank);
            for (auto edge : nodes[at].children) {
                require(!s.frontier.count(edge.second), "Duplicate frontier child");
                s.frontier[edge.second] = next;
            }
            ++stats["processed_trie_edges"];
        }
    }
    std::vector<int> candidates(const std::vector<int>& occurrences, const State& s) const {
        Mask candidate; bool first = true;
        for (int at : occurrences) {
            Mask allowed;
            const auto& tokens = s.frontier.at(at);
            for (int p = 0; p < in.n; ++p)
                if (s.domains[classes[at]].has(p) && s.inverse[tokens[p]] < 0) allowed |= Mask::bit(tokens[p]);
            candidate = first ? allowed : candidate & allowed; first = false;
            if (!candidate) return {};
        }
        std::vector<int> out;
        for (int token : mask_values(candidate)) {
            std::map<int, int> ranks; bool valid = true;
            for (int at : occurrences) {
                const auto& tokens = s.frontier.at(at);
                int rank = int(std::find(tokens.begin(), tokens.end(), token)-tokens.begin()), cls = classes[at];
                if (ranks.count(cls) && ranks.at(cls) != rank) { valid = false; break; }
                ranks[cls] = rank;
            }
            if (valid) out.push_back(token);
        }
        return out;
    }
    bool ready_filter(const std::vector<int>& group_order,
                      const std::map<int, std::vector<int>>& groups,
                      std::map<int, std::vector<int>>& possible, const State& s) {
        std::vector<int> cards;
        for (const auto& group : groups) cards.push_back(group.first);
        while (true) {
            bool changed = false;
            std::vector<int> class_order;
            std::map<int, std::vector<std::pair<int, int>>> by_class;
            for (int card : group_order) for (int at : groups.at(card)) {
                int cls = classes[at]; if (!by_class.count(cls)) class_order.push_back(cls);
                by_class[cls].emplace_back(card, at);
            }
            for (int cls : class_order) {
                const auto& entries = by_class.at(cls); if (entries.size() < 2) continue;
                Mask supported; bool first = true;
                for (auto [card, at] : entries) {
                    Mask ranks; const auto& tokens = s.frontier.at(at);
                    for (int token : possible.at(card))
                        ranks |= Mask::bit(int(std::find(tokens.begin(), tokens.end(), token)-tokens.begin()));
                    supported = first ? ranks : supported & ranks; first = false;
                }
                if (!supported) return false;
                for (auto [card, at] : entries) {
                    const auto& tokens = s.frontier.at(at); std::vector<int> kept;
                    for (int token : possible.at(card))
                        if (supported.has(int(std::find(tokens.begin(), tokens.end(), token)-tokens.begin()))) kept.push_back(token);
                    if (kept.empty()) return false;
                    if (kept != possible.at(card)) {
                        stats["ready_class_reductions"] += possible.at(card).size()-kept.size();
                        possible[card] = std::move(kept); changed = true;
                    }
                }
            }
            bool narrow = false;
            for (int card : cards) narrow |= possible.at(card).size() < cards.size();
            if (cards.size() > 1 && narrow) {
                std::vector<Mask> masks;
                for (int card : cards) { Mask mask; for (int t : possible.at(card)) mask |= Mask::bit(t); masks.push_back(mask); }
                std::vector<Mask> unions(std::size_t(1) << cards.size());
                for (std::size_t subset = 1; subset < unions.size(); ++subset) {
                    std::size_t low = subset & (~subset+1); int bit = 0, count = 0;
                    while ((std::size_t(1) << bit) != low) ++bit;
                    for (std::size_t x = subset; x; x &= x-1) ++count;
                    unions[subset] = unions[subset ^ low] | masks[bit];
                    int size = unions[subset].count();
                    if (size < count) { ++stats["hall_rejections"]; return false; }
                    if (size == count && subset != unions.size()-1) {
                        for (int i = 0; i < int(cards.size()); ++i) {
                            if (subset & (std::size_t(1) << i)) continue;
                            int card = cards[i]; std::vector<int> kept;
                            for (int t : possible.at(card)) if (!unions[subset].has(t)) kept.push_back(t);
                            if (kept.empty()) { ++stats["hall_rejections"]; return false; }
                            if (kept != possible.at(card)) {
                                stats["hall_reductions"] += possible.at(card).size()-kept.size();
                                possible[card] = std::move(kept); changed = true;
                            }
                        }
                    }
                }
            }
            if (!changed) return true;
        }
    }
    bool limit_reached() {
        if (stats["search_nodes"] >= in.node_limit) { stop = "node_limit"; return true; }
        return false;
    }
    bool recurse(State& s) {
        if (limit_reached()) return false;
        ++stats["search_nodes"];
        auto assigned = std::count_if(s.assigned.begin(), s.assigned.end(), [](int t) { return t >= 0; });
        stats["maximum_assigned_cards"] = std::max(stats["maximum_assigned_cards"], std::uint64_t(assigned));
        stats["maximum_frontier"] = std::max(stats["maximum_frontier"], std::uint64_t(s.frontier.size()));
        if (!settle(s)) { ++stats["pruned_states"]; return true; }
        if (s.frontier.empty()) {
            std::vector<int> cards, tokens;
            for (int c = 0; c < in.n; ++c) if (s.assigned[c] < 0) cards.push_back(c);
            for (int t = 0; t < in.n; ++t) if (s.inverse[t] < 0) tokens.push_back(t);
            require(cards.size() == tokens.size(), "Bijection completion size mismatch");
            do {
                if (limit_reached()) return false;
                if (stats["terminal_permutations_checked"] >= in.node_limit) {
                    stop = "terminal_permutation_limit"; return false;
                }
                ++stats["terminal_permutations_checked"];
                auto complete = s.inverse;
                for (int i = 0; i < int(cards.size()); ++i) complete[tokens[i]] = cards[i];
                solutions.push_back({complete, cards, s.used});
                if (in.solution_limit >= 0 && solutions.size() >= std::size_t(in.solution_limit)) {
                    stop = "solution_limit"; return false;
                }
            } while (std::next_permutation(tokens.begin(), tokens.end()));
            return true;
        }
        std::vector<int> group_order;
        std::map<int, std::vector<int>> groups, possible;
        for (const auto& item : s.frontier) {
            int card = nodes[item.first].card;
            if (!groups.count(card)) group_order.push_back(card);
            groups[card].push_back(item.first);
        }
        for (int card : group_order) {
            possible[card] = candidates(groups.at(card), s);
            if (possible.at(card).empty()) { ++stats["pruned_states"]; return true; }
        }
        if (!ready_filter(group_order, groups, possible, s)) { ++stats["pruned_states"]; return true; }
        int chosen = group_order[0];
        auto score = [&](int c) { return std::make_tuple(int(possible.at(c).size()), -int(groups.at(c).size()), -degree[c], c); };
        for (int card : group_order) if (score(card) < score(chosen)) chosen = card;
        ++stats[possible.at(chosen).size() == 1 ? "singleton_card_assignments" : "assigned_card_branches"];
        for (int token : possible.at(chosen)) {
            if (limit_reached()) return false;
            State next = s; next.assigned[chosen] = token; next.inverse[token] = chosen;
            if (!recurse(next)) return false;
        }
        return true;
    }
    void run() { exhausted = propagate(initial.domains) ? recurse(initial) : true; }
    void output() const {
        std::string status = !solutions.empty() ? "sat" : exhausted ? "unsat" : "unknown";
        std::cout << "STATUS " << status << ' ' << int(exhausted) << ' ' << stop << '\n';
        std::cout << "META " << nodes.size()-1 << ' ' << initial.domains.size() << ' ' << relations.size() << ' ' << anchor << '\n';
        for (const auto& entry : stats) std::cout << "STAT " << entry.first << ' ' << entry.second << '\n';
        for (const auto& solution : solutions) {
            std::cout << "KEY " << solution.order.size(); for (int c : solution.order) std::cout << ' ' << c; std::cout << '\n';
            auto used = mask_values(solution.used); std::cout << "USED " << used.size(); for (int p : used) std::cout << ' ' << p; std::cout << '\n';
            std::cout << "UNOBS " << solution.unobserved.size(); for (int c : solution.unobserved) std::cout << ' ' << c; std::cout << '\n';
        }
        std::cout << "END\n";
    }
};

int main() {
    try {
        Search search(read_input()); search.run(); search.output(); return 0;
    } catch (const std::exception& error) {
        std::cerr << "Input/search error: " << error.what() << '\n'; return 2;
    }
}
