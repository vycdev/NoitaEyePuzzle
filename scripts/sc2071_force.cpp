// Rank Separator moves by exact space-emission agreement on a supplied near deck.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <unordered_set>
#include <vector>

constexpr int max_cards = 83;
constexpr int max_claims = 1027;
using Move = std::array<uint8_t, max_cards>;
using Bits = std::array<uint64_t, (max_claims + 63) / 64>;

struct Claim {
    int slot;
    int expected;
    std::vector<int> earlier;
};

struct Candidate {
    Move row;
    int hits;
    int votes;
    int width;

    bool operator<(const Candidate& other) const {
        if (hits != other.hits) return hits > other.hits;
        if (votes != other.votes) return votes > other.votes;
        if (width != other.width) return width < other.width;
        return row < other.row;
    }
};

struct RowHash {
    size_t operator()(const Move& row) const {
        size_t hash = 1469598103934665603ULL;
        for (int element : row) hash = (hash ^ element) * 1099511628211ULL;
        return hash;
    }
};

double cpu() {
    return double(std::clock()) / CLOCKS_PER_SEC;
}

void retain(std::vector<Candidate>& list, Candidate candidate, size_t limit) {
    if (list.size() == limit && !(candidate < list.back())) return;
    if (std::any_of(list.begin(), list.end(), [&](const Candidate& item) {
            return item.row == candidate.row;
        })) return;
    list.insert(std::lower_bound(list.begin(), list.end(), candidate), candidate);
    if (list.size() > limit) list.pop_back();
}

struct Solver {
    int cards;
    int site;
    int low;
    int high;
    std::vector<Claim> claims;
    std::array<std::array<int, max_cards>, max_cards> votes{};
    double finish;
    uint64_t sweeps = 0;
    bool capped = false;
    Move identity{};
    std::vector<Candidate> best;

    int local(int absolute, int clock) const {
        int p = absolute - clock;
        return p < 0 ? p + cards : p;
    }

    int absolute(int p, int clock) const {
        p += clock;
        return p >= cards ? p - cards : p;
    }

    bool admissible(const Move& row) const {
        return (row[site] + 1) % cards != site;
    }

    bool hit(const Claim& claim, const Move& row) const {
        int p = claim.slot;
        for (int clock : claim.earlier) p = absolute(row[local(p, clock)], clock);
        return p == claim.expected;
    }

    Candidate score(const Move& row) const {
        Candidate result{row, 0, 0, 0};
        for (const Claim& claim : claims) result.hits += hit(claim, row);
        for (int i = 0; i < cards; ++i) {
            result.width += row[i] != i;
            result.votes += votes[i][row[i]];
        }
        return result;
    }

    void record(const Candidate& candidate) {
        if (candidate.width >= low && admissible(candidate.row)) retain(best, candidate, 24);
    }

    bool out_of_time() {
        if (cpu() >= finish) capped = true;
        return capped;
    }

    std::vector<Candidate> neighbors(const Candidate& base, bool extend, size_t limit) {
        std::vector<Candidate> choices;
        if (out_of_time()) return choices;
        ++sweeps;
        std::array<Bits, max_cards> touched{};
        std::array<int, max_claims> original{};
        const int count = (int(claims.size()) + 63) / 64;
        for (int i = 0; i < int(claims.size()); ++i) {
            const Claim& claim = claims[i];
            int p = claim.slot;
            for (int clock : claim.earlier) {
                int d = local(p, clock);
                touched[d][i / 64] |= uint64_t(1) << (i % 64);
                p = absolute(base.row[d], clock);
            }
            original[i] = p == claim.expected;
        }

        // Extending only between cycles gives each layer one more transposition
        // from identity and never removes a site from the growing support.
        std::array<int, max_cards> cycle;
        cycle.fill(-1);
        for (int i = 0; extend && i < cards; ++i)
            for (int j = i; cycle[j] == -1; j = base.row[j]) cycle[j] = i;

        Candidate trial = base;
        for (int a = 0; a < cards; ++a) {
            for (int b = a + 1; b < cards; ++b) {
                if (extend && cycle[a] == cycle[b]) continue;
                const int x = base.row[a], y = base.row[b];
                trial.width = base.width + (y != a) + (x != b) - (x != a) - (y != b);
                if (trial.width > high || (!extend && trial.width < low)) continue;
                std::swap(trial.row[a], trial.row[b]);
                if (extend || admissible(trial.row)) {
                    trial.hits = base.hits;
                    for (int word = 0; word < count; ++word) {
                        uint64_t pending = touched[a][word] | touched[b][word];
                        while (pending) {
                            int i = word * 64 + std::countr_zero(pending);
                            pending &= pending - 1;
                            trial.hits += hit(claims[i], trial.row) - original[i];
                        }
                    }
                    trial.votes = base.votes + votes[a][y] + votes[b][x] - votes[a][x] - votes[b][y];
                    retain(choices, trial, limit);
                    record(trial);
                }
                std::swap(trial.row[a], trial.row[b]);
            }
        }
        return choices;
    }

    void make_votes() {
        for (const Claim& claim : claims) {
            if (claim.slot == claim.expected) continue;
            for (int clock : claim.earlier)
                ++votes[local(claim.slot, clock)][local(claim.expected, clock)];
        }
        std::iota(identity.begin(), identity.end(), 0);
    }

    void exact() {
        Move row = identity;
        do {
            if (out_of_time()) return;
            const Candidate trial = score(row);
            if (trial.width <= high) record(trial);
        } while (std::next_permutation(row.begin(), row.begin() + cards));
    }

    void search(int beam_width, int descents, uint64_t seed) {
        std::vector<Candidate> current{score(identity)};
        for (int step = 1; step < high && !out_of_time(); ++step) {
            std::vector<Candidate> next;
            for (const Candidate& candidate : current) {
                for (const Candidate& child : neighbors(candidate, true, beam_width))
                    retain(next, child, beam_width);
            }
            current = std::move(next);
            if (current.empty()) break;
        }
        if (best.empty()) return;
        std::unordered_set<Move, RowHash> visited;
        std::mt19937_64 rng(seed);
        for (int descent = 0; descent < descents && !out_of_time(); ++descent) {
            Candidate base = best[descent % best.size()];
            if (descent >= 12) {
                for (int k = 0; k < 1 + descent % 3; ++k) {
                    for (int attempt = 0; attempt < 80; ++attempt) {
                        Move kicked = base.row;
                        int a = int(rng() % cards), b = int(rng() % cards);
                        std::swap(kicked[a], kicked[b]);
                        if (a == b || !admissible(kicked)) continue;
                        Candidate trial = score(kicked);
                        if (trial.width < low || trial.width > high) continue;
                        base = trial;
                        record(base);
                        break;
                    }
                }
            }
            for (int pass = 0; pass < 12 && visited.insert(base.row).second; ++pass) {
                auto next = neighbors(base, false, 4);
                auto selected = std::find_if(next.begin(), next.end(), [&](const Candidate& item) {
                    return item < base && !visited.contains(item.row);
                });
                if (selected == next.end()) break;
                base = *selected;
            }
        }
    }
};

int main() {
    Solver solver{};
    int bodies, beam_width, descents, score_count;
    double budget;
    uint64_t seed;
    if (!(std::cin >> solver.cards >> solver.site >> solver.low >> solver.high
          >> bodies >> beam_width >> descents >> budget >> seed >> score_count)) return 2;
    solver.finish = cpu() + budget;
    std::array<int, max_cards> origin{};
    for (int p = 0, g; p < solver.cards; ++p) {
        std::cin >> g;
        origin.at(g) = p;
    }
    for (int body = 0; body < bodies; ++body) {
        int count;
        std::cin >> count;
        std::vector<int> earlier;
        for (int t, g; count--; ) {
            std::cin >> t >> g;
            solver.claims.push_back({(solver.site + t) % solver.cards, origin.at(g),
                                    {earlier.rbegin(), earlier.rend()}});
            earlier.push_back((t + 1) % solver.cards);
        }
    }
    if (solver.claims.size() > max_claims || !std::cin) return 2;
    solver.make_votes();
    if (score_count) {
        for (int i = 0; i < score_count; ++i) {
            auto move = solver.identity;
            for (int p = 0, v; p < solver.cards; ++p) {
                std::cin >> v;
                move[p] = v;
            }
            std::cout << solver.score(move).hits << '\n';
        }
        return 0;
    }
    if (solver.cards <= 8) solver.exact();
    else solver.search(beam_width, descents, seed);
    const size_t count = std::min(size_t(3), solver.best.size());
    std::cout << count << ' ' << solver.sweeps << ' ' << solver.capped << ' ' << cpu() << '\n';
    for (size_t j = 0; j < count; ++j) {
        const Candidate& result = solver.best[j];
        std::cout << result.hits << ' ' << result.votes << ' ' << result.width;
        for (int i = 0; i < solver.cards; ++i) std::cout << ' ' << int(result.row[i]);
        std::cout << '\n';
    }
}
