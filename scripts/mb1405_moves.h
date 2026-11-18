#pragma once

#include <array>
#include <tuple>

// Unadvanced identity, directed triangle, or two reciprocal disjoint edges.
struct MoveRow {
    uint32_t code = 0;
    static constexpr int image[6][4] = {{0,1,2,3}, {1,2,0,3}, {2,0,1,3},
                                         {1,0,3,2}, {2,3,0,1}, {3,2,1,0}};
    int site(int i) const { return int((code >> (7*i)) & 127); }
    int kind() const { return int(code >> 28); }
    int size() const { return kind() == 0 ? 0 : kind() < 3 ? 3 : 4; }
    int operator[](int r) const {
        for (int i = 0; i < size(); ++i) {
            if (site(i) == r) return site(image[kind()][i]);
        }
        return r;
    }
    auto order() const {
        return std::make_tuple(size() ? site(0) : -1, site(1), site(2),
                               size() == 4 ? site(3) : -1, kind());
    }
};

template<class Mask> class MoveDomains {
    static constexpr int Max = 83;
    using Sites = std::array<Mask, Max>;
    struct Letter {
        Sites prior{}, outgoing{}, incoming{}, swaps{}, supported{};
        std::array<int, Max> degree{};
        Mask forced = 0;
        int edge_count = 0;
        uint32_t count = 0;
        bool support_ready = false, count_ready = false;
        bool restricted = false;
        std::vector<MoveRow> bank;
    };
    int n = 0;
    Mask full = 0;
    std::vector<Letter> letters;

    static Mask flag(int site) { return Mask(1) << site; }
    static int first_bit(Mask mask) {
        const uint64_t low = uint64_t(mask);
        return low ? __builtin_ctzll(low) : 64 + __builtin_ctzll(uint64_t(__uint128_t(mask) >> 64));
    }
    static int population(Mask mask) {
        return __builtin_popcountll(uint64_t(mask)) + __builtin_popcountll(uint64_t(__uint128_t(mask) >> 64));
    }
    template<class Visit> static void each(Mask mask, Visit visit) {
        for (; mask; mask &= mask - 1) visit(first_bit(mask));
    }
    Mask unadvance(Mask mask) const { return (mask >> 1) | ((mask & 1) << (n-1)); }
    Mask advance(Mask mask) const { return ((mask << 1) & full) | (mask >> (n-1)); }

    // The solver trails both permutation directions. Reconcile its current
    // forward masks after undo or a frontier jump using the same edge updates.
    void update(Letter& letter, const Mask* domain) {
        for (int u = 0; u < n; ++u) {
            if (domain[u] == letter.prior[u]) continue;
            letter.prior[u] = domain[u];
            letter.support_ready = letter.count_ready = false;
            const Mask targets = unadvance(domain[u]);
            if (targets & flag(u)) letter.forced &= ~flag(u);
            else letter.forced |= flag(u);
            const Mask next = targets & ~flag(u);
            each(letter.outgoing[u] ^ next, [&](int v) {
                const bool added = next & flag(v);
                letter.incoming[v] ^= flag(u);
                if (letter.outgoing[v] & flag(u)) {
                    letter.swaps[u] ^= flag(v);
                    letter.swaps[v] ^= flag(u);
                    const int delta = added ? 1 : -1;
                    letter.degree[u] += delta;
                    letter.degree[v] += delta;
                    letter.edge_count += delta;
                }
            });
            letter.outgoing[u] = next;
            ++changed_positions;
        }
    }
    bool matches(const Letter& letter, MoveRow row) const {
        Mask moved = 0;
        for (int j = 0; j < row.size(); ++j) {
            const int u = row.site(j);
            if (!(letter.outgoing[u] & flag(row.site(MoveRow::image[row.kind()][j])))) return false;
            moved |= flag(u);
        }
        return !(letter.forced & ~moved);
    }
    void bank_supports(Letter& letter) {
        Mask always_moved = full;
        for (auto row : letter.bank) {
            if (!matches(letter, row)) continue;
            ++letter.count;
            Mask moved = 0;
            for (int j = 0; j < row.size(); ++j) {
                const int u = row.site(j);
                moved |= flag(u);
                letter.supported[u] |= flag(row.site(MoveRow::image[row.kind()][j]));
            }
            always_moved &= moved;
        }
        if (letter.count) each(full & ~always_moved, [&](int u) { letter.supported[u] |= flag(u); });
    }
    bool dense_supports(Letter& letter) {
        if (letter.forced) return false;
        int min_in = n, min_out = n;
        for (int u = 0; u < n; ++u) {
            min_out = std::min(min_out, population(letter.outgoing[u]));
            min_in = std::min(min_in, population(letter.incoming[u]));
        }
        if (min_in + min_out <= n) return false;
        // Every arc has a directed triangle by the pigeonhole principle.
        for (int u = 0; u < n; ++u) letter.supported[u] = letter.outgoing[u] | flag(u);
        return true;
    }
    int swap_partners(const Letter& letter, int u, int v, Mask missing) const {
        const Mask endpoints = flag(u) | flag(v);
        if (!missing) return letter.edge_count - letter.degree[u] - letter.degree[v] + 1;
        const int w = first_bit(missing);
        missing &= missing - 1;
        if (!missing) return population(letter.swaps[w] & ~endpoints);
        return !(missing & (missing-1)) && bool(letter.swaps[w] & missing);
    }
    void graph_supports(Letter& letter, bool need_count) {
        if (!need_count && dense_supports(letter)) return;
        const int required = population(letter.forced);
        uint32_t total = required == 0;
        std::array<uint32_t, Max> moved{};
        if (required <= 4) {
            const bool all_pairs_supported = !required && letter.edge_count > 2*n-3;
            if (all_pairs_supported) {
                letter.supported = letter.swaps;
                if (need_count) {
                    const int edges = letter.edge_count;
                    int pairs = edges * (edges-1) / 2;
                    for (int u = 0; u < n; ++u) pairs -= letter.degree[u] * (letter.degree[u]-1) / 2;
                    total += pairs;
                }
            } else {
                uint32_t swap_sum = 0;
                Mask lower = 0;
                for (int u = 0; u < n; ++u) {
                    lower |= flag(u);
                    Mask candidates = letter.swaps[u] & ~lower;
                    if (required >= 3 && !(letter.forced & flag(u))) candidates &= letter.forced;
                    each(candidates, [&](int v) {
                        const int partners = swap_partners(letter, u, v, letter.forced & ~(flag(u) | flag(v)));
                        if (!partners) return;
                        letter.supported[u] |= flag(v);
                        letter.supported[v] |= flag(u);
                        swap_sum += partners;
                        moved[u] += partners;
                        moved[v] += partners;
                    });
                }
                total += swap_sum / 2;
            }
        }
        if (required <= 3) {
            uint32_t arc_sum = 0;
            for (int u = 0; u < n; ++u) {
                Mask options = letter.outgoing[u];
                if (!required && !need_count) options &= ~letter.supported[u];
                if (required >= 2 && !(letter.forced & flag(u))) options &= letter.forced;
                each(options, [&](int v) {
                    const Mask missing = letter.forced & ~(flag(u) | flag(v));
                    if (missing & (missing-1)) return;
                    Mask closes = letter.outgoing[v] & letter.incoming[u];
                    if (missing) closes &= missing;
                    if (!closes) return;
                    letter.supported[u] |= flag(v);
                    if (required || need_count) {
                        const int count = population(closes);
                        arc_sum += count;
                        moved[u] += count;
                    }
                });
            }
            total += arc_sum / 3;
        }
        letter.count = total;
        for (int u = 0; u < n; ++u) {
            if (!required || total > moved[u]) letter.supported[u] |= flag(u);
        }
    }

public:
    uint64_t changed_positions = 0;
    uint32_t universe = 0;

    void build(int cards, int alphabet) {
        n = cards;
        full = flag(n)-1;
        const uint64_t k = n;
        universe = uint32_t(1 + (n >= 3 ? k*(k-1)*(k-2)/3 : 0)
                              + (n >= 4 ? k*(k-1)*(k-2)*(k-3)/8 : 0));
        letters.resize(alphabet);
        restrict_bank(0, {MoveRow{}});
        for (auto& letter : letters) letter.forced = full;
    }
    void restrict_bank(int x, std::vector<MoveRow> rows) {
        std::sort(rows.begin(), rows.end(), [](MoveRow a, MoveRow b) { return a.order() < b.order(); });
        rows.erase(std::unique(rows.begin(), rows.end(), [](MoveRow a, MoveRow b) { return a.code == b.code; }), rows.end());
        auto& letter = letters[x];
        letter.restricted = true;
        letter.bank = std::move(rows);
        letter.support_ready = letter.count_ready = false;
    }
    void sync(int x, const Mask* domain, bool need_count = false) {
        auto& letter = letters[x];
        update(letter, domain);
        if (letter.support_ready && (!need_count || letter.count_ready)) return;
        letter.supported.fill(0);
        letter.count = 0;
        if (letter.restricted) bank_supports(letter);
        else graph_supports(letter, need_count);
        letter.support_ready = true;
        letter.count_ready = need_count || letter.restricted;
    }
    Mask support(int x, int site) const { return advance(letters[x].supported[site]); }
    uint32_t count(int x) const { return letters[x].count; }

    // Enumerate supported moves from graph edges rather than scanning the
    // complete site-tuple catalogue. Each orientation and pairing occurs once.
    template<class Visit> void for_each_supported_row(int x, Visit visit) const {
        const auto& letter = letters[x];
        if (letter.restricted) {
            for (auto row : letter.bank) if (matches(letter, row)) visit(row);
            return;
        }
        const int required = population(letter.forced);
        if (!required) visit(MoveRow{});
        if (required > 4) return;
        Mask lower = 0;
        for (int u = 0; u < n; ++u) {
            lower |= flag(u);
            const Mask above = full & ~lower;
            if (letter.forced & (lower & ~flag(u))) break;
            if (required <= 3) each(letter.outgoing[u] & above, [&](int v) {
                const Mask missing = letter.forced & ~(flag(u) | flag(v));
                if (missing & (missing - 1)) return;
                Mask closes = letter.outgoing[v] & letter.incoming[u] & above;
                if (missing) closes &= missing;
                each(closes, [&](int w) {
                    const auto kind = v < w ? 1u : 2u;
                    const uint32_t code = u | (min(v, w) << 7) | (max(v, w) << 14);
                    visit(MoveRow{code | (kind << 28)});
                });
            });
            each(letter.swaps[u] & above, [&](int v) {
                const Mask missing = letter.forced & ~(flag(u) | flag(v));
                if (!swap_partners(letter, u, v, missing)) return;
                const int unmet = population(missing);
                Mask starts = above & ~flag(v);
                if (unmet == 2) starts &= missing & ~(missing & (missing - 1));
                each(starts, [&](int w) {
                    const Mask left = missing & ~flag(w);
                    if (left & (left - 1)) return;
                    Mask ends = letter.swaps[w] & above & ~flag(v) & ~(flag(w + 1) - 1);
                    if (left) ends &= left;
                    each(ends, [&](int z) {
                        const int second = std::min(v, w);
                        const int fourth = std::max(v, z);
                        const int third = v + w + z - second - fourth;
                        const uint32_t kind = 3 + (v > w) + (v > z);
                        const uint32_t code = u | (second << 7) | (third << 14) | (fourth << 21);
                        visit(MoveRow{code | (kind << 28)});
                    });
                });
            });
        }
    }

    // Generate rows only for a certificate or an explicit small-row audit.
    // The identity, site tuple and orientation order matches step 1397.
    template<class Visit> bool visit_rows(int x, Visit visit) const {
        const auto& letter = letters[x];
        if (letter.restricted) {
            for (auto row : letter.bank) if (matches(letter, row) && visit(row)) return true;
            return false;
        }
        if (!letter.forced && visit({})) return true;
        for (int u = 0; u < n; ++u) for (int v = u+1; v < n; ++v) for (int w = v+1; w < n; ++w) {
            const Mask sites = flag(u) | flag(v) | flag(w);
            const uint32_t code = u | (v<<7) | (w<<14);
            if (!(letter.forced & ~sites)) {
                for (unsigned kind = 1; kind <= 2; ++kind) {
                    const MoveRow row{code | (kind<<28)};
                    if (matches(letter, row) && visit(row)) return true;
                }
            }
            if (letter.forced & ~(sites | (full & ~(flag(w+1)-1)))) continue;
            for (int z = w+1; z < n; ++z) {
                if (letter.forced & ~(sites | flag(z))) continue;
                for (unsigned kind = 3; kind <= 5; ++kind) {
                    const MoveRow row{code | (uint32_t(z)<<21) | (kind<<28)};
                    if (matches(letter, row) && visit(row)) return true;
                }
            }
        }
        return false;
    }
    MoveRow first(int x) const {
        MoveRow row;
        if (!visit_rows(x, [&](MoveRow found) { row = found; return true; })) {
            throw std::runtime_error("no canonical legal move");
        }
        return row;
    }
};
