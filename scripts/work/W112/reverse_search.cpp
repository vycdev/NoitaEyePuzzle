// Independent phase construction and reverse-order exact search for W112.
#include <array>
#include <chrono>
#include <cstdint>
#include <ctime>
#include <iomanip>
#include <iostream>
#include <unordered_set>
#include <utility>
#include <vector>

namespace {

constexpr int max_period = 16;
constexpr std::size_t memo_limit = 100000;

struct LabelSet {
    std::uint64_t low = 0;
    std::uint64_t high = 0;
    bool operator==(const LabelSet&) const = default;

    void insert(int glyph) {
        if (glyph < 64) {
            low |= std::uint64_t{1} << glyph;
        } else {
            high |= std::uint64_t{1} << (glyph - 64);
        }
    }

    LabelSet operator|(const LabelSet& rhs) const {
        return {low | rhs.low, high | rhs.high};
    }

    int size() const {
        return __builtin_popcountll(low) + __builtin_popcountll(high);
    }
};

using Support = std::array<LabelSet, max_period>;
using Body = std::vector<int>;

struct SupportHash {
    std::size_t operator()(const Support& support) const {
        std::uint64_t hash = 0;
        for (const LabelSet& phase : support) {
            hash ^= phase.low + 0x9e3779b97f4a7c15ULL + (hash << 6) + (hash >> 2);
            hash ^= phase.high + 0x9e3779b97f4a7c15ULL + (hash << 6) + (hash >> 2);
        }
        return hash;
    }
};

struct Choice {
    int origin;
    Support support;
};

struct Option {
    int seam;
    int change;
    std::vector<Choice> choices;
    std::vector<int> witness;
};

struct Counters {
    std::uint64_t nodes = 0;
    std::uint64_t placements = 0;
    std::uint64_t leaves = 0;
    std::uint64_t memo_hits = 0;
    std::uint64_t memo_states = 0;
    std::uint64_t final_trials = 0;
};

struct Expired {};

class Search {
public:
    Search(int period, int cap, int affected, double seconds, std::vector<Body> packet,
           std::vector<Option> options)
        : period_(period), cap_(cap), affected_(affected), packet_(std::move(packet)),
          options_(std::move(options)), origins_(packet_.size(), 0), started_(std::clock()),
          deadline_(started_ + static_cast<std::clock_t>(seconds * CLOCKS_PER_SEC)) {}

    void run() {
        bool exhaustive = true;
        try {
            for (int body = static_cast<int>(packet_.size()) - 1; body >= 0; --body) {
                if (body != affected_) {
                    unaffected_.push_back(body);
                }
            }
            Support rooted = phase_support(packet_[unaffected_.front()], 0, 0, 0);
            bool viable = fits(rooted, {});
            for (std::size_t depth = 1; viable && depth < unaffected_.size(); ++depth) {
                auto rotations = choices(packet_[unaffected_[depth]], 0, 0);
                viable = !rotations.empty();
                ordinary_.push_back(std::move(rotations));
            }
            for (auto& option : options_) {
                if (viable) {
                    option.choices = choices(packet_[affected_], option.seam, option.change);
                    pending_ += !option.choices.empty();
                }
            }
            if (viable && pending_) {
                memo_.resize(ordinary_.size() + 1);
                visit(0, rooted);
            }
        } catch (Expired&) {
            exhaustive = false;
        }
        std::cout << std::setprecision(9) << double(std::clock() - started_) / CLOCKS_PER_SEC
                  << ' ' << counts_.nodes << ' ' << counts_.placements << ' ' << counts_.leaves
                  << ' ' << counts_.memo_hits << ' ' << counts_.memo_states << ' '
                  << counts_.final_trials << '\n';
        for (const auto& option : options_) {
            if (!option.witness.empty()) {
                std::cout << "feasible";
                for (int origin : option.witness) {
                    std::cout << ' ' << origin;
                }
            } else {
                std::cout << (exhaustive ? "absent" : "unknown");
            }
            std::cout << '\n';
        }
    }

private:
    Support phase_support(const Body& body, int origin, int seam, int change) const {
        Support result{};
        if (seam >= 0) {
            for (int t = 0; t < static_cast<int>(body.size()); ++t) {
                const int phase = (t + origin + period_ + (t >= seam ? change : 0)) % period_;
                result[phase].insert(body[t]);
            }
        }
        return result;
    }

    std::vector<Choice> choices(const Body& body, int seam, int change) const {
        std::vector<Choice> result;
        for (int origin = period_ - 1; origin >= 0; --origin) {
            const auto support = phase_support(body, origin, seam, change);
            if (!fits(support, {})) {
                return {};
            }
            bool duplicate = false;
            for (const auto& choice : result) {
                duplicate |= choice.support == support;
            }
            if (!duplicate) {
                result.push_back({origin, support});
            }
        }
        return result;
    }

    bool fits(const Support& occupied, const Support& added) const {
        for (int phase = 0; phase < period_; ++phase) {
            if ((occupied[phase] | added[phase]).size() > cap_) {
                return false;
            }
        }
        return true;
    }

    bool join(const Support& occupied, const Support& added, Support& output) const {
        for (int phase = 0; phase < period_; ++phase) {
            output[phase] = occupied[phase] | added[phase];
            if (output[phase].size() > cap_) {
                return false;
            }
        }
        return true;
    }

    void finish(const Support& occupied) {
        ++counts_.leaves;
        for (auto& option : options_) {
            if (!option.witness.empty()) {
                continue;
            }
            for (const auto& choice : option.choices) {
                ++counts_.final_trials;
                if (fits(occupied, choice.support)) {
                    origins_[affected_] = choice.origin;
                    for (int origin : origins_) {
                        option.witness.push_back((origin - origins_[0] + period_) % period_);
                    }
                    --pending_;
                    break;
                }
            }
        }
    }

    void visit(std::size_t depth, const Support& occupied) {
        if ((counts_.nodes++ & 127) == 0 && std::clock() >= deadline_) {
            throw Expired{};
        }
        auto& seen = memo_[depth];
        if (seen.find(occupied) != seen.end()) {
            ++counts_.memo_hits;
            return;
        }
        if (counts_.memo_states < memo_limit) {
            seen.insert(occupied);
            ++counts_.memo_states;
        }
        if (depth == ordinary_.size()) {
            finish(occupied);
            return;
        }
        const int body = unaffected_[depth + 1];
        for (const auto& choice : ordinary_[depth]) {
            ++counts_.placements;
            Support grown{};
            if (join(occupied, choice.support, grown)) {
                origins_[body] = choice.origin;
                visit(depth + 1, grown);
                if (!pending_) {
                    return;
                }
            }
        }
    }

    int period_;
    int cap_;
    int affected_;
    std::vector<Body> packet_;
    std::vector<Option> options_;
    std::vector<int> origins_;
    std::clock_t started_;
    std::clock_t deadline_;
    std::vector<int> unaffected_;
    std::vector<std::vector<Choice>> ordinary_;
    std::vector<std::unordered_set<Support, SupportHash>> memo_;
    Counters counts_;
    std::size_t pending_ = 0;
};

}  // namespace

int main() {
    int period, cap, affected, body_count, option_count;
    double seconds;
    if (!(std::cin >> period >> cap >> affected >> seconds >> body_count >> option_count) ||
        period < 2 || period > max_period || body_count < 2 || affected < 0 ||
        affected >= body_count || option_count < 1 || seconds <= 0) {
        return 2;
    }
    std::vector<Body> packet(body_count);
    for (auto& body : packet) {
        int length;
        if (!(std::cin >> length) || length < 1) {
            return 2;
        }
        body.resize(length);
        for (int& glyph : body) {
            if (!(std::cin >> glyph) || glyph < 0 || glyph >= 128) {
                return 2;
            }
        }
    }
    std::vector<Option> options(option_count);
    for (auto& option : options) {
        if (!(std::cin >> option.seam >> option.change) || option.seam < -1 ||
            option.seam >= static_cast<int>(packet[affected].size()) ||
            option.change < -1 || option.change > 1) {
            return 2;
        }
    }
    Search(period, cap, affected, seconds, std::move(packet), std::move(options)).run();
}
