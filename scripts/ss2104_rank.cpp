// Compare symbolic reset coordinates across bodies. No card order is an input.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <pthread.h>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace {
constexpr int Cards = 83;
constexpr int Clocks = 52;
constexpr int Beam = 64;
constexpr int Terminal = 8;
constexpr std::array Cuts{12, 20, 28, 36, 44, 52};
using Mask = __uint128_t;
using Domains = std::array<Mask, Cards>;
using Order = std::array<uint8_t, Cards>; // segment coordinates, independent of glyph values
using Votes = std::array<double, Cards>;

constexpr Mask bit(int position) { return Mask(1) << position; }
constexpr Mask Full = bit(Cards) - 1;
constexpr int next(int site) { return site == Cards - 1 ? 0 : site + 1; }
constexpr int prev(int site) { return site == 0 ? Cards - 1 : site - 1; }
constexpr Mask neighbors(int site) { return bit(next(site)) | bit(prev(site)); }

int count(Mask options) {
    return __builtin_popcountll(uint64_t(options)) + __builtin_popcountll(uint64_t(options >> 64));
}

template <class Visitor>
void visit(Mask options, const Visitor& visitor) {
    uint64_t lo = options, hi = options >> 64;
    while (lo) {
        visitor(__builtin_ctzll(lo));
        lo &= lo - 1;
    }
    while (hi) {
        visitor(64 + __builtin_ctzll(hi));
        hi &= hi - 1;
    }
}

struct Input {
    int space, extra;
    Order pull;
    std::vector<std::vector<int>> bodies;
};

struct Path {
    Domains reset, after;
    Order origin, pre_fire;
    std::array<char, Clocks> actions{};
    Mask used_reset = 0, used_after = 0, required, forbidden;
    int fired = -1, last_space = -1;
    double score = 0;

    explicit Path(const Input& input) : required(bit(input.space) | bit(input.extra)),
                                        forbidden(neighbors(input.space) | neighbors(input.extra)) {
        reset.fill(Full);
        after.fill(Full);
        std::iota(origin.begin(), origin.end(), 0);
        const auto landing = std::find(input.pull.begin(), input.pull.end(), prev(input.space));
        forbidden |= bit(int(landing - input.pull.begin()));
    }
};

// Assign a clock to a passive reader, to space, or to the first second-mover read.
// At the unknown move, start a new symbolic coordinate frame. Neither frame gets
// a concrete deck. Masks record the allowable coordinate of a repeated glyph.
bool extend(const Input& input, Path& path, int t, int glyph, char kind, bool score = true) {
    if (kind == 'S' && (t == 0 || t - path.last_space == 1)) return false;
    if (kind == 'X' && path.fired >= 0) return false;
    if (kind != 'S' && t - path.last_space > 20) return false;
    const Mask movers = bit(input.space) | bit(input.extra);
    const Mask sites = kind == 'S' ? bit(input.space) : kind == 'X' ? bit(input.extra)
                                   : Full & ~(path.forbidden | movers);
    if (!sites || (sites & path.forbidden)) return false;
    Mask allowed = 0;
    visit(sites, [&](int site) { allowed |= bit(path.origin[site]); });
    auto& domains = path.fired < 0 ? path.reset : path.after;
    auto& assigned = path.fired < 0 ? path.used_reset : path.used_after;
    const Mask old = domains[glyph];
    const Mask open = count(old) == 1 ? old : old & ~assigned;
    const Mask narrowed = open & allowed;
    if (!narrowed) return false;
    domains[glyph] = narrowed;
    if (count(narrowed) == 1) {
        assigned |= narrowed;
        if (kind == 'P') {
            visit(sites, [&](int site) {
                if (narrowed & bit(path.origin[site])) {
                    path.required |= bit(site);
                    path.forbidden |= neighbors(site);
                }
            });
        }
    }
    if (score) {
        const double prior = kind == 'S' ? .17 : kind == 'X' ? .07 : .76;
        path.score += std::log(prior * Cards * count(narrowed) / (count(open) * count(sites)));
    }
    path.actions[t] = kind;
    Order rotated;
    for (int p = 0; p < Cards; ++p)
        rotated[p] = path.origin[next(kind == 'S' ? input.pull[p] : p)];
    path.origin = rotated;
    if (kind == 'S') path.last_space = t;
    if (kind == 'X') {
        path.pre_fire = rotated;
        path.fired = t;
        std::iota(path.origin.begin(), path.origin.end(), 0);
    }
    return true;
}

bool better(const Path& a, const Path& b) {
    return a.score != b.score ? a.score > b.score : a.actions < b.actions;
}

using Strata = std::array<std::vector<Path>, 2>;
using CutPaths = std::array<Strata, Cuts.size()>;

CutPaths hypotheses(const Input& input, const std::vector<int>& body) {
    Strata beam;
    beam[0].emplace_back(input);
    CutPaths result;
    size_t cut = 0;
    for (int t = 0; t < Cuts.back() && t < int(body.size()); ++t) {
        Strata successors;
        for (const auto& stratum : beam) {
            for (const auto& path : stratum) {
                for (const auto kind : {'P', 'S', 'X'}) {
                    auto copy = path;
                    if (extend(input, copy, t, body[t], kind))
                        successors[copy.fired >= 0].push_back(std::move(copy));
                }
            }
        }
        for (auto& stratum : successors) {
            auto end = stratum.begin() + std::min(size_t(Beam), stratum.size());
            std::partial_sort(stratum.begin(), end, stratum.end(), better);
            stratum.erase(end, stratum.end());
        }
        beam = std::move(successors);
        if (t + 1 != Cuts[cut]) continue;
        for (size_t stratum = 0; stratum < beam.size(); ++stratum) {
            auto& retained = result[cut][stratum];
            for (const auto& path : beam[stratum]) {
                if (path.fired >= 0 && t - path.fired < 4) continue;
                retained.push_back(path);
                if (retained.size() == Terminal) break;
            }
        }
        ++cut;
    }
    return result;
}

bool compare(const Path& moved, const Path& ref, int shared, double weight, Votes& votes) {
    if (!std::equal(moved.actions.begin(), moved.actions.begin() + shared, ref.actions.begin()))
        return false;
    if ((moved.required | ref.required) & (moved.forbidden | ref.forbidden)) return false;
    // A fire along the common prefix also starts the same post-move frame.
    const bool shared_fire = moved.fired == ref.fired && moved.fired < shared;
    Domains joined, post;
    Mask used = 0, used_post = 0;
    for (int g = 0; g < Cards; ++g) {
        joined[g] = moved.reset[g] & ref.reset[g];
        post[g] = shared_fire ? moved.after[g] & ref.after[g] : moved.after[g];
        if (!joined[g]) return false;
        if (count(joined[g]) == 1) {
            if (used & joined[g]) return false;
            used |= joined[g];
        }
        if (!post[g]) return false;
        if (count(post[g]) == 1) {
            if (used_post & post[g]) return false;
            used_post |= post[g];
        }
    }
    Order inverse;
    for (int p = 0; p < Cards; ++p) inverse[moved.pre_fire[p]] = p;
    for (int g = 0; g < Cards; ++g) {
        // A vote needs new information from a different reset body.
        if (joined[g] == Full || post[g] == Full ||
            (joined[g] == moved.reset[g] && post[g] == moved.after[g])) continue;
        Mask left = 0;
        visit(joined[g], [&](int reset) { left |= bit(inverse[reset]); });
        const Mask right = post[g];
        const int a = count(left), b = count(right), overlap = count(left & right);
        const double deficit = 1. - double(Cards * overlap) / (a * b);
        if (deficit > 0) {
            // Disjoint domains require both positions to be moved. Spread the
            // vote over the remaining possibilities, discounting broad masks.
            const double strength = weight * deficit * (1. / a + 1. / b) / 2;
            visit(left, [&](int p) { votes[p] += strength / (2 * a); });
            visit(right, [&](int p) { votes[p] += strength / (2 * b); });
        } else if (a == 1 && b == 1 && overlap) {
            visit(left, [&](int p) { votes[p] -= .15 * weight; });
        }
    }
    return true;
}

double total_weight(const Strata& paths, double best) {
    double total = 0;
    for (const auto& stratum : paths)
        for (const auto& path : stratum) total += std::exp(path.score - best);
    return total;
}

double best_score(const Strata& paths) {
    double best = -INFINITY;
    for (const auto& stratum : paths)
        if (!stratum.empty()) best = std::max(best, stratum.front().score);
    return best;
}

Input receive() {
    Input input{};
    int bodies;
    if (!(std::cin >> input.space >> input.extra >> bodies) || bodies < 2 || bodies > 9 ||
        input.space < 0 || input.space >= Cards || input.extra < 0 || input.extra >= Cards ||
        input.space == input.extra || (neighbors(input.space) & bit(input.extra)))
        throw std::runtime_error("invalid mover sites or body count");
    Mask seen = 0;
    for (auto& slot : input.pull) {
        int p;
        if (!(std::cin >> p) || p < 0 || p >= Cards || (seen & bit(p)))
            throw std::runtime_error("invalid first move");
        seen |= bit(p);
        slot = p;
    }
    for (int i = 0; i < bodies; ++i) {
        int length;
        if (!(std::cin >> length) || length < 1 || length > 1027)
            throw std::runtime_error("invalid body length");
        auto& body = input.bodies.emplace_back(length);
        for (auto& glyph : body)
            if (!(std::cin >> glyph) || glyph < 0 || glyph >= Cards)
                throw std::runtime_error("invalid glyph");
    }
    std::string forbidden;
    if (std::cin >> forbidden) throw std::runtime_error("unexpected input field");
    return input;
}

void rank(const Input& input) {
    std::vector<CutPaths> paths;
    for (const auto& body : input.bodies) paths.push_back(hypotheses(input, body));
    Votes votes{};
    int eligible = 0, compatible = 0;
    for (size_t cut = 0; cut < Cuts.size(); ++cut) {
        for (size_t a = 0; a < paths.size(); ++a) {
            const auto& src = paths[a][cut];
            const auto best = best_score(src), total = total_weight(src, best);
            for (size_t b = 0; b < paths.size(); ++b) {
                if (a == b) continue;
                const auto& dest = paths[b][cut];
                const auto refbest = best_score(dest), refsum = total_weight(dest, refbest);
                if (total == 0 || refsum == 0) continue;
                int shared = 0;
                while (shared < Cuts[cut] && input.bodies[a][shared] == input.bodies[b][shared])
                    ++shared;
                if (shared == Cuts[cut]) continue;
                const double scale = (2 + std::min(shared, 8)) / (10. * total * refsum);
                for (const auto& moved : src[1]) {
                    for (const auto& stratum : dest) {
                        for (const auto& ref : stratum) {
                            const double weight = scale * std::exp(moved.score - best + ref.score - refbest);
                            ++eligible;
                            compatible += compare(moved, ref, shared, weight, votes);
                        }
                    }
                }
            }
        }
    }
    std::cout << eligible << ' ' << compatible << '\n' << std::setprecision(17);
    for (double vote : votes) std::cout << vote << '\n';
}

// This mode checks that a known zero/one-firing prefix schedule survives the
// symbolic mask transitions. It does not affect ranking or accept a deck.
void schedule_check(int argc, char** argv, const Input& input) {
    if (argc != int(input.bodies.size()) + 1) throw std::runtime_error("schedule count");
    for (size_t b = 0; b < input.bodies.size(); ++b) {
        Path path(input);
        const std::string schedule(argv[b + 1]);
        if (schedule.size() > input.bodies[b].size() || schedule.size() > Clocks)
            throw std::runtime_error("schedule length");
        for (size_t t = 0; t < schedule.size(); ++t) {
            if (!extend(input, path, int(t), input.bodies[b][t], schedule[t], false))
                throw std::runtime_error("true symbolic path rejected");
        }
        std::cout << path.fired;
        if (path.fired >= 0)
            for (int p : path.pre_fire) std::cout << ' ' << p;
        std::cout << '\n' << std::hex;
        for (const auto* domains : {&path.reset, &path.after}) {
            for (auto mask : *domains)
                std::cout << uint64_t(mask >> 64) << ' ' << uint64_t(mask) << ' ';
            std::cout << '\n';
        }
        std::cout << std::dec;
    }
    std::cout << "PASS\n";
}
} // namespace

int main(int argc, char** argv) {
    try {
        pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
        const auto input = receive();
        if (argc == 1) rank(input);
        else schedule_check(argc, argv, input);
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
