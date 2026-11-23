// Shared suffix graph. Crop projection and row-domain splits adapted from sr1664_search.cpp.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <cstring>
#include <iomanip>
#include <functional>
#include <numeric>
#include <stdexcept>
#include <string>
#include <time.h>
#include <tuple>
#include "ss1666_graph.h"
#include <vector>

double awake() {
    timespec now{};
    clock_gettime(CLOCK_UPTIME_RAW, &now);
    return now.tv_sec + now.tv_nsec * 1e-9;
}
#include "ss1666_score.h"

namespace {
constexpr int max_cards = 29;
constexpr int bodies = 9;
constexpr uint32_t alone = uint32_t{1} << 31;
constexpr int unknown = 255;
using Row = std::array<uint8_t, max_cards>;

uint32_t bit(int i) { return uint32_t{1} << i; }

Row identity() {
    Row row;
    std::iota(row.begin(), row.end(), 0);
    return row;
}

struct Move {
    Row pull{}, push{}, row{};
    Move(const Row& perm, int n) : row(perm) {
        for (int dest = 0; dest < n; ++dest) {
            pull[dest] = (row[dest] + 1) % n;
            push[pull[dest]] = dest;
        }
    }
};

std::vector<Move> catalogue(int n) {
    std::vector<Move> options;
    options.emplace_back(identity(), n);
    for (int width = 2; width <= std::min(n, 4); ++width) {
        // Increasing support mask, then lexicographic derangements.
        for (uint32_t mask = bit(width) - 1; mask < bit(n);) {
            std::array<int, 4> support{};
            uint32_t left = mask;
            for (int i = 0; i < width; ++i) {
                support[i] = __builtin_ctz(left);
                left &= left - 1;
            }
            auto sources = support;
            while (std::next_permutation(sources.begin(), sources.begin() + width)) {
                Row row = identity();
                int i = 0;
                for (; i < width && support[i] != sources[i]; ++i) row[support[i]] = sources[i];
                if (i == width) options.emplace_back(row, n);
            }
            const auto lowest = mask & -mask;
            const auto raised = mask + lowest;
            mask = raised | (((raised ^ mask) >> 2) / lowest);
        }
    }
    return options;
}

struct Path {
    int begin;  // Reset, or the last time this glyph was observed in this body.
    int end;
    uint8_t from;  // Used for reset anchors and known-letter constraints.
    uint8_t to;    // Used only for known-letter constraints.
};

struct Projection {
    uint32_t partners;
    int from, to;
    std::vector<Row> gaps;  // Fixed transports between uses of this row.
};

struct Option {
    uint32_t partners, changed_inputs;
    int move;
};

struct Domain {
    std::vector<int> indices;
    uint32_t partners = 0;
};

struct Active {
    const Domain* domain = nullptr;
    Row assigned{};
    uint32_t defaults = 0;
};

struct Stats {
    uint64_t options = 0, projected = 0, pairs_compatible = 0, paths = 0;
    uint64_t branches = 0, suffix_leaves = 0, crop_leaves = 0, boundary_hits = 0;
};

class Search {
    int n, alphabet, max_repairs;
    bool witness_only;
    uint8_t* witness;
    double deadline;
    const uint8_t *sites, *cipher;
    Row reset, positions, readers;
    std::vector<Move> stock, moves;
    std::vector<Active> active;
    std::vector<int> opened;
    std::vector<std::vector<Option>> options;
    std::vector<std::array<std::vector<int>, max_cards>> alternatives;
    std::vector<Path> known, hidden;
    std::vector<int> previous;
    std::string text;
    Language graph;
    std::vector<Slot> slots;
    std::vector<bool> boundary;
    std::vector<std::unordered_map<std::string, NodeId>> boundaries;
    const char* progress;
    double started;
    uint64_t ticks = 0;
    int status = 0;  // 0 complete, 2 deadline.
    Stats stats;

    bool live() {
        if ((++ticks & 2047) == 0 && awake() >= deadline) status = 2;
        if (!witness_only && (ticks & 0xffffff) == 0) report("construction", 0);
        return status == 0;
    }

    int label(int i) const { return static_cast<uint8_t>(text[i]); }

    void paths(const uint8_t* crib, const int* lengths) {
        int offset = 0;
        for (int body = 0; body < bodies; ++body) {
            std::array<int, max_cards> last;
            last.fill(-1);
            Row state = positions;
            bool start_suffix = true;
            for (int i = offset; i < offset + lengths[body]; ++i) {
                const int glyph = cipher[i];
                const int anchor = last[glyph];
                last[glyph] = i;
                previous[i] = anchor;
                const int next = crib[i];
                const int from = anchor < 0 ? positions[glyph] :
                    (crib[anchor] == unknown ? 0 : sites[crib[anchor]]);
                Path path{anchor < 0 ? offset : anchor, i, static_cast<uint8_t>(from),
                          static_cast<uint8_t>(next == unknown ? unknown : sites[next])};
                if (next == unknown) {
                    unsigned prefix = 0;
                    if (start_suffix) {
                        for (int j = std::max(offset, i-4); j < i; ++j) prefix = 27*prefix + crib[j];
                    }
                    hidden.push_back(path);
                    slots.push_back({static_cast<unsigned>(i-offset), prefix, start_suffix});
                    boundary.push_back(start_suffix);
                    start_suffix = false;
                } else {
                    known.push_back(path);
                    if (!witness_only && readers[state[glyph]] != next) {
                        throw std::logic_error("Stock crop mismatch");
                    }
                    for (int j = 0; j < n; ++j) state[j] = stock[next].push[state[j]];
                }
            }
            offset += lengths[body];
        }
        boundaries.resize(hidden.size());
        std::stable_sort(known.begin(), known.end(), [](const Path& a, const Path& b) {
            return a.end - a.begin < b.end - b.begin;
        });
    }

    std::vector<Projection> projections(int letter) const {
        const uint32_t others = (bit(alphabet) - 1) & ~bit(letter);
        std::array<uint32_t, max_cards> single;
        single.fill(others | alone);
        std::vector<Projection> result;
        for (const auto& path : known) {
            int start = path.from;
            int first = path.begin;
            while (first < path.end && label(first) != letter) {
                start = stock[label(first)].push[start];
                ++first;
            }
            if (first == path.end) continue;
            uint32_t partner_mask = 0;
            for (int i = path.begin; i < path.end; ++i) partner_mask |= bit(label(i));
            partner_mask &= others;
            int stop = path.end, wanted = path.to;
            while (label(stop - 1) != letter) wanted = stock[label(--stop)].pull[wanted];
            if (first == stop - 1) {
                if (stock[letter].push[start] != wanted) throw std::logic_error("Crop path mismatch");
                single[start] &= partner_mask;
                continue;
            }
            Projection item{partner_mask, start, wanted, {}};
            Row gap = identity();
            for (int i = first + 1; i < stop; ++i) {
                const int step = label(i);
                if (step == letter) {
                    item.gaps.push_back(gap);
                    gap = identity();
                } else {
                    for (int j = 0; j < n; ++j) gap[j] = stock[step].push[gap[j]];
                }
            }
            result.push_back(std::move(item));
        }
        for (int at = 0; at < n; ++at) {
            if (single[at] != (others | alone)) {
                result.push_back({single[at], at, stock[letter].push[at], {}});
            }
        }
        std::stable_sort(result.begin(), result.end(), [](const Projection& a, const Projection& b) {
            return std::make_tuple(__builtin_popcount(a.partners), a.gaps.size()) <
                   std::make_tuple(__builtin_popcount(b.partners), b.gaps.size());
        });
        return result;
    }

    void project() {
        if (!max_repairs) return;
        moves = catalogue(n);
        stats.options = moves.size();
        std::vector<uint32_t> unions(alphabet, 0);
        for (int x = 0; x < alphabet; ++x) {
            const auto conditions = projections(x);
            for (int m = 0; m < static_cast<int>(moves.size()); ++m) {
                if (!live()) return;
                const Row& push = moves[m].push;
                uint32_t possible = alone | ((bit(alphabet) - 1) & ~bit(x));
                if (max_repairs == 1) possible = alone;
                for (const auto& condition : conditions) {
                    if (!(possible & ~condition.partners)) continue;
                    int at = push[condition.from];
                    for (const Row& gap : condition.gaps) at = push[gap[at]];
                    if (at != condition.to) possible &= condition.partners;
                    if (!possible) break;
                }
                if (!possible) continue;
                uint32_t diff = 0;
                for (int i = 0; i < n; ++i) {
                    if (push[i] != stock[x].push[i]) diff |= bit(i);
                }
                if (diff) {
                    options[x].push_back({possible, diff, m});
                    unions[x] |= possible;
                }
            }
        }
        // Keep only candidates with at least one mutually compatible partner or
        // that can meet every projected equation on their own.
        for (int x = 0; x < alphabet; ++x) {
            uint32_t reciprocal = alone;
            for (int y = 0; y < alphabet; ++y) {
                if (unions[y] & bit(x)) reciprocal |= bit(y);
            }
            auto& row = options[x];
            row.erase(std::remove_if(row.begin(), row.end(), [&](Option& option) {
                option.partners &= reciprocal;
                return !option.partners;
            }), row.end());
            uint32_t union_mask = 0;
            for (int id = 0; id < static_cast<int>(row.size()); ++id) {
                union_mask |= row[id].partners;
                uint32_t diff = row[id].changed_inputs;
                while (diff) {
                    alternatives[x][__builtin_ctz(diff)].push_back(id);
                    diff &= diff - 1;
                }
            }
            stats.projected += row.size();
            stats.pairs_compatible += __builtin_popcount(union_mask & ~alone);
            if (!live()) return;
        }
        stats.pairs_compatible /= 2;
    }

    const Move& candidate(int x, int id) const { return moves[options[x][id].move]; }

    using Key = std::array<const Move*, max_cards>;

    Key complete_key() const {
        Key complete{};
        for (int x = 0; x < alphabet; ++x) {
            complete[x] = active[x].domain ? &candidate(x, active[x].domain->indices[0]) : &stock[x];
        }
        return complete;
    }

    bool replay(const Key& complete) const {
        // Independent forward-deck replay, including each crop and every reset.
        Row deck = reset;
        for (int i = 0; i < static_cast<int>(text.size()); ++i) {
            if (i == 0 || body_starts[i]) deck = reset;
            const int x = label(i);
            if (deck[sites[x]] != cipher[i]) return false;
            Row next{};
            for (int k = 0; k < n; ++k) next[k] = deck[complete[x]->pull[k]];
            deck = next;
        }
        return true;
    }

    NodeId unite(NodeId a, NodeId b) {
        auto check = [this] { return live(); };
        return graph.unite(a, b, check);
    }

    std::string boundary_state() const {
        std::string id;
        id.reserve(4 * alphabet + 2 * (n+1) + 1);
        id.push_back(static_cast<char>(opened.size()));
        for (int x : opened) {
            id.push_back(static_cast<char>(x));
            id.append(reinterpret_cast<const char*>(active[x].assigned.data()), n);
        }
        // Every domain is exactly the catalogue filtered by the assigned
        // destinations, default lookups and its allowed partner. The order
        // of opening rows also determines which row may still be opened.
        for (const auto& row : active) {
            id.append(reinterpret_cast<const char*>(&row.defaults), sizeof(row.defaults));
        }
        return id;
    }

    NodeId visit(bool crop, size_t index) {
        if (!live()) return 0;
        if (crop && index == known.size()) {
            ++stats.crop_leaves;
            if (witness_only) {
                const Key complete = complete_key();
                if (!replay(complete)) throw std::logic_error("Witness replay discrepancy");
                for (int x = 0; x < alphabet; ++x) {
                    std::copy_n(complete[x]->row.begin(), n, witness + x*n);
                }
                return 1;
            }
            return visit(false, 0);
        }
        if (!crop && index == hidden.size()) {
            ++stats.suffix_leaves;
            return 1;
        }
        const Path& path = (crop ? known : hidden)[index];
        const int prior = previous[path.end];
        const int start = !crop && prior >= 0 ? sites[label(prior)] : path.from;
        ++stats.paths;
        if (!crop && boundary[index]) {
            auto& memo = boundaries[index];
            const std::string state = boundary_state();
            const auto hit = memo.find(state);
            if (hit != memo.end()) {
                ++stats.boundary_hits;
                return hit->second;
            }
            const NodeId result = walk(false, index, path, path.begin, start);
            if (!status) {
                if (memo.size() >= 30000) memo.clear();
                memo.emplace(state, result);
            }
            return result;
        }
        return walk(crop, index, path, path.begin, start);
    }

    NodeId walk(bool crop, size_t index, const Path& path, int i, int at) {
        for (; i < path.end; ++i) {
            const int x = label(i);
            const Active& row = active[x];
            if (row.defaults & bit(at)) {
                at = stock[x].push[at];
            } else if (row.domain) {
                if (row.assigned[at] != unknown) at = row.assigned[at];
                else return split(crop, index, path, i, at, x);
            } else if (can_open(x, at)) {
                return open_or_default(crop, index, path, i, at, x);
            } else {
                at = stock[x].push[at];
            }
        }
        if (crop) return at == path.to ? visit(true, index + 1) : 0;
        const int emission = readers[at];
        if (emission == unknown) return 0;
        text[path.end] = emission;
        return graph.prepend(emission, visit(false, index + 1));
    }

    bool terminal_ok(bool crop, const Path& path, int i, int dest) const {
        return i + 1 != path.end || (crop ? dest == path.to : readers[dest] != unknown);
    }

    bool can_open(int x, int at) const {
        return opened.size() < static_cast<size_t>(max_repairs) && !alternatives[x][at].empty() &&
            (opened.empty() || (active[opened[0]].domain->partners & bit(x)));
    }

    void add(Domain& target, int x, int id) const {
        target.indices.push_back(id);
        target.partners |= options[x][id].partners;
    }

    NodeId split(bool crop, size_t index, const Path& path, int i, int at, int x) {
        if (!live()) return false;
        Active& row = active[x];
        const Domain* original = row.domain;
        const int dest = candidate(x, original->indices[0]).push[at];
        bool common = true;
        for (const int id : original->indices) {
            if (candidate(x, id).push[at] != dest) {
                common = false;
                break;
            }
        }
        if (common) {
            if (!terminal_ok(crop, path, i, dest)) return false;
            row.assigned[at] = dest;
            const NodeId result = walk(crop, index, path, i + 1, dest);
            row.assigned[at] = unknown;
            return result;
        }
        std::array<Domain, max_cards> groups;
        for (const int id : original->indices) {
            const int next = candidate(x, id).push[at];
            if (terminal_ok(crop, path, i, next)) add(groups[next], x, id);
        }
        NodeId result = 0;
        for (int next = 0; next < n && !status && !(witness_only && result); ++next) {
            if (groups[next].indices.empty()) continue;
            ++stats.branches;
            row.assigned[at] = next;
            row.domain = &groups[next];
            result = unite(result, walk(crop, index, path, i + 1, next));
        }
        row.domain = original;
        row.assigned[at] = unknown;
        return result;
    }

    NodeId open_or_default(bool crop, size_t index, const Path& path, int i, int at, int x) {
        if (!live()) return false;
        Active& row = active[x];
        const int stock_dest = stock[x].push[at];
        NodeId result = 0;
        if (terminal_ok(crop, path, i, stock_dest)) {
            row.defaults |= bit(at);
            result = walk(crop, index, path, i + 1, stock_dest);
            row.defaults &= ~bit(at);
            if ((witness_only && result) || status) return result;
        }
        const int other = opened.empty() ? -1 : opened[0];
        std::array<Domain, max_cards> groups;
        for (const int id : alternatives[x][at]) {
            const auto& option = options[x][id];
            const int dest = candidate(x, id).push[at];
            if (!(option.changed_inputs & row.defaults) && (other < 0 || (option.partners & bit(other)))
                && terminal_ok(crop, path, i, dest)) {
                add(groups[dest], x, id);
            }
        }
        Domain narrowed;
        const Domain* other_domain = other < 0 ? nullptr : active[other].domain;
        if (other_domain) {
            for (int id : other_domain->indices) {
                if (options[other][id].partners & bit(x)) add(narrowed, other, id);
            }
            if (narrowed.indices.empty()) throw std::logic_error("Partner mask discrepancy");
            active[other].domain = &narrowed;
        }
        opened.push_back(x);
        for (int dest = 0; dest < n && !status && !(witness_only && result); ++dest) {
            if (groups[dest].indices.empty()) continue;
            ++stats.branches;
            row.assigned[at] = dest;
            row.domain = &groups[dest];
            result = unite(result, walk(crop, index, path, i + 1, dest));
        }
        opened.pop_back();
        row.domain = nullptr;
        row.assigned[at] = unknown;
        if (other_domain) active[other].domain = other_domain;
        return result;
    }

    std::vector<bool> body_starts;

public:
    Search(int n_, int a_, const uint8_t* q, const uint8_t* rows, const uint8_t* sites_,
           const uint8_t* cipher_, const uint8_t* crib, const int* lengths, const char* output,
           int k, double end, uint8_t* key_out)
        : n(n_), alphabet(a_), max_repairs(k), witness_only(key_out != nullptr), witness(key_out),
          deadline(end), sites(sites_), cipher(cipher_), active(a_), options(a_), alternatives(a_),
          progress(output), started(awake()) {
        readers.fill(unknown);
        reset.fill(0);
        positions.fill(0);
        std::copy_n(q, n, reset.begin());
        for (int i = 0; i < n; ++i) positions[q[i]] = i;
        for (int x = 0; x < alphabet; ++x) {
            readers[sites[x]] = x;
            Row row{};
            std::copy_n(rows + x*n, n, row.begin());
            stock.emplace_back(row, n);
            active[x].assigned.fill(unknown);
        }
        std::copy_n(lengths, bodies, body_lengths.begin());
        const int size = std::accumulate(lengths, lengths + bodies, 0);
        text.assign(reinterpret_cast<const char*>(crib), size);
        previous.resize(size);
        body_starts.resize(size);
        int first = 0;
        for (int b = 0; b < bodies; ++b) {
            if (lengths[b]) body_starts[first] = true;
            first += lengths[b];
        }
        paths(crib, lengths);
    }

    void report(const char* phase, const NodeId root, const char* scoring = "") const {
        if (!progress || !*progress) return;
        const std::string temporary = std::string(progress) + ".tmp";
        std::ofstream out(temporary);
        out << std::setprecision(17) << "{\"phase\":\"" << phase << "\",\"search_awake\":"
            << awake()-started << ",\"allocated_nodes\":" << graph.nodes.size()-2
            << ",\"allocated_edges\":" << graph.edges.size()+graph.unary << ",\"root\":" << root
            << ",\"catalogue\":" << stats.options << ",\"projected_options\":" << stats.projected
            << ",\"projected_pairs\":" << stats.pairs_compatible << ",\"paths\":" << stats.paths
            << ",\"branches\":" << stats.branches << ",\"crop_terminals\":" << stats.crop_leaves
            << ",\"suffix_terminals\":" << stats.suffix_leaves
            << ",\"boundary_cache_hits\":" << stats.boundary_hits << scoring << "}\n";
        out.close();
        if (!out || std::rename(temporary.c_str(), progress)) throw std::runtime_error("Progress write failed");
    }

    int run(const double* table, double* summary, uint8_t* texts, const uint8_t* wanted) {
        if (awake() >= deadline) return 2;
        project();
        if (awake() >= deadline || status) return 2;
        if (witness_only) {
            // First project the genuine crop, then constrain the requested full reading.
            hidden.clear();
            known.clear();
            slots.clear();
            boundary.clear();
            boundaries.clear();
            std::copy_n(wanted, text.size(), text.begin());
            const int* lengths = body_lengths.data();
            paths(wanted, lengths);
            const auto found = visit(true, 0);
            return awake() >= deadline || status ? 2 : (found ? 0 : 3);
        }
        const NodeId root = visit(true, 0);
        if (status || awake() >= deadline) {
            report("construction_cap", 0);
            return 2;
        }
        graph.finish();
        decltype(boundaries)().swap(boundaries);
        report("graph_complete", root);
        auto publish = [this, root](const char* phase, const char* details) { report(phase, root, details); };
        return Score(graph, root, slots, table, deadline, publish).run(summary, texts);
    }

private:
    std::array<int, bodies> body_lengths{};
};
}  // namespace

extern "C" int ss1666_search(int n, int a, const uint8_t* q, const uint8_t* rows,
                             const uint8_t* sites, const uint8_t* cipher, const uint8_t* crib,
                             const int* lengths, const char* output, int k, double deadline,
                             const double* table, double* summary, uint8_t* texts,
                             const uint8_t* wanted, uint8_t* witness) {
    try {
        Search search(n, a, q, rows, sites, cipher, crib, lengths, output, k, deadline, witness);
        return search.run(table, summary, texts, wanted);
    } catch (const std::exception& error) {
        fprintf(stderr, "%s\n", error.what());
        return -1;
    }
}
