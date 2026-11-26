// Exact fixed-shape window decisions for the Noita Eye puzzle.
#include <algorithm>
#include <array>
#include <cstdint>
#include <numeric>
#include <vector>

namespace {
constexpr int max_cards = 83, max_width = 12;
using Positions = std::array<int, max_width>;

struct Set {
    uint64_t low = 0, high = 0;
    bool has(int p) const {
        return p < 64 ? (low >> p) & 1 : (high >> (p - 64)) & 1;
    }
    void add(int p) {
        if (p < 64) low |= uint64_t{1} << p;
        else high |= uint64_t{1} << (p - 64);
    }
};

struct Matcher {
    int n, bank;
    int shape[7];
    uint8_t push[max_cards][max_cards]{}, pull[max_cards][max_cards]{};
    int forward_reader[max_cards]{}, back_reader[max_cards]{};
    Set neighbor[max_cards]{};
    int order[max_cards][max_cards]{};
    int pattern[max_width]{};
    int selected[max_width]{};
    bool right[max_width]{}, fresh[max_width]{};
    uint64_t work = 0, cap = 0;
    bool capped = false;
    int length = 0;
    std::vector<Set>* witnesses = nullptr;
    unsigned witness_cap = 0;

    int mod(int x) const { return (x + 2 * n) % n; }

    Matcher(int cards, int sites, const int* image) : n(cards), bank(sites) {
        std::copy_n(image, 7, shape);
        for (int r = 0; r < n; ++r) {
            neighbor[r].add(mod(r - 1));
            neighbor[r].add(mod(r + 1));
            for (int p = 0; p < n; ++p) {
                int relative = mod(p - r + 3) - 3;
                int new_offset = relative <= 3 ? shape[relative + 3] : relative;
                int dest = mod(r - 1 + new_offset);
                push[r][p] = dest;
                pull[r][dest] = p;
            }
            forward_reader[r] = push[r][r];
            back_reader[forward_reader[r]] = r;
            for (int i = 0; i < n; ++i) {
                int distance = i % 2 ? -(i + 1) / 2 : i / 2;
                order[r][i] = mod(r + distance);
            }
        }
    }

    bool fits(Set used, int count) const {
        if (count > bank) return false;
        if (bank <= (n + 2) / 3 || count == bank) return true;
        int first = 0;
        while (!used.has(first)) ++first;
        int run = 0, room = count;
        for (int d = 1; d <= n; ++d) {
            int p = mod(first + d);
            if (used.has(p) || used.has(mod(p - 1)) || used.has(mod(p + 1))) {
                room += (run + 1) / 2;
                run = 0;
            } else {
                ++run;
            }
        }
        return room >= bank;
    }

    // Endpoint singleton removal is exact: after removing that read,
    // each of the other reads bars at most two readers, and each tracked
    // identity bars one. Reverse emission has the same bijective property.
    int strip_singleton_ends(int first, int end) {
        while (end - first > 1 && bank >= end - first && n > 3 * (end - first - 1)
               && bank <= (n + 2) / 3) {
            if (std::count(pattern + first, pattern + end, pattern[first]) == 1) ++first;
            else if (std::count(pattern + first, pattern + end, pattern[end - 1]) == 1) --end;
            else break;
        }
        length = end - first;
        int labels[max_width];
        std::fill_n(labels, max_width, -1);
        int classes = 0;
        for (int i = 0; i < length; ++i) {
            int label = pattern[i + first];
            if (labels[label] < 0) labels[label] = classes++;
            pattern[i] = labels[label];
        }
        return classes;
    }

    // Positive shortcut only. Build translated individual tracks; avoid
    // moving any peer card at each read. Then replay all the tracks.
    bool detached(int classes) const {
        int track[max_width][max_width]{};
        int offsets[max_width]{};
        std::array<int, max_width> labels{}, frequencies{};
        std::iota(labels.begin(), labels.end(), 0);
        for (int t = 0; t < length; ++t) ++frequencies[pattern[t]];
        std::sort(labels.begin(), labels.begin() + classes, [&](int a, int b) {
            return frequencies[a] > frequencies[b];
        });
        for (int a = 0; a < classes; ++a) {
            int p = 0;
            Set blocked;
            for (int t = 0; t < length; ++t) {
                track[a][t] = p;
                if (pattern[t] == a) {
                    if (blocked.has(p)) return false;
                    blocked.add(mod(p - 1));
                    blocked.add(mod(p + 1));
                    p = forward_reader[p];
                } else {
                    p = mod(p - 1);
                }
            }
        }
        for (int i = 1; i < classes; ++i) {
            int a = labels[i];
            Set banned;
            for (int j = 0; j < i; ++j) {
                const int b = labels[j], offset = offsets[b];
                banned.add(offset); // Initial identities must be distinct.
                for (int t = 0; t < length; ++t) {
                    if (pattern[t] == a) {
                        const int delta = offset + track[b][t] - track[a][t];
                        for (int u = 0; u < length; ++u) {
                            if (pattern[u] != b) continue;
                            int read_delta = offset + track[b][u] - track[a][t];
                            banned.add(mod(read_delta - 1));
                            banned.add(mod(read_delta + 1));
                        }
                        for (int d = -3; d <= 3; ++d)
                            if (shape[d + 3] != d) banned.add(mod(delta - d));
                    } else if (pattern[t] == b) {
                        const int delta = offset + track[b][t] - track[a][t];
                        for (int d = -3; d <= 3; ++d)
                            if (shape[d + 3] != d) banned.add(mod(delta + d));
                    }
                }
            }
            int offset = 0;
            while (offset < n && banned.has(offset)) ++offset;
            if (offset == n) return false;
            offsets[a] = offset;
        }
        Set readers, blocked;
        int used = 0;
        for (int t = 0; t < length; ++t) {
            int a = pattern[t], r = mod(offsets[a] + track[a][t]);
            if (blocked.has(r)) return false;
            if (!readers.has(r)) {
                readers.add(r);
                ++used;
                blocked.add(mod(r - 1));
                blocked.add(mod(r + 1));
            }
            for (int b = 0; b < classes; ++b) {
                int p = mod(offsets[b] + track[b][t]);
                if (a != b && p == r) return false;
                if (t + 1 < length && push[r][p] != mod(offsets[b] + track[b][t + 1]))
                    return false;
            }
        }
        return fits(readers, used);
    }

    bool discover(int lo, int hi, Positions left, Positions far, int classes, Set used,
                  Set blocked, int count) {
        int depth = hi - lo;
        if (depth + 1 == length) {
            if (!fits(used, count)) return false;
            if (witnesses == nullptr) return true;
            if (witnesses->size() == witness_cap) capped = true;
            else witnesses->push_back(used);
            return false;
        }
        bool forward = right[depth], is_new = fresh[depth];
        int t = forward ? hi + 1 : lo - 1, label = pattern[t];
        const Positions& inner = forward ? far : left;
        auto test = [&](int r) {
            if (++work > cap) {
                capped = true;
                return false;
            }
            if (blocked.has(r) || (count == bank && !used.has(r))) return false;
            int position = forward ? r : forward_reader[r];
            if (is_new && std::find(inner.begin(), inner.begin() + classes, position)
                          != inner.begin() + classes) return false;
            Positions before = left, after = far;
            if (forward) {
                for (int k = 0; k < classes; ++k)
                    if (far[k] >= 0) after[k] = push[r][far[k]];
                if (is_new) {
                    int p = position;
                    for (int k = hi; k >= lo; --k) p = pull[selected[k]][p];
                    before[label] = p;
                    after[label] = forward_reader[r];
                }
            } else {
                for (int k = 0; k < classes; ++k)
                    if (left[k] >= 0) before[k] = pull[r][left[k]];
                if (is_new) {
                    int p = position;
                    for (int k = lo; k <= hi; ++k) p = push[selected[k]][p];
                    before[label] = r;
                    after[label] = p;
                }
            }
            selected[t] = r;
            Set next_used = used, next_blocked = blocked;
            next_used.add(r);
            next_blocked.low |= neighbor[r].low;
            next_blocked.high |= neighbor[r].high;
            return discover(forward ? lo : t, forward ? t : hi, before, after, classes,
                            next_used, next_blocked, count + !used.has(r));
        };
        if (!is_new) return test(forward ? far[label] : back_reader[left[label]]);
        int previous = selected[forward ? hi : lo];
        // Detached placements first for long mostly distinct patterns.
        for (int i = 0; i < n && !capped; ++i)
            if (test(order[previous][(i + n / 4) % n])) return true;
        return false;
    }

    int possible(const uint8_t* word, int width, uint64_t allowance) {
        std::copy_n(word, width, pattern);
        work = 0;
        capped = false;
        cap = allowance;
        int classes = strip_singleton_ends(0, width);
        if (witnesses == nullptr && (length == 1 || detached(classes))) return 1;

        double costs[max_width][max_width]{};
        bool directions[max_width][max_width]{}, new_labels[max_width][max_width]{};
        for (int span = length - 1; span > 0; --span) {
            for (int lo = 0; lo + span <= length; ++lo) {
                int hi = lo + span - 1;
                auto is_new = [&](int t) {
                    return std::find(pattern + lo, pattern + hi + 1, pattern[t]) == pattern + hi + 1;
                };
                bool rn = hi + 1 < length && is_new(hi + 1);
                bool ln = lo > 0 && is_new(lo - 1);
                double rc = 1e50, lc = 1e50;
                if (hi + 1 < length) rc = (rn ? 18 : 1) * (1 + costs[lo][hi + 1]);
                if (lo > 0) lc = (ln ? 20 : 1) * (1 + costs[lo - 1][hi]);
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
            right[depth] = directions[lo][hi];
            fresh[depth] = new_labels[lo][hi];
            if (right[depth]) ++hi;
            else --lo;
        }
        Positions left, far;
        left.fill(-1);
        far.fill(-1);
        left[pattern[pivot]] = selected[pivot] = 0;
        far[pattern[pivot]] = forward_reader[0];
        Set used;
        used.add(0);
        bool result = discover(pivot, pivot, left, far, classes, used, neighbor[0], 1);
        return capped ? -1 : result;
    }
};

void physical(int n, const int* shape, int r, int* deck) {
    std::rotate(deck, deck + 1, deck + n);
    int lifted[7];
    for (int i = 0; i < 7; ++i) lifted[i] = deck[(r - 4 + i + n) % n];
    for (int i = 0; i < 7; ++i) deck[(r - 1 + shape[i] + n) % n] = lifted[i];
}

int code3(int a, int b, int c) {
    if (a == b) return c == a ? 0 : 1;
    return c == a ? 2 : c == b ? 3 : 4;
}

int short_tracks(const Matcher& model) {
    int mask = 0;
    for (int r = 0; r < model.n; ++r) {
        if (model.neighbor[0].has(r)) continue;
        int second = model.pull[0][r];
        for (int s = 0; s < model.n; ++s) {
            if (model.neighbor[0].has(s) || model.neighbor[r].has(s)) continue;
            Set sites;
            sites.add(0);
            sites.add(r);
            sites.add(s);
            int count = 1 + (r != 0) + (s != 0 && s != r);
            if (!model.fits(sites, count)) continue;
            int third = model.pull[0][model.pull[r][s]];
            mask |= 1 << code3(0, second, third);
        }
    }
    return mask;
}
}  // namespace

extern "C" {
Matcher* s4_new(int n, int bank, const int* shape) { return new Matcher(n, bank, shape); }
void s4_free(Matcher* model) { delete model; }
int s4_possible(Matcher* model, const uint8_t* values, int length, uint64_t cap, uint64_t* work) {
    int result = model->possible(values, length, cap);
    *work = model->work;
    return result;
}
int s4_short(const Matcher* model) { return short_tracks(*model); }

int s4_supports(Matcher* model, const uint8_t* values, int length, uint64_t node_cap,
                uint64_t* packed, unsigned limit) {
    std::vector<Set> witnesses;
    model->witnesses = &witnesses;
    model->witness_cap = limit;
    model->possible(values, length, node_cap);
    model->witnesses = nullptr;
    if (model->capped) return -1;
    for (unsigned i = 0; i < witnesses.size(); ++i) {
        packed[2 * i] = witnesses[i].low;
        packed[2 * i + 1] = witnesses[i].high;
    }
    return static_cast<int>(witnesses.size());
}


int s4_brute(int n, int k, const int* shape, uint64_t* branches) {
    int mask = 0;
    *branches = 0;
    int initial[max_cards];
    std::iota(initial, initial + n, 0);
    for (unsigned bank = 1; bank < (1u << n); bank += 2) {
        if (__builtin_popcount(bank) != k || (bank & (bank << 1)) || (bank >> (n - 1))) continue;
        int first[max_cards];
        std::copy_n(initial, n, first);
        physical(n, shape, 0, first);
        for (int r = 0; r < n; ++r) {
            if (!(bank & (1u << r))) continue;
            int second[max_cards];
            std::copy_n(first, n, second);
            physical(n, shape, r, second);
            for (int s = 0; s < n; ++s) {
                if (!(bank & (1u << s))) continue;
                mask |= 1 << code3(0, first[r], second[s]);
                ++*branches;
            }
        }
    }
    return mask;
}

int s4_plant(Matcher* model, const uint8_t* text, uint8_t* glyphs, int length,
             const uint8_t* reset, const uint8_t* readers) {
    int n = model->n;
    int deck[max_cards], positions[max_cards], letter[max_cards];
    std::fill_n(letter, n, -1);
    for (int a = 0; a < model->bank; ++a) letter[readers[a]] = a;
    for (int p = 0; p < n; ++p) {
        deck[p] = reset[p];
        positions[reset[p]] = p;
    }
    for (int t = 0; t < length; ++t) {
        int r = readers[text[t]];
        glyphs[t] = deck[r];
        physical(n, model->shape, r, deck);
    }
    for (int t = 0; t < length; ++t) {
        int r = positions[glyphs[t]];
        if (letter[r] != text[t]) return 0;
        for (int p = 0; p < n; ++p) positions[p] = model->push[r][positions[p]];
    }
    return 1;
}
}

extern "C" int s4_brute_word(int n, int k, const int* shape, const uint8_t* word, int width) {
    for (unsigned bank = 1; bank < (1u << n); bank += 2) {
        if (__builtin_popcount(bank) != k || (bank & (bank << 1)) || (bank >> (n - 1))) continue;
        int initial[max_cards], names[max_width];
        std::iota(initial, initial + n, 0);
        std::fill_n(names, max_width, -1);
        names[0] = 0;
        physical(n, shape, 0, initial);
        auto search = [&](auto& self, int t, const int* deck) -> bool {
            if (t == width) return true;
            for (int r = 0; r < n; ++r) {
                if (!(bank & (1u << r))) continue;
                int label = word[t], glyph = deck[r], old = names[label];
                if (old >= 0 ? glyph != old
                             : std::find(names, names + max_width, glyph) != names + max_width)
                    continue;
                int next[max_cards];
                std::copy_n(deck, n, next);
                physical(n, shape, r, next);
                names[label] = glyph;
                if (self(self, t + 1, next)) return true;
                names[label] = old;
            }
            return false;
        };
        if (search(search, 1, initial)) return 1;
    }
    return 0;
}
