// Finite-domain projection for the planted-key W4 puzzle neighbourhoods.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdlib>
#include <ctime>
#include <functional>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <string>
#include <utility>
#include <vector>

using Row = std::vector<int>;
constexpr int MAX_CARDS = 83;

struct Move {
    Row pull, push, sites;

    explicit Move(Row entries) : pull(std::move(entries)), push(pull.size()) {
        for (int i = 0; i < static_cast<int>(pull.size()); ++i) {
            push[pull[i]] = i;
            if (pull[i] != i) sites.push_back(i);
        }
    }
};

struct Deck {
    std::array<int, MAX_CARDS> at{}, position{};
    int offset = 0, n;

    explicit Deck(const Row& reset) : n(static_cast<int>(reset.size())) {
        for (int i = 0; i < n; ++i) {
            at[i] = reset[i];
            position[reset[i]] = i;
        }
    }

    int wrap(int i) const { return i >= n ? i - n : i; }
    int glyph(int site) const { return at[wrap(site + offset)]; }
    int site(int glyph) const { return wrap(position[glyph] + n - offset); }

    void advance(const Move& move) {
        offset = wrap(offset + 1);
        std::array<int, 4> incoming{};
        const auto& sites = move.sites;
        for (size_t i = 0; i < sites.size(); ++i) incoming[i] = glyph(move.pull[sites[i]]);
        for (size_t i = 0; i < sites.size(); ++i) {
            int index = wrap(sites[i] + offset);
            at[index] = incoming[i];
            position[incoming[i]] = index;
        }
    }
};

struct Body {
    Row cipher, crib, truth;
    std::vector<Deck> before;
    Row first_use;
    int start;
};

struct Witness {
    std::vector<std::pair<int, int>> reset;
    std::vector<std::pair<int, Row>> moves;
    std::vector<std::pair<int, int>> changes;
};

struct Search {
    int n, a;
    Row readers, letters, reset, fixed_names, samples;
    std::vector<Move> planted;
    std::vector<bool> fixed_rows;
    std::vector<Body> bodies;
    std::map<Row, Witness> texts;
    std::map<int, Witness> best;
    long long single = 0, branches = 0, pairs = 0, mixed = 0, repairs = 0, seeds = 0;
    long long operations = 0;
    std::clock_t begin = std::clock();
    double cap;
    bool capped = false;
    std::string phase;

    explicit Search(double limit) : cap(limit) {
        int body_count;
        std::cin >> n >> a >> body_count;
        assert(0 < a && a <= n && n <= MAX_CARDS);
        readers = input(a);
        letters.assign(n, -1);
        for (int x = 0; x < a; ++x) letters[readers[x]] = x;
        reset = input(n);
        fixed_names = input(n);
        auto locks = input(a);
        for (int x = 0; x < a; ++x) {
            planted.emplace_back(input(n));
            fixed_rows.push_back(locks[x] || !x);
        }
        int start = 0;
        for (int m = 0; m < body_count; ++m) {
            int len;
            std::cin >> len;
            auto cipher = input(len), crib = input(len), truth = input(len);
            Body body{cipher, crib, truth, {}, Row(a, len), start};
            Deck deck(reset);
            for (int i = 0; i < len; ++i) {
                int x = truth[i];
                assert(deck.glyph(readers[x]) == cipher[i]);
                body.before.push_back(deck);
                if (i + 1 < len) body.first_use[x] = std::min(body.first_use[x], i);
                deck.advance(planted[x]);
            }
            bodies.push_back(std::move(body));
            start += len;
        }
        int count;
        std::cin >> count;
        samples = input(count);
        assert(std::cin);
    }

    static Row input(int size) {
        Row row(size);
        for (int& value : row) std::cin >> value;
        return row;
    }

    double cpu() const { return double(std::clock() - begin) / CLOCKS_PER_SEC; }
    bool time_left() {
        if ((++operations & 255) == 0 && cpu() >= cap) capped = true;
        return !capped;
    }

    int before_advance(int site) const { return site == 0 ? n - 1 : site - 1; }
    int after_advance(int site) const { return site + 1 == n ? 0 : site + 1; }

    // A known glyph-to-glyph interval crossing one free occurrence directly
    // fixes one pull entry. Start-of-message anchors use the planted reset.
    Row required(int x, int y = -1, bool names_free = false) const {
        Row entries(n, -1);
        Deck origin(reset);
        for (const Body& body : bodies) {
            Row last(n, -1);
            for (int t = 0; t < static_cast<int>(body.crib.size()) && body.crib[t] >= 0; ++t) {
                int g = body.cipher[t], last_t = last[g], pivot = -1;
                int now = readers[body.crib[t]];
                last[g] = t;
                if (last_t < 0 && names_free) continue;
                int start_site = last_t < 0 ? origin.site(g) : readers[body.crib[last_t]];
                for (int u = std::max(0, last_t); u < t; ++u) {
                    int label = body.crib[u];
                    if (label != x && label != y) continue;
                    if (pivot != -1) {
                        pivot = -2;
                        break;
                    }
                    pivot = u;
                }
                if (pivot < 0 || body.crib[pivot] != x) continue;
                for (int u = std::max(0, last_t); u < pivot; ++u) {
                    start_site = planted[body.crib[u]].push[before_advance(start_site)];
                }
                for (int u = t - 1; u > pivot; --u) {
                    now = after_advance(planted[body.crib[u]].pull[now]);
                }
                int source = before_advance(start_site);
                assert(planted[x].pull[now] == source);
                assert(entries[now] == -1 || entries[now] == source);
                entries[now] = source;
            }
        }
        return entries;
    }

    // Exact support-domain enumeration, with one optional restriction on how
    // many sites can fall outside the original four moved sites.
    void variants(int x, const Row& must, int outside_limit,
                  const std::function<void(const Move&)>& visit) {
        Row inside(n, 0), mandatory(n, 0), pool, support;
        for (int i : planted[x].sites) inside[i] = 1;
        for (int i = 0; i < n; ++i) {
            if (must[i] >= 0 && must[i] != i) {
                mandatory[i] = mandatory[must[i]] = 1;
            }
        }
        int outside = 0;
        for (int i = 0; i < n; ++i) {
            if (mandatory[i]) {
                assert(must[i] != i);
                support.push_back(i);
                outside += !inside[i];
            } else if (must[i] != i && (outside_limit || inside[i])) {
                pool.push_back(i);
            }
        }
        Row row(n);
        std::iota(row.begin(), row.end(), 0);
        std::function<void(size_t, int)> choose = [&](size_t first, int used_outside) {
            if (!time_left() || used_outside > outside_limit) return;
            if (support.size() != 1) {
                Row source = support;
                std::sort(source.begin(), source.end());
                do {
                    bool fits = true;
                    for (size_t i = 0; i < support.size(); ++i) {
                        int site = support[i];
                        if (source[i] == site || (must[site] >= 0 && must[site] != source[i])) {
                            fits = false;
                            break;
                        }
                    }
                    if (!fits) continue;
                    for (size_t i = 0; i < support.size(); ++i) row[support[i]] = source[i];
                    if (row != planted[x].pull) visit(Move(row));
                    for (int site : support) row[site] = site;
                    if (!time_left()) return;
                } while (std::next_permutation(source.begin(), source.end()));
            }
            if (support.size() == 4) return;
            for (size_t i = first; i < pool.size() && !capped; ++i) {
                support.push_back(pool[i]);
                choose(i + 1, used_outside + !inside[pool[i]]);
                support.pop_back();
            }
        };
        choose(0, outside);
    }

    void remember(Witness witness) {
        if (witness.changes.empty()) return;
        Row fingerprint;
        for (auto [p, x] : witness.changes) {
            fingerprint.push_back(p);
            fingerprint.push_back(x);
            if (!std::binary_search(samples.begin(), samples.end(), p)) continue;
            auto item = best.find(p);
            if (item == best.end() || witness.changes.size() < item->second.changes.size()) {
                best.insert_or_assign(p, witness);
            }
        }
        if (texts.size() < 128) texts.try_emplace(fingerprint, std::move(witness));
    }

    // Extensional emission/advance constraints: each admitted assignment is
    // a complete reset/row tuple, and deterministic propagation fixes its text.
    void propagate(int x, const Move* mx, int y = -1, const Move* my = nullptr,
                   int left = -1, int right = -1) {
        Row changed_reset;
        if (left >= 0) {
            changed_reset = reset;
            std::swap(changed_reset[left], changed_reset[right]);
        }
        Witness witness;
        if (left >= 0) witness.reset = {{left, reset[right]}, {right, reset[left]}};
        for (const Body& body : bodies) {
            int len = static_cast<int>(body.cipher.size());
            int first = len;
            if (x >= 0) first = body.first_use[x];
            if (y >= 0) first = std::min(first, body.first_use[y]);
            if (left < 0 && first == len) continue;
            Deck deck = left < 0 ? body.before[first] : Deck(changed_reset);
            int start = left < 0 ? first + 1 : 0;
            if (left < 0) {
                deck.advance(body.truth[first] == x ? *mx : *my);
            }
            for (int i = start; i < len; ++i) {
                int label = letters[deck.site(body.cipher[i])];
                if (label < 0 || (body.crib[i] >= 0 && label != body.crib[i])) return;
                if (label != body.truth[i]) witness.changes.emplace_back(body.start + i, label);
                deck.advance(label == x ? *mx : label == y ? *my : planted[label]);
            }
        }
        if (witness.changes.empty()) return;
        if (x >= 0) witness.moves.emplace_back(x, mx->pull);
        if (y >= 0) witness.moves.emplace_back(y, my->pull);
        remember(std::move(witness));
    }

    // Given a first different legal read, there is exactly one second row
    // that restores the entire planted deck immediately after that read.
    void rejoin(int x, const Move& mx) {
        for (const Body& body : bodies) {
            int len = static_cast<int>(body.cipher.size());
            int first = body.first_use[x];
            if (first == len) continue;
            Deck deck = body.before[first];
            deck.advance(mx);
            for (int t = first + 1; t + 1 < len; ++t) {
                int label = letters[deck.site(body.cipher[t])];
                if (label < 0 || (body.crib[t] >= 0 && label != body.crib[t])) break;
                if (label == body.truth[t]) {
                    deck.advance(label == x ? mx : planted[label]);
                    continue;
                }
                if (label != x && !fixed_rows[label]) {
                    Row row(n);
                    int support = 0;
                    for (int site = 0; site < n; ++site) {
                        int glyph = body.before[t + 1].glyph(site);
                        row[site] = before_advance(deck.site(glyph));
                        support += row[site] != site;
                    }
                    if (support <= 4 && row != planted[label].pull) {
                        Move repair(std::move(row));
                        ++repairs;
                        propagate(x, &mx, label, &repair);
                    }
                }
                break;
            }
        }
    }

    void reset_names() {
        Row names(n, -1), sources(n, -1), identity(n);
        std::iota(identity.begin(), identity.end(), 0);
        auto bind = [&](int site, int glyph) {
            assert((names[site] < 0 || names[site] == glyph)
                   && (sources[glyph] < 0 || sources[glyph] == site));
            names[site] = glyph;
            sources[glyph] = site;
        };
        for (int site = 0; site < n; ++site) {
            if (fixed_names[site] >= 0) bind(site, fixed_names[site]);
        }
        // With all moves fixed, each known prefix read determines a reset
        // name. Continue on anonymous reset-site labels beyond those anchors.
        for (const Body& body : bodies) {
            Deck trace(identity);
            for (size_t t = 0; t < body.crib.size() && body.crib[t] >= 0; ++t) {
                bind(trace.glyph(readers[body.crib[t]]), body.cipher[t]);
                trace.advance(planted[body.crib[t]]);
            }
        }
        if (std::none_of(sources.begin(), sources.end(), [](int site) { return site < 0; })) return;

        Witness trace;
        std::function<void(size_t, int, Deck)> assign = [&](size_t message, int start, Deck deck) {
            if (!time_left()) return;
            size_t saved = trace.changes.size();
            for (; message < bodies.size(); ++message, start = 0, deck = Deck(identity)) {
                const auto& body = bodies[message];
                for (int t = start; t < static_cast<int>(body.cipher.size()); ++t) {
                    int glyph = body.cipher[t], known = body.crib[t];
                    int site = sources[glyph];
                    if (site < 0) {
                        for (int label = 0; label < a && time_left(); ++label) {
                            int candidate = deck.glyph(readers[label]);
                            if (names[candidate] >= 0 || (known >= 0 && label != known)) continue;
                            ++branches;
                            bind(candidate, glyph);
                            assign(message, t, deck);
                            names[candidate] = sources[glyph] = -1;
                        }
                        trace.changes.resize(saved);
                        return;
                    }
                    int label = letters[deck.site(site)];
                    if (label < 0 || (known >= 0 && label != known)) {
                        trace.changes.resize(saved);
                        return;
                    }
                    if (label != body.truth[t]) trace.changes.emplace_back(body.start + t, label);
                    deck.advance(planted[label]);
                }
            }
            if (!trace.changes.empty()) {
                Witness witness = trace;
                Row remaining;
                for (int glyph = 0; glyph < n; ++glyph) {
                    if (sources[glyph] < 0) remaining.push_back(glyph);
                }
                auto next = remaining.begin();
                for (int site = 0; site < n; ++site) {
                    int glyph = names[site] < 0 ? *next++ : names[site];
                    if (glyph != reset[site]) witness.reset.emplace_back(site, glyph);
                }
                assert(next == remaining.end());
                remember(std::move(witness));
            }
            trace.changes.resize(saved);
        };
        assign(0, 0, Deck(identity));
    }

    void narrow() {
        phase = "reset names";
        reset_names();
        phase = "single rows";
        for (int x = 1; x < a && time_left(); ++x) {
            if (fixed_rows[x]) continue;
            if (std::all_of(bodies.begin(), bodies.end(), [&](const Body& b) {
                return b.first_use[x] == static_cast<int>(b.cipher.size());
            })) continue;  // This row cannot cause a first changed letter.
            variants(x, required(x), 4, [&](const Move& move) {
                ++single;
                propagate(x, &move);
            });
        }
    }

    void widen() {
        phase = "two rows, one new support site";
        for (int x = 1; x < a && time_left(); ++x) {
            if (fixed_rows[x]) continue;
            for (int y = 1; y < a && time_left(); ++y) {
                if (x == y || fixed_rows[y]) continue;
                if (std::all_of(bodies.begin(), bodies.end(), [&](const Body& body) {
                    return std::min(body.first_use[x], body.first_use[y]) ==
                           static_cast<int>(body.cipher.size());
                })) continue;
                std::vector<Move> second;
                variants(y, required(y, x), 0, [&](const Move& move) { second.push_back(move); });
                if (second.empty()) continue;
                variants(x, required(x, y), 1, [&](const Move& first) {
                    if (x > y && std::all_of(first.sites.begin(), first.sites.end(), [&](int site) {
                        return planted[x].pull[site] != site;
                    })) return;  // The all-stock orientation was already tested.
                    for (const auto& move : second) {
                        if (!time_left()) break;
                        ++pairs;
                        propagate(x, &first, y, &move);
                    }
                });
            }
        }

        phase = "stock support and reset swap";
        for (int x = 1; x < a && time_left(); ++x) {
            if (fixed_rows[x]) continue;
            variants(x, required(x, -1, true), 0, [&](const Move& move) {
                for (int i = 0; i < n && time_left(); ++i) {
                    if (fixed_names[i] >= 0) continue;
                    for (int j = i + 1; j < n && time_left(); ++j) {
                        if (fixed_names[j] >= 0) continue;
                        ++mixed;
                        propagate(x, &move, -1, nullptr, i, j);
                    }
                }
            });
        }

        phase = "forced one-step rejoin";
        for (int x = 1; x < a && time_left(); ++x) {
            if (fixed_rows[x]) continue;
            // No prefix pruning here. A repair can occur in another body
            // before the first changed read in the body seeding this proposal.
            variants(x, Row(n, -1), 1, [&](const Move& move) {
                ++seeds;
                rejoin(x, move);
            });
        }
    }

    static void emit(const Witness& w) {
        std::cout << "W " << w.reset.size();
        for (auto [site, glyph] : w.reset) std::cout << ' ' << site << ' ' << glyph;
        std::cout << ' ' << w.moves.size();
        for (const auto& [x, row] : w.moves) {
            std::cout << ' ' << x;
            for (int site : row) std::cout << ' ' << site;
        }
        std::cout << ' ' << w.changes.size();
        for (auto [p, x] : w.changes) std::cout << ' ' << p << ' ' << x;
        std::cout << '\n';
    }

    void report() const {
        std::cout << (capped ? "CAPPED" : "COMPLETE") << ' ' << cpu() << ' '
                  << branches << ' ' << single << ' ' << pairs << ' ' << mixed << ' '
                  << seeds << ' ' << repairs << '\n' << phase << '\n';
        for (const auto& [fingerprint, w] : texts) emit(w);
        for (const auto& [p, w] : best) emit(w);
    }
};

int main(int argc, char** argv) {
    if (argc != 3) return 2;
    Search search(std::stod(argv[2]));
    std::string mode(argv[1]);
    if (mode != "narrow" && mode != "wide") return 2;
    if (mode == "narrow") search.narrow();
    else search.widen();
    search.report();
}
