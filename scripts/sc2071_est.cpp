// Estimate space clocks by tracing a noisy near deck and a word-gap prior.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>

constexpr int N = 83;
constexpr int MaxClocks = 144;
constexpr int HazardSize = 18;
using Slots = std::array<uint8_t, N>;
using ClockBits = std::array<uint64_t, (MaxClocks + 63) / 64>;

struct Path {
    Slots at, place;
    Slots fixed, used;
    ClockBits spaces{};
    double score;
    int age;
};

struct Body {
    std::vector<int> glyphs;
    std::vector<int> forced;
    std::vector<double> weight;
};

struct FrameReader {
    int site;
    int width;
    double decay;
    double reliability;
    bool prior_only;
    Slots origin{}, move{};
    std::array<double, N> mass{};
    std::array<double, HazardSize> hazard{};
    std::vector<int> active;

    static int wrap(int p) {
        return p < 0 ? p + N : (p >= N ? p - N : p);
    }

    Path initial() const {
        Path path{};
        std::iota(path.at.begin(), path.at.end(), 0);
        path.place = path.at;
        path.fixed.fill(N);
        path.used.fill(N);
        // A prefix may begin in the middle of a word. The caller can leave
        // the first cell unconstrained when the form does not start on a word.
        path.age = 0;
        return path;
    }

    void update(Path& path, int clock) const {
        const Slots before = path.at;
        for (int dst : active) {
            const int src = before[wrap(move[dst] + clock)];
            const int c = wrap(dst + clock);
            path.at[c] = src;
            path.place[src] = c;
        }
    }

    std::vector<Path> best(const Body& body) const {
        constexpr double random = 1.0 / N;
        std::vector<Path> beam{initial()};
        std::vector<Path> proposals;
        beam.reserve(width * 2);
        proposals.reserve(width * 2);
        for (int t = 0; t < int(body.glyphs.size()); ++t) {
            proposals.clear();
            const double inlier = prior_only ? 0.0 : reliability * std::exp(-decay * t);
            const double noise = (1 - inlier) * random;
            const int glyph = body.glyphs[t], r = origin[glyph], clock = t % N;
            const double weight = body.weight[t];
            for (const Path& path : beam) {
                const int anchored = path.fixed[glyph];
                const int raw = wrap(path.place[anchored == N ? r : anchored] - clock);
                const int space_origin = path.at[wrap(site + clock)];
                const bool can_bind = active.empty() || (anchored == N || anchored == space_origin);
                const bool occupied = !active.empty() && path.used[space_origin] != N
                                      && path.used[space_origin] != glyph;
                const double h = hazard[std::min(path.age, HazardSize - 1)];
                if (body.forced[t] != 1 && (anchored == N || raw != site)) {
                    Path letter = path;
                    const double emission = anchored != N ? 0.95 * mass[raw] + 0.05 * random
                        : (path.used[r] == N ? inlier * mass[raw] : 0.0) + noise;
                    letter.score += weight * std::log(std::max(1e-15, (1 - h) * emission / random));
                    letter.age = std::min(path.age + 1, HazardSize - 1);
                    proposals.push_back(std::move(letter));
                }
                if (body.forced[t] != 0 && h > 0 && can_bind && !occupied) {
                    Path space = path;
                    const double emission = anchored != N ? .95
                        : (raw == site ? inlier : 0.0) + noise;
                    space.score += weight * std::log(h * emission / random);
                    space.spaces[t / 64] |= uint64_t(1) << (t % 64);
                    space.age = 0;
                    if (!active.empty()) {
                        space.fixed[glyph] = space_origin;
                        space.used[space_origin] = glyph;
                        update(space, wrap(clock + 1));
                    }
                    proposals.push_back(std::move(space));
                }
            }
            if (proposals.empty()) return {};
            const auto order = [](const Path& a, const Path& b) {
                if (a.score != b.score) return a.score > b.score;
                return a.spaces < b.spaces;
            };
            if (active.empty()) {
                std::array<bool, HazardSize> seen{};
                std::sort(proposals.begin(), proposals.end(), order);
                beam.clear();
                for (const Path& possible : proposals) {
                    if (seen[possible.age]) continue;
                    seen[possible.age] = true;
                    beam.push_back(possible);
                }
            } else {
                if (int(proposals.size()) > width) {
                    std::partial_sort(proposals.begin(), proposals.begin() + width, proposals.end(), order);
                    proposals.resize(width);
                } else {
                    std::sort(proposals.begin(), proposals.end(), order);
                }
                beam.swap(proposals);
            }
        }
        return beam;
    }
};

int main() {
    FrameReader model;
    int bodies;
    if (!(std::cin >> model.site >> model.width >> model.decay >> model.reliability
          >> model.prior_only >> bodies)) return 2;
    for (int i = 0, glyph; i < N; ++i) {
        std::cin >> glyph;
        model.origin.at(glyph) = i;
    }
    for (int i = 0, value; i < N; ++i) {
        std::cin >> value;
        model.move[i] = value;
        if (value != i) model.active.push_back(i);
    }
    for (double& p : model.mass) std::cin >> p;
    for (double& h : model.hazard) std::cin >> h;
    std::cout.precision(12);
    for (int b = 0; b < bodies; ++b) {
        Body body;
        int count;
        if (!(std::cin >> count) || count <= 0 || count > MaxClocks) return 2;
        body.glyphs.resize(count);
        body.forced.resize(count);
        body.weight.resize(count);
        for (auto& g : body.glyphs) std::cin >> g;
        for (auto& f : body.forced) std::cin >> f;
        for (auto& w : body.weight) std::cin >> w;
        if (!std::cin) return 2;
        std::vector<Path> result = model.best(body);
        if (result.empty()) {
            std::cout << "EMPTY\n";
            continue;
        }
        const auto& best = result.front();
        std::cout << best.score;
        for (int t = 0; t < count; ++t)
            if (best.spaces[t / 64] & (uint64_t(1) << (t % 64))) std::cout << ' ' << t;
        std::cout << '\n';
    }
}
