// Necessary conditions for copied windows in the Separator practice puzzle.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <ctime>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <pthread/qos.h>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using Mask = __uint128_t;
using GlyphPair = std::pair<int, int>;

constexpr Mask bit(int slot) { return Mask{1} << slot; }
bool single(Mask sites) { return sites && !(sites & (sites - 1)); }
int first(Mask sites) {
    return uint64_t(sites) ? std::countr_zero(uint64_t(sites))
                          : 64 + std::countr_zero(uint64_t(sites >> 64));
}
int count(Mask sites) {
    return std::popcount(uint64_t(sites)) + std::popcount(uint64_t(sites >> 64));
}
double seconds(clockid_t clock) { return clock_gettime_nsec_np(clock) * 1e-9; }

struct Components {
    std::vector<int> parent, size;
    explicit Components(int total = 0) : parent(total), size(total, 1) {
        std::iota(parent.begin(), parent.end(), 0);
    }
    int root(int cell) {
        while (cell != parent[cell]) {
            parent[cell] = parent[parent[cell]];
            cell = parent[cell];
        }
        return cell;
    }
    bool join(int a, int b) {
        a = root(a);
        b = root(b);
        if (a == b) return false;
        if (size[a] < size[b]) std::swap(a, b);
        parent[b] = a;
        size[a] += size[b];
        return true;
    }
};

struct Window {
    int left, start, right, other, width;
    std::vector<GlyphPair> arrows;
};
struct Read { int slot, flag; };
struct Transition { int old_deck, new_deck, flag; };
struct Query { Mask space_sites; std::string flags; };

struct Sheet {
    int n = 0, readers = 0, low = 0, high = 0, cells = 0, decks = 0;
    bool supplied = false, valid_chart = true;
    Mask all = 0, moved = 0;
    std::vector<std::vector<int>> ciphertext, state;
    std::vector<int> pull, push, offset, flag_root;
    std::vector<Window> windows;
    std::vector<std::vector<int>> nodes;
    std::vector<std::pair<int, int>> visible;
    std::vector<Transition> steps;
    Components slots;

    Mask back(Mask mask) const { return (mask >> 1) | ((mask & 1) << (n - 1)); }
    Mask ahead(Mask mask) const { return ((mask << 1) & all) | (mask >> (n - 1)); }
    Mask near(Mask mask) const { return back(mask) | ahead(mask); }
    int card(int body, int t, int glyph) const { return n * state[body][t] + glyph; }
    int flag(int body, int t) const { return flag_root[offset[body] + t]; }
    int next_space(int site) const { return push[(site + n - 1) % n]; }

    explicit Sheet(int cards) : n(cards) {
        int bodies, ties, known_move;
        std::cin >> readers >> low >> high >> known_move >> bodies >> ties;
        if (n < 4 || n > 127 || readers < 1 || readers > n / 2 || low < 2 || high > n ||
            high < low || bodies < 1 || bodies > 30 || ties < 0 || ties > 200)
            throw std::runtime_error("sheet dimensions");
        supplied = known_move;
        all = bit(n) - 1;
        if (supplied) {
            pull.resize(n);
            push.assign(n, -1);
            for (int dst = 0; dst < n; ++dst) {
                int& src = pull[dst];
                std::cin >> src;
                if (src < 0 || src >= n || push[src] >= 0) throw std::runtime_error("move row");
                push[src] = dst;
                if (src != dst) moved |= bit(src);
            }
            if (count(moved) < low || count(moved) > high) throw std::runtime_error("move support");
        }

        ciphertext.resize(bodies);
        state.resize(bodies);
        offset.resize(bodies);
        for (int b = 0; b < bodies; ++b) {
            int length;
            std::cin >> length;
            if (length < 1 || length > 1500) throw std::runtime_error("body length");
            offset[b] = cells;
            cells += length;
            ciphertext[b].resize(length);
            state[b].resize(length + 1);
            for (int& glyph : ciphertext[b]) {
                std::cin >> glyph;
                if (glyph < 0 || glyph >= n) throw std::runtime_error("glyph");
            }
        }

        // Identical emitted prefixes use the same reset history. A fork's
        // pre-read deck is shared even though its current glyphs differ.
        Components flags(cells);
        decks = 1;
        for (int b = 0; b < bodies; ++b) {
            for (int t = 1; t < int(state[b].size()); ++t) {
                for (int earlier = 0; earlier < b; ++earlier) {
                    if (t < int(state[earlier].size()) && state[b][t - 1] == state[earlier][t - 1] &&
                        ciphertext[b][t - 1] == ciphertext[earlier][t - 1]) {
                        state[b][t] = state[earlier][t];
                        flags.join(offset[b] + t - 1, offset[earlier] + t - 1);
                        break;
                    }
                }
                if (!state[b][t]) state[b][t] = decks++;
            }
        }

        std::vector<bool> visible_read(cells);
        for (int w = 0; w < ties; ++w) {
            Window window{};
            auto& [a, s, b, t, width, arrows] = window;
            std::cin >> a >> s >> b >> t >> width;
            if (a < 0 || a >= bodies || b < 0 || b >= bodies || s < 0 || t < 0 || width < 1 ||
                s + width > int(ciphertext[a].size()) || t + width > int(ciphertext[b].size()))
                throw std::runtime_error("window extent");
            for (int k = 0; k < width; ++k) {
                const int x = offset[a] + s + k, y = offset[b] + t + k;
                flags.join(x, y);
                visible_read[x] = visible_read[y] = true;
                arrows.emplace_back(ciphertext[a][s + k], ciphertext[b][t + k]);
            }
            std::sort(arrows.begin(), arrows.end());
            arrows.erase(std::unique(arrows.begin(), arrows.end()), arrows.end());
            windows.push_back(std::move(window));
        }
        flag_root.resize(cells);
        for (int i = 0; i < cells; ++i) flag_root[i] = flags.root(i);

        std::vector<bool> seen_deck(decks);
        for (int b = 0; b < bodies; ++b) {
            for (int t = 0; t < int(ciphertext[b].size()); ++t) {
                const int next = state[b][t + 1];
                if (!seen_deck[next]) {
                    steps.push_back({state[b][t] * n, next * n, flag(b, t)});
                    seen_deck[next] = true;
                }
                if (visible_read[offset[b] + t]) visible.emplace_back(b, t);
            }
        }

        int length;
        std::cin >> length;
        nodes.resize(length);
        for (auto& node : nodes) {
            int members;
            std::cin >> members;
            for (int k = 0; k < members; ++k) {
                int b, t;
                std::cin >> b >> t;
                node.insert(node.end(), {b, t});
            }
        }
        if (!std::cin) throw std::runtime_error("sheet input");
        build_chart();
    }

    bool unite(Components& equal, const Window& w, int k, int a, int b) const {
        return equal.join(card(w.left, w.start + k, a), card(w.right, w.other + k, b));
    }

    // All arrows of one chart apply at every boundary. If overlapping charts
    // imply another arrow, lift it across that same chart too.
    void build_chart() {
        slots = Components(decks * n);
        bool changed = true;
        std::vector<int> at(decks * n, -1);
        while (changed && valid_chart) {
            changed = false;
            for (const auto& w : windows)
                for (int k = 0; k <= w.width; ++k)
                    for (auto [a, b] : w.arrows) changed |= unite(slots, w, k, a, b);
            std::fill(at.begin(), at.end(), -1);
            std::vector<int> seen(decks * n, -1);
            for (int p = 0; p < decks * n; ++p) {
                const int r = slots.root(p), deck = p / n;
                at[p] = r;
                if (seen[r] == deck) {
                    valid_chart = false;
                    return;
                }
                seen[r] = deck;
            }
            std::vector<int> left(decks * n, -1);
            for (auto& w : windows) {
                const auto prior = w.arrows.size();
                for (int k = 0; k <= w.width; ++k) {
                    const int a = card(w.left, w.start + k, 0), b = card(w.right, w.other + k, 0);
                    for (int g = 0; g < n; ++g) left[at[a + g]] = g;
                    for (int g = 0; g < n; ++g)
                        if (const int source = left[at[b + g]]; source >= 0)
                            w.arrows.emplace_back(source, g);
                    for (int g = 0; g < n; ++g) left[at[a + g]] = -1;
                }
                std::sort(w.arrows.begin(), w.arrows.end());
                w.arrows.erase(std::unique(w.arrows.begin(), w.arrows.end()), w.arrows.end());
                changed |= w.arrows.size() != prior;
            }
        }
    }

    bool bank_fits(Mask required, Mask forbidden) const {
        if ((required & forbidden) || (required & ahead(required)) || count(required) > readers)
            return false;
        // required includes the candidate separator, cutting the free cycle.
        Mask free = all & ~(required | near(required) | forbidden);
        if (const int anchor = first(required); anchor)
            free = (free >> anchor) | ((free << (n - anchor)) & all);
        int capacity = count(required);
        while (capacity < readers && free) {
            const Mask left = free & -free;
            free &= ~(left | (left << 1));
            ++capacity;
        }
        return capacity >= readers;
    }
};

struct Propagation {
    const Sheet& sheet;
    const double start = seconds(CLOCK_PROCESS_CPUTIME_ID), deadline, cap;
    std::vector<int> flags, alias;
    std::vector<Mask> domains, push, pull;
    std::vector<Read> reads;
    Mask space, required = 0;
    bool changed = false;
    int passes = 0;

    Propagation(const Sheet& s, const Query& q, double until, double limit)
        : sheet(s), deadline(until), cap(limit), flags(s.cells, 3), alias(s.decks * s.n),
          domains(s.decks * s.n, s.all), push(s.n, s.all), pull(s.n, s.all),
          space(s.supplied ? q.space_sites : 1) {}

    bool over() const {
        return seconds(CLOCK_PROCESS_CPUTIME_ID) - start >= cap ||
               seconds(CLOCK_UPTIME_RAW) >= deadline;
    }
    template<class T> void restrict(T& old, T allowed) {
        if ((old & allowed) != old) {
            old &= allowed;
            changed = true;
        }
    }
    bool same_action(int a, int b) const {
        return a == b || (flags[a] == flags[b] && flags[a] != 3);
    }

    bool set_prefix(const Query& query) {
        for (int i = 0; i < int(query.flags.size()); ++i) {
            const auto& node = sheet.nodes.at(i);
            const int choice = 1 << (query.flags[i] - '0');
            for (size_t k = 0; k < node.size(); k += 2) {
                const int b = node[k], t = node[k + 1];
                int& flag = flags[sheet.flag(b, t)];
                flag &= choice;
                if (!flag) return false;
                reads.push_back({sheet.card(b, t, sheet.ciphertext[b][t]), sheet.flag(b, t)});
            }
        }
        return true;
    }

    void position_aliases() {
        Components equal = sheet.slots;
        for (const auto& w : sheet.windows) {
            const int left = int(sheet.ciphertext[w.left].size());
            const int right = int(sheet.ciphertext[w.right].size());
            for (int k = -1; w.start + k >= 0 && w.other + k >= 0; --k) {
                if (!same_action(sheet.flag(w.left, w.start + k), sheet.flag(w.right, w.other + k)))
                    break;
                for (auto [a, b] : w.arrows) sheet.unite(equal, w, k, a, b);
            }
            for (int k = w.width; w.start + k < left && w.other + k < right; ++k) {
                if (!same_action(sheet.flag(w.left, w.start + k), sheet.flag(w.right, w.other + k)))
                    break;
                for (auto [a, b] : w.arrows) sheet.unite(equal, w, k + 1, a, b);
            }
        }
        for (int i = 0; i < int(alias.size()); ++i) alias[i] = equal.root(i);
        for (auto [b, t] : sheet.visible)
            reads.push_back({sheet.card(b, t, sheet.ciphertext[b][t]), sheet.flag(b, t)});
        for (auto& read : reads) read.slot = alias[read.slot];
    }

    bool injective() {
        std::vector<int> seen(alias.size(), -1);
        for (int start_deck = 0; start_deck < int(alias.size()); start_deck += sheet.n) {
            Mask occupied = 0, available = 0;
            for (int g = 0; g < sheet.n; ++g) {
                const int r = alias[start_deck + g];
                if (seen[r] == start_deck) return false;
                seen[r] = start_deck;
                const Mask mask = domains[r];
                if (single(mask)) {
                    if (occupied & mask) return false;
                    occupied |= mask;
                }
                available |= mask;
            }
            if (available != sheet.all) return false;
            if (!occupied) continue;
            for (int g = 0; g < sheet.n; ++g) {
                Mask& mask = domains[alias[start_deck + g]];
                if (!single(mask)) restrict(mask, sheet.all ^ occupied);
                if (!mask) return false;
            }
        }
        return true;
    }

    bool bank() {
        for (auto [p, f] : reads) {
            Mask& d = domains[p];
            if (flags[f] == 2) {
                restrict(space, d);
                restrict(d, space);
            } else if (!(d & space)) {
                restrict(flags[f], 1);
            }
            if (single(space)) {
                if (flags[f] == 1) restrict(d, sheet.all ^ space);
                if (d == space) restrict(flags[f], 2);
            }
            if (!d || !flags[f] || !space) return false;
            if (single(d) && !(required & d)) {
                required |= d;
                changed = true;
            }
        }
        const Mask unknown_forbidden = !sheet.supplied && single(push.back()) ? push.back() : 0;
        Mask surviving = 0, bank_union = 0;
        for (Mask sites = space; sites; sites &= sites - 1) {
            const int s = first(sites);
            const Mask pinned = required | bit(s);
            const Mask forbidden = sheet.supplied ? bit(sheet.next_space(s)) : unknown_forbidden;
            if (!sheet.bank_fits(pinned, forbidden)) continue;
            surviving |= bit(s);
            bank_union |= count(pinned) == sheet.readers ? pinned : sheet.all & ~(sheet.near(pinned) | forbidden);
            if (bank_union == sheet.all && !sheet.supplied) break;
        }
        restrict(space, surviving);
        if (!space) return false;
        if (!sheet.supplied) restrict(push.back(), sheet.all ^ (required | space));
        for (auto [p, f] : reads) {
            restrict(domains[p], bank_union);
            if (!domains[p]) return false;
        }
        return true;
    }

    // Given a concrete move, only the moved sites require explicit lookup.
    Mask fixed_image(Mask from, bool inverse) const {
        if (from == sheet.all) return from;
        const auto& map = inverse ? sheet.pull : sheet.push;
        Mask result = from & ~sheet.moved;
        for (Mask work = from & sheet.moved; work; work &= work - 1)
            result |= bit(map[first(work)]);
        return result;
    }

    Mask image(Mask from, Mask wanted, bool inverse) const {
        if (sheet.supplied) return fixed_image(from, inverse) & wanted;
        const auto& map = inverse ? pull : push;
        Mask result = 0;
        while (from && result != wanted) {
            result |= map[first(from)] & wanted;
            from &= from - 1;
        }
        return result;
    }

    bool arrows() {
        if (sheet.supplied) return true;
        int forced = 0, movable = 0;
        for (int p = 0; p < sheet.n; ++p) {
            if (!push[p] || !pull[p]) return false;
            // Keep the two directions of the same physical move synchronized.
            for (Mask missing = sheet.all ^ push[p]; missing; missing &= missing - 1)
                restrict(pull[first(missing)], sheet.all ^ bit(p));
            for (Mask missing = sheet.all ^ pull[p]; missing; missing &= missing - 1)
                restrict(push[first(missing)], sheet.all ^ bit(p));
            if (single(push[p])) restrict(pull[first(push[p])], bit(p));
            if (single(pull[p])) restrict(push[first(pull[p])], bit(p));
            forced += !(push[p] & bit(p));
            movable += push[p] != bit(p);
        }
        if (forced > sheet.high || movable < sheet.low) return false;
        for (int p = 0; p < sheet.n; ++p) {
            if (forced == sheet.high && (push[p] & bit(p))) restrict(push[p], bit(p));
            if (movable == sheet.low && push[p] != bit(p)) restrict(push[p], sheet.all ^ bit(p));
        }
        return true;
    }

    bool transition(const Transition& step) {
        int& options = flags[step.flag];
        for (int g = 0; g < sheet.n; ++g) {
            Mask& src = domains[alias[step.old_deck + g]];
            Mask& dst = domains[alias[step.new_deck + g]];
            if (src == sheet.all && dst == sheet.all) continue;
            const Mask advanced = sheet.back(src);
            const Mask ordinary = options & 1 ? advanced & dst : 0;
            const Mask swapped = options & 2 ? image(advanced, dst, false) : 0;
            restrict(options, (ordinary ? 1 : 0) | (swapped ? 2 : 0));
            if (!options) return false;
            if (!sheet.supplied && options == 2) {
                if (single(advanced)) restrict(push[first(advanced)], dst);
                if (single(dst)) restrict(pull[first(dst)], advanced);
            }
            const Mask allowed_before_move = ordinary | (swapped ? image(swapped, advanced, true) : 0);
            restrict(src, sheet.ahead(allowed_before_move));
            restrict(dst, ordinary | swapped);
            if (!src || !dst) return false;
        }
        return true;
    }

    const char* run(const Query& query, bool t1_only) {
        if (!set_prefix(query)) return "T1";
        if (t1_only) return "survives";
        if (!sheet.valid_chart) return "chart";
        if (!space) return "bank";
        position_aliases();
        // A fixed cap on propagation rounds also leaves unresolved cases alive.
        constexpr int MaxPasses = 16;
        for (; passes < MaxPasses; ++passes) {
            if (over()) return "cap";
            changed = false;
            if (!injective()) return "slots";
            if (!bank()) return "bank";
            if (!arrows()) return "move";
            for (const auto& step : sheet.steps) if (!transition(step)) return "path";
            for (auto it = sheet.steps.rbegin(); it != sheet.steps.rend(); ++it)
                if (!transition(*it)) return "path";
            if (!changed) break;
        }
        return "survives";
    }
};

int main() {
    try {
        pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::cout << std::setprecision(10);
        int n;
        double deadline, cap;
        while (std::cin >> n >> deadline >> cap) {
            Sheet sheet(n);
            int total;
            std::cin >> total;
            for (int i = 0; i < total; ++i) {
                int t1;
                uint64_t low, high;
                std::string flags;
                std::cin >> t1 >> low >> high >> flags;
                if (!std::cin) throw std::runtime_error("query input");
                if (flags == "-") flags.clear();
                if (flags.find_first_not_of("01") != std::string::npos)
                    throw std::runtime_error("query flags");
                const Query query{Mask(low) | (Mask(high) << 64), flags};
                Propagation probe(sheet, query, deadline, cap);
                const char* reason = probe.run(query, t1);
                std::cout << (probe.over() ? "cap" : reason) << ' '
                          << seconds(CLOCK_PROCESS_CPUTIME_ID) - probe.start << ' ' << probe.passes << '\n';
            }
            std::cout << "chart " << sheet.valid_chart << ' ' << sheet.decks << '\n';
        }
        if (!std::cin.eof()) throw std::runtime_error("trailing input");
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
