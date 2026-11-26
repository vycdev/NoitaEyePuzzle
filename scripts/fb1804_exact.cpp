// Decide exact local glyph-equality languages for the Noita deck puzzle.
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <set>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>

namespace {
constexpr int max_length = 13;
constexpr int max_cards = 83;
using Pattern = std::array<int, max_length>;
using Position = std::array<uint8_t, max_length>;
using SiteRow = std::array<uint8_t, max_cards>;
using Code = uint64_t;

Code canonical(const Pattern& pattern, int begin, int end) {
    Position labels;
    labels.fill(255);
    Code code = 0;
    int next = 0;
    for (int i = begin; i < end; ++i) {
        if (labels[pattern[i]] == 255) labels[pattern[i]] = next++;
        code = (code << 4) | labels[pattern[i]];
    }
    return code;
}

struct Exact {
    int n, length = 0, pivot = 0;
    bool rotation, front, bijective = true;
    std::vector<int> enabled, displaced;
    std::array<bool, max_cards> available{};
    std::array<SiteRow, max_cards> push{}, pull{}, nearby{}, spread{};
    std::array<std::vector<int>, max_cards> destinations, neighbors;
    Pattern pattern{}, sites{}, next_side{}, next_new{};
    std::array<int, max_cards> blocked{};
    uint64_t nodes = 0, low_effort_cap = 0;
    bool use_spread = false;

    Exact(int cards, int mode, std::istream& input)
        : n(cards), rotation(mode == 1), front(mode == 2) {
        if (n < 3 || n > max_cards) throw std::runtime_error("bad deck size");
        for (int r = 0; r < n; ++r) {
            for (int to = 0; to < n; ++to) {
                int from;
                if (!(input >> from) || from < 0 || from >= n)
                    throw std::runtime_error("bad pull table");
                pull[r][to] = from;
                push[r][from] = to;
            }
            for (int i = 0; i < n; ++i)
                if (pull[r][push[r][i]] != i) throw std::runtime_error("not bijective");
            if (front) {
                for (int site = 0; site < n; ++site) {
                    int expected = site == r ? 0 : r == 0 ? site
                                 : site == 0 ? n - 1 : site < r ? site : site - 1;
                    if (push[r][site] != expected) throw std::runtime_error("not front");
                }
            }
            destinations[push[r][r]].push_back(r);
            neighbors[r] = {(r + n - 1) % n, (r + 1) % n};
        }
        std::mt19937 generator(1804);
        for (int i = 0; i < n; ++i) {
            for (int offset = 0; offset < n; ++offset) {
                int r = i + ((offset & 1) ? -(offset + 1) / 2 : offset / 2) + n;
                nearby[i][offset] = r % n;
            }
            std::iota(spread[i].begin(), spread[i].begin() + n, 0);
            std::shuffle(spread[i].begin(), spread[i].begin() + n, generator);
            bijective &= destinations[i].size() == 1;
            if (rotation)
                for (int r = 0; r < n; ++r)
                    if (push[r][(i + r) % n] != (push[0][i] + r) % n)
                        throw std::runtime_error("not rotation invariant");
        }
        for (int i = 0; i < n; ++i)
            if (push[0][i] != (i + n - 1) % n) displaced.push_back(i);
    }

    bool isolated_witness() const {
        // Construct an exact witness by picking independent translations of
        // the cards that emit. Each track sees its own reads and pure advance
        // during all other steps. Forbid any shift that would violate that
        // premise, the position bijection, or bank separation.
        const int classes = 1 + *std::max_element(pattern.begin(), pattern.begin() + length);
        Pattern frequency{}, labels{}, shift{};
        std::array<Position, max_length> track{};
        std::array<std::vector<int>, max_length> reads;
        for (int t = 0; t < length; ++t) ++frequency[pattern[t]];
        std::iota(labels.begin(), labels.begin() + classes, 0);
        std::stable_sort(labels.begin(), labels.begin() + classes,
                         [&](int a, int b) { return frequency[a] > frequency[b]; });
        for (int label = 0; label < classes; ++label) {
            int position = 0;
            std::bitset<max_cards> used;
            for (int t = 0; t < length; ++t) {
                track[label][t] = position;
                if (pattern[t] == label) {
                    if (used[neighbors[position][0]] || used[neighbors[position][1]]) return false;
                    used.set(position);
                    reads[label].push_back(t);
                    position = push[position][position];
                } else {
                    position = (position + n - 1) % n;
                }
            }
        }
        for (int i = 1; i < classes; ++i) {
            const int label = labels[i];
            std::bitset<max_cards> banned;
            const auto& own = track[label];
            for (int j = 0; j < i; ++j) {
                int other = labels[j], delta = shift[other];
                const auto& peer = track[other];
                banned.set(delta);
                for (int t : reads[label]) {
                    for (int q : reads[other]) {
                        int r = (delta + peer[q] - own[t] + n) % n;
                        banned.set(neighbors[r][0]);
                        banned.set(neighbors[r][1]);
                    }
                    for (int offset : displaced)
                        banned.set((delta + peer[t] - own[t] - offset + 2*n) % n);
                }
                for (int t : reads[other])
                    for (int offset : displaced)
                        banned.set((delta + peer[t] + offset - own[t] + n) % n);
            }
            int selected = 0;
            while (selected < n && banned[selected]) ++selected;
            if (selected == n) return false;
            shift[label] = selected;
        }
        // Independently replay the resulting tracked positions at every read.
        Pattern positions = shift;
        for (int t = 0; t < length; ++t) {
            int reader = (track[pattern[t]][t] + shift[pattern[t]]) % n;
            if (positions[pattern[t]] != reader) throw std::runtime_error("bad witness");
            for (int k = 0; k < classes; ++k) positions[k] = push[reader][positions[k]];
        }
        return true;
    }

    void enable_readers() {
        enabled.clear();
        available.fill(false);
        for (int r = 0; r < n; ++r) {
            // A card emitted within this window is still at 0 or in
            // [n-(length-2), n-1] before every later read. Positive readers
            // below that range always introduce a fresh label and act alike
            // on all tracked cards. Collapse them to one isolated reader.
            if (front && n > 2 * length + 3 && r != 0 && r != n / 2
                && r < n - (length - 2)) continue;
            enabled.push_back(r);
            available[r] = true;
        }
    }

    void use(int r, int change) {
        for (int a : neighbors[r]) blocked[a] += change;
    }

    bool witness(int lo, int hi, int classes, const Position& left, const Position& right) {
        if (low_effort_cap && nodes >= low_effort_cap) return false;
        ++nodes;
        if (hi - lo + 1 == length) return true;
        int depth = hi - lo;
        bool extend_right = next_side[depth];
        bool fresh = next_new[depth];
        int t = extend_right ? hi + 1 : lo - 1;
        int label = pattern[t];
        if (extend_right && fresh && lo == 0 && t == length - 1 && static_cast<int>(enabled.size()) > 2 * t + classes) return true;

        auto try_reader = [&](int r) {
            if (!available[r] || blocked[r]) return false;
            const auto& forward = push[r];
            const auto& backward = pull[r];
            int inner = extend_right ? r : forward[r];
            const auto& edge = extend_right ? right : left;
            if (fresh && std::find(edge.begin(), edge.end(), inner) != edge.end()) return false;

            Position new_left = left, new_right = right;
            if (extend_right) {
                for (int k = 0; k < max_length; ++k)
                    if (right[k] != 255) new_right[k] = forward[right[k]];
                if (fresh) {
                    new_right[label] = forward[r];
                    for (int k = hi; k >= lo; --k) r = pull[sites[k]][r];
                    new_left[label] = r;
                }
            } else {
                for (int k = 0; k < max_length; ++k)
                    if (left[k] != 255) new_left[k] = backward[left[k]];
                if (fresh) {
                    new_left[label] = r;
                    for (int k = lo; k <= hi; ++k) inner = push[sites[k]][inner];
                    new_right[label] = inner;
                }
            }
            // r may have been transported to the opposite edge.
            const int selected = extend_right ? backward[new_right[label]] : new_left[label];
            sites[t] = selected;
            use(selected, 1);
            const bool result = witness(extend_right ? lo : t, extend_right ? t : hi,
                                        classes + fresh, new_left, new_right);
            use(selected, -1);
            return result;
        };

        if (!fresh) {
            if (extend_right) return try_reader(right[label]);
            for (int r : destinations[left[label]])
                if (try_reader(r)) return true;
            return false;
        }

        // Favor nearby readers first. Every site is still visited on failure.
        if (enabled.size() != static_cast<size_t>(n)) {
            for (int r : enabled)
                if (try_reader(r)) return true;
            return false;
        }
        const int base = sites[extend_right ? hi : lo];
        for (int offset = 0; offset < n; ++offset) {
            const auto& order = use_spread ? spread[base] : nearby[base];
            if (try_reader(order[offset])) return true;
        }
        return false;
    }

    bool possible() {
        if (rotation && length >= 6 && displaced.size() <= 5 && isolated_witness()) return true;
        // Choose a reader order by interval dynamic programming. A repeated
        // label has a forced forward reader and usually a forced backward one.
        double cost[max_length][max_length]{};
        bool side[max_length][max_length]{};
        bool fresh_right[max_length][max_length]{};
        bool fresh_left[max_length][max_length]{};
        for (int width = length - 1; width > 0; --width) {
            for (int lo = 0; lo + width <= length; ++lo) {
                int hi = lo + width - 1;
                double right_cost = 1e40, left_cost = 1e40;
                if (hi + 1 < length) {
                    bool fresh = std::find(pattern.begin() + lo, pattern.begin() + hi + 1,
                                           pattern[hi + 1]) == pattern.begin() + hi + 1;
                    fresh_right[lo][hi] = fresh;
                    right_cost = (fresh ? (hi + 2 == length ? 1 : 25) : .25)
                                 * (1 + cost[lo][hi + 1]);
                }
                if (lo > 0) {
                    bool fresh = std::find(pattern.begin() + lo, pattern.begin() + hi + 1,
                                           pattern[lo - 1]) == pattern.begin() + hi + 1;
                    fresh_left[lo][hi] = fresh;
                    left_cost = (fresh ? 25 : (bijective ? .25 : 3))
                                * (1 + cost[lo - 1][hi]);
                }
                side[lo][hi] = right_cost <= left_cost;
                cost[lo][hi] = std::min(right_cost, left_cost);
            }
        }
        pivot = 0;
        for (int i = 1; i < length; ++i)
            if (cost[i][i] < cost[pivot][pivot]) pivot = i;
        for (int lo = pivot, hi = pivot; hi - lo + 1 < length;) {
            int depth = hi - lo;
            next_side[depth] = side[lo][hi];
            next_new[depth] = next_side[depth] ? fresh_right[lo][hi] : fresh_left[lo][hi];
            if (next_side[depth]) ++hi;
            else --lo;
        }

        auto run_pivots = [&]() {
          for (int r : enabled) {
            Position left, right;
            left.fill(255);
            right.fill(255);
            left[pattern[pivot]] = r;
            right[pattern[pivot]] = push[r][r];
            sites[pivot] = r;
            use(r, 1);
            const bool result = witness(pivot, pivot, 1, left, right);
            use(r, -1);
            if (result) return true;
            if (rotation) break;
          }
          return false;
        };
        if (rotation && length >= 7) {
            low_effort_cap = nodes + 144;
            if (run_pivots()) {
                low_effort_cap = 0;
                return true;
            }
            low_effort_cap = nodes + 800;
            use_spread = true;
            const bool found = run_pivots();
            use_spread = false;
            low_effort_cap = 0;
            if (found) return true;
        }
        return run_pivots();
    }
};

struct Census {
    Exact& model;
    std::unordered_set<Code> previous;
    std::set<Code> minimal;
    uint64_t allowed = 0, forbidden = 0;

    void patterns(int pos, int next, Code code) {
        if (pos == model.length) {
            const auto& p = model.pattern;
            if (previous.contains(code >> 4)
                || previous.contains(canonical(p, 1, pos))) {
                ++forbidden;
            } else if ((model.n > 3 * (pos - 1)
                        && (std::count(p.begin(), p.begin() + pos, p[pos-1]) == 1
                            || (model.bijective
                                && std::count(p.begin(), p.begin() + pos, p[0]) == 1)))
                       || model.possible()) {
                // Extend a witnessed prefix/suffix by a new card. At most
                // 2*(pos-1) reader sites adjoin the bank and at most pos-1
                // address used cards (behind the left edge if bijective).
                ++allowed;
            } else {
                ++forbidden;
                minimal.insert(code);
            }
            return;
        }
        for (int label = 0; label <= next; ++label) {
            model.pattern[pos] = label;
            patterns(pos + 1, std::max(next, label + 1), (code << 4) | label);
        }
    }

    void run(int limit) {
        // Carry the full previous forbidden set for exact prefix/suffix
        // pruning; print only new minimal forbidden contiguous patterns.
        for (int length = 1; length <= limit; ++length) {
            model.length = length;
            model.enable_readers();
            allowed = forbidden = model.nodes = 0;
            minimal.clear();
            patterns(0, 0, 0);
            std::cout << length << ' ' << allowed << ' ' << forbidden << ' '
                      << model.nodes << ' ' << minimal.size();
            for (Code code : minimal) std::cout << ' ' << std::hex << code << std::dec;
            std::cout << std::endl;
            if (length == limit || forbidden == 0) continue;
            const auto old = std::move(previous);
            previous.clear();
            previous.reserve(forbidden);
            previous.insert(minimal.begin(), minimal.end());
            auto collect = [&](auto&& self, int pos, int next, Code code) -> void {
                if (pos == length) {
                    if (old.contains(code >> 4) || old.contains(canonical(model.pattern, 1, pos)))
                        previous.insert(code);
                    return;
                }
                for (int label = 0; label <= next; ++label) {
                    model.pattern[pos] = label;
                    self(self, pos + 1, std::max(next, label + 1), (code << 4) | label);
                }
            };
            if (!old.empty()) collect(collect, 0, 0, 0);
        }
    }
};
}  // namespace

int main(int argc, char** argv) {
    if (argc != 5) return 2;
    int n = std::stoi(argv[1]), limit = std::stoi(argv[2]);
    if (limit < 1 || limit > max_length) return 2;
    std::ifstream input(argv[4]);
    Exact model(n, std::stoi(argv[3]), input);
    Census census{model, {}, {}, 0, 0};
    census.run(limit);
}
