// Count distinct legal moved sets for the two rows on the observed W4 stall.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <vector>

#ifdef __APPLE__
#include <pthread.h>
#endif

using Mask = __uint128_t;
constexpr int Size = 83;
using Permutation = std::array<int, Size>;

Mask bit(int p) { return Mask(1) << p; }
int count(Mask mask) {
    return __builtin_popcountll(static_cast<uint64_t>(mask)) +
           __builtin_popcountll(static_cast<uint64_t>(mask >> 64));
}

struct Family {
    Mask required = 0, forbidden = 0;
    unsigned widths = 0b11101;

    bool operator==(const Family&) const = default;

    uint64_t size() const {
        const int forced = count(required);
        if ((required & forbidden) || forced > 4) return 0;
        const int available = Size - count(required | forbidden);
        uint64_t ways = 1, total = 0;
        for (int extra = 0; forced + extra <= 4 && extra <= available; ++extra) {
            if (widths & (1U << (forced + extra))) total += ways;
            ways = ways * (available - extra) / (extra + 1);
        }
        return total;
    }
};

struct Assignments {
    Permutation source, owner;
    Mask fixed = 0, destinations = 0, sources = 0;
    bool possible = true;

    Assignments() {
        source.fill(-1);
        owner.fill(-1);
    }

    void put(int p, int q) {
        if ((source[p] >= 0 && source[p] != q) || (owner[q] >= 0 && owner[q] != p)) {
            possible = false;
            return;
        }
        source[p] = q;
        owner[q] = p;
        if (p == q) fixed |= bit(p);
        else {
            destinations |= bit(p);
            sources |= bit(q);
        }
    }

    Family family() const {
        if (!possible) return {0, 0, 0};
        Family result{destinations | sources, fixed};
        const int assigned = count(destinations);
        // A single unmatched identity is the only obstruction in a
        // complete bipartite graph with its diagonal removed.
        if (destinations == sources) result.widths &= ~(1U << (assigned + 1));
        return result;
    }
};

struct Mixed {
    int p, q;
    Permutation after;
};

template<class Visit>
void enumerate(int start, int remaining, Mask selected, std::array<int, 4>& points,
               int width, Mask forbidden, const Visit& visit) {
    if (!remaining) {
        visit(selected, points, width);
        return;
    }
    for (int p = start; p <= Size - remaining; ++p) {
        if (forbidden & bit(p)) continue;
        points[width - remaining] = p;
        enumerate(p + 1, remaining - 1, selected | bit(p), points, width, forbidden, visit);
    }
}

uint64_t universe(const std::vector<Family>& families, int begin, Family common) {
    uint64_t result = 0;
    for (int i = begin; i < int(families.size()); ++i) {
        const auto& family = families[i];
        Family overlap{common.required | family.required, common.forbidden | family.forbidden,
                       common.widths & family.widths};
        const auto width_sum = overlap.size();
        if (width_sum) result += width_sum - universe(families, i + 1, overlap);
    }
    return result;
}

int main() {
#ifdef __APPLE__
    pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
#endif
    const auto started = std::clock();
    Assignments left, right;
    int a, b, mixed_count;
    std::cin >> a >> b >> mixed_count;
    for (int i = 0, p, q; i < a; ++i) {
        std::cin >> p >> q;
        left.put(p, q);
    }
    for (int i = 0, p, q; i < b; ++i) {
        std::cin >> p >> q;
        right.put(p, q);
        assert(p == q);
    }
    std::vector<Mixed> mixed(mixed_count);
    Mask relevant = 0;
    for (auto& entry : mixed) {
        std::cin >> entry.p >> entry.q;
        relevant |= bit(entry.p);
        for (int& value : entry.after) std::cin >> value;
    }
    Permutation plant_left, plant_right, inverse_left;
    for (int& q : plant_left) std::cin >> q;
    for (int& q : plant_right) std::cin >> q;
    assert(std::cin);
    for (int p = 0; p < Size; ++p) inverse_left[plant_left[p]] = p;

    Assignments single_left = left, single_right = right;
    for (const auto& entry : mixed) {
        single_left.put(entry.after[plant_right[entry.p]], entry.q);
        const int required = inverse_left[entry.q];
        const auto arc = std::find(entry.after.begin(), entry.after.end(), required);
        assert(arc != entry.after.end());
        single_right.put(entry.p, int(arc - entry.after.begin()));
    }

    uint64_t paired = 0, right_single = 0, left_single = 0, right_projection = 0, scanned = 0;
    const Family f_left = single_left.family(), f_right = single_right.family();
    auto has_member = [](Family f, Mask support) {
        return !(f.required & ~support) && !(f.forbidden & support) && (f.widths & (1U << count(support)));
    };
    const auto evaluate = [&](Mask support, const std::array<int, 4>& points, int width) {
        ++scanned;
        right_single += has_member(f_right, support);
        Assignments baseline = left;
        for (const auto& entry : mixed)
            if (!(support & bit(entry.p))) baseline.put(entry.after[entry.p], entry.q);
        if (!baseline.family().size()) return;
        if (!(support & relevant)) {
            paired += baseline.family().size();
            ++right_projection;
            return;
        }
        std::vector<Family> families;
        auto permutation = points;
        do {
            bool deranged = true;
            for (int i = 0; i < width; ++i) deranged &= points[i] != permutation[i];
            if (!deranged) continue;
            Assignments arcs = baseline;
            for (const auto& entry : mixed) {
                if (!(support & bit(entry.p))) continue;
                auto index = std::find(points.begin(), points.begin() + width, entry.p) - points.begin();
                arcs.put(entry.after[permutation[index]], entry.q);
            }
            const Family family = arcs.family();
            if (family.size() && std::find(families.begin(), families.end(), family) == families.end())
                families.push_back(family);
        } while (std::next_permutation(permutation.begin(), permutation.begin() + width));
        if (!families.empty()) {
            paired += universe(families, 0, {});
            ++right_projection;
        }
    };
    std::array<int, 4> points{};
    for (int width : {0, 2, 3, 4}) {
        enumerate(0, width, 0, points, width, right.fixed, evaluate);
        enumerate(0, width, 0, points, width, f_left.forbidden,
                  [&](Mask support, const auto&, int) { left_single += has_member(f_left, support); });
    }
    assert(left_single == f_left.size() && right_single == f_right.size());
    std::cout << "{\"single_left\":" << left_single << ",\"single_right\":" << right_single
              << ",\"product\":" << left_single * right_single << ",\"joint\":" << paired
              << ",\"right_projection\":" << right_projection << ",\"right_sets_scanned\":" << scanned
              << ",\"cpu_seconds\":" << double(std::clock() - started) / CLOCKS_PER_SEC << "}\n";
}
