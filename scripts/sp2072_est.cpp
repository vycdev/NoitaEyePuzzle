// Estimate space clocks for the Separator practice puzzle with moved slots supplied.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <memory>
#include <numeric>
#include <stdexcept>
#include <string_view>
#include <vector>

constexpr int N = 83;
constexpr int MaxClocks = 144;
constexpr int HazardSize = 18;
constexpr double RandomGlyph = 1.0 / N;
using Profile = std::array<double, N>;
using Cards = std::array<std::array<float, N>, N>;  // [glyph][absolute slot]
using ClockBits = std::array<uint64_t, (MaxClocks + 63) / 64>;

int wrap(int p) {
    return p < 0 ? p + N : (p >= N ? p - N : p);
}

struct Path {
    std::shared_ptr<const Cards> cards;
    ClockBits spaces{};
    double score = 0;
    int age = 0;
    bool update = false;
};

struct Body {
    std::vector<int> glyphs, forced;
    std::vector<double> weights;
};

struct Emission {
    double letter, space, space_inlier;
};

struct Model {
    int site = 0, width = 0, errors = 0;
    double reliability = 0, conditioning = 0;
    bool prior_only = false;
    std::array<int, N> origin{};
    std::vector<int> support;
    Profile mass{};
    std::array<double, HazardSize> hazard{};

    std::shared_ptr<Cards> initial() const {
        auto cards = std::make_shared<Cards>();
        const float wrong = double(errors) / (N * (N - 1));
        for (int g = 0; g < N; ++g) {
            cards->at(g).fill(wrong);
            cards->at(g)[origin[g]] = 1 - double(errors) / N;
        }
        return cards;
    }

    Emission emission(const Cards& cards, int glyph, int clock) const {
        if (prior_only) return {RandomGlyph, RandomGlyph, 0};
        const auto& places = cards[glyph];
        double ordinary = 0;
        for (int p = 0; p < N; ++p) ordinary += mass[p] * places[wrap(p + clock)];
        const double inlier = reliability * places[wrap(site + clock)];
        const double noise = (1 - reliability) * RandomGlyph;
        return {reliability * ordinary + noise, inlier + noise, inlier};
    }

    // Moment-match conditioning on the observed space glyph. The freed
    // column mass goes to the other glyphs that previously occupied the slot.
    void observe(Cards& cards, int glyph, int slot, double trust) const {
        const auto places = cards[glyph];
        const double wrong = 1 - places[slot];
        if (trust == 0 || wrong < 1e-6) return;
        for (int g = 0; g < N; ++g) {
            if (g == glyph) continue;
            auto& row = cards[g];
            const double share = trust * row[slot] / wrong;
            for (int p = 0; p < N; ++p)
                if (p != slot) row[p] += share * places[p];
            row[slot] *= 1 - trust;
        }
        for (int p = 0; p < N; ++p) cards[glyph][p] *= 1 - trust;
        cards[glyph][slot] += trust;
    }

    // A uniform derangement sends an incoming card to any other moved slot
    // with equal probability. Reusing these marginals drops the correlations
    // from having one fixed permutation across all moves and reset bodies.
    void transport(Cards& cards, int clock) const {
        if (support.empty()) return;
        std::array<int, N> moved{};
        std::transform(support.begin(), support.end(), moved.begin(),
                       [clock](int p) { return wrap(p + clock); });
        const double scale = 1.0 / (support.size() - 1);
        for (auto& row : cards) {
            double total = 0;
            for (size_t i = 0; i < support.size(); ++i) total += row[moved[i]];
            for (size_t i = 0; i < support.size(); ++i) {
                float& cell = row[moved[i]];
                cell = (total - cell) * scale;
            }
        }
    }

    void space_update(Cards& cards, int glyph, int clock) const {
        const auto e = emission(cards, glyph, clock);
        observe(cards, glyph, wrap(site + clock), conditioning * e.space_inlier / e.space);
        transport(cards, wrap(clock + 1));
    }

    Path best(const Body& body) const {
        std::vector<Path> beam{Path{initial()}}, proposals;
        beam.reserve(width * 2);
        proposals.reserve(width * 2);
        const auto order = [](const Path& a, const Path& b) {
            if (a.score != b.score) return a.score > b.score;
            return a.spaces < b.spaces;
        };
        for (size_t t = 0; t < body.glyphs.size(); ++t) {
            proposals.clear();
            const int glyph = body.glyphs[t], forced = body.forced[t], clock = t % N;
            const double weight = body.weights[t];
            for (const Path& path : beam) {
                const auto e = emission(*path.cards, glyph, clock);
                const double h = hazard[path.age];
                if (forced != 1) {
                    Path letter = path;
                    const double p = (1 - h) * e.letter;
                    letter.score += weight * std::log(std::max(1e-15, p / RandomGlyph));
                    letter.age = std::min(path.age + 1, HazardSize - 1);
                    proposals.push_back(std::move(letter));
                }
                if (forced != 0 && h > 0) {
                    Path space = path;
                    space.score += weight * std::log(h * e.space / RandomGlyph);
                    space.spaces[t / 64] |= uint64_t(1) << (t % 64);
                    space.age = 0;
                    space.update = !prior_only;
                    proposals.push_back(std::move(space));
                }
            }
            if (proposals.empty()) throw std::runtime_error("No legal clock schedule");
            const auto keep = std::min(proposals.size(), size_t(width));
            std::partial_sort(proposals.begin(), proposals.begin() + keep, proposals.end(), order);
            proposals.resize(keep);
            if (prior_only) {
                std::array<bool, HazardSize> seen{};
                std::erase_if(proposals, [&seen](const Path& path) {
                    const bool duplicate = seen[path.age];
                    seen[path.age] = true;
                    return duplicate;
                });
            }
            for (auto& p : proposals) {
                if (p.update) {
                    auto cards = std::make_shared<Cards>(*p.cards);
                    space_update(*cards, glyph, clock);
                    p.cards = std::move(cards);
                    p.update = false;
                }
            }
            beam.swap(proposals);
        }
        return beam.front();
    }

    void reader_counts(const Body& body, const Path& path, Profile& counts) const {
        if (prior_only) return;
        Cards cards = *initial();
        for (size_t t = 0; t < body.glyphs.size(); ++t) {
            const int glyph = body.glyphs[t], clock = t % N;
            if ((path.spaces[t / 64] >> (t % 64)) & 1) {
                space_update(cards, glyph, clock);
                continue;
            }
            const auto& places = cards[glyph];
            // Uniform beliefs have zero weight in the refit.
            const double weight = body.weights[t] * std::exp(-double(t) / 45);
            for (int p = 0; p < N; ++p)
                counts[p] += weight * std::max(0.0, places[wrap(p + clock)] - RandomGlyph);
        }
    }
};

void close(double actual, double expected) {
    if (std::abs(actual - expected) > 1e-5) throw std::runtime_error("Marginal check failed");
}

void self_test() {
    Model model;
    std::iota(model.origin.begin(), model.origin.end(), 0);
    model.support = {0, 3, 7, 82};
    Cards cards = *model.initial();
    model.transport(cards, 2);
    const std::array<int, 4> slots{1, 2, 5, 9};
    std::array<int, 4> perm = slots;
    std::array<std::array<int, 4>, 4> hits{};
    int count = 0;
    do {
        bool valid = true;
        for (size_t i = 0; i < slots.size(); ++i) valid &= perm[i] != slots[i];
        if (!valid) continue;
        ++count;
        for (size_t i = 0; i < slots.size(); ++i) {
            const auto origin = std::find(slots.begin(), slots.end(), perm[i]) - slots.begin();
            ++hits[origin][i];
        }
    } while (std::next_permutation(perm.begin(), perm.end()));
    for (int g = 0; g < N; ++g) {
        auto where = std::find(slots.begin(), slots.end(), g);
        for (int p = 0; p < N; ++p) {
            auto destination = std::find(slots.begin(), slots.end(), p);
            if (where == slots.end() || destination == slots.end()) close(cards[g][p], g == p);
            else close(cards[g][p], double(hits[where - slots.begin()][destination - slots.begin()]) / count);
        }
    }
    model.errors = 82;
    cards = *model.initial();
    model.observe(cards, 5, 17, 1.0);
    for (int g = 0; g < N; ++g) {
        for (int p = 0; p < N; ++p) {
            const double expected = g == 5 ? double(p == 17) : (p == 17 ? 0.0 : 1.0 / (N - 1));
            close(cards[g][p], expected);
        }
    }
    model.transport(cards, 2);
    for (int g = 0; g < N; ++g) {
        close(std::accumulate(cards[g].begin(), cards[g].end(), 0.), 1);
        double total = 0;
        for (int h = 0; h < N; ++h) total += cards[h][g];
        close(total, 1);
    }
    std::cout << "PASS " << count << " derangements, "
              << 2 * N * N + 2 * N << " marginal checks\n";
}

int main(int argc, char** argv) {
    if (argc == 2 && std::string_view(argv[1]) == "--self-test") {
        self_test();
        return 0;
    }
    Model model;
    int bodies, moved;
    if (!(std::cin >> model.site >> model.width >> model.errors >> model.reliability
          >> model.conditioning >> model.prior_only >> bodies >> moved)) return 2;
    if (model.width < HazardSize || moved == 1 || moved < 0 || moved > N) return 2;
    for (int i = 0, glyph; i < N; ++i) {
        std::cin >> glyph;
        model.origin.at(glyph) = i;
    }
    model.support.resize(moved);
    for (int& p : model.support) std::cin >> p;
    for (double& p : model.mass) std::cin >> p;
    for (double& h : model.hazard) std::cin >> h;
    std::cout.precision(12);
    Profile counts{};
    for (int b = 0; b < bodies; ++b) {
        int count;
        if (!(std::cin >> count) || count <= 0 || count > MaxClocks) return 2;
        Body body;
        body.glyphs.resize(count);
        body.forced.resize(count);
        body.weights.resize(count);
        for (auto& g : body.glyphs) std::cin >> g;
        for (auto& f : body.forced) std::cin >> f;
        for (auto& w : body.weights) std::cin >> w;
        if (!std::cin) return 2;
        const auto best = model.best(body);
        std::cout << best.score;
        for (int t = 0; t < count; ++t)
            if ((best.spaces[t / 64] >> (t % 64)) & 1) std::cout << ' ' << t;
        std::cout << '\n';
        model.reader_counts(body, best, counts);
    }
    for (double value : counts) std::cout << value << ' ';
    std::cout << '\n';
}
