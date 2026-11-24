// Exact shared-row support and finishing search for synthetic L1249 practice decks.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <memory>
#include <set>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace {
using Mask = unsigned __int128;
using Clock = std::chrono::steady_clock;
constexpr unsigned char pad = 127;
constexpr int max_cards = 83;
constexpr int max_letters = 83;

Mask bit(int i) { return Mask{1} << i; }
int size(Mask x) { return __builtin_popcountll(uint64_t(x)) + __builtin_popcountll(uint64_t(x >> 64)); }
int first(Mask x) {
    uint64_t low = uint64_t(x);
    return low ? __builtin_ctzll(low) : 64 + __builtin_ctzll(uint64_t(x >> 64));
}
bool single(Mask x) { return x && !(x & (x - 1)); }

template<class Function> void each(Mask values, Function apply) {
    while (values) {
        apply(first(values));
        values &= values - 1;
    }
}

struct Limit {};
struct Budget {
    std::clock_t cpu_start = std::clock();
    Clock::time_point awake_start = Clock::now();
    double cpu, awake;
    void check() const {
        double elapsed = double(std::clock() - cpu_start) / CLOCKS_PER_SEC;
        if (elapsed >= cpu || Clock::now() - awake_start >= std::chrono::duration<double>(awake))
            throw Limit{};
    }
};

struct Move {
    std::array<unsigned char,4> from{pad,pad,pad,pad}, to{pad,pad,pad,pad};
    int image(int site) const {
        for (int i = 0; i < 4 && from[i] != pad; ++i)
            if (site == from[i]) return to[i];
        return site;
    }
    Mask map(Mask values, bool reverse) const {
        const auto& src = reverse ? to : from;
        const auto& dst = reverse ? from : to;
        Mask changed = values;
        for (int i = 0; i < 4 && src[i] != pad; ++i)
            changed &= ~bit(src[i]);
        for (int i = 0; i < 4 && src[i] != pad; ++i)
            if (values & bit(src[i])) changed |= bit(dst[i]);
        return changed;
    }
    bool supports(Mask a, Mask b, Mask overlap) const {
        for (int i = 0; i < 4 && from[i] != pad; ++i) {
            if ((a & bit(from[i])) && (b & bit(to[i]))) return true;
            overlap &= ~bit(from[i]);
        }
        return overlap != 0;
    }
    uint64_t signature() const {
        uint64_t sig = 0;
        for (int i = 0; i < 4; ++i) sig = (sig << 14) | (from[i] << 7) | to[i];
        return sig;
    }
};

struct Relation {
    std::array<Mask,max_cards> push{}, pull{};
    void link(int src, int dst) {
        push[src] |= bit(dst);
        pull[dst] |= bit(src);
    }
    void merge(const Relation& other, int n) {
        for (int j = 0; j < n; ++j) {
            push[j] |= other.push[j];
            pull[j] |= other.pull[j];
        }
    }
};

struct Family {
    std::vector<Move> rows;
    Relation edges;
    Family(std::vector<Move>&& bank, int n, const Budget& budget) : rows(std::move(bank)) {
        std::array<size_t,max_cards> moved{};
        size_t scanned = 0;
        for (const Move& row : rows) {
            if ((++scanned & 8191) == 0) budget.check();
            for (int i = 0; i < 4 && row.from[i] != pad; ++i) {
                ++moved[row.from[i]];
                edges.link(row.from[i], row.to[i]);
            }
        }
        for (int j = 0; j < n; ++j) if (moved[j] < rows.size()) edges.link(j,j);
    }
};

struct Observation { int glyph, letter, next; };
struct Message { std::vector<int> glyphs, letters; };
struct Pair { Mask before, after, overlap; };
using Bank = std::shared_ptr<const Family>;
struct State {
    std::vector<Bank> rows;
    std::vector<Mask> positions;
    State(const std::vector<Bank>& banks, int num_positions, Mask any)
        : rows(banks), positions(num_positions, any) {}
};

struct Packet {
    int n, a, mode;
    std::vector<int> sites, reset_hint, names, opened;
    std::vector<Message> messages;
    std::vector<Move> incumbent;
    Mask readers = 0, any;
    explicit Packet(std::istream& input) {
        int count, open, pins;
        input >> n >> a >> count >> open >> pins >> mode;
        if (!input || n > max_cards || a > max_letters || a > n || n < 4)
            throw std::runtime_error("Invalid deck dimensions");
        sites.resize(a);
        for (int& site : sites) { input >> site; readers |= bit(site); }
        any = bit(n) - 1;
        reset_hint.resize(n);
        for (int& site : reset_hint) input >> site;
        names.assign(n,-1);
        for (int i = 0, glyph, site; i < pins; ++i) { input >> glyph >> site; names.at(glyph) = site; }
        opened.resize(open);
        for (int& x : opened) input >> x;
        for (int x = 0; x < a; ++x) {
            Move row;
            std::vector<int> move(n);
            for (int dst = 0; dst < n; ++dst) { int src; input >> src; move.at(src) = dst; }
            for (int src = 0, i = 0; src < n; ++src) if (move[src] != src) {
                row.from.at(i) = src;
                row.to.at(i++) = move[src];
            }
            incumbent.push_back(row);
        }
        for (int i = 0, length; i < count; ++i) {
            input >> length;
            Message line{std::vector<int>(length), std::vector<int>(length)};
            for (int j = 0; j < length; ++j) input >> line.glyphs[j] >> line.letters[j];
            messages.push_back(std::move(line));
        }
        if (!input) throw std::runtime_error("Truncated practice packet");
    }

    int advance(int position) const { return position ? position - 1 : n - 1; }
    Mask advance(Mask values) const { return (values >> 1) | ((values & 1) << (n-1)); }
    Mask unadvance(Mask values) const { return ((values << 1) & any) | (values >> (n-1)); }
    std::vector<Bank> catalogue(const Budget& budget) const {
        std::vector<Bank> banks;
        for (int x = 0; x < a; ++x) {
            if (std::find(opened.begin(), opened.end(), x) == opened.end()) {
                banks.push_back(std::make_shared<Family>(std::vector<Move>{incumbent[x]}, n, budget));
                continue;
            }
            std::vector<Move> rows;
            const int predecessor = advance(sites[x]);
            auto save = [&](const Move& move) {
                if (!(readers & bit(move.image(predecessor)))) rows.push_back(move);
            };
            save(Move{});
            if (x != 0) for (int i = 0; i < n; ++i) {
                budget.check();
                for (int j = i + 1; j < n; ++j) for (int k = j + 1; k < n; ++k) {
                    auto u = static_cast<unsigned char>(i), v = static_cast<unsigned char>(j);
                    auto w = static_cast<unsigned char>(k);
                    save(Move{{u,v,w,pad},{v,w,u,pad}});
                    save(Move{{u,v,w,pad},{w,u,v,pad}});
                    for (int l = k + 1; l < n; ++l) {
                        auto z = static_cast<unsigned char>(l);
                        save(Move{{u,v,w,z},{v,u,z,w}});
                        save(Move{{u,v,w,z},{w,z,u,v}});
                        save(Move{{u,v,w,z},{z,w,v,u}});
                    }
                }
            }
            banks.push_back(std::make_shared<Family>(std::move(rows), n, budget));
        }
        return banks;
    }
};

struct Engine {
    const Packet& packet;
    const Budget& budget;
    int n;
    std::vector<int> starts;
    std::vector<Observation> events;
    size_t sweeps = 0, nodes = 0, rejects = 0, tests = 0;
    int contradiction = -1;
    uint64_t keys = 0;
    std::vector<std::set<uint64_t>> exact;
    std::vector<int> found_q;
    std::vector<Move> found_rows;

    Engine(const Packet& pk, const Budget& time, bool prefix) : packet(pk), budget(time), n(pk.n) {
        for (const auto& message : pk.messages) {
            int count = int(message.glyphs.size());
            if (prefix) count = int(std::find(message.letters.begin(), message.letters.end(), -1)
                                    - message.letters.begin());
            if (!count) continue;
            starts.push_back(int(events.size()));
            for (int i = 0; i < count; ++i) {
                int next = i+1 < count ? int(events.size())+1 : -1;
                events.push_back({message.glyphs[i], message.letters[i], next});
            }
        }
        if (events.empty()) { // One shared reset domain even with no emissions.
            starts.push_back(0);
            events.push_back({-1,-1,-1});
        }
        exact.resize(packet.opened.size());
    }

    State initial(const std::vector<Bank>& rows) const {
        State state(rows, int(events.size())*n, packet.any);
        for (int start : starts) for (int glyph = 0; glyph < n; ++glyph)
            if (packet.names[glyph] >= 0) state.positions[start*n+glyph] = bit(packet.names[glyph]);
        for (size_t i = 0; i < events.size(); ++i) {
            const auto& event = events[i];
            if (event.glyph >= 0)
                state.positions[i*n+event.glyph] &= event.letter >= 0
                    ? bit(packet.sites[event.letter]) : packet.readers;
        }
        return state;
    }

    static bool narrow(Mask& domain, Mask possible, bool& changed) {
        Mask kept = domain & possible;
        changed |= kept != domain;
        domain = kept;
        return kept != 0;
    }

    bool bijection(Mask* domain, bool& changed) const {
        Mask fixed = 0, seen = 0, multiple = 0;
        for (int glyph = 0; glyph < n; ++glyph) {
            Mask values = domain[glyph];
            if (!values) return false;
            if (single(values)) {
                if (fixed & values) return false;
                fixed |= values;
            }
            multiple |= seen & values;
            seen |= values;
        }
        if (seen != packet.any) return false;
        const Mask unique = seen & ~multiple;
        for (int glyph = 0; glyph < n; ++glyph) {
            Mask values = domain[glyph];
            if (single(values)) continue;
            if (!narrow(domain[glyph], ~fixed, changed)) return false;
            const Mask forced = values & unique;
            if (forced && (!single(forced) || !narrow(domain[glyph], forced, changed))) return false;
        }
        return true;
    }

    bool reset(State& state, bool& changed) const {
        Mask* first_reset = &state.positions[starts.front()*n];
        for (int start : starts) for (int glyph = 0; glyph < n; ++glyph)
            if (!narrow(first_reset[glyph], state.positions[start*n+glyph], changed)) return false;
        if (!bijection(first_reset, changed)) return false;
        for (int start : starts) for (int glyph = 0; glyph < n; ++glyph)
            if (!narrow(state.positions[start*n+glyph], first_reset[glyph], changed)) return false;
        return true;
    }

    Mask image(const std::array<Mask,max_cards>& relation, Mask values) const {
        if (values == packet.any) return values;
        Mask result = 0;
        while (values && result != packet.any) {
            result |= relation[first(values)];
            values &= values - 1;
        }
        return result;
    }

    bool step(State& state, int i, bool reverse, bool& changed) const {
        const Observation& event = events[i];
        Mask* before = &state.positions[i*n];
        if (event.glyph < 0) return bijection(before, changed);
        Mask read = event.letter >= 0 ? bit(packet.sites[event.letter]) : packet.readers;
        if (!narrow(before[event.glyph], read, changed) || !bijection(before, changed)) return false;
        if (event.next < 0) return true;
        Mask* after = &state.positions[event.next*n];
        std::array<int,max_letters> options{};
        Mask possible_read = 0, emitted_after = 0;
        int num_options = 0;
        for (int x = event.letter < 0 ? 0 : event.letter, end = event.letter < 0 ? packet.a : x+1;
             x < end; ++x) {
            const Mask site = bit(packet.sites[x]);
            if (!(site & before[event.glyph])) continue;
            const Relation& edges = state.rows[x]->edges;
            Mask emission = edges.push[packet.advance(packet.sites[x])] & after[event.glyph];
            if (!emission) continue;
            int next_glyph = events[event.next].glyph;
            // This is a necessary condition for the next emitted glyph under this letter.
            if (next_glyph != event.glyph &&
                !(image(edges.push, packet.advance(before[next_glyph] & ~site)) & after[next_glyph]))
                continue;
            options[num_options++] = x;
            possible_read |= site;
            emitted_after |= emission;
        }
        if (!narrow(before[event.glyph], possible_read, changed) ||
            !narrow(after[event.glyph], emitted_after, changed)) return false;
        const Family& first_bank = *state.rows[options[0]];
        if (num_options == 1 && first_bank.rows.size() == 1) {
            const Move& move = first_bank.rows.front();
            for (int g = 0; g < n; ++g) {
                if (reverse) {
                    if (!narrow(before[g], packet.unadvance(move.map(after[g], true)), changed)) return false;
                } else if (!narrow(after[g], move.map(packet.advance(before[g]), false), changed)) return false;
            }
        } else {
            Relation united;
            const Relation* edges = &first_bank.edges;
            if (num_options > 1) {
                united = *edges;
                for (int j = 1; j < num_options; ++j) united.merge(state.rows[options[j]]->edges, n);
                edges = &united;
            }
            for (int g = 0; g < n; ++g) {
                if (reverse) {
                    Mask source = image(edges->pull, after[g]);
                    if (!narrow(before[g], packet.unadvance(source), changed)) return false;
                } else if (!narrow(after[g], image(edges->push, packet.advance(before[g])), changed)) return false;
            }
        }
        return true;
    }

    bool filter_rows(State& state, bool& changed) {
        for (int x : packet.opened) {
            const Family& bank = *state.rows[x];
            if (bank.rows.size() < 2) continue;
            std::vector<Pair> constraints;
            Mask site = bit(packet.sites[x]);
            for (int i = 0; i < int(events.size()); ++i) {
                const auto [glyph, letter, next] = events[i];
                if (next < 0 || (letter >= 0 && letter != x)) continue;
                const Mask* before = &state.positions[i*n];
                const Mask* after = &state.positions[next*n];
                if (letter < 0 && before[glyph] != site) continue;
                for (int g = 0; g < n; ++g) {
                    Mask a = packet.advance(before[g]), b = after[g];
                    if (a == packet.any || b == packet.any) continue;
                    Mask overlap = a & b;
                    if (size(overlap) <= 4) constraints.push_back({a,b,overlap});
                }
            }
            if (constraints.empty()) continue;
            Mask must_move = 0;
            std::array<Mask,max_cards> outgoing, incoming;
            outgoing.fill(packet.any);
            incoming.fill(packet.any);
            for (const Pair& pair : constraints) {
                if (single(pair.before)) outgoing[first(pair.before)] &= pair.after;
                if (single(pair.after)) incoming[first(pair.after)] &= pair.before;
            }
            for (int j = 0; j < n; ++j) {
                if (!(outgoing[j] & incoming[j] & bit(j))) must_move |= bit(j);
            }
            if (size(must_move) > 4) { contradiction = -3-x; return false; }
            constraints.erase(std::remove_if(constraints.begin(),constraints.end(),[](const Pair& pair) {
                return single(pair.before) || single(pair.after);
            }),constraints.end());
            auto score = [](const Pair& p) {
                return (p.overlap ? 10000 : 0) + size(p.before)*size(p.after);
            };
            auto compare = [&](const Pair& a, const Pair& b) {
                return std::pair{score(a),std::pair{a.before,a.after}} <
                       std::pair{score(b),std::pair{b.before,b.after}};
            };
            std::sort(constraints.begin(),constraints.end(),compare);
            constraints.erase(std::unique(constraints.begin(),constraints.end(),[](const Pair& a, const Pair& b) {
                return a.before == b.before && a.after == b.after;
            }),constraints.end());
            std::vector<Move> kept;
            size_t scanned = 0;
            for (const Move& move : bank.rows) {
                if ((++scanned & 2047) == 0) budget.check();
                bool admitted = true;
                Mask required = must_move;
                for (int i = 0; i < 4 && move.from[i] != pad; ++i) {
                    int src = move.from[i], dst = move.to[i];
                    if (!(outgoing[src] & bit(dst)) || !(incoming[dst] & bit(src))) {
                        admitted = false;
                        break;
                    }
                    required &= ~bit(src);
                }
                if (!admitted || required) continue;
                for (const Pair& p : constraints) {
                    ++tests;
                    if (!move.supports(p.before,p.after,p.overlap)) { admitted = false; break; }
                }
                if (admitted) kept.push_back(move);
            }
            if (kept.empty()) { contradiction = -3-x; return false; }
            if (kept.size() != bank.rows.size()) {
                state.rows[x] = std::make_shared<Family>(std::move(kept), n, budget);
                changed = true;
            }
        }
        return true;
    }

    bool propagate(State& state) {
        bool changed;
        do {
            ++sweeps;
            budget.check();
            changed = false;
            if (!reset(state,changed)) { contradiction = -2; return false; }
            for (int i = 0; i < int(events.size()); ++i)
                if (!step(state,i,false,changed)) { contradiction = i; return false; }
            for (int i = int(events.size())-1; i >= 0; --i)
                if (!step(state,i,true,changed)) { contradiction = i; return false; }
            if (!filter_rows(state,changed)) return false;
        } while (changed);
        contradiction = -1;
        return true;
    }

    bool save_key(const State& state, bool enumerate) {
        const Mask* start = &state.positions[starts.front()*n];
        std::vector<int> q(n);
        for (int glyph = 0; glyph < n; ++glyph) q[first(start[glyph])] = glyph;
        // Deterministic independent leaf check covering every observed emission.
        int offset = 0;
        for (size_t m = 0; m < starts.size(); ++m) {
            const int end = m+1 < starts.size() ? starts[m+1] : int(events.size());
            std::vector<int> deck = q;
            for (int i = offset; i < end; ++i) {
                const auto [glyph, letter, next] = events[i];
                if (glyph < 0) continue;
                int site = int(std::find(deck.begin(),deck.end(),glyph) - deck.begin());
                int x = int(std::find(packet.sites.begin(),packet.sites.end(),site) - packet.sites.begin());
                if (x == packet.a || (letter >= 0 && letter != x)) return false;
                if (next < 0) continue;
                std::rotate(deck.begin(), deck.begin()+1, deck.end());
                auto previous = deck;
                const Move& row = state.rows[x]->rows.front();
                for (int j = 0; j < 4 && row.from[j] != pad; ++j)
                    deck[row.to[j]] = previous[row.from[j]];
            }
            offset = end;
        }
        ++keys;
        if (enumerate) {
            for (size_t i = 0; i < exact.size(); ++i)
                exact[i].insert(state.rows[packet.opened[i]]->rows.front().signature());
            return false; // Visit all consistent keys to get exact projections.
        }
        found_q = std::move(q);
        for (const auto& bank : state.rows) found_rows.push_back(bank->rows.front());
        return true;
    }

    bool search(const State& state, bool enumerate) {
        ++nodes;
        budget.check();
        const Mask* start = &state.positions[starts.front()*n];
        int glyph = -1, x = -1, best = n+1;
        for (int g = 0; g < n; ++g) if (int count = size(start[g]); count > 1 && count < best) {
            best = count;
            glyph = g;
        }
        size_t best_row = size_t(-1);
        for (int letter : packet.opened) {
            auto count = state.rows[letter]->rows.size();
            if (count > 1 && count < best_row) {
                x = letter;
                best_row = count;
            }
        }
        if (x == -1 && glyph == -1) return save_key(state,enumerate);
        auto try_child = [&](State& child) {
            if (propagate(child)) return search(child,enumerate);
            ++rejects;
            return false;
        };
        if (glyph >= 0 && (x == -1 || best_row > size_t(best))) {
            Mask choices = start[glyph];
            int hint = packet.reset_hint[glyph];
            while (choices) {
                int location = choices & bit(hint) ? hint : first(choices);
                choices &= ~bit(location);
                State child = state;
                child.positions[starts.front()*n+glyph] = bit(location);
                if (try_child(child)) return true;
            }
        } else if (best_row <= 32 || enumerate) {
            for (const Move& row : state.rows[x]->rows) {
                State child = state;
                child.rows[x] = std::make_shared<Family>(std::vector<Move>{row}, n, budget);
                if (try_child(child)) return true;
            }
        } else {
            // Partition a wide row set by one image, keeping the rest of each row unresolved.
            const auto& rows = state.rows[x]->rows;
            std::array<size_t,max_cards> moved{};
            size_t scanned = 0;
            for (const Move& row : rows) {
                if ((++scanned & 8191) == 0) budget.check();
                for (int j = 0; j < 4 && row.from[j] != pad; ++j) ++moved[row.from[j]];
            }
            int site = -1;
            size_t balance = 0;
            for (int j = 0; j < n; ++j) {
                size_t value = std::min(moved[j], rows.size()-moved[j]);
                if (value > balance) { site = j; balance = value; }
            }
            if (site < 0) {
                // A common support can still carry different permutations.
                for (int j = 0; j < n; ++j)
                    if (size(state.rows[x]->edges.push[j]) > 1) { site = j; break; }
            }
            if (site < 0) throw std::runtime_error("Duplicate legal row");
            std::vector<std::vector<Move>> partitions(n);
            for (const Move& row : rows) partitions[row.image(site)].push_back(row);
            Mask images = state.rows[x]->edges.push[site];
            int hint = packet.incumbent[x].image(site);
            while (images) {
                int dst = images & bit(hint) ? hint : first(images);
                images &= ~bit(dst);
                State child = state;
                child.rows[x] = std::make_shared<Family>(std::move(partitions[dst]), n, budget);
                if (try_child(child)) return true;
            }
        }
        return false;
    }
};

void describe(std::ostream& output, const char* name, const Engine& engine, const State& state,
              const std::string& status, const std::string& bases) {
    output << name << ' ' << status << ' ' << engine.sweeps << ' ' << engine.nodes << ' '
           << engine.rejects << ' ' << engine.tests << ' ' << engine.contradiction << ' '
           << engine.keys << '\n';
    for (int x : engine.packet.opened) {
        const bool empty = status == "EMPTY";
        const auto& rows = state.rows[x]->rows;
        output << x << ' ' << (empty ? 0 : rows.size()) << '\n';
        std::ofstream binary(bases + "." + name + "." + std::to_string(x), std::ios::binary);
        if (!empty) for (const Move& row : rows) {
            uint64_t signature = row.signature();
            binary.write(reinterpret_cast<const char*>(&signature), sizeof(signature));
        }
    }
    output.flush();
}
} // namespace

extern "C" int dr43_run(const char* source, const char* result, double cpu, double awake) {
    try {
        Budget budget{std::clock(),Clock::now(),cpu,awake};
        std::ifstream input(source);
        const Packet packet(input);
        std::ofstream output(result);
        auto banks = packet.catalogue(budget);
        output << "initial";
        for (int x : packet.opened) output << ' ' << banks[x]->rows.size();
        output << '\n';
        Engine prefix(packet,budget,true);
        State pre = prefix.initial(banks);
        if (packet.mode == 0) {
            std::string status = "OPEN";
            try { if (!prefix.propagate(pre)) status = "EMPTY"; }
            catch (const Limit&) { status = "CAPPED"; }
            describe(output,"prefix",prefix,pre,status,result);
            if (status == "EMPTY") {
                describe(output,"full",prefix,pre,status,result);
                output << "finish PREFIX_EMPTY 0 0 0 0\n";
                return 0;
            }
        }
        Engine full(packet,budget,false);
        State joint = full.initial(pre.rows);
        std::string root_status = "OPEN";
        try { if (!full.propagate(joint)) root_status = "EMPTY"; }
        catch (const Limit&) { root_status = "CAPPED"; }
        describe(output,"full",full,joint,root_status,result);
        std::string finish = root_status;
        if (root_status == "OPEN" && packet.mode != 2) {
            try { finish = full.search(joint,packet.mode == 1) ? "REPLAY" : "COMPLETE"; }
            catch (const Limit&) { finish = "CAPPED"; }
        }
        output << "finish " << finish << ' ' << full.nodes << ' ' << full.rejects << ' '
               << full.sweeps << ' ' << full.keys << '\n';
        if (packet.mode == 1) for (const auto& signatures : full.exact) {
            output << "exact";
            for (auto signature : signatures) output << ' ' << signature;
            output << '\n';
        }
        if (finish == "REPLAY") {
            for (int glyph : full.found_q) output << glyph << ' ';
            output << '\n';
            for (const Move& row : full.found_rows) output << row.signature() << ' ';
            output << '\n';
        }
        return output ? 0 : 3;
    } catch (const Limit&) { return 2; }
      catch (const std::exception& error) {
        std::ofstream out(std::string(result)+".error");
        out << error.what() << '\n';
        return 1;
    }
}
