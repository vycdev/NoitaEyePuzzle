// Deterministic, suffix-interned language of distinct practice readings.
#pragma once
#include <array>
#include <cstdint>
#include <limits>
#include <stdexcept>
#include <unordered_map>
#include <vector>

using NodeId = uint32_t;
using Edge = uint32_t;

inline Edge edge(unsigned letter, NodeId child) { return (child << 5) | letter; }
inline unsigned letter_of(Edge e) { return e & 31; }
inline NodeId child_of(Edge e) { return e >> 5; }

struct LanguageNode {
    uint32_t start = 0;
    uint32_t size = 0;
    unsigned depth = 0;
};

inline uint64_t mix(uint64_t x) {
    x ^= x >> 30;
    x *= 0xbf58476d1ce4e5b9ULL;
    x ^= x >> 27;
    x *= 0x94d049bb133111ebULL;
    return x ^ (x >> 31);
}

class Language {
    std::vector<NodeId> table = std::vector<NodeId>(1024);
    std::unordered_map<uint64_t, NodeId> unions;
    uint64_t hash(const Edge* list, unsigned size) const {
        uint64_t value = size;
        for (unsigned i = 0; i < size; ++i) value = value * 0x9e3779b185ebca87ULL + list[i];
        return mix(value);
    }

    void grow() {
        std::vector<NodeId> larger(table.size() * 2);
        const size_t mask = larger.size() - 1;
        for (NodeId id = 2; id < nodes.size(); ++id) {
            const auto [start, size, depth] = nodes[id];
            const Edge* list = size == 1 ? &start : edges.data() + start;
            size_t slot = hash(list, size) & mask;
            while (larger[slot]) slot = (slot + 1) & mask;
            larger[slot] = id;
        }
        table.swap(larger);
    }

public:
    // 0 denotes empty language and 1 the single empty continuation.
    std::vector<LanguageNode> nodes = {{}, {}};
    std::vector<Edge> edges;
    size_t unary = 0;

    NodeId intern(const Edge* list, unsigned size) {
        const size_t mask = table.size() - 1;
        size_t slot = hash(list, size) & mask;
        while (const NodeId id = table[slot]) {
            const auto [start, length, depth] = nodes[id];
            if (length == size) {
                const Edge* existing = length == 1 ? &start : edges.data() + start;
                if (std::equal(list, list + size, existing)) return id;
            }
            slot = (slot + 1) & mask;
        }
        if (nodes.size() >= (uint64_t{1} << 27) ||
            edges.size() + size > std::numeric_limits<uint32_t>::max()) {
            throw std::overflow_error("Suffix graph index space exhausted");
        }
        const auto id = static_cast<NodeId>(nodes.size());
        table[slot] = id;
        const uint32_t start = size == 1 ? list[0] : static_cast<uint32_t>(edges.size());
        nodes.push_back({start, size, nodes[child_of(list[0])].depth + 1});
        if (size > 1) edges.insert(edges.end(), list, list + size);
        else ++unary;
        if (10 * nodes.size() > 7 * table.size()) grow();
        return id;
    }

    Edge transition(const LanguageNode& node, unsigned i) const {
        return node.size == 1 ? node.start : edges[node.start+i];
    }

    NodeId prepend(unsigned letter, NodeId tail) {
        if (!tail) return 0;
        const Edge one = edge(letter, tail);
        return intern(&one, 1);
    }

    template<class Alive>
    NodeId unite(NodeId left, NodeId right, Alive& live) {
        if (left == right || !right) return left;
        if (!left) return right;
        if (!live()) return 0;
        if (left > right) std::swap(left, right);
        const uint64_t key = (uint64_t{left} << 32) | right;
        const auto hit = unions.find(key);
        if (hit != unions.end()) return hit->second;
        const auto l = nodes[left], r = nodes[right];
        if (!l.depth || l.depth != r.depth) throw std::logic_error("Unequal suffix depths at union");
        std::array<Edge, 27> merged{};
        unsigned a = 0, b = 0, k = 0;
        while (a < l.size && b < r.size) {
            const Edge ea = transition(l, a), eb = transition(r, b);
            if (letter_of(ea) < letter_of(eb)) {
                merged[k++] = ea;
                ++a;
            } else if (letter_of(eb) < letter_of(ea)) {
                merged[k++] = eb;
                ++b;
            } else {
                const NodeId child = unite(child_of(ea), child_of(eb), live);
                if (!child) return 0;
                merged[k++] = edge(letter_of(ea), child);
                ++a;
                ++b;
            }
        }
        while (a < l.size) merged[k++] = transition(l, a++);
        while (b < r.size) merged[k++] = transition(r, b++);
        const NodeId id = intern(merged.data(), k);
        if (unions.size() >= 500000) unions.clear();
        unions.emplace(key, id);
        return id;
    }

    void finish() {
        decltype(table)().swap(table);
        decltype(unions)().swap(unions);
    }
};
