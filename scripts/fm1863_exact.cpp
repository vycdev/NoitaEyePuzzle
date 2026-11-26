// Exact equality-pattern census for per-read move menus in the Noita puzzle.
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>

namespace {
constexpr int max_cards = 83;
constexpr int max_length = 12;
using Code = uint64_t;
using Pattern = std::array<int, max_length>;
using Positions = std::array<int, max_length>;
using SiteSet = std::bitset<max_cards>;
using Row = std::array<uint8_t, max_cards>;

struct Action {
    Row push{}, pull{};
    int reader, choice;
};

struct Exact {
    const int n, bank_size, choices;
    const bool rotation, independent_tracks, sticky, project_front;
    int length = 0;
    Pattern pattern{};
    std::vector<Action> actions;
    std::array<std::vector<int>, max_cards> destinations;
    std::array<std::vector<int>, max_cards> reader_order;
    std::array<int, max_cards> blocked{}, used{};
    std::array<int, max_length> selected{};
    std::array<bool, max_length> to_right{}, fresh{};
    std::vector<int> displacements;
    uint64_t nodes = 0;

    Exact(int cards, int bank, int mode, int detached, int stay, bool project, std::istream& input)
        : n(cards), bank_size(bank), choices(read_choices(input)), rotation(mode),
          independent_tracks(detached), sticky(stay), project_front(project) {
        if (n < 3 || n > max_cards || bank_size < 1 || 2 * bank_size > n)
            throw std::runtime_error("bad deck or bank size");
        if (independent_tracks && !rotation) throw std::runtime_error("track symmetry");
        for (int r = 0; r < n; ++r) {
            for (int s = 0; s < choices; ++s) {
                Action action{};
                action.reader = r;
                action.choice = s;
                SiteSet filled;
                for (int p = 0; p < n; ++p) {
                    int q;
                    if (!(input >> q) || q < 0 || q >= n || filled[q])
                        throw std::runtime_error("invalid action");
                    filled.set(q);
                    action.push[p] = q;
                    action.pull[q] = p;
                }
                destinations[action.push[r]].push_back(static_cast<int>(actions.size()));
                actions.push_back(action);
            }
            for (int offset = 0; offset < n; ++offset)
                reader_order[r].push_back(mod(r + (offset % 2 ? -(offset + 1) / 2 : offset / 2)));
        }
        if (!rotation) {
            for (const Action& action : actions)
                if (action.push != actions[action.choice].push)
                    throw std::runtime_error("non-front action");
        }
        if (rotation) {
            for (const Action& action : actions)
                for (int p = 0; p < n; ++p)
                    if (action.push[mod(p + action.reader)]
                        != mod(actions[action.choice].push[p] + action.reader))
                        throw std::runtime_error("non-rotational action");
        }
        if (independent_tracks) {
            for (int p = 0; p < n; ++p) {
                if (actions.front().push[p] != mod(p - 1)) displacements.push_back(p);
                if (sticky && actions.front().push[p] != mod(p - 1))
                    throw std::runtime_error("bad identity");
            }
            if (sticky && actions[1].push[0] != 0) throw std::runtime_error("bad sticky shape");
        }
    }

    static int read_choices(std::istream& input) {
        int size;
        if (!(input >> size) || size < 1 || size > 32) throw std::runtime_error("bad menu size");
        return size;
    }

    int mod(int p) const { return (p + n) % n; }

    void place_reader(int r, int delta) {
        used[r] += delta;
        blocked[mod(r - 1)] += delta;
        blocked[mod(r + 1)] += delta;
    }

    bool fits_bank() const {
        int included = n - static_cast<int>(std::count(used.begin(), used.begin() + n, 0));
        if (included > bank_size) return false;
        // A maximal independent set on a cycle covers the cycle with
        // closed neighborhoods of size three.
        if (bank_size <= (n + 2) / 3 || included == bank_size) return true;
        if (included == 0) return true;
        int occupied = 0;
        while (!used[occupied]) ++occupied;
        int run = 0;
        for (int offset = 1; offset <= n; ++offset) {
            int p = mod(occupied + offset);
            if (used[p] || blocked[p]) {
                included += (run + 1) / 2;
                run = 0;
            } else {
                ++run;
            }
        }
        return included >= bank_size;
    }

    // The pure-advance or detached-track shortcut only returns a positive
    // result after replaying a concrete legal sequence. The fallback is exact
    // even when this greedy construction fails.
    bool detached_witness(bool pure) {
        std::array<Positions, max_length> track{};
        std::array<std::vector<int>, max_length> read_times, move_times;
        Positions offsets{}, order{};
        std::array<int, max_length> choice{};
        int classes = 1 + *std::max_element(pattern.begin(), pattern.begin() + length);
        for (int t = 0; t < length; ++t) {
            int label = pattern[t];
            read_times[label].push_back(t);
            if (!pure && (!sticky || (t + 1 < length && pattern[t + 1] == label))) {
                choice[t] = static_cast<int>(sticky);
                move_times[label].push_back(t);
            }
        }

        for (int label = 0; label < classes; ++label) {
            int p = 0;
            SiteSet seen;
            for (int t = 0; t < length; ++t) {
                track[label][t] = p;
                if (pattern[t] == label) {
                    if (seen[mod(p - 1)] || seen[mod(p + 1)]) return false;
                    seen.set(p);
                    p = actions[p * choices + choice[t]].push[p];
                } else {
                    p = mod(p - 1);
                }
            }
        }

        std::vector<int> sticky_support;
        if (!pure && sticky)
            for (int p = 0; p < n; ++p)
                if (actions[1].push[p] != mod(p - 1)) sticky_support.push_back(p);
        const auto& support = sticky ? sticky_support : displacements;
        std::iota(order.begin(), order.begin() + classes, 0);
        std::stable_sort(order.begin(), order.begin() + classes, [&](int a, int b) {
            return read_times[a].size() > read_times[b].size();
        });
        for (int i = 1; i < classes; ++i) {
            const int label = order[i];
            const auto& own = track[label];
            SiteSet banned;
            for (int j = 0; j < i; ++j) {
                const int other = order[j], shift = offsets[other];
                const auto& peer = track[other];
                banned.set(shift);
                for (int t : read_times[label]) {
                    for (int q : read_times[other]) {
                        int reader = mod(shift + peer[q] - own[t]);
                        banned.set(mod(reader - 1));
                        banned.set(mod(reader + 1));
                    }
                }
                for (int t : move_times[label])
                    for (int p : support)
                        banned.set(mod(shift + peer[t] - own[t] - p + n));
                for (int t : move_times[other])
                    for (int p : support)
                        banned.set(mod(shift + peer[t] + p - own[t]));
            }
            int s = 0;
            while (s < n && banned[s]) ++s;
            if (s == n) return false;
            offsets[label] = s;
        }
        Positions positions = offsets;
        std::vector<int> readers;
        for (int t = 0; t < length; ++t) {
            int label = pattern[t];
            int r = mod(track[label][t] + offsets[label]);
            if (r != positions[label] || blocked[r]) throw std::runtime_error("bad detached witness");
            readers.push_back(r);
            place_reader(r, 1);
            const Action& action = actions[r * choices + choice[t]];
            for (int k = 0; k < classes; ++k) positions[k] = action.push[positions[k]];
        }
        const bool fits = fits_bank();
        for (int r : readers) place_reader(r, -1);
        return fits;
    }

    bool extend(int lo, int hi, const Positions& left, const Positions& right) {
        ++nodes;
        const int depth = hi - lo;
        if (depth + 1 == length) return fits_bank();
        const bool forward = to_right[depth], is_new = fresh[depth];
        const int t = forward ? hi + 1 : lo - 1, label = pattern[t];
        const auto& edge = forward ? right : left;
        auto test = [&](int index) {
            const auto& action = actions[index];
            const int r = action.reader;
            if (blocked[r]) return false;
            const int inner = forward ? r : action.push[r];
            if (is_new && std::find(edge.begin(), edge.end(), inner) != edge.end()) return false;

            Positions earlier = left, later = right;
            if (forward) {
                for (int k = 0; k < max_length; ++k)
                    if (right[k] >= 0) later[k] = action.push[right[k]];
                if (is_new) {
                    int p = r;
                    for (int k = hi; k >= lo; --k) p = actions[selected[k]].pull[p];
                    earlier[label] = p;
                    later[label] = action.push[r];
                }
            } else {
                for (int k = 0; k < max_length; ++k)
                    if (left[k] >= 0) earlier[k] = action.pull[left[k]];
                if (is_new) {
                    int p = inner;
                    for (int k = lo; k <= hi; ++k) p = actions[selected[k]].push[p];
                    earlier[label] = r;
                    later[label] = p;
                }
            }
            selected[t] = index;
            place_reader(r, 1);
            const bool result = extend(forward ? lo : t, forward ? t : hi, earlier, later);
            place_reader(r, -1);
            return result;
        };

        if (is_new) {
            int base = actions[selected[forward ? hi : lo]].reader;
            for (int r : reader_order[base])
                for (int s = 0; s < choices; ++s)
                    if (test(r * choices + s)) return true;
        } else if (forward) {
            for (int s = 0; s < choices; ++s)
                if (test(right[label] * choices + s)) return true;
        } else {
            for (int index : destinations[left[label]])
                if (test(index)) return true;
        }
        return false;
    }

    int front_status();

    bool possible(bool identity) {
        if (length <= bank_size && identity && detached_witness(true)) return true;
        if (length <= bank_size && independent_tracks && detached_witness(false)) return true;
        if (!rotation && project_front) {
            int grade = front_status();
            if (grade) return grade > 0;
        }
        double costs[max_length][max_length]{};
        bool directions[max_length][max_length]{}, new_labels[max_length][max_length]{};
        for (int width = length - 1; width > 0; --width) {
            for (int lo = 0; lo + width <= length; ++lo) {
                int hi = lo + width - 1;
                auto is_new = [&](int t) {
                    return std::find(pattern.begin() + lo, pattern.begin() + hi + 1, pattern[t])
                           == pattern.begin() + hi + 1;
                };
                bool rn = hi + 1 < length && is_new(hi + 1);
                bool ln = lo > 0 && is_new(lo - 1);
                double rc = 1e80, lc = 1e80;
                if (hi + 1 < length)
                    rc = (rn ? 18 : choices) * (1 + costs[lo][hi + 1]);
                if (lo > 0)
                    lc = (ln ? 20 : choices + .25) * (1 + costs[lo - 1][hi]);
                directions[lo][hi] = rc <= lc;
                new_labels[lo][hi] = rc <= lc ? rn : ln;
                costs[lo][hi] = std::min(rc, lc);
            }
        }
        int pivot = 0;
        for (int i = 1; i < length; ++i)
            if (costs[i][i] < costs[pivot][pivot]) pivot = i;
        for (int lo = pivot, hi = pivot; hi - lo + 1 < length;) {
            int depth = hi - lo;
            to_right[depth] = directions[lo][hi];
            fresh[depth] = new_labels[lo][hi];
            if (to_right[depth]) ++hi; else --lo;
        }
        const int label = pattern[pivot];
        for (int r = 0; r < (rotation ? 1 : n); ++r) {
            place_reader(r, 1);
            for (int s = 0; s < choices; ++s) {
                Positions left, right;
                left.fill(-1);
                right.fill(-1);
                const int index = r * choices + s;
                left[label] = r;
                right[label] = actions[index].push[r];
                selected[pivot] = index;
                if (extend(pivot, pivot, left, right)) {
                    place_reader(r, -1);
                    return true;
                }
            }
            place_reader(r, -1);
        }
        return false;
    }
};

#include "fm1863_front.hpp"

struct Census {
    Exact& model;
    const bool identity;
    std::unordered_set<Code> previous, forbidden;
    std::vector<Code> minimal;
    uint64_t allowed = 0;
    bool fast_fresh_end = false;

    Code suffix(int end) const {
        Positions relabel;
        relabel.fill(-1);
        int next = 0;
        Code code = 0;
        for (int i = 1; i < end; ++i) {
            int label = model.pattern[i];
            if (relabel[label] < 0) relabel[label] = next++;
            code = (code << 4) | relabel[label];
        }
        return code;
    }

    void patterns(int pos, int next, Code code) {
        if (pos < model.length) {
            for (int label = 0; label <= next; ++label) {
                model.pattern[pos] = label;
                patterns(pos + 1, std::max(next, label + 1), (code << 4) | label);
            }
            return;
        }
        if (previous.contains(code >> 4) || previous.contains(suffix(pos))) {
            forbidden.insert(code);
            return;
        }
        const auto& p = model.pattern;
        // For a single fixed shape, emitted destinations across readers form
        // a bijection. For a fresh end, at most 3*(pos-1) choices are blocked
        // by a used card or cyclic bank adjacency.
        bool fresh_end = fast_fresh_end
                         && (std::count(p.begin(), p.begin() + pos, p[0]) == 1
                             || std::count(p.begin(), p.begin() + pos, p[pos - 1]) == 1);
        if (next <= model.n && (fresh_end || model.possible(identity))) {
            ++allowed;
        } else {
            forbidden.insert(code);
            minimal.push_back(code);
        }
    }

    void run(int limit) {
        for (int length = 1; length <= limit; ++length) {
            model.length = length;
            model.nodes = allowed = 0;
            minimal.clear();
            SiteSet destinations;
            for (int r = 0; r < model.n; ++r)
                destinations.set(model.actions[r * model.choices].push[r]);
            fast_fresh_end = model.n > 3 * (length - 1)
                             && model.bank_size >= length
                             && model.bank_size <= (model.n + 2) / 3
                             && static_cast<int>(destinations.count()) == model.n;
            patterns(0, 0, 0);
            std::cout << length << ' ' << allowed << ' ' << forbidden.size() << ' '
                      << model.nodes << ' ' << minimal.size();
            // Use one flushed line per complete length.
            for (Code code : minimal) std::cout << ' ' << std::hex << code << std::dec;
            std::cout << std::endl;
            previous = std::move(forbidden);
            forbidden.clear();
        }
    }
};
}  // namespace

int main(int argc, char** argv) {
    if (argc != 9 && argc != 10) return 2;
    int limit = std::stoi(argv[3]);
    if (limit < 1 || limit > max_length) return 2;
    std::ifstream input(argv[8]);
    Exact model(std::stoi(argv[1]), std::stoi(argv[2]), std::stoi(argv[4]),
                std::stoi(argv[5]), std::stoi(argv[6]), argc == 9 || std::stoi(argv[9]), input);
    const bool identity = std::stoi(argv[7]);
    if (identity)
        for (int r = 0; r < model.n; ++r)
            for (int p = 0; p < model.n; ++p)
                if (model.actions[r * model.choices].push[p] != model.mod(p - 1))
                    throw std::runtime_error("identity shortcut needs first shape to be advance");
    Census census{model, identity, {}, {}, {}, 0, false};
    census.run(limit);
}
