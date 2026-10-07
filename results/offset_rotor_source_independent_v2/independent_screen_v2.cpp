#include <algorithm>
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <tuple>
#include <unordered_map>
#include <utility>
#include <vector>

struct Edge { int to; int delta; };
struct Check { bool linear_consistent=false; bool forced_collision=false; bool necessary_compatible=false; };

static int modnorm(int x, int p) { x %= p; return x < 0 ? x + p : x; }

// Independent graph-potential check for X[c_i] - Q[p_i] = i (mod p).
// It uses BFS over the literal sparse constraint graph, not the producer's UF.
static Check compatible(const std::vector<int>& cipher,
                        const std::vector<int>& plain,
                        int p=83) {
    if (cipher.size() != plain.size() || p < 2) return {};
    std::map<int,int> xnode, qnode;
    for (int v : cipher) if (!xnode.count(v)) xnode[v] = static_cast<int>(xnode.size());
    const int nx = static_cast<int>(xnode.size());
    for (int v : plain) if (!qnode.count(v)) qnode[v] = nx + static_cast<int>(qnode.size());
    const int n = nx + static_cast<int>(qnode.size());
    std::vector<int> kind(n, 0), label(n, 0);
    for (const auto& kv : xnode) { kind[kv.second] = 0; label[kv.second] = kv.first; }
    for (const auto& kv : qnode) { kind[kv.second] = 1; label[kv.second] = kv.first; }
    std::vector<std::vector<Edge>> graph(n);
    for (int i = 0; i < static_cast<int>(cipher.size()); ++i) {
        const int x = xnode[cipher[i]], q = qnode[plain[i]], d = i % p;
        graph[q].push_back({x, d});
        graph[x].push_back({q, modnorm(-d, p)});
    }
    std::vector<int> value(n, 0), component(n, -1);
    int component_id = 0;
    for (int start = 0; start < n; ++start) {
        if (component[start] != -1) continue;
        std::vector<int> stack{start};
        component[start] = component_id;
        value[start] = 0;
        while (!stack.empty()) {
            int u = stack.back(); stack.pop_back();
            for (const auto& edge : graph[u]) {
                const int wanted = modnorm(value[u] + edge.delta, p);
                if (component[edge.to] == -1) {
                    component[edge.to] = component_id;
                    value[edge.to] = wanted;
                    stack.push_back(edge.to);
                } else if (component[edge.to] != component_id || value[edge.to] != wanted) {
                    return {false, false, false};
                }
            }
        }
        ++component_id;
    }
    std::set<std::tuple<int,int,int>> seen;
    for (int v = 0; v < n; ++v) {
        auto key = std::make_tuple(kind[v], component[v], value[v]);
        if (!seen.insert(key).second) return {true, true, false};
    }
    return {true, false, true};
}

static std::vector<std::size_t> scan(const std::vector<int>& cipher,
                                     const std::vector<int>& text,
                                     int p) {
    std::vector<std::size_t> out;
    if (cipher.empty() || text.size() < cipher.size()) return out;
    for (std::size_t off = 0; off <= text.size() - cipher.size(); ++off) {
        std::vector<int> window(text.begin() + off, text.begin() + off + cipher.size());
        if (compatible(cipher, window, p).necessary_compatible) out.push_back(off);
    }
    return out;
}

static void self_test() {
    const int p = 83;
    // Plant X[c]=c and Q[q]=10+10q, then emit c_i=i+Q[p_i] mod 83.
    std::vector<int> plain{0,1,0,2}, cipher;
    const int qv[3] = {10,20,30};
    for (int i = 0; i < static_cast<int>(plain.size()); ++i) cipher.push_back((i + qv[plain[i]]) % p);
    auto positive = compatible(cipher, plain, p);
    if (!positive.necessary_compatible) throw std::runtime_error("planted positive rejected");

    auto cycle = compatible({0,1,1,0}, {0,0,1,1}, p);
    if (cycle.linear_consistent) throw std::runtime_error("inconsistent cycle accepted");

    std::vector<int> collision_cipher{0};
    for (int c = 2; c <= 83; ++c) collision_cipher.push_back(c);
    collision_cipher.push_back(1); // positions 0 and 83 share the same forced X-coordinate
    std::vector<int> collision_plain(collision_cipher.size(), 0);
    auto collision = compatible(collision_cipher, collision_plain, p);
    if (!collision.linear_consistent || !collision.forced_collision)
        throw std::runtime_error("forced same-type collision missed");

    // A six-symbol source has a planted three-symbol candidate at the last offset.
    std::vector<int> text{8,9,7,3,4,5};
    std::vector<int> tail_plain(text.end()-3, text.end()), tail_cipher;
    for (int i = 0; i < 3; ++i) tail_cipher.push_back((i + tail_plain[i] + 1) % p);
    auto offsets = scan(tail_cipher, text, p);
    if (offsets.empty() || offsets.back() != 3)
        throw std::runtime_error("inclusive final offset not reached");
    std::cout << "{\"positive\":\"pass\",\"inconsistent_cycle\":\"reject\",\"forced_collision\":\"reject\",\"final_offset\":3,\"offset_survivors\":[";
    for (std::size_t i=0; i<offsets.size(); ++i) { if (i) std::cout << ','; std::cout << offsets[i]; }
    std::cout << "]}\n";
}

int main(int argc, char** argv) {
    try {
        if (argc == 2 && std::string(argv[1]) == "--self-test") { self_test(); return 0; }
        int p = 83;
        std::size_t window_size = 0, cipher_size = 0, text_size = 0;
        if (!(std::cin >> p >> window_size >> cipher_size) || p < 2 || window_size == 0 || cipher_size != window_size)
            throw std::runtime_error("stdin header must be: modulus window_size cipher_size");
        std::vector<int> cipher(cipher_size);
        for (int& v : cipher) if (!(std::cin >> v)) throw std::runtime_error("missing cipher label");
        if (!(std::cin >> text_size)) throw std::runtime_error("missing text length");
        std::vector<int> text(text_size);
        for (int& v : text) if (!(std::cin >> v)) throw std::runtime_error("missing text symbol");
        auto survivors = scan(cipher, text, p);
        std::cout << "{\"window_count\":" << survivors.size() << ",\"offsets\":[";
        for (std::size_t i=0; i<survivors.size(); ++i) { if (i) std::cout << ','; std::cout << survivors[i]; }
        std::cout << "]}\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 2;
    }
}
