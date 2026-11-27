// Necessary path domains for common-reset L1249 practice messages.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <deque>
#include <fstream>
#include <iostream>
#include <set>
#include <stdexcept>
#include <string>
#include <type_traits>
#include <vector>

#include "mv1401_moves.h"
#include "mv1401_matching.h"

using Mask = __uint128_t;
using Table = std::array<Mask, 83>;

Mask bit(int index) { return Mask(1) << index; }
int first(Mask mask) { return Matching<Mask>::bit(mask); }
int size(Mask mask) { return Matching<Mask>::size(mask); }

template<class Visit> void each(Mask choices, Visit visit) {
    for (; choices; choices &= choices - 1) visit(first(choices));
}

struct TablePair {
    Table direct{}, inverse{};
};

struct Edge {
    int left, right, letter, glyph;
};

struct Timeout {};

struct Cut {
    int n, a, states;
    int card_probes, row_probes;
    double deadline;
    Mask full;
    std::vector<int> sites, released;
    std::vector<Edge> edges;
    std::vector<std::vector<int>> neighbors;
    std::vector<TablePair> domains;
    MoveDomains<Mask> moves;
    uint64_t operations = 0;
    int tested = 0, dead = 0, useful = 0;

    Cut(std::istream& in, double seconds) {
        if (!(in >> n >> a >> states >> card_probes >> row_probes) ||
            n < 3 || n > 83 || a < 1 || a > n || states < 1) {
            throw std::runtime_error("invalid path frame");
        }
        deadline = double(std::clock()) / CLOCKS_PER_SEC + seconds;
        full = bit(n) - 1;
        sites.resize(a);
        for (int& site : sites) in >> site;
        int count;
        in >> count;
        released.resize(count);
        for (int& x : released) in >> x;
        in >> count;
        edges.resize(count);
        for (auto& edge : edges) in >> edge.left >> edge.right >> edge.letter >> edge.glyph;
        moves.build(n, a);
        for (int x = 0; x < a; ++x) {
            int length;
            in >> length;
            if (length < 0) continue;
            std::vector<MoveRow> bank(length);
            for (auto& row : bank) in >> row.code;
            moves.restrict_bank(x, std::move(bank));
        }
        domains.resize(a + states);
        for (auto& domain : domains) {
            for (int i = 0; i < n; ++i) {
                uint64_t low, high;
                in >> low >> high;
                domain.direct[i] = Mask(low) | (Mask(high) << 64);
                each(domain.direct[i], [&](int j) { domain.inverse[j] |= bit(i); });
            }
        }
        if (!in) throw std::runtime_error("truncated path frame");
        neighbors.resize(domains.size());
        std::vector<int> hidden;
        for (int i = 0; i < int(edges.size()); ++i) {
            auto [left, right, letter, glyph] = edges[i];
            const int job = int(domains.size()) + i;
            neighbors[left].push_back(job);
            neighbors[right].push_back(job);
            if (letter < 0) hidden.push_back(job);
            else neighbors[letter].push_back(job);
        }
        for (int x = 0; x < a; ++x) {
            neighbors[x].insert(neighbors[x].end(), hidden.begin(), hidden.end());
        }
    }

    void check_clock() const {
        if (double(std::clock()) / CLOCKS_PER_SEC >= deadline) throw Timeout{};
    }

    // Meet only the still-live targets. The inverse scan wins on dense tables.
    static Mask unreachable(const Table& forward, const Table& reverse, Mask from, Mask target) {
        for (int i = 0; i < 3 && from && target; ++i) {
            target &= ~forward[first(from)];
            from &= from - 1;
        }
        Mask found = 0;
        each(target, [&](int to) { if (reverse[to] & from) found |= bit(to); });
        return target & ~found;
    }

    bool propagate(std::vector<TablePair>& current, int changed = -1) {
        std::deque<int> queue;
        std::vector<bool> queued(current.size() + edges.size());
        auto schedule = [&](int job) {
            if (!queued[job]) {
                queued[job] = true;
                queue.push_back(job);
            }
        };
        auto wake = [&](int table) {
            schedule(table);
            for (int job : neighbors[table]) schedule(job);
        };
        if (changed < 0) {
            for (int job = 0; job < int(queued.size()); ++job) schedule(job);
        } else {
            wake(changed);
        }
        auto narrow = [&](int table, int index, Mask keep) {
            auto& entry = current[table];
            const Mask lost = entry.direct[index] & ~keep;
            if (lost) {
                entry.direct[index] ^= lost;
                each(lost, [&](int other) { entry.inverse[other] &= ~bit(index); });
                wake(table);
            }
            return entry.direct[index] != 0;
        };
        while (!queue.empty()) {
            if ((operations++ & 63) == 0) check_clock();
            const int job = queue.front();
            queue.pop_front();
            queued[job] = false;
            if (job < a) {
                moves.sync(job, current[job].direct.data());
                for (int i = 0; i < n; ++i) {
                    if (!narrow(job, i, moves.support(job, i))) return false;
                }
                continue;
            }
            if (job < int(current.size())) {
                const auto& deck = current[job];
                Matching<Mask> matching(deck.direct.data(), deck.inverse.data(), n, full);
                std::array<uint8_t, 83> empty;
                empty.fill(255);
                if (!matching.solve(empty.data())) return false;
                for (int g = 0; g < n; ++g) {
                    if (!narrow(job, g, matching.component[g])) return false;
                }
                continue;
            }
            const auto [left, right, known, glyph] = edges[job - current.size()];
            const auto& before = current[left];
            const auto& after = current[right];
            int letter = known;
            TablePair mixed;
            if (known < 0) {
                Mask emitting = 0, successors = 0;
                int viable = 0;
                for (int x = 0; x < a; ++x) {
                    const auto& row = current[x];
                    if (!(before.direct[glyph] & bit(sites[x]))) continue;
                    const Mask next = row.inverse[sites[x]] & after.direct[glyph];
                    if (!next) continue;
                    successors |= next;
                    emitting |= bit(sites[x]);
                    letter = x;
                    ++viable;
                    for (int site = 0; site < n; ++site) {
                        mixed.direct[site] |= row.direct[site];
                        mixed.inverse[site] |= row.inverse[site];
                    }
                }
                if (!narrow(left, glyph, emitting) || !narrow(right, glyph, successors)) return false;
                if (viable != 1) letter = -1;
            }

            const auto& update = letter < 0 ? mixed : current[letter];
            for (int g = 0; g < n; ++g) {
                const Mask old_sites = before.direct[g], new_sites = after.direct[g];
                if (!narrow(left, g, ~unreachable(update.direct, update.inverse, new_sites, old_sites)) ||
                    !narrow(right, g, ~unreachable(update.inverse, update.direct, old_sites, new_sites))) {
                    return false;
                }
            }
            if (letter >= 0) {
                // Every arrow transports some glyph shared by the two decks.
                for (int to = 0; to < n; ++to) {
                    const Mask old_sites = update.direct[to];
                    const Mask lost = unreachable(before.direct, before.inverse, after.inverse[to], old_sites);
                    if (!narrow(letter, to, ~lost)) {
                        return false;
                    }
                }
            }
        }
        return true;
    }

    static void restrict(TablePair& table, int index, Mask allowed) {
        each(table.direct[index] & ~allowed, [&](int j) { table.inverse[j] &= ~bit(index); });
        table.direct[index] &= allowed;
    }

    bool split(int table, int index, const std::vector<Mask>& parts) {
        std::vector<TablePair> united(domains.size());
        int viable = 0;
        for (Mask part : parts) {
            check_clock();
            auto branch = domains;
            restrict(branch[table], index, part);
            ++tested;
            if (!propagate(branch, table)) {
                ++dead;
                continue;
            }
            ++viable;
            for (size_t p = 0; p < united.size(); ++p) {
                for (int i = 0; i < n; ++i) {
                    united[p].direct[i] |= branch[p].direct[i];
                    united[p].inverse[i] |= branch[p].inverse[i];
                }
            }
        }
        if (!viable) return false;
        bool different = false;
        for (size_t p = 0; p < united.size() && !different; ++p) {
            different = united[p].direct != domains[p].direct;
        }
        useful += different;
        // Propagate the union too. Keep the previous complete result on timeout.
        if (different) {
            if (!propagate(united)) return false;
            domains = std::move(united);
        }
        return true;
    }

    bool run() {
        auto base = domains;
        if (!propagate(base)) return false;
        domains = std::move(base);
        std::set<int> active(released.begin(), released.end());
        std::set<std::pair<int, int>> windows;
        for (auto [left, right, x, glyph] : edges) {
            if (!active.count(x)) continue;
            for (int g = 0; g < n; ++g) {
                const int before = size(domains[left].direct[g]), after = size(domains[right].direct[g]);
                if (before > 1 && before <= 3 && after < n) windows.emplace(left, g);
                if (after > 1 && after <= 3 && before < n) windows.emplace(right, g);
            }
        }
        int tried = 0;
        for (auto [state, glyph] : windows) {
            const Mask available = domains[state].direct[glyph];
            if (size(available) < 2) continue;
            if (tried++ == card_probes) break;
            std::vector<Mask> parts;
            each(available, [&](int site) { parts.push_back(bit(site)); });
            if (!split(state, glyph, parts)) return false;
        }

        // Probe stays versus departures, round-robin across released rows.
        // Inactive rows have no known edge to prioritize.
        std::vector<std::vector<int>> priorities;
        for (int x : released) {
            std::array<int, 83> scores{};
            bool used = false;
            for (auto [left, right, letter, glyph] : edges) {
                if (letter != x) continue;
                used = true;
                for (int g = 0; g < n; ++g) {
                    const Mask from = domains[left].direct[g], to = domains[right].direct[g];
                    if (size(from) > 8 || size(to) > 8) continue;
                    each(to, [&](int site) {
                        scores[site] += 1 + (from & bit((site + 1) % n) ? 0 : 2);
                    });
                    each(from, [&](int site) { ++scores[(site + n - 1) % n]; });
                }
            }
            std::vector<int> order;
            if (used) {
                for (int site = 0; site < n; ++site) order.push_back(site);
                std::stable_sort(order.begin(), order.end(),
                                 [&](int i, int j) { return scores[i] > scores[j]; });
            }
            priorities.push_back(std::move(order));
        }
        tried = 0;
        for (int rank = 0; rank < n && tried < row_probes; ++rank) {
            for (size_t i = 0; i < released.size() && tried < row_probes; ++i) {
                if (priorities[i].empty()) continue;
                const int x = released[i], site = priorities[i][rank];
                const Mask diag = bit((site + 1) % n), current = domains[x].direct[site];
                if (!(current & diag) || !(current & ~diag)) continue;
                ++tried;
                if (!split(x, site, {diag, current & ~diag})) return false;
            }
        }
        return true;
    }

    void output(std::ostream& out, const std::string& status) {
        out << status << ' ' << operations << ' ' << tested << ' ' << dead << ' ' << useful << '\n';
        for (int x = 0; x < a; ++x) {
            moves.sync(x, domains[x].direct.data(), true);
            out << moves.count(x) << ' ';
        }
        out << '\n';
        for (const auto& table : domains) {
            for (int i = 0; i < n; ++i) {
                const Mask m = table.direct[i];
                out << uint64_t(m) << ' ' << uint64_t(m >> 64) << ' ';
            }
            out << '\n';
        }
    }
};

int main(int argc, char** argv) {
    if (argc != 4) return 2;
    std::ifstream input(argv[1]);
    Cut cut(input, std::stod(argv[3]));
    std::string status;
    try {
        status = cut.run() ? "COMPLETE" : "SCOPED_UNSAT";
    } catch (const Timeout&) {
        status = "PARTIAL_CPU_CAP";
    }
    std::ofstream output(argv[2]);
    cut.output(output, status);
}
