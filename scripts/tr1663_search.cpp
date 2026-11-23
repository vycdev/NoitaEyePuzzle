// Enumerate width-four two-row repairs of the practice puzzle, with fixed reset/readers.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <utility>
#include <vector>
#if defined(__aarch64__)
#include <arm_neon.h>
#endif

namespace {
constexpr int capacity = 32;
constexpr int body_count = 9;
constexpr int max_pairs = 351;
using Row = std::array<uint8_t, capacity>;

struct Move {
    Row row, push, pull;
};

Row identity() {
    Row row;
    std::iota(row.begin(), row.end(), 0);
    return row;
}

Move move_for(const Row& row, int n) {
    Move move{row, identity(), identity()};
    for (int i = 0; i < n; ++i) {
        move.pull[i] = (row[i] + 1) % n;
        move.push[move.pull[i]] = i;
    }
    return move;
}

std::vector<Move> catalogue(int n) {
    std::vector<Move> moves{move_for(identity(), n)};
    for (int width = 2; width <= std::min(n, 4); ++width) {
        // Visit each support of this size by increasing bitmask, then its derangements.
        const uint32_t end = uint32_t{1} << n;
        for (uint32_t mask = (uint32_t{1} << width) - 1; mask < end;) {
            std::array<int, 4> sites{};
            uint32_t left = mask;
            for (int i = 0; i < width; ++i) {
                sites[i] = __builtin_ctz(left);
                left &= left - 1;
            }
            auto sources = sites;
            while (std::next_permutation(sources.begin(), sources.begin() + width)) {
                Row row = identity();
                int i = 0;
                while (i < width && sites[i] != sources[i]) {
                    row[sites[i]] = sources[i];
                    ++i;
                }
                if (i == width) moves.push_back(move_for(row, n));
            }
            const auto lowest = mask & -mask;
            const auto raised = mask + lowest;
            mask = raised | (((raised ^ mask) >> 2) / lowest);
        }
    }
    return moves;
}

Row lookup(const Row& table, const Row& indices) {
    Row result;
#if defined(__aarch64__)
    const uint8x16x2_t bank{{vld1q_u8(table.data()), vld1q_u8(table.data() + 16)}};
    vst1q_u8(result.data(), vqtbl2q_u8(bank, vld1q_u8(indices.data())));
    vst1q_u8(result.data() + 16, vqtbl2q_u8(bank, vld1q_u8(indices.data() + 16)));
#else
    for (int i = 0; i < capacity; ++i) result[i] = table[indices[i]];
#endif
    return result;
}

Row inverse(const Row& row) {
    Row result;
    for (int i = 0; i < capacity; ++i) result[row[i]] = i;
    return result;
}

double awake() {
    timespec now{};
    clock_gettime(CLOCK_UPTIME_RAW, &now);
    return now.tv_sec + now.tv_nsec * 1e-9;
}

struct Event {
    int letter;
    Row gap, inverse_gap;  // Fixed steps between this free action and the next one.
};

struct Equation {
    int length;
    uint8_t first, last;  // Positions before the first and after the last free action.
    std::array<int, 2> uses;
};

struct Body {
    std::vector<Event> steps;
    std::vector<Equation> equations;
};

struct Repair {
    const std::string* reading;
    uint8_t x, y;
    int first, second;
};

struct PairStats {
    uint64_t x, y, unary_x, unary_y, combinations, crop_keys, full_keys, new_readings;
};

struct Search {
    int n;
    Row reset, positions;
    const uint8_t *sites, *cipher, *crib;
    std::array<int, body_count + 1> offsets{};
    std::array<int, body_count> replay_order{};
    std::array<int, 2> free_rows{};
    Row reader;
    std::vector<Move> options;
    std::vector<const Move*> key;
    std::array<Body, body_count> bodies;
    std::unordered_set<std::string> seen;
    std::vector<Repair> repairs;
    std::string text;
    int cap;
    double deadline;
    uint64_t iterations = 0;
    int status = 0;  // 0 complete, 1 reading overflow, 2 deadline.

    bool check_time() {
        if ((++iterations & 4095) == 0 && awake() >= deadline) status = 2;
        return status == 0;
    }

    // Only the 770 supplied letters are constraints. This keeps all suffixes open.
    void equations() {
        for (int b = 0; b < body_count; ++b) {
            Body& body = bodies[b];
            body.steps.clear();
            body.equations.clear();
            std::array<int, 2> counts{};
            Row leading = identity(), gap = identity();
            for (int i = offsets[b]; i < offsets[b + 1] && crib[i] != 255; ++i) {
                const int label = crib[i];
                if (!body.steps.empty()) {
                    const auto first = leading[positions[cipher[i]]];
                    const auto wanted = sites[label];
                    const auto last = std::find(gap.begin(), gap.end(), wanted) - gap.begin();
                    body.equations.push_back({static_cast<int>(body.steps.size()), first,
                                              static_cast<uint8_t>(last), counts});
                }
                const int which = label == free_rows[0] ? 0 : label == free_rows[1] ? 1 : -1;
                if (which >= 0) {
                    if (body.steps.empty()) leading = gap;
                    else {
                        body.steps.back().gap = gap;
                        body.steps.back().inverse_gap = inverse(gap);
                    }
                    body.steps.push_back({which, identity(), identity()});
                    ++counts[which];
                    gap = identity();
                } else {
                    gap = lookup(key[label]->push, gap);
                }
            }
        }
    }

    using Condition = std::pair<const Body*, const Equation*>;

    static bool holds(const Condition& constraint, const std::array<const Move*, 2>& chosen) {
        const auto& [body, equation] = constraint;
        int at = equation->first;
        for (int j = 0; j < equation->length; ++j) {
            const auto& event = body->steps[j];
            at = chosen[event.letter]->push[at];
            if (j + 1 < equation->length) at = event.gap[at];
        }
        return at == equation->last;
    }

    static std::pair<int, int> isolate(const Condition& constraint, int dependent, const Move& primary) {
        const auto& [body, equation] = constraint;
        int input = equation->first, output = equation->last;
        for (int j = 0; body->steps[j].letter != dependent; ++j) {
            const auto& event = body->steps[j];
            input = event.gap[primary.push[input]];
        }
        for (int j = equation->length - 1; body->steps[j].letter != dependent; --j) {
            output = body->steps[j - 1].inverse_gap[primary.pull[output]];
        }
        return {input, output};
    }

    bool decode() {
        for (const int b : replay_order) {
            Row state = positions;
            for (int i = offsets[b]; i < offsets[b + 1]; ++i) {
                const auto label = reader[state[cipher[i]]];
                if (label == 255 || (crib[i] != 255 && label != crib[i])) return false;
                text[i] = label;
                state = lookup(key[label]->push, state);
            }
        }
        return true;
    }

    // Independent replay in forward deck coordinates for each distinct reading.
    bool encode() const {
        for (int b = 0; b < body_count; ++b) {
            Row deck = reset;
            for (int i = offsets[b]; i < offsets[b + 1]; ++i) {
                const auto label = static_cast<uint8_t>(text[i]);
                if (deck[sites[label]] != cipher[i]) return false;
                deck = lookup(deck, key[label]->pull);
            }
        }
        return true;
    }

    void pair(int x, int y, PairStats& stats) {
        free_rows = {x, y};
        stats.x = x;
        stats.y = y;
        equations();
        std::array<std::vector<Condition>, 2> unary;
        std::vector<Condition> mixed;
        for (const auto& body : bodies) {
            for (const auto& equation : body.equations) {
                if (equation.uses[0] && equation.uses[1]) mixed.emplace_back(&body, &equation);
                else unary[equation.uses[1] > 0].emplace_back(&body, &equation);
            }
        }
        auto easiest = [](const Condition& a, const Condition& b) { return a.second->length < b.second->length; };
        std::array<std::vector<int>, 2> domains;
        for (int side = 0; side < 2; ++side) {
            std::stable_sort(unary[side].begin(), unary[side].end(), easiest);
            for (int i = 0; i < static_cast<int>(options.size()); ++i) {
                if (!check_time()) return;
                const std::array<const Move*, 2> chosen{&options[i], &options[i]};
                if (std::all_of(unary[side].begin(), unary[side].end(), [&](const Condition& test) {
                    return holds(test, chosen);
                })) domains[side].push_back(i);
            }
        }
        stats.unary_x = domains[0].size();
        stats.unary_y = domains[1].size();
        const int primary = domains[0].size() <= domains[1].size() ? 0 : 1;
        const int dependent = 1 - primary;
        std::vector<Condition> isolated, remaining;
        for (const auto& condition : mixed) {
            (condition.second->uses[dependent] == 1 ? isolated : remaining).push_back(condition);
        }
        std::stable_sort(isolated.begin(), isolated.end(), easiest);
        std::stable_sort(remaining.begin(), remaining.end(), easiest);
        using Postings = std::array<std::array<std::vector<int>, capacity>, capacity>;
        Postings postings;
        if (!isolated.empty()) {
            for (const int j : domains[dependent]) {
                for (int at = 0; at < n; ++at) postings[at][options[j].push[at]].push_back(j);
            }
        }
        const Move* saved_x = key[x];
        const Move* saved_y = key[y];
        std::array<const Move*, 2> chosen{};
        std::array<int, 2> ids{};
        for (const int i : domains[primary]) {
            if (!check_time()) break;
            ids[primary] = i;
            chosen[primary] = &options[i];
            const std::vector<int>* possible = &domains[dependent];
            std::array<std::pair<int, int>, capacity> needed{};
            Row required;
            required.fill(255);
            int count = 0;
            bool feasible = true;
            for (const auto& constraint : isolated) {
                auto [from, to] = isolate(constraint, dependent, options[i]);
                if (required[from] == to) continue;
                const auto& posting = postings[from][to];
                if (required[from] != 255 || posting.empty()) {
                    feasible = false;
                    break;
                }
                required[from] = to;
                needed[count++] = {from, to};
                if (posting.size() < possible->size()) possible = &posting;
            }
            if (!feasible) continue;
            for (const int j : *possible) {
                if (!check_time()) break;
                ++stats.combinations;
                ids[dependent] = j;
                chosen[dependent] = &options[j];
                const auto& push = options[j].push;
                if (!std::all_of(needed.begin(), needed.begin() + count, [&](const auto& requirement) {
                    return push[requirement.first] == requirement.second;
                })) continue;
                if (!std::all_of(remaining.begin(), remaining.end(), [&](const Condition& constraint) {
                    return holds(constraint, chosen);
                })) continue;
                ++stats.crop_keys;
                key[x] = chosen[0];
                key[y] = chosen[1];
                if (!decode()) continue;
                ++stats.full_keys;
                const auto [reading, inserted] = seen.insert(text);
                if (!inserted) continue;
                if (!encode()) throw std::logic_error("independent forward replay failed");
                ++stats.new_readings;
                if (static_cast<int>(seen.size()) > cap) {
                    status = 1;
                    break;
                }
                repairs.push_back({&*reading, static_cast<uint8_t>(x), static_cast<uint8_t>(y), ids[0], ids[1]});
            }
            if (status) break;
        }
        key[x] = saved_x;
        key[y] = saved_y;
    }
};
}

extern "C" int tr1663_search(int n, int a, const uint8_t* reset, const uint8_t* rows,
        const uint8_t* sites, const uint8_t* cipher, const uint8_t* crib, const int* lengths,
        const char* path, int cap, double deadline, uint64_t* metrics) {
    try {
        Search search{};
        search.n = n;
        search.reset = identity();
        std::copy_n(reset, n, search.reset.begin());
        search.positions = inverse(search.reset);
        search.sites = sites;
        search.cipher = cipher;
        search.crib = crib;
        search.cap = cap;
        search.deadline = deadline;
        search.options = catalogue(n);
        search.reader.fill(255);
        std::vector<Move> fixed(a);
        std::vector<int> counts(a);
        for (int j = 0; j < a; ++j) {
            Row row = identity();
            std::copy_n(rows + j * n, n, row.begin());
            fixed[j] = move_for(row, n);
            search.key.push_back(&fixed[j]);
            search.reader[sites[j]] = j;
        }
        std::array<int, body_count> first_failure{};
        for (int b = 0; b < body_count; ++b) {
            search.replay_order[b] = b;
            search.offsets[b + 1] = search.offsets[b] + lengths[b];
            const int stop = search.offsets[b + 1];
            first_failure[b] = 1000000;
            Row positions = search.positions;
            for (int i = search.offsets[b]; i < stop; ++i) {
                const int label = search.reader[positions[cipher[i]]];
                if (crib[i] != 255) {
                    if (label != crib[i]) return -3;
                    ++counts[label];

                }
                if (label == 255) {
                    first_failure[b] = i - search.offsets[b];
                    break;
                }
                positions = lookup(search.key[label]->push, positions);
            }
        }
        std::stable_sort(search.replay_order.begin(), search.replay_order.end(), [&](int x, int y) {
            return first_failure[x] < first_failure[y];
        });
        search.text.resize(search.offsets.back());
        std::vector<std::pair<int, int>> pairs;
        for (int x = 0; x < a; ++x) for (int y = x + 1; y < a; ++y) pairs.emplace_back(x, y);
        std::stable_sort(pairs.begin(), pairs.end(), [&](const auto& x, const auto& y) {
            return counts[x.first] + counts[x.second] < counts[y.first] + counts[y.second];
        });
        std::array<PairStats, max_pairs> stats{};
        uint64_t started = 0, complete = 0;
        for (const auto& [x, y] : pairs) {
            if (awake() >= deadline) search.status = 2;
            if (search.status) break;
            search.pair(x, y, stats[started++]);
            if (!search.status) ++complete;
        }
        metrics[0] = pairs.size();
        metrics[1] = started;
        metrics[2] = complete;
        metrics[3] = search.seen.size();
        metrics[4] = search.options.size();
        for (uint64_t j = 0; j < started; ++j) {
            const auto& s = stats[j];
            const std::array<uint64_t, 8> record{s.x, s.y, s.unary_x, s.unary_y, s.combinations,
                                                s.crop_keys, s.full_keys, s.new_readings};
            std::copy(record.begin(), record.end(), metrics + 5 + j * record.size());
        }
        if (search.status) return search.status;
        std::ofstream out(path, std::ios::binary | std::ios::trunc);
        for (const auto& repair : search.repairs) {
            if (!search.check_time()) return search.status;
            out.put(repair.x);
            out.put(repair.y);
            out.write(reinterpret_cast<const char*>(search.options[repair.first].row.data()), n);
            out.write(reinterpret_cast<const char*>(search.options[repair.second].row.data()), n);
            out.write(repair.reading->data(), repair.reading->size());
        }
        out.close();
        return out ? 0 : -2;
    } catch (...) {
        return -1;
    }
}
