// The step 2008 window objective and replay, with the supplied move held fixed.
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wreturn-type"
#define main wb2008_archived_main
#include "wb2008_v1.cpp"
#undef main
#pragma clang diagnostic pop

#include <set>

namespace {
bool permutation(Deck row) {
    std::sort(row.begin(), row.end());
    return row == identity();
}

struct TimedKey {
    Winner key;
    double cpu = 0;
};

void print_candidate(const TimedKey& item) {
    std::cout << item.cpu << '\n';
    print_key(item.key);
}

struct Shortlist {
    std::vector<TimedKey> keys;
    static constexpr size_t Width = 4;

    void insert(const Winner& key, double cpu) {
        auto found = std::find_if(keys.begin(), keys.end(), [&](const auto& item) {
            return key.deck == item.key.deck;
        });
        if (found != keys.end()) {
            if (!key.score.better_than(found->key.score)) return;
            keys.erase(found);
        }
        keys.push_back({key, cpu});
        std::stable_sort(keys.begin(), keys.end(), [](const auto& left, const auto& right) {
            return left.key.score.better_than(right.key.score);
        });
        if (keys.size() > Width) keys.pop_back();
    }
};

void search(const Packet& input, const Move& move, const Timer& timer, RNG& rng) {
    constexpr int Epochs = 40;
    const double span = timer.cpu_cap / Epochs;
    Shortlist shortlist;
    // Keep all encountered legal deck/site pairs, even if their window score is lower.
    std::set<std::pair<Deck, int>> legal_seen;
    std::vector<TimedKey> legal;
    uint64_t proposals = 0;
    int epochs = 0;
    double best_cpu = 0;
    auto evaluate_key = [&](const Deck& deck, int site, Winner& best) {
        ++proposals;
        auto fitness = evaluate(input, move, site, trace(input, deck, move, site));
        if (fitness.better_than(best.score)) {
            best.update(deck, move, site, fitness);
            best_cpu = timer.used();
        }
        if (fitness.match >= 0 && legal_seen.emplace(deck, site).second)
            legal.push_back({{deck, move.pull, site, fitness}, timer.used()});
        return fitness;
    };
    for (int epoch = 0; epoch < Epochs && !timer.over(); ++epoch) {
        ++epochs;
        Winner best;
        Deck deck = identity();
        std::shuffle(deck.begin(), deck.end(), rng);
        int space = rng() % Cards;
        const double stop = span * (epoch + 1);
        if (!shortlist.keys.empty() && epoch % 3 != 0) {
            const auto& seed = shortlist.keys[epoch % shortlist.keys.size()].key;
            deck = seed.deck;
            space = seed.space;
            for (int i = 0; i < 3 + epoch % 9; ++i) swap_two(deck, rng);
        } else {
            int value = early_consistency(input, deck);
            for (int i = 0; i < 16000; ++i) {
                if (!(i % 256) && timer.over()) break;
                Deck trial = deck;
                swap_two(trial, rng);
                const int next = early_consistency(input, trial);
                const double heat = 40.0 + 125.0 * (16000 - i) / 16000.0;
                if (next >= value || std::generate_canonical<double, 53>(rng) <
                                     std::exp((next - value) / heat)) {
                    value = next;
                    deck = trial;
                }
            }
            for (int s = 0; s < Cards; ++s) evaluate_key(deck, s, best);
            space = best.space;
        }
        auto value = evaluate_key(deck, space, best);
        double now = timer.used();
        while (now < stop && !timer.awake_over()) {
            const double fraction = (stop - now) / span;
            const double heat = 4 + 110 * fraction * fraction;
            for (int i = 0; i < 32; ++i) {
                Deck trial = deck;
                int site = space;
                const unsigned arm = rng() % 100;
                if (arm < 90) {
                    swap_two(trial, rng);
                } else if (arm < 96) {
                    site = rng() % Cards;
                } else {
                    const int shift = 1 + rng() % (Cards - 1);
                    for (int& position : trial) position = wrap(position + shift);
                    site = wrap(site + shift);
                }
                const auto next = evaluate_key(trial, site, best);
                const int delta = next.guidance - value.guidance;
                if (delta >= 0 || std::generate_canonical<double, 53>(rng) < std::exp(delta / heat)) {
                    deck = trial;
                    space = site;
                    value = next;
                }
            }
            now = timer.used();
        }
        shortlist.insert(best, best_cpu);
        if (!legal.empty()) break;
    }
    std::cout << "search " << timer.used() << ' ' << timer.awake_over() << ' '
              << proposals << ' ' << epochs << ' ' << shortlist.keys.size() << ' ' << legal.size() << '\n';
    for (const auto& key : shortlist.keys) print_candidate(key);
    for (const auto& key : legal) print_candidate(key);
}

struct Legality {
    const Packet& input;
    const Move& move;

    // A failing prefix depends only on the glyphs it has read. With those glyphs
    // unchanged, their transports and all space decisions in the prefix are unchanged.
    // Transport a glyph only when observed, replaying just the swaps since its last use.
    Mask conflict(const Deck& initial, int space) const {
        const int forbidden = move.forbidden(space);
        Mask dependencies = 0, occupied = bit(space);
        if (space == forbidden) return 0;
        for (const auto& body : input.bodies) {
            Deck until{};
            Deck positions;
            Sites events;
            int spaces = 0, phase = 0;
            for (int cell : body) {
                const int glyph = input.glyphs[cell];
                dependencies |= bit(glyph);
                int position = until[glyph] ? positions[glyph] : initial[glyph];
                for (int k = until[glyph] ? until[glyph] - 1 : 0; k < spaces; ++k) {
                    const int offset = events[k];
                    position = wrap(move.push[wrap(position - offset)] + offset);
                }
                until[glyph] = spaces + 1;
                positions[glyph] = position;
                const int site = wrap(position - phase);
                if (!(occupied & bit(site))) {
                    if (site == forbidden || (occupied & (bit(wrap(site - 1)) | bit(wrap(site + 1)))))
                        return dependencies;
                    occupied |= bit(site);
                    if (count(occupied) > Readers) return dependencies;
                }
                phase = wrap(phase + 1);
                if (site == space) events[spaces++] = phase;
            }
        }
        // A bit outside the card mask denotes the absence of a conflict, even for short tiny sheets.
        return bank_exists(occupied, forbidden) ? All + 1 : dependencies;
    }
};

struct Swap {
    int a, b;
    Mask glyphs;
    void apply(Deck& deck) const { std::swap(deck[a], deck[b]); }
};

void polish(const Packet& input, const Move& move, const Timer& timer, Deck deck) {
    const Deck start = deck;
    const Legality legality{input, move};
    std::vector<Swap> swaps;
    for (int a = 0; a < Cards; ++a)
        for (int b = a + 1; b < Cards; ++b) swaps.push_back({a, b, bit(a) | bit(b)});
    const Mask feasible = All + 1;
    std::set<std::pair<Deck, int>> seen;
    std::vector<TimedKey> legal;
    uint64_t roots = 0, singles = 0, doubles = 0;
    auto save = [&](int space) {
        if (!seen.emplace(deck, space).second) return;
        const auto fitness = evaluate(input, move, space, trace(input, deck, move, space));
        if (fitness.match < 0) throw std::runtime_error("inconsistent incremental replay");
        legal.push_back({{deck, move.pull, space, fitness}, timer.used()});
    };
    bool complete = true;
    for (int site = 0; site < Cards; ++site) {
        ++roots;
        const Mask root = legality.conflict(deck, site);
        if (root == feasible) save(site);
        for (size_t i = 0; i < swaps.size(); ++i) {
            if (!(i % 16) && timer.over()) {
                complete = false;
                break;
            }
            const Swap first = swaps[i];
            if (root != feasible && !(root & first.glyphs)) continue;
            first.apply(deck);
            ++singles;
            Mask middle = legality.conflict(deck, site);
            if (middle == feasible) save(site);
            for (size_t j = 0; j < swaps.size(); ++j) {
                if (i == j) continue;
                const Swap second = swaps[j];
                if (middle != feasible && !(middle & second.glyphs)) continue;
                // For disjoint swaps either order gives the same deck. Prefer the earlier
                // first swap only if that order survived the root's necessary condition.
                if (j < i && !(first.glyphs & second.glyphs) &&
                    (root == feasible || (root & second.glyphs))) continue;
                ++doubles;
                second.apply(deck);
                if (legality.conflict(deck, site) == feasible) save(site);
                second.apply(deck);
            }
            first.apply(deck);
        }
        if (!complete) break;
    }
    if (deck != start) throw std::runtime_error("polish did not restore the center");
    std::cout << "polish " << timer.used() << ' ' << timer.awake_over() << ' ' << complete
              << ' ' << roots << ' ' << singles << ' ' << doubles << ' ' << legal.size() << '\n';
    for (const auto& key : legal) print_candidate(key);
}
}  // namespace

int main() {
    try {
        pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::cout << std::setprecision(12);
        std::string mode;
        while (std::cin >> mode) {
            Timer timer;
            uint64_t seed;
            std::cin >> seed >> timer.cpu_cap >> timer.deadline;
            Packet input;
            input.read();
            Deck row;
            for (int& p : row) std::cin >> p;
            if (!std::cin || !permutation(row)) throw std::runtime_error("space move");
            const Move move(row);
            if (Cards == 83 && move.arcs.size() != 16) throw std::runtime_error("move width");
            if (mode == "search") {
                RNG rng(seed);
                search(input, move, timer, rng);
            } else if (mode == "polish") {
                Deck deck;
                for (int& glyph : deck) std::cin >> glyph;
                if (!std::cin || !permutation(deck)) throw std::runtime_error("polish deck");
                polish(input, move, timer, inverse(deck));
            } else {
                throw std::runtime_error("expected search or polish");
            }
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
