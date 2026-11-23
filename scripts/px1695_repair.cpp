// Improve a 43-card puzzle proposal using only emitted glyphs in supplied prefixes.
#include <algorithm>
#include <array>
#include <chrono>
#include <compare>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>

using Clock = std::chrono::steady_clock;
using Time = Clock::time_point;
constexpr int max_cards = 83;
constexpr int no_position = 1000000;

struct Score {
    int leading = 0;
    int hits = 0;
    auto operator<=>(const Score&) const = default;
};

struct Move {
    int size = 0;
    std::array<int, 4> site{}, source{};
    bool operator==(const Move&) const = default;
};

using Row = std::vector<int>;

Move sparse(const Row& row) {
    Move move;
    for (int i = 0; i < int(row.size()); ++i)
        if (row[i] != i) {
            if (move.size >= 4) throw std::invalid_argument("Move support exceeds four");
            move.site[move.size++] = i;
        }
    for (int i = 0; i < move.size; ++i) {
        auto end = move.site.begin() + move.size;
        auto at = std::find(move.site.begin(), end, row[move.site[i]]);
        if (at == end) throw std::invalid_argument("Move does not preserve support");
        move.source[i] = int(at - move.site.begin());
    }
    return move;
}

Row dense(const Move& move, int n) {
    Row row(n);
    std::iota(row.begin(), row.end(), 0);
    for (int i = 0; i < move.size; ++i) row[move.site[i]] = move.site[move.source[i]];
    return row;
}

struct Key {
    Row names;
    std::vector<Move> moves;
};

struct Body {
    Row letters, glyphs;
};

struct Problem {
    int n = 0, a = 0;
    Row readers;
    std::vector<Body> bodies;
    Key initial;
    std::vector<std::vector<Move>> ranks;
    int total = 0;
};

Row read_row(std::istream& stream, int n) {
    Row row(n);
    for (int& x : row) stream >> x;
    return row;
}

Problem load(const std::string& input) {
    std::ifstream f(input);
    Problem p;
    int bodies = 0;
    f >> p.n >> p.a >> bodies;
    if (!f || p.n < 2 || p.n > max_cards || p.a < 1 || p.a > p.n || bodies < 1)
        throw std::invalid_argument("Invalid prefix dimensions");
    p.readers = read_row(f, p.a);
    for (int m = 0; m < bodies; ++m) {
        int len = 0;
        f >> len;
        if (len < 1) throw std::invalid_argument("Empty prefix");
        p.total += len;
        p.bodies.push_back({read_row(f, len), read_row(f, len)});
    }
    p.initial.names = read_row(f, p.n);
    for (int j = 0; j < p.a; ++j) p.initial.moves.push_back(sparse(read_row(f, p.n)));
    p.ranks.resize(p.a);
    for (auto& ranks : p.ranks) {
        int count = 0;
        f >> count;
        for (int j = 0; j < count; ++j) ranks.push_back(sparse(read_row(f, p.n)));
    }
    if (!f) throw std::invalid_argument("Invalid prefix payload");
    return p;
}

std::vector<Move> menu(const Problem& p, int letter) {
    std::vector<Move> options;
    Row reads(p.n);
    for (int site : p.readers) reads[site] = 1;
    int forbidden = (p.readers[letter] + p.n - 1) % p.n;
    auto consider = [&](Move move) {
        int preimage = forbidden;
        for (int k = 0; k < move.size; ++k)
            if (move.site[move.source[k]] == forbidden) preimage = move.site[k];
        if (!reads[preimage]) options.push_back(move);
    };
    consider({});
    if (letter == 0) return options;
    for (int i = 0; i < p.n; ++i)
        for (int j = i + 1; j < p.n; ++j)
            for (int k = j + 1; k < p.n; ++k) {
                consider({3, {i, j, k}, {1, 2, 0}});
                consider({3, {i, j, k}, {2, 0, 1}});
                for (int l = k + 1; l < p.n; ++l) {
                    consider({4, {i, j, k, l}, {1, 0, 3, 2}});
                    consider({4, {i, j, k, l}, {2, 3, 0, 1}});
                    consider({4, {i, j, k, l}, {3, 2, 1, 0}});
                }
            }
    return options;
}

struct Deck {
    std::array<uint8_t, max_cards> cards{};
    int head = 0, size;

    explicit Deck(const Row& names) : size(int(names.size())) {
        std::copy(names.begin(), names.end(), cards.begin());
    }

    int physical(int site) const {
        int at = head + site;
        return at < size ? at : at - size;
    }

    int at(int site) const { return cards[physical(site)]; }

    void advance(const Move& move) {
        if (++head == size) head = 0;
        int sites[4];
        uint8_t old[4];
        for (int i = 0; i < move.size; ++i) {
            sites[i] = physical(move.site[i]);
            old[i] = cards[sites[i]];
        }
        for (int i = 0; i < move.size; ++i) cards[sites[i]] = old[move.source[i]];
    }
};

struct Trace {
    std::vector<Deck> states;
    Row hits;
    Score score;
};

std::vector<Trace> traces(const Problem& p, const Key& key) {
    std::vector<Trace> result;
    for (const auto& body : p.bodies) {
        Deck deck(key.names);
        Trace trace;
        const int len = int(body.letters.size());
        for (int j = 0; j < len; ++j) {
            trace.states.push_back(deck);
            int letter = body.letters[j];
            bool hit = deck.at(p.readers[letter]) == body.glyphs[j];
            trace.hits.push_back(trace.score.hits += hit);
            if (hit && trace.score.leading == j) ++trace.score.leading;
            deck.advance(key.moves[letter]);
        }
        result.push_back(std::move(trace));
    }
    return result;
}

Score sum_scores(const std::vector<Trace>& trace) {
    Score sum;
    for (const auto& body : trace) {
        sum.leading += body.score.leading;
        sum.hits += body.score.hits;
    }
    return sum;
}

struct Slice {
    const Body* body;
    Deck before;
    int first, last, leading, hits;
    Row tail_slots;
};

struct Affected {
    std::vector<Slice> slices;
    int leading = 0, hits = 0;
};

Affected affected(const Problem& p, const Key& key, const std::vector<Trace>& trace, int target) {
    Affected a;
    Row indexes(p.n);
    std::iota(indexes.begin(), indexes.end(), 0);
    for (size_t m = 0; m < p.bodies.size(); ++m) {
        const auto& body = p.bodies[m];
        const auto& old = trace[m];
        auto end = body.letters.end() - 1;
        auto start = std::find(body.letters.begin(), end, target);
        if (start == end) {
            a.leading += old.score.leading;
            a.hits += old.score.hits;
            continue;
        }
        const int first = int(start - body.letters.begin());
        const int last = int(std::find(std::make_reverse_iterator(end), body.letters.rend(),
                                       target).base() - body.letters.begin()) - 1;
        Slice slice{&body, old.states[first], first, last, std::min(first + 1, old.score.leading),
                    old.hits[first], {}};
        Deck ordinal(indexes);
        for (int j = last + 1; j < int(body.letters.size()); ++j) {
            int letter = body.letters[j];
            slice.tail_slots.push_back(ordinal.at(p.readers[letter]));
            ordinal.advance(key.moves[letter]);
        }
        a.slices.push_back(std::move(slice));
    }
    return a;
}

template<bool leading_only>
int slice_score(const Problem& p, const Key& key, const Slice& slice, int target, const Move& candidate) {
    if (leading_only && slice.leading <= slice.first) return slice.leading;
    int count = leading_only ? slice.leading : slice.hits;
    const auto& body = *slice.body;
    Deck deck = slice.before;
    deck.advance(candidate);
    for (int j = slice.first + 1; j <= slice.last; ++j) {
        int letter = body.letters[j];
        bool hit = deck.at(p.readers[letter]) == body.glyphs[j];
        if (leading_only && !hit) return count;
        count += hit;
        deck.advance(letter == target ? candidate : key.moves[letter]);
    }
    for (size_t k = 0; k < slice.tail_slots.size(); ++k) {
        bool hit = deck.at(slice.tail_slots[k]) == body.glyphs[slice.last + 1 + k];
        if (leading_only && !hit) return count;
        count += hit;
    }
    return count;
}

struct Best {
    Score score;
    Move move;
    int evaluated = 0, ties = 0;
    bool complete = false;
};

Best best_row(const Problem& p, const Key& key, const std::vector<Trace>& trace, int target,
              const std::vector<Move>& options, Time deadline) {
    const auto a = affected(p, key, trace, target);
    Best result{sum_scores(trace), key.moves[target]};
    if (a.slices.empty()) {
        result.ties = result.evaluated = int(options.size());
        result.complete = true;
        return result;
    }
    for (const auto& candidate : options) {
        if ((result.evaluated & 255) == 0 && Clock::now() >= deadline) return result;
        ++result.evaluated;
        Score score{a.leading, a.hits};
        for (const Slice& slice : a.slices)
            score.leading += slice_score<true>(p, key, slice, target, candidate);
        if (score.leading < result.score.leading) continue;
        if (score.leading == p.total) score.hits = p.total;
        else
            for (const Slice& slice : a.slices)
                score.hits += slice_score<false>(p, key, slice, target, candidate);
        if (score > result.score) {
            result.score = score;
            result.move = candidate;
            result.ties = 1;
        } else if (score == result.score) {
            ++result.ties;
        }
    }
    result.complete = true;
    return result;
}

struct Reset {
    Score score;
    int first = -1, second = -1;
};

Reset best_reset(const Problem& p, const Key& key, Score old) {
    Key ordinal = key;
    std::iota(ordinal.names.begin(), ordinal.names.end(), 0);
    auto trace = traces(p, ordinal);
    std::vector<Body> slots = p.bodies;
    for (size_t m = 0; m < slots.size(); ++m)
        for (size_t j = 0; j < slots[m].letters.size(); ++j)
            slots[m].letters[j] = trace[m].states[j].at(p.readers[slots[m].letters[j]]);
    Reset best{old};
    Row names = key.names;
    for (int i = 0; i < p.n; ++i)
        for (int j = i + 1; j < p.n; ++j) {
            std::swap(names[i], names[j]);
            Score score;
            for (const auto& body : slots) {
                int run = 0;
                for (size_t k = 0; k < body.letters.size(); ++k) {
                    bool hit = names[body.letters[k]] == body.glyphs[k];
                    score.hits += hit;
                    if (hit && run == int(k)) ++run;
                }
                score.leading += run;
            }
            if (score > best.score) best = {score, i, j};
            std::swap(names[i], names[j]);
        }
    return best;
}

Row row_order(const Problem& p, const std::vector<Trace>& trace) {
    Row emitted(p.a, no_position), causal(p.a, no_position), first(p.a, no_position);
    for (size_t m = 0; m < p.bodies.size(); ++m) {
        const auto& body = p.bodies[m];
        const auto& old = trace[m];
        Row used(p.a);
        for (size_t j = 0; j < body.letters.size(); ++j) {
            int letter = body.letters[j], position = int(j * p.bodies.size() + m);
            const bool hit = old.hits[j] != (j ? old.hits[j - 1] : 0);
            if (!hit) {
                emitted[letter] = std::min(emitted[letter], position);
                for (int x = 1; x < p.a; ++x)
                    if (used[x]) causal[x] = std::min(causal[x], position);
            }
            if (j + 1 < body.letters.size()) {
                used[letter] = 1;
                first[letter] = std::min(first[letter], position);
            }
        }
    }
    Row order;
    for (int x = 1; x < p.a; ++x)
        if (first[x] != no_position) order.push_back(x);
    std::sort(order.begin(), order.end(), [&](int x, int y) {
        return std::tie(emitted[x], causal[x], first[x], x) < std::tie(emitted[y], causal[y], first[y], y);
    });
    return order;
}

void print_row(std::ostream& out, const Row& row) {
    out << '[';
    for (size_t i = 0; i < row.size(); ++i) out << (i ? "," : "") << row[i];
    out << ']';
}

void print_key(std::ostream& out, const Problem& p, const Key& key) {
    out << "\"q\":";
    print_row(out, key.names);
    out << ",\"T\":[";
    for (int i = 0; i < p.a; ++i) {
        if (i) out << ',';
        print_row(out, dense(key.moves[i], p.n));
    }
    out << ']';
}

void print_score(std::ostream& out, Score score) {
    out << '[' << score.leading << ',' << score.hits << ']';
}

void audit(std::ostream& out, const Problem& p, const Row& targets) {
    auto trace = traces(p, p.initial);
    out << "{\"initial\":";
    print_score(out, sum_scores(trace));
    out << ",\"rows\":[";
    for (size_t i = 0; i < targets.size(); ++i) {
        const int x = targets[i];
        auto result = best_row(p, p.initial, trace, x, menu(p, x), Time::max());
        if (i) out << ',';
        out << "{\"letter\":" << x << ",\"candidates\":" << result.evaluated
            << ",\"ties\":" << result.ties << ",\"site_row\":";
        print_row(out, dense(result.move, p.n));
        out << ",\"score\":";
        print_score(out, result.score);
        out << '}';
    }
    out << "]}\n";
}

void solve(std::ostream& out, const Problem& p, double seconds, uint64_t seed) {
    const auto started = Clock::now();
    const auto deadline = started + std::chrono::duration_cast<Clock::duration>(
        std::chrono::duration<double>(seconds));
    std::mt19937_64 rng(seed);
    Key current = p.initial, best = current;
    auto trace = traces(p, current);
    auto current_score = sum_scores(trace);
    const Score initial = current_score;
    auto best_score = initial;
    uint64_t evaluated = 0;
    int rows = 0, swaps = 0, restarts = 0, sweeps = 0;
    std::vector<std::vector<Move>> menus(p.a);
    auto get_menu = [&](int x) -> const std::vector<Move>& {
        if (menus[x].empty()) menus[x] = menu(p, x);
        return menus[x];
    };
    auto update = [&] {
        trace = traces(p, current);
        current_score = sum_scores(trace);
        if (current_score > best_score) {
            best = current;
            best_score = current_score;
        }
    };
    while (best_score.leading < p.total && Clock::now() < deadline) {
        bool improved = false;
        const auto order = row_order(p, trace);
        for (int x : order) {
            if (best_score.leading == p.total || Clock::now() >= deadline) break;
            const auto result = best_row(p, current, trace, x, get_menu(x), deadline);
            evaluated += result.evaluated;
            if (!result.complete) break;
            ++rows;
            if (result.score > current_score) {
                current.moves[x] = result.move;
                update();
                if (current_score != result.score) throw std::logic_error("Row score replay mismatch");
                improved = true;
            }
        }
        if (best_score.leading == p.total || Clock::now() >= deadline) break;
        const auto reset = best_reset(p, current, current_score);
        if (reset.first >= 0) {
            std::swap(current.names[reset.first], current.names[reset.second]);
            update();
            if (current_score != reset.score) throw std::logic_error("Name score replay mismatch");
            improved = true;
            ++swaps;
        }
        ++sweeps;
        if (improved) continue;
        current = best;
        auto restart = row_order(p, traces(p, current));
        if (restart.empty()) break;
        // Cycle from small local perturbations to a new top-eight combination.
        constexpr int sizes[] = {1, 2, 4, 8, max_cards};
        int width = std::min(sizes[restarts % 5], int(restart.size()));
        std::shuffle(restart.begin(), restart.end(), rng);
        for (int j = 0; j < width; ++j) {
            const int x = restart[j];
            const auto& choices = p.ranks[x].empty() ? get_menu(x) : p.ranks[x];
            current.moves[x] = choices[rng() % choices.size()];
        }
        ++restarts;
        update();
    }
    out << "{";
    print_key(out, p, best);
    out << ",\"initial\":";
    print_score(out, initial);
    out << ",\"final\":";
    print_score(out, best_score);
    out << ",\"row_candidates\":" << evaluated << ",\"exact_row_updates_tested\":" << rows
        << ",\"reset_swaps\":" << swaps << ",\"restarts\":" << restarts << ",\"sweeps\":" << sweeps
        << ",\"seconds\":" << std::chrono::duration<double>(Clock::now() - started).count()
        << ",\"stop\":\"" << (best_score.leading == p.total ? "FULL_PREFIX" : "TIME_OR_STALL") << "\"}\n";
}

int main(int argc, char** argv) {
    try {
        if (argc < 4) return 2;
        const auto p = load(argv[2]);
        std::ofstream out(argv[3]);
        std::string mode = argv[1];
        if (mode == "solve" && argc == 6) solve(out, p, std::stod(argv[4]), std::stoull(argv[5]));
        else if (mode == "audit") {
            Row targets;
            for (int i = 4; i < argc; ++i) {
                int x = std::stoi(argv[i]);
                if (x < 0 || x >= p.a) throw std::invalid_argument("Invalid target row");
                targets.push_back(x);
            }
            audit(out, p, targets);
        } else return 2;
        return out ? 0 : 3;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 4;
    }
}
