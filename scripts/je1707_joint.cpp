// Exact fixed-reset replay across the rows identified by one-row reading witnesses.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <limits>
#include <memory>
#include <optional>
#include <stdexcept>
#include <string>
#include <tuple>
#include <unordered_set>
#include <vector>

using Card = std::uint8_t;
constexpr int max_cards = 37;
constexpr int max_letters = 27;
constexpr int max_bodies = 9;
constexpr std::size_t reading_limit = 8000000;
constexpr std::size_t witness_key_limit = 16000000;
constexpr int witness_depth = 5;
using Row = std::array<Card, max_cards>;
using Mask = std::uint64_t;
using Big = std::array<std::uint32_t, 24>;
using KeyCode = std::array<int, max_letters>;
using KeyEdits = std::array<std::uint32_t, witness_depth>;
constexpr std::uint64_t base = 1000000000;

struct KeyHash {
    std::size_t operator()(const KeyEdits& code) const {
        std::size_t hash = 0xcbf29ce484222325ULL;
        for (int row : code) hash = (hash ^ unsigned(row)) * 0x100000001b3ULL;
        return hash;
    }
};

double awake() {
    timespec now{};
    clock_gettime(CLOCK_UPTIME_RAW, &now);
    return now.tv_sec + now.tv_nsec * 1e-9;
}

std::string decimal(const Big& count) {
    int used = count.size() - 1;
    while (used > 0 && !count[used]) --used;
    std::string value = std::to_string(count[used]);
    while (used > 0) {
        auto digits = std::to_string(count[--used]);
        value += std::string(9 - digits.size(), '0') + digits;
    }
    return value;
}

struct Observation {
    int start, end, slot, expected;
};

struct DeckDomain {
    std::vector<int> keys;
    std::array<Mask, max_cards> forward{}, reverse{};
    std::uint64_t generation{};
};

using Domains = std::array<std::shared_ptr<const DeckDomain>, max_letters>;

struct Arc {
    int index, row, slot;
    Mask choices;
};

struct Cursor {
    std::size_t at{};
    Arc blocked{0, -1, 0, 0};
    std::uint64_t generation{};
};

struct MoveSupport {
    std::array<Card, 4> sources{};
    int count{};
};

struct Witness {
    KeyCode code;
    std::vector<Card> text;
    double score;
    std::size_t index;
    std::array<double, max_bodies> bodies{};
};

struct Stop { bool size_limit = false; };

class Search {
public:
    int n{}, alphabet{}, bodies{};
    double deadline;
    bool literal;
    Row reset{}, reader{}, sites{};
    std::array<Row, max_letters> original{}, fixed_inverse{};
    std::array<int, max_letters> fixed{}, variable{};
    std::vector<Row> menu;
    std::vector<MoveSupport> supports;
    std::vector<int> offsets, hidden_ends;
    std::vector<std::size_t> suffix_offsets;
    std::vector<Observation> prefix, suffix;
    std::vector<Card> cipher, crib, reference, text, winner;
    std::vector<double> model;
    std::array<Row, max_letters> winning_moves{};
    double best{}, stock_score{};
    std::size_t calls{}, known_calls{}, hidden_calls{}, leaves{}, best_index{}, ties{1};
    std::uint64_t domain_generation{};
    Big legal_keys{};
    std::unordered_set<std::string> readings;
    std::vector<std::pair<std::vector<Card>, std::string>> tiny_projection;
    KeyCode base_key{};
    std::unordered_set<KeyEdits, KeyHash> witness_keys;
    std::vector<KeyCode> expanded;

    Search(std::istream& in, double limit, bool audit) : deadline(limit), literal(audit) {
        in >> n >> alphabet >> bodies;
        if (!in || n < 2 || n > max_cards || alphabet < 2 || alphabet > max_letters ||
                bodies < 1 || bodies > max_bodies)
            throw std::runtime_error("Invalid puzzle dimensions");
        reader.fill(255);
        for (int x = 0; x < alphabet; ++x) {
            int site;
            in >> site;
            sites[x] = site;
            reader[site] = x;
        }
        for (int slot = 0; slot < n; ++slot) {
            int glyph;
            in >> glyph;
            reset[glyph] = slot;
        }
        for (int x = 0; x < alphabet; ++x) {
            for (int slot = 0; slot < n; ++slot) {
                int source;
                in >> source;
                const int old = (source + 1) % n;
                original[x][old] = slot;
                fixed_inverse[x][slot] = old;
            }
            in >> fixed[x];
        }
        offsets.push_back(0);
        for (int body = 0; body < bodies; ++body) {
            int size;
            in >> size;
            for (int i = 0; i < size; ++i) {
                int g;
                in >> g;
                cipher.push_back(g);
            }
            for (int i = 0; i < size; ++i) {
                int x;
                in >> x;
                crib.push_back(x < 0 ? 255 : x);
                if (x < 0 && i >= 4) hidden_ends.push_back(offsets.back() + i);
            }
            for (int i = 0; i < size; ++i) {
                int x;
                in >> x;
                reference.push_back(x);
            }
            offsets.push_back(offsets.back() + size);
        }
        if (!in) throw std::runtime_error("Truncated puzzle input");
        text = reference;
        winner = reference;
        winning_moves = original;
    }

    void guard() {
        if ((++calls & 255) == 0 && awake() >= deadline) throw Stop{};
    }

    void build_menu() {
        Row neutral{};
        for (int old = 0; old < n; ++old) neutral[old] = (old + n - 1) % n;
        auto add = [&](std::initializer_list<int> targets, std::initializer_list<int> sources) {
            Row move = neutral;
            MoveSupport support;
            auto at = sources.begin();
            for (int target : targets) {
                const int old = (*at++ + 1) % n;
                move[old] = target;
                support.sources[support.count++] = old;
            }
            menu.push_back(move);
            supports.push_back(support);
        };
        add({}, {});
        for (int i = 0; i < n; ++i)
            for (int j = i + 1; j < n; ++j)
                for (int k = j + 1; k < n; ++k) {
                    add({i, j, k}, {j, k, i});
                    add({i, j, k}, {k, i, j});
                    for (int l = k + 1; l < n; ++l) {
                        add({i, j, k, l}, {j, i, l, k});
                        add({i, j, k, l}, {k, l, i, j});
                        add({i, j, k, l}, {l, k, j, i});
                    }
                }
    }

    // Step 1703's single-row witness, retaining a row when any legal substitution
    // changes the reading. No answers are consulted, and the other rows stay fixed.
    void find_variable() {
        std::vector<Row> before(reference.size());
        std::vector<std::vector<int>> first(bodies, std::vector<int>(alphabet, -1));
        for (int m = 0; m < bodies; ++m) {
            Row pos = reset;
            for (int i = offsets[m]; i < offsets[m + 1]; ++i) {
                const int x = reference[i];
                if (reader[pos[cipher[i]]] != x || (crib[i] != 255 && crib[i] != x))
                    throw std::runtime_error("Reference did not replay");
                before[i] = pos;
                if (first[m][x] < 0) first[m][x] = i;
                for (int g = 0; g < n; ++g) pos[g] = original[x][pos[g]];
            }
        }
        for (int x = 1; x < alphabet; ++x) {
            if (fixed[x]) continue;
            for (const Row& move : menu) {
                guard();
                if (reader[move[sites[x]]] != 255 || move == original[x]) continue;
                bool replay = true, changed = false;
                for (int m = 0; m < bodies && replay; ++m) {
                    const int start = first[m][x];
                    if (start < 0) continue;
                    Row pos = before[start];
                    for (int g = 0; g < n; ++g) pos[g] = move[pos[g]];
                    for (int i = start + 1; i < offsets[m + 1]; ++i) {
                        const int letter = reader[pos[cipher[i]]];
                        if (letter == 255 || (crib[i] != 255 && crib[i] != letter)) {
                            replay = false;
                            break;
                        }
                        changed |= letter != reference[i];
                        const Row& action = letter == x ? move : original[letter];
                        for (int g = 0; g < n; ++g) pos[g] = action[pos[g]];
                    }
                }
                if (replay && changed) {
                    variable[x] = 1;
                    break;
                }
            }
        }
    }

    std::shared_ptr<DeckDomain> domain(std::vector<int> keys) {
        auto result = std::make_shared<DeckDomain>();
        result->keys = std::move(keys);
        result->generation = ++domain_generation;
        std::array<std::size_t, max_cards> changed{};
        for (int id : result->keys) {
            const auto& move = menu[id];
            const auto& support = supports[id];
            for (int i = 0; i < support.count; ++i) {
                const int slot = support.sources[i];
                result->forward[slot] |= Mask{1} << move[slot];
                result->reverse[move[slot]] |= Mask{1} << slot;
                ++changed[slot];
            }
        }
        for (int slot = 0; slot < n; ++slot) {
            if (changed[slot] == result->keys.size()) continue;
            const int neutral = (slot + n - 1) % n;
            result->forward[slot] |= Mask{1} << neutral;
            result->reverse[neutral] |= Mask{1} << slot;
        }
        return result;
    }

    Mask next(const Domains& domains, int row, int old) const {
        return domains[row] ? domains[row]->forward[old] : Mask{1} << original[row][old];
    }

    Mask previous(const Domains& domains, int row, int dest) const {
        return domains[row] ? domains[row]->reverse[dest] : Mask{1} << fixed_inverse[row][dest];
    }

    static bool single(Mask mask) { return std::has_single_bit(mask); }

    Arc trace(const Domains& domains, const Observation& obs) const {
        int slot = obs.slot >= 0 ? obs.slot : sites[text[obs.start]];
        for (int i = obs.start; i < obs.end; ++i) {
            const int row = text[i];
            const Mask options = next(domains, row, slot);
            if (!single(options)) return {i, row, slot, options};
            slot = std::countr_zero(options);
        }
        return {obs.end, -1, slot, 0};
    }

    bool restrict_arc(Domains& domains, const Arc& arc, int dest) {
        if (!(arc.choices & (Mask{1} << dest))) return false;
        const auto& keys = domains[arc.row]->keys;
        std::vector<int> narrowed;
        for (int id : keys)
            if (menu[id][arc.slot] == dest) narrowed.push_back(id);
        domains[arc.row] = domain(std::move(narrowed));
        return true;
    }

    void prepare_paths() {
        suffix_offsets.push_back(0);
        for (int m = 0; m < bodies; ++m) {
            std::array<int, max_cards> last;
            last.fill(-1);
            for (int i = offsets[m]; i < offsets[m + 1]; ++i) {
                const int start = last[cipher[i]];
                const int slot = start < 0 ? reset[cipher[i]] :
                    (crib[start] == 255 ? -1 : sites[crib[start]]);
                Observation obs{start < 0 ? offsets[m] : start, i, slot, crib[i]};
                if (crib[i] == 255) suffix.push_back(obs);
                else prefix.push_back(obs);
                last[cipher[i]] = i;
            }
            suffix_offsets.push_back(suffix.size());
        }
        auto rank = [&](const Observation& obs) {
            int free = 0;
            for (int i = obs.start; i < obs.end; ++i) free += variable[reference[i]];
            return std::tuple(free, obs.end - obs.start, obs.end);
        };
        std::sort(prefix.begin(), prefix.end(), [&](const auto& a, const auto& b) {
            return rank(a) < rank(b);
        });
    }

    void known(Domains domains, const std::vector<Observation>& observations) {
        guard();
        ++known_calls;
        std::vector<Observation> pending, remaining = observations;
        Arc branch{};
        for (;;) {
            pending.clear();
            bool shrank = false;
            for (const auto& obs : remaining) {
                const auto arc = trace(domains, obs);
                const int wanted = sites[obs.expected];
                if (arc.row < 0) {
                    if (arc.slot != wanted) return;
                    continue;
                }
                int slot = wanted, at = obs.end - 1;
                for (; at > arc.index; --at) {
                    const auto options = previous(domains, text[at], slot);
                    if (!single(options)) break;
                    slot = std::countr_zero(options);
                }
                if (at == arc.index) {
                    if (!restrict_arc(domains, arc, slot)) return;
                    shrank = true;
                    continue;
                }
                if (pending.empty()) branch = arc;
                pending.push_back(obs);
            }
            if (pending.empty()) {
                std::array<Cursor, max_bodies> cursors;
                for (int m = 0; m < bodies; ++m) cursors[m].at = suffix_offsets[m];
                hidden(std::move(domains), cursors);
                return;
            }
            if (!shrank) break;
            remaining.swap(pending);
        }
        for (auto choices = branch.choices; choices; choices &= choices - 1) {
            Domains alternative = domains;
            restrict_arc(alternative, branch, std::countr_zero(choices));
            known(std::move(alternative), pending);
        }
    }

    // Detect an impossible reader before branching a path whose remainder is fixed.
    Mask reader_destinations(const Domains& domains, const Arc& arc, int end) const {
        Mask allowed = 0;
        for (auto choices = arc.choices; choices; choices &= choices - 1) {
            const int dest = std::countr_zero(choices);
            int slot = dest, i = arc.index + 1;
            for (; i < end; ++i) {
                const auto options = next(domains, text[i], slot);
                if (!single(options)) break;
                slot = std::countr_zero(options);
            }
            if (i < end || reader[slot] != 255) allowed |= Mask{1} << dest;
        }
        return allowed;
    }

    void hidden(Domains domains, std::array<Cursor, max_bodies> cursors) {
        guard();
        ++hidden_calls;
        Arc branch{0, -1, 0, 0};
        for (;;) {
            auto priority = std::tuple(std::numeric_limits<int>::max(), suffix.size());
            bool changed = false;
            for (int m = 0; m < bodies && !changed; ++m) {
                auto& cursor = cursors[m];
                const auto end = suffix_offsets[m + 1];
                if (cursor.at == end) continue;
                if (cursor.blocked.row < 0 ||
                        cursor.generation != domains[cursor.blocked.row]->generation) {
                    for (; cursor.at < end; ++cursor.at) {
                        const auto& obs = suffix[cursor.at];
                        auto arc = trace(domains, obs);
                        if (arc.row < 0) {
                            const int x = reader[arc.slot];
                            if (x == 255) return;
                            text[obs.end] = x;
                            continue;
                        }
                        arc.choices = reader_destinations(domains, arc, obs.end);
                        if (!arc.choices) return;
                        if (single(arc.choices)) {
                            restrict_arc(domains, arc, std::countr_zero(arc.choices));
                            cursor.blocked.row = -1;
                            changed = true;
                        } else {
                            cursor.blocked = arc;
                            cursor.generation = domains[arc.row]->generation;
                        }
                        break;
                    }
                }
                if (cursor.at == end || changed) continue;
                const auto rank = std::tuple(std::popcount(cursor.blocked.choices), end - cursor.at);
                if (rank < priority) {
                    priority = rank;
                    branch = cursor.blocked;
                }
            }
            if (!changed) break;
            branch.row = -1;
        }
        if (branch.row < 0) {
            add_reading(domains);
            return;
        }
        for (auto choices = branch.choices; choices; choices &= choices - 1) {
            Domains alternative = domains;
            restrict_arc(alternative, branch, std::countr_zero(choices));
            hidden(std::move(alternative), cursors);
        }
    }

    double score(const std::vector<Card>& reading) const {
        double result = 0;
        if (model.empty()) return result;
        for (int i : hidden_ends) {
            int code = 0;
            for (int j = i - 4; j <= i; ++j) code = 27 * code + reading[j];
            result += model[code];
        }
        return result;
    }

    void add_reading(const Domains& domains) {
        // A leaf fixes only traversed arcs. Every remaining row completion
        // gives precisely this reading, and different leaves have disjoint keys.
        Big count{};
        count[0] = 1;
        int used = 1;
        for (int row = 0; row < alphabet; ++row) {
            if (!domains[row]) continue;
            std::uint64_t carry = 0, size = domains[row]->keys.size();
            for (int i = 0; i < used; ++i) {
                carry += size * count[i];
                count[i] = carry % base;
                carry /= base;
            }
            if (carry) count[used++] = carry;
        }
        std::uint64_t carry = 0;
        for (std::size_t i = 0; i < count.size(); ++i) {
            carry += std::uint64_t{legal_keys[i]} + count[i];
            legal_keys[i] = carry % base;
            carry /= base;
        }
        ++leaves;
        std::vector<Card> signature;
        signature.reserve(suffix.size());
        for (const auto& obs : suffix) signature.push_back(text[obs.end]);
        if (literal) tiny_projection.emplace_back(signature, decimal(count));
        if (!readings.emplace(signature.begin(), signature.end()).second) return;
        if (readings.size() > reading_limit) throw Stop{true};
        if (text == reference) return;
        const double value = score(text);
        if (value == best) ++ties;
        if (value <= best) return;
        best = value;
        best_index = leaves;
        ties = 1;
        winner = text;
        for (int row = 0; row < alphabet; ++row)
            if (domains[row]) winning_moves[row] = menu[domains[row]->keys.front()];
    }

    static bool better(const Witness& one, const Witness& other) {
        if (one.score != other.score) return one.score > other.score;
        return one.index < other.index;
    }

    std::array<double, max_bodies> body_scores(const std::vector<Card>& reading) const {
        std::array<double, max_bodies> scores{};
        if (model.empty()) return scores;
        int body = 0;
        for (int i : hidden_ends) {
            while (i >= offsets[body + 1]) ++body;
            int code = 0;
            for (int j = i - 4; j <= i; ++j) code = 27 * code + reading[j];
            scores[body] += model[code];
        }
        return scores;
    }

    std::optional<Witness> save_witness(const KeyCode& code, const std::vector<Card>& reading) {
        KeyEdits edits{};
        std::size_t edits_used = 0;
        for (int row = 0; row < alphabet; ++row) {
            if (code[row] == base_key[row]) continue;
            edits.at(edits_used++) = (unsigned(row) << 19) | unsigned(code[row] + 1);
        }
        if (!witness_keys.insert(edits).second) return {};
        ++leaves;
        legal_keys[0] = witness_keys.size();
        if (witness_keys.size() > witness_key_limit) throw Stop{true};
        std::vector<Card> signature;
        for (std::size_t i = 0; i < crib.size(); ++i)
            if (crib[i] == 255) signature.push_back(reading[i]);
        if (literal) tiny_projection.emplace_back(signature, "1");
        if (!readings.emplace(signature.begin(), signature.end()).second) return {};
        if (readings.size() > reading_limit) throw Stop{true};
        const double value = score(reading);
        const auto index = leaves - 1;
        if (index && value == best) ++ties;
        if (value > best) {
            best = value;
            best_index = index;
            ties = 1;
            winner = reading;
            for (int x = 0; x < alphabet; ++x) winning_moves[x] = menu[code[x]];
        }
        return Witness{code, reading, value, index, body_scores(reading)};
    }

    // Exhaust the one-row neighborhood as in 1703, saving one next anchor
    // per changed row in each expansion.
    void neighbors(const Witness& anchor, std::vector<Witness>& leaders) {
        guard();
        if (std::find(expanded.begin(), expanded.end(), anchor.code) != expanded.end()) return;
        expanded.push_back(anchor.code);
        std::vector<Row> before(anchor.text.size());
        std::vector<std::vector<int>> first(bodies, std::vector<int>(alphabet, -1));
        for (int m = 0; m < bodies; ++m) {
            Row pos = reset;
            for (int i = offsets[m]; i < offsets[m + 1]; ++i) {
                const int x = anchor.text[i];
                if (reader[pos[cipher[i]]] != x || (crib[i] != 255 && crib[i] != x))
                    throw std::runtime_error("Joint witness did not replay");
                before[i] = pos;
                if (first[m][x] < 0) first[m][x] = i;
                const auto& action = menu[anchor.code[x]];
                for (int g = 0; g < n; ++g) pos[g] = action[pos[g]];
            }
        }
        auto code = anchor.code;
        auto reading = anchor.text;
        for (int x = 1; x < alphabet; ++x) {
            if (fixed[x]) continue;
            std::array<std::optional<Witness>, max_bodies + 1> leaders_by_score;
            for (std::size_t id = 0; id < menu.size(); ++id) {
                guard();
                const auto& move = menu[id];
                if (reader[move[sites[x]]] != 255 || int(id) == anchor.code[x]) continue;
                bool replay = true;
                for (int m = 0; m < bodies && replay; ++m) {
                    const int start = first[m][x];
                    if (start < 0) continue;
                    Row pos = before[start];
                    for (int g = 0; g < n; ++g) pos[g] = move[pos[g]];
                    for (int i = start + 1; i < offsets[m + 1]; ++i) {
                        const int letter = reader[pos[cipher[i]]];
                        if (letter == 255 || (crib[i] != 255 && crib[i] != letter)) {
                            replay = false;
                            break;
                        }
                        reading[i] = letter;
                        const Row& action = letter == x ? move : menu[anchor.code[letter]];
                        for (int g = 0; g < n; ++g) pos[g] = action[pos[g]];
                    }
                }
                if (!replay) continue;
                code[x] = id;
                const auto found = save_witness(code, reading);
                if (!found) continue;
                auto& overall = leaders_by_score.back();
                if (!overall || better(*found, *overall)) overall = found;
                for (int m = 0; m < bodies; ++m) {
                    const auto lo = offsets[m], hi = offsets[m + 1];
                    if (std::equal(reading.begin() + lo, reading.begin() + hi, anchor.text.begin() + lo))
                        continue;
                    auto& local = leaders_by_score[m];
                    if (!local || found->bodies[m] > local->bodies[m] ||
                            (found->bodies[m] == local->bodies[m] && found->index < local->index))
                        local = found;
                }
            }
            code[x] = anchor.code[x];
            reading = anchor.text;
            for (auto& candidate : leaders_by_score) {
                if (candidate) {
                    variable[x] = 1;
                    leaders.push_back(std::move(*candidate));
                }
            }
        }
    }

    std::vector<Witness> frontier_for(std::vector<Witness>& candidates,
                                     const std::array<double, max_bodies>& starting_scores) const {
        constexpr std::size_t width = 8;
        std::vector<Witness> frontier;
        std::sort(candidates.begin(), candidates.end(), better);
        auto add = [&](const Witness& candidate) {
            if (std::none_of(frontier.begin(), frontier.end(),
                    [&](const auto& item) { return item.index == candidate.index; }))
                frontier.push_back(candidate);
        };
        for (const auto& candidate : candidates) {
            add(candidate);
            if (frontier.size() == width / 2) break;
        }
        std::vector<std::pair<double, const Witness*>> local;
        if (!candidates.empty()) {
            for (int m = 0; m < bodies; ++m) {
                const auto best_for_body = std::max_element(candidates.begin(), candidates.end(),
                    [m](const auto& a, const auto& b) {
                        if (a.bodies[m] != b.bodies[m]) return a.bodies[m] < b.bodies[m];
                        return a.index > b.index;
                    });
                local.emplace_back(best_for_body->bodies[m] - starting_scores[m], &*best_for_body);
            }
        }
        std::sort(local.begin(), local.end(), [](const auto& a, const auto& b) {
            if (a.first != b.first) return a.first > b.first;
            return a.second->index < b.second->index;
        });
        for (const auto& [gain, candidate] : local) {
            if (frontier.size() == width) break;
            if (gain > 0) add(*candidate);
        }
        for (const auto& candidate : candidates) {
            if (frontier.size() == width) break;
            add(candidate);
        }
        return frontier;
    }

    void run_witness() {
        build_menu();
        KeyCode code{};
        for (int x = 0; x < alphabet; ++x) {
            auto row = std::find(menu.begin(), menu.end(), original[x]);
            if (row == menu.end()) throw std::runtime_error("Invalid witness move");
            code[x] = row - menu.begin();
        }
        base_key = code;
        best = stock_score = score(reference);
        Witness root = *save_witness(code, reference);
        const auto starting_scores = root.bodies;
        std::vector<Witness> frontier{std::move(root)};
        for (int depth = 0; depth < witness_depth; ++depth) {
            std::vector<Witness> next;
            for (const auto& anchor : frontier) neighbors(anchor, next);
            frontier = frontier_for(next, starting_scores);
        }
        if (awake() >= deadline) throw Stop{};
    }

    void run() {
        build_menu();
        find_variable();
        prepare_paths();
        Domains domains;
        for (int row = 0; row < alphabet; ++row) {
            if (!variable[row]) continue;
            std::vector<int> ids;
            for (std::size_t i = 0; i < menu.size(); ++i)
                if (reader[menu[i][sites[row]]] == 255) ids.push_back(i);
            domains[row] = domain(std::move(ids));
        }
        best = stock_score = score(reference);
        known(std::move(domains), prefix);
        if (awake() >= deadline) throw Stop{};
        if (readings.empty()) throw std::runtime_error("Reference key escaped enumeration");
    }

    void report(std::ostream& out, const char* status) const {
        out.precision(17);
        out << status << '\n'
            << leaves << ' ' << readings.size() << ' ' << decimal(legal_keys) << ' ' << calls
            << ' ' << best_index << ' ' << ties << ' ' << hidden_ends.size()
            << ' ' << known_calls << ' ' << hidden_calls << '\n'
            << stock_score << ' ' << best << '\n';
        for (int row = 0; row < alphabet; ++row) if (variable[row]) out << row << ' ';
        out << '\n';
        for (int row = 0; row < alphabet; ++row) {
            Row pull{};
            for (int old = 0; old < n; ++old) pull[winning_moves[row][old]] = (old + n - 1) % n;
            for (int site = 0; site < n; ++site) out << int(pull[site]) << ' ';
            out << '\n';
        }
        for (auto x : winner) out << char('A' + x);
        out << '\n';
        for (const auto& [reading, multiplicity] : tiny_projection) {
            for (auto x : reading) out << char('A' + x);
            out << ' ' << multiplicity << '\n';
        }
        if (literal) {
            for (const auto& anchor : expanded) {
                out << "ANCHOR";
                for (int row = 0; row < alphabet; ++row) {
                    Row pull{};
                    for (int old = 0; old < n; ++old)
                        pull[menu[anchor[row]][old]] = (old + n - 1) % n;
                    for (int site = 0; site < n; ++site) out << ' ' << int(pull[site]);
                }
                out << '\n';
            }
        }
    }
};

int main(int argc, char** argv) {
    if (argc != 5 && argc != 6) return 2;
    try {
        std::ifstream in(argv[1]);
        std::ofstream out(argv[2]);
        const std::string model_file = argv[3];
        Search search(in, std::stod(argv[4]), model_file == "-");
        if (!search.literal) {
            std::ifstream model(model_file, std::ios::binary);
            search.model.resize(14348907); // 27^5 conditional log probabilities.
            model.read(reinterpret_cast<char*>(search.model.data()), search.model.size() * sizeof(double));
            if (!model || model.peek() != EOF) return 3;
        }
        const char* status = "COMPLETE";
        try {
            if (argc == 6 && std::string(argv[5]) == "witness") search.run_witness();
            else search.run();
        } catch (const Stop& stop) {
            status = stop.size_limit ? "SIZE_CAP" : "TIME_CAP";
        }
        search.report(out, status);
        return out ? 0 : 4;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 5;
    }
}
