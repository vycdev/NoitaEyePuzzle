// Legal joint reader-site proposals around a complete used-site bank.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <vector>

namespace {
class Neighbors {
    int n, a, anchor, repair_width, count = 0;
    const uint8_t* base;
    const int32_t* hard;
    const double* support;
    uint8_t* output;
    int capacity;
    std::vector<uint8_t> trial;
    std::vector<int> occupied;

    int mod(int d) const { return d < 0 ? d + n : d >= n ? d - n : d; }
    int index(int x, int y, int delta) const { return (x*a + y)*n + delta; }
    bool clashes(int p, int q) const {
        const int d = mod(p - q);
        return d <= 1 || d == n - 1;
    }
    bool admissible(int x, int p) const {
        for (int y = 0; y < a; ++y) {
            if (x == y || trial[y] == 255) continue;
            int d = mod(trial[y] - p);
            if (d <= 1 || d == n - 1 || hard[index(x, y, d)]) return false;
        }
        return true;
    }
    void save() {
        if (count < capacity) {
            std::memcpy(output + count*a, trial.data(), a);
            ++count;
        }
    }
    std::vector<int> ranked_sites(int x) const {
        std::vector<std::pair<double, int>> candidates;
        for (int p = 0; p < n; ++p) {
            if (!admissible(x, p)) continue;
            double score = 0.;
            for (int y = 0; y < a; ++y) {
                if (x != y && trial[y] != 255)
                    score += support[index(x, y, mod(trial[y] - p))];
            }
            candidates.emplace_back(-score, p);
        }
        std::sort(candidates.begin(), candidates.end());
        std::vector<int> sites;
        for (const auto& [score, p] : candidates) {
            if (static_cast<int>(sites.size()) >= repair_width) break;
            sites.push_back(p);
        }
        return sites;
    }
    void repair(const std::array<int, 2>& blockers, int depth, int size) {
        if (depth == size) {
            save();
            return;
        }
        const int x = blockers[depth];
        for (int p : ranked_sites(x)) {
            trial[x] = p;
            repair(blockers, depth + 1, size);
            trial[x] = 255;
        }
    }

public:
    Neighbors(int n, int a, int anchor, int width, const uint8_t* bank,
              const int32_t* hard, const double* support, uint8_t* out, int capacity)
        : n(n), a(a), anchor(anchor), repair_width(width), base(bank), hard(hard),
          support(support), output(out), capacity(capacity), trial(bank, bank+a), occupied(n, -1) {
        for (int x = 0; x < a; ++x) occupied[base[x]] = x;
    }

    int generate(int mask_count, const uint32_t* masks, bool local) {
        if (local) {
            for (int x = 0; x < a; ++x) {
                if (x == anchor) continue;
                for (int p = 0; p < n; ++p) {
                    if (p == base[x] || clashes(p, 0)) continue;
                    std::array<int, 2> blockers;
                    int size = 0;
                    for (int d = -1; d <= 1; ++d) {
                        const int y = occupied[mod(p + d)];
                        if (y >= 0 && y != x) blockers[size++] = y;
                    }
                    for (int j = 0; j < size; ++j) trial[blockers[j]] = 255;
                    if (admissible(x, p)) {
                        trial[x] = p;
                        repair(blockers, 0, size);
                        if (size == 2) {
                            std::swap(blockers[0], blockers[1]);
                            repair(blockers, 0, size);
                        }
                        trial[x] = base[x];
                    }
                    for (int j = 0; j < size; ++j) trial[blockers[j]] = base[blockers[j]];
                }
                for (int y = x + 1; y < a; ++y) {
                    if (y == anchor) continue;
                    std::swap(trial[x], trial[y]);
                    if (admissible(x, trial[x]) && admissible(y, trial[y])) save();
                    std::swap(trial[x], trial[y]);
                }
            }
        }
        for (int i = 0; i < mask_count; ++i) {
            // Put the anchor on the stationary side. The complementary shift is
            // the same relative move with the opposite sign.
            const uint32_t mask = masks[i];
            std::vector<int> moving, stationary;
            for (int x = 0; x < a; ++x)
                ((mask >> x) & 1 ? moving : stationary).push_back(x);
            for (int offset = 1; offset < n; ++offset) {
                bool legal = true;
                for (int x : moving) {
                    trial[x] = mod(base[x] + offset);
                    for (int y : stationary) {
                        const int d = mod(base[y] - trial[x]);
                        if (d <= 1 || d == n - 1 || hard[index(x, y, d)]) {
                            legal = false;
                            break;
                        }
                    }
                    if (!legal) break;
                }
                if (legal) save();
            }
            for (int x : moving) trial[x] = base[x];
        }
        return count;
    }
};
}  // namespace

extern "C" int js1789_moves(int n, int a, int anchor, int width, const uint8_t* bank,
                            const int32_t* hard, const double* support, int mask_count,
                            const uint32_t* masks, int local, uint8_t* out, int capacity) {
    return Neighbors(n, a, anchor, width, bank, hard, support, out, capacity)
        .generate(mask_count, masks, local != 0);
}

extern "C" void js1789_pair(int n, int a, int count, const uint8_t* banks,
                            const int32_t* hard, const double* support,
                            int32_t* failures, double* scores) {
    for (int i = 0; i < count; ++i, banks += a) {
        int fail = 0;
        double score = 0.;
        for (int x = 0; x < a; ++x) {
            for (int y = x + 1; y < a; ++y) {
                int d = banks[y] - banks[x];
                if (d < 0) d += n;
                const int j = (x*a + y)*n + d;
                fail += hard[j];
                score += support[j];
            }
        }
        failures[i] = fail;
        scores[i] = score;
    }
}
