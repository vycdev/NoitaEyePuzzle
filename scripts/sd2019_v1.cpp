// Size-blind window/deck search for the Separator practice-sheet puzzle.
#include "sd2019_wb.cpp"

#include <bit>
#include <limits>
#include <set>
#include <tuple>

namespace {
constexpr int MinWidth = 2;
constexpr int MaxWidth = std::min(35, Cards);
constexpr int Space = 0;  // Fix the rotational freedom at the space reader.

int mod(int p) {
    p %= Cards;
    return p < 0 ? p + Cards : p;
}

int width(const Deck& move) {
    int used = 0;
    for (int p = 0; p < Cards; ++p) used += move[p] != p;
    return used;
}

bool legal_width(const Deck& move) {
    const int size = width(move);
    return size >= MinWidth && size <= MaxWidth;
}

int draw(RNG& rng, int size) { return int(rng() % size); }

int except(RNG& rng, int omit) {
    const int p = draw(rng, Cards - 1);
    return p + (p >= omit);
}

struct Event {
    int glyph;
    int first;
    std::vector<int> gaps;  // From the current known space back to the first one.

    int reset(const Deck& pull) const {
        int p = Space;
        for (int gap : gaps) p = wrap(pull[wrap(p + gap - 1)] + 1);
        return mod(p + first);
    }
};

struct Anchors {
    Deck positions;
    Mask used = 0;
    int conflicts = 0;

    int merit() const { return count(used) - (Cards + 1) * conflicts; }
};

struct Evidence {
    std::vector<Event> events;

    explicit Evidence(const Packet& input) {
        std::set<std::pair<std::vector<int>, int>> unique;
        for (const auto& body : input.bodies) {
            std::vector<int> times;
            for (int t = 0; t < int(body.size()); ++t) {
                const int flag = input.flags[body[t]];
                if (flag < 0) break;
                if (!flag) continue;
                times.push_back(t);
                const int g = input.glyphs[body[t]];
                if (!unique.emplace(times, g).second) continue;
                Event e{g, times[0], {}};
                for (int i = int(times.size()) - 1; i > 0; --i)
                    e.gaps.push_back(mod(times[i] - times[i - 1] - 1) + 1);
                events.push_back(e);
            }
        }
        std::stable_sort(events.begin(), events.end(), [](const Event& a, const Event& b) {
            return std::tuple(a.gaps.size(), a.first) < std::tuple(b.gaps.size(), b.first);
        });
    }

    Anchors fit(const Deck& pull) const {
        Anchors fit;
        fit.positions.fill(-1);
        for (const auto& event : events) {
            const int p = event.reset(pull);
            int& owned = fit.positions[event.glyph];
            if (owned == p) continue;
            if (owned >= 0 || (fit.used & bit(p))) {
                ++fit.conflicts;
            } else {
                owned = p;
                fit.used |= bit(p);
            }
        }
        return fit;
    }

    Deck repair(Deck pull, const Anchors& current, RNG& rng) const {
        if (events.empty()) return pull;
        const auto& event = events[draw(rng, int(events.size()))];
        if (event.gaps.empty()) return pull;
        int wanted = current.positions[event.glyph];
        if (wanted < 0) {
            wanted = draw(rng, Cards);
            if (current.used & bit(wanted)) return pull;
        }
        const int old = event.reset(pull);
        if (wanted == old) return pull;
        const int index = draw(rng, int(event.gaps.size()));
        int at = Space;
        for (int i = 0; i < index; ++i)
            at = wrap(pull[wrap(at + event.gaps[i] - 1)] + 1);
        const int arc = wrap(at + event.gaps[index] - 1);
        const Deck push = inverse(pull);
        int goal = mod(wanted - event.first);
        for (int i = int(event.gaps.size()) - 1; i > index; --i)
            goal = wrap(push[wrap(goal - 1)] - event.gaps[i] + 1);
        std::swap(pull[arc], pull[push[wrap(goal - 1)]]);
        return pull;
    }
};

template<class Visitor>
bool small_moves(const std::vector<int>& sites, int largest, Visitor&& visit) {
    // Enumerate every derangement on each chosen support. The toy oracle also
    // uses this entry point, with a larger exhaustive width than the main run.
    for (int size = MinWidth; size <= largest; ++size) {
        std::vector<int> indexes(size);
        std::iota(indexes.begin(), indexes.end(), 0);
        do {
            std::vector<int> values;
            for (int i : indexes) values.push_back(sites[i]);
            auto images = values;
            do {
                auto pull = identity();
                bool deranged = true;
                for (int j = 0; j < size; ++j) {
                    if (values[j] == images[j]) {
                        deranged = false;
                        break;
                    }
                    pull[values[j]] = images[j];
                }
                if (deranged && !visit(pull, size)) return false;
            } while (std::next_permutation(images.begin(), images.end()));
            int i = size - 1;
            while (i >= 0 && indexes[i] == int(sites.size()) - size + i) --i;
            if (i < 0) break;
            ++indexes[i];
            for (int j = i + 1; j < size; ++j) indexes[j] = indexes[j - 1] + 1;
        } while (true);
    }
    return true;
}

using Allowed = std::array<Mask, Cards>;

struct PrefixDecks {
    const Packet& input;
    const Move& move;
    const Timer& timer;
    const Paths& paths;
    const Allowed& restrictions;
    uint64_t quota;
    uint64_t nodes = 0;
    int forbidden = move.forbidden(Space);
    Deck deck{};
    std::array<std::vector<Placement>, Cards> domains{};

    template<class Visitor>
    void walk(Mask used, Mask bank, Visitor& visit) {
        if (timer.over() || nodes >= quota) return;
        ++nodes;
        if (used == All) {
            visit(deck);
            return;
        }
        int chosen = -1;
        int smallest = Cards + 1;
        std::array<Placement, Cards> options{};
        const Mask unusable = bank | next_sites(bank) | prev_sites(bank);
        const Mask conflicts = unusable ^ bank;
        for (int g = 0; g < Cards; ++g) {
            if (deck[g] >= 0) continue;
            std::array<Placement, Cards> live{};
            int size = 0;
            for (const auto p : domains[g]) {
                if (!(used & bit(p.slot)) && !(conflicts & p.sites) &&
                    count(bank | p.sites) <= Readers)
                    live[size++] = p;
            }
            if (!size) return;
            if (size < smallest) {
                chosen = g;
                smallest = size;
                options = live;
                if (size == 1) break;
            }
        }
        for (int i = 0; i < smallest && nodes < quota; ++i) {
            const auto p = options[i];
            const Mask next = bank | p.sites;
            if (!bank_exists(next, forbidden)) continue;
            deck[chosen] = p.slot;
            walk(used | bit(p.slot), next, visit);
        }
        deck[chosen] = -1;
    }

    template<class Visitor>
    uint64_t run(const Anchors& anchors, const Deck& order, Visitor visit) {
        if (anchors.conflicts) return 0;
        deck = anchors.positions;
        const auto allowed = paths.domains(input, Space, forbidden);
        Mask bank = bit(Space);
        for (int g = 0; g < Cards; ++g) {
            if (deck[g] >= 0) {
                const Mask reads = allowed[g][deck[g]];
                if (!reads || !(restrictions[g] & bit(deck[g]))) return 0;
                bank |= reads;
                continue;
            }
            for (int p : order)
                if (!(anchors.used & bit(p)) && (restrictions[g] & bit(p)) && allowed[g][p])
                    domains[g].push_back({p, allowed[g][p]});
            if (domains[g].empty()) return 0;
        }
        if (bank_exists(bank, forbidden)) walk(anchors.used, bank, visit);
        return nodes;
    }
};

Deck random_move(int size, RNG& rng) {
    auto slots = identity();
    std::shuffle(slots.begin(), slots.end(), rng);
    Deck images = slots;
    do {
        std::shuffle(images.begin(), images.begin() + size, rng);
    } while (std::equal(slots.begin(), slots.begin() + size, images.begin(),
                        [](int a, int b) { return a != b; }) == false);
    Deck pull = identity();
    for (int i = 0; i < size; ++i) pull[slots[i]] = images[i];
    return pull;
}

Deck mutate(Deck pull, RNG& rng, bool resize) {
    const int a = draw(rng, Cards);
    const int b = except(rng, a);
    switch (draw(rng, resize ? 5 : 3)) {
    case 0: {
        const auto rename = [=](int p) { return p == a ? b : p == b ? a : p; };
        auto result = pull;
        for (int p = 0; p < Cards; ++p) result[rename(p)] = rename(pull[p]);
        return result;
    }
    case 1:
    case 2:
        if (pull[a] != a && pull[b] != b && pull[a] != b && pull[b] != a)
            std::swap(pull[a], pull[b]);
        break;
    case 3:
        std::swap(pull[a], pull[b]);  // Insert into a cycle, join cycles, or create a pair.
        break;
    default:
        if (pull[a] != a) std::swap(pull[a], pull[inverse(pull)[a]]);
        break;
    }
    return pull;
}

bool accept(int delta, double temperature, RNG& rng) {
    return delta >= 0 || std::generate_canonical<double, 53>(rng) < std::exp(delta / temperature);
}

struct MoveRecord {
    Deck pull{};
    int merit = std::numeric_limits<int>::min();
};

struct Search {
    const Packet& input;
    const Timer& timer;
    RNG& rng;
    Evidence evidence{input};
    Winner winner{};
    std::array<MoveRecord, MaxWidth + 1> best{};
    std::array<uint64_t, MaxWidth + 1> sizes{};
    uint64_t moves = 0, proposals = 0, probes = 0, nodes = 0, leaves = 0;
    uint64_t exact_prelude = 0;
    int anchors_best = std::numeric_limits<int>::max();
    double legal_at = -1;

    bool over() const {
        return timer.over() || (legal_at >= 0 && timer.used() >= legal_at + 4);
    }

    void inspect(const Deck& deck, const Move& move, Fitness fitness) {
        if (fitness.match >= 0 && legal_at < 0) legal_at = timer.used();
        winner.update(deck, move, Space, fitness);
    }

    Deck complete_greedy(const Move& move, const Paths& paths, const Anchors& anchor, Deck order) {
        auto deck = anchor.positions;
        auto used = anchor.used;
        const int forbidden = move.forbidden(Space);
        Mask bank = bit(Space);
        for (int g = 0; g < Cards; ++g)
            if (deck[g] >= 0)
                for (int cell : paths.by_glyph[g]) bank |= bit(paths.charts[cell][deck[g]]);
        auto glyphs = identity();
        std::stable_sort(glyphs.begin(), glyphs.end(), [&](int a, int b) {
            return paths.by_glyph[a].size() > paths.by_glyph[b].size();
        });
        for (int g : glyphs) {
            if (deck[g] >= 0) continue;
            int selected = -1;
            int penalty = std::numeric_limits<int>::max();
            Mask next_bank = 0;
            for (int p : order) {
                if (used & bit(p)) continue;
                int conflicts = 0;
                Mask reads = 0;
                for (int cell : paths.by_glyph[g]) {
                    const int s = paths.charts[cell][p];
                    conflicts += (s == Space) != bool(input.flags[cell]);
                    reads |= bit(s);
                }
                const Mask joined = bank | reads;
                const int loss = 24 * conflicts + 12 * count(reads & bit(forbidden))
                    + 8 * (count(joined & next_sites(joined)) - count(bank & next_sites(bank)))
                    + count(reads & ~bank);
                if (loss < penalty) {
                    penalty = loss;
                    selected = p;
                    next_bank = joined;
                }
            }
            deck[g] = selected;
            used |= bit(selected);
            bank = next_bank;
        }
        return deck;
    }

    void probe(const Deck& pull, const Anchors& anchor) {
        if (over()) return;
        ++probes;
        const Move move(pull);
        const Paths paths(input, move);
        auto order = identity();
        std::shuffle(order.begin(), order.end(), rng);
        const Deck proposed = complete_greedy(move, paths, anchor, order);
        inspect(proposed, move, evaluate(input, move, Space, trace(input, proposed, move, Space, true)));
        if (anchor.conflicts) return;
        Allowed all;
        all.fill(All);
        PrefixDecks exact{input, move, timer, paths, all, 1536};
        nodes += exact.run(anchor, order, [&](const Deck& deck) {
            ++leaves;
            const auto reads = trace(input, deck, move, Space);
            inspect(deck, move, evaluate(input, move, Space, reads));
        });
    }

    Anchors record(const Deck& pull, int size, bool scout) {
        const Anchors value = evidence.fit(pull);
        ++moves;
        ++sizes[size];
        anchors_best = std::min(anchors_best, value.conflicts);
        auto& prior = best[size];
        if (value.merit() > prior.merit) {
            prior = {pull, value.merit()};
            if (scout || !value.conflicts) probe(pull, value);
        } else if (value.conflicts == 0 && moves % 257 == 0) {
            probe(pull, value);
        }
        return value;
    }

    void move_epoch(Deck pull, double stop, bool resize) {
        const int fixed_width = width(pull);
        auto current = record(pull, fixed_width, true);
        const double start = timer.used();
        for (double now = start; now < stop && !over(); now = timer.used()) {
            const double progress = (now - start) / (stop - start);
            const double temperature = 8 + 140 * (1 - progress) * (1 - progress);
            for (int k = 0; k < 64; ++k) {
                const Deck trial = draw(rng, 4) == 0 ? evidence.repair(pull, current, rng)
                                                    : mutate(pull, rng, resize);
                const int size = width(trial);
                if (trial == pull || size < MinWidth || size > MaxWidth ||
                    (!resize && size != fixed_width)) continue;
                const auto value = record(trial, size, true);
                if (accept(value.merit() - current.merit(), temperature, rng)) {
                    pull = trial;
                    current = value;
                }
            }
        }
    }

    void joint_epoch(double stop) {
        Deck deck = winner.deck, pull = winner.row;
        auto value = winner.score;
        const double start = timer.used();
        for (double now = start; now < stop && !over(); now = timer.used()) {
            const double progress = (now - start) / (stop - start);
            const double temperature = 5 + 100 * (1 - progress) * (1 - progress);
            for (int k = 0; k < 64; ++k) {
                Deck trial = deck, next = pull;
                const int kind = draw(rng, 100);
                if (kind < 62) {
                    const int g = draw(rng, Cards);
                    std::swap(trial[g], trial[except(rng, g)]);
                } else {
                    next = mutate(pull, rng, true);
                    if (!legal_width(next)) continue;
                    if (kind >= 82) {
                        const auto anchor = evidence.fit(next);
                        for (int g = 0; g < Cards; ++g) {
                            if (anchor.positions[g] < 0 || anchor.positions[g] == trial[g]) continue;
                            const int swap = int(std::find(trial.begin(), trial.end(), anchor.positions[g]) -
                                                 trial.begin());
                            std::swap(trial[g], trial[swap]);
                        }
                    }
                }
                const Move move(next);
                const auto fit = evaluate(input, move, Space, trace(input, trial, move, Space, true));
                ++proposals;
                ++sizes[width(next)];
                inspect(trial, move, fit);
                const int delta = fit.guidance - value.guidance - 28 * (fit.wrong_flags - value.wrong_flags);
                if (accept(delta, temperature, rng)) {
                    deck = trial;
                    pull = next;
                    value = fit;
                }
            }
        }
    }

    void run() {
        const auto order = identity();
        const std::vector<int> all(order.begin(), order.end());
        small_moves(all, 3, [&](const Deck& pull, int size) {
            if (over() || timer.used() >= .05 * timer.cpu_cap) return false;
            ++exact_prelude;
            record(pull, size, false);
            return true;
        });
        const double start = timer.used();
        const double scout_end = .36 * timer.cpu_cap;
        for (int size = MinWidth; size <= MaxWidth && !over(); ++size) {
            const double stop = start + (scout_end - start) * (size - MinWidth + 1) /
                                        (MaxWidth - MinWidth + 1);
            const Deck pull = size > 3 ? random_move(size, rng) : best[size].pull;
            move_epoch(legal_width(pull) ? pull : random_move(size, rng), stop, false);
        }
        constexpr int Epochs = 48;
        for (int i = 0; i < Epochs && !over(); ++i) {
            const double stop = scout_end + (timer.cpu_cap - scout_end) * (i + 1) / Epochs;
            if (i % 3 == 2) {
                joint_epoch(stop);
                continue;
            }
            int size = MinWidth + i / 3 * (MaxWidth - MinWidth + 1) / (Epochs / 3);
            if (i % 3 == 1) {
                const auto it = std::max_element(best.begin(), best.end(),
                    [](const MoveRecord& a, const MoveRecord& b) { return a.merit < b.merit; });
                size = int(it - best.begin());
            }
            const auto pull = i % 3 == 1 ? best[size].pull : random_move(size, rng);
            move_epoch(pull, stop, true);
        }
    }
};
}  // namespace

#ifndef SD_TOY
int main() {
    try {
        pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        Timer timer;
        uint64_t seed;
        std::cin >> seed >> timer.cpu_cap >> timer.deadline;
        Packet input;
        input.read();
        for (int& flag : input.flags) std::cin >> flag;
        if (!std::cin || timer.cpu_cap <= 0 || input.glyphs.empty())
            throw std::runtime_error("incomplete search packet");
        RNG rng(seed);
        Search search{input, timer, rng};
        search.run();
        const auto& best = search.winner;
        if (!legal_width(best.row)) throw std::runtime_error("no selected proposal");
        std::cout << std::setprecision(12) << timer.used() << ' ' << timer.awake_over() << ' '
                  << search.moves << ' ' << search.proposals << ' ' << search.probes << ' '
                  << search.nodes << ' ' << search.leaves << ' ' << search.anchors_best << ' '
                  << search.exact_prelude << ' ' << search.legal_at << '\n';
        for (int size = MinWidth; size <= MaxWidth; ++size) std::cout << search.sizes[size] << ' ';
        std::cout << '\n';
        const auto fit = best.score;
        std::cout << fit.match << ' ' << fit.guidance << ' ' << fit.raw << ' '
                  << fit.wrong_flags << ' ' << Space << '\n';
        for (int x : inverse(best.deck)) std::cout << x << ' ';
        std::cout << '\n';
        for (int x : best.row) std::cout << x << ' ';
        std::cout << '\n';
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
#endif
