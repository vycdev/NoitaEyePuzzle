// Exact optional-seam search. Domains shrink monotonically as phase sets grow.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <ctime>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <unordered_set>
#include <vector>

namespace {

constexpr int panels_limit = 9;
constexpr int phases_limit = 16;
using WordPair = std::array<std::uint64_t, 2>;
using Support = std::array<WordPair, phases_limit>;

struct Domain {
    WordPair bits{};

    void insert(unsigned choice) {
        bits[choice / 64] |= std::uint64_t{1} << (choice % 64);
    }

    bool empty() const {
        return (bits[0] | bits[1]) == 0;
    }

    template <class Visit>
    bool each(Visit visit) const {
        for (unsigned word = 0; word < bits.size(); ++word) {
            std::uint64_t pending = bits[word];
            while (pending != 0) {
                if (visit(64 * word + std::countr_zero(pending))) {
                    return true;
                }
                pending &= pending - 1;
            }
        }
        return false;
    }
};

struct Hash {
    std::size_t operator()(const Support& occupied) const {
        std::uint64_t hash = 0;
        for (const auto& lane : occupied) {
            hash = std::rotl(hash ^ lane[0], 31) + lane[1];
        }
        return hash;
    }
};

struct Choice {
    int seam = 0;
    int origin = 0;
    Support masks{};
};

struct Panel {
    std::vector<int> body;
    std::vector<int> seams;
    std::vector<Choice> choices;
    int inventory = 0;
};

int count(const WordPair& lane) {
    return std::popcount(lane[0]) + std::popcount(lane[1]);
}

Choice phase_sets(const Panel& panel, int period, int seam, int origin) {
    Choice choice{seam, origin, {}};
    int phase = origin;
    for (int position = 0; position < static_cast<int>(panel.body.size()); ++position) {
        if (seam != 0 && position == seam) {
            phase = (phase + period - 1) % period;
        }
        int glyph = panel.body[position];
        choice.masks[phase][glyph / 64] |= std::uint64_t{1} << (glyph % 64);
        phase = (phase + 1) % period;
    }
    return choice;
}

struct TimeLimit {};

class FilteredSearch {
public:
    FilteredSearch(std::vector<Panel> panels, int period, int cap, bool reverse, double seconds)
        : panels_(std::move(panels)), period_(period), cap_(cap), reverse_(reverse),
          order_(panels_.size()), chosen_(panels_.size(), 0), memo_(panels_.size()),
          start_(std::clock()), deadline_(start_ + static_cast<std::clock_t>(seconds * CLOCKS_PER_SEC)) {}

    void run() {
        bool feasible = false;
        bool capped = false;
        try {
            Domains domains{};
            if (prepare(domains)) {
                feasible = search(0, {}, domains);
            }
        } catch (const TimeLimit&) {
            capped = true;
        }
        std::cout << (feasible ? "feasible" : capped ? "unknown" : "absent") << ' '
                  << std::setprecision(9) << double(std::clock() - start_) / CLOCKS_PER_SEC
                  << ' ' << nodes_ << ' ' << placements_ << ' ' << domain_trials_ << ' '
                  << domain_failures_ << ' ' << memo_hits_ << ' ' << memo_size_ << '\n';
        if (feasible) {
            int root = panels_[0].choices[chosen_[0]].origin;
            for (std::size_t panel = 0; panel < panels_.size(); ++panel) {
                const auto& choice = panels_[panel].choices[chosen_[panel]];
                std::cout << choice.seam << ' ' << (choice.origin - root + period_) % period_ << '\n';
            }
        }
    }

private:
    using Domains = std::array<Domain, panels_limit>;

    WordPair united(const WordPair& first, const WordPair& second) const {
        return {first[0] | second[0], first[1] | second[1]};
    }

    bool fits(const Support& pooled, const Support& candidate) const {
        for (int phase = 0; phase < period_; ++phase) {
            if (count(united(pooled[phase], candidate[phase])) > cap_) {
                return false;
            }
        }
        return true;
    }

    bool combined(const Support& pooled, const Support& candidate, Support& grown) const {
        for (int phase = 0; phase < period_; ++phase) {
            grown[phase] = united(pooled[phase], candidate[phase]);
            if (count(grown[phase]) > cap_) {
                return false;
            }
        }
        return true;
    }

    bool prepare(Domains& domains) {
        std::iota(order_.begin(), order_.end(), 0);
        for (auto& panel : panels_) {
            Support regular = phase_sets(panel, period_, 0, 0).masks;
            for (const auto& lane : regular) {
                panel.inventory += count(lane);
            }
        }
        if (reverse_) {
            std::reverse(order_.begin(), order_.end());
        } else {
            std::stable_sort(order_.begin(), order_.end(), [this](int a, int b) {
                return panels_[a].inventory > panels_[b].inventory;
            });
        }
        for (std::size_t depth = 0; depth < order_.size(); ++depth) {
            Panel& panel = panels_[order_[depth]];
            auto seams = panel.seams;
            seams.insert(seams.begin(), 0);
            if (reverse_) {
                std::reverse(seams.begin(), seams.end());
            }
            std::unordered_set<Support, Hash> distinct;
            const int offsets = depth == 0 ? 1 : period_;
            for (int seam : seams) {
                for (int index = 0; index < offsets; ++index) {
                    const int origin = reverse_ ? offsets - 1 - index : index;
                    Choice candidate = phase_sets(panel, period_, seam, origin);
                    if (fits({}, candidate.masks) && distinct.insert(candidate.masks).second) {
                        domains[depth].insert(panel.choices.size());
                        panel.choices.push_back(std::move(candidate));
                    }
                }
            }
            if (domains[depth].empty()) {
                return false;
            }
        }
        return true;
    }

    void check_time(std::uint64_t trials) const {
        if ((trials & 8191) == 0 && std::clock() >= deadline_) {
            throw TimeLimit{};
        }
    }

    bool filter(std::size_t start, const Support& pooled, Domains& domains) {
        for (std::size_t depth = start; depth < order_.size(); ++depth) {
            Domain legal{};
            const auto& choices = panels_[order_[depth]].choices;
            domains[depth].each([&](unsigned index) {
                check_time(domain_trials_++);
                if (fits(pooled, choices[index].masks)) {
                    legal.insert(index);
                }
                return false;
            });
            if (legal.empty()) {
                ++domain_failures_;
                return false;
            }
            domains[depth] = legal;
        }
        return true;
    }

    bool search(std::size_t depth, const Support& pooled, const Domains& domains) {
        ++nodes_;
        if (depth == order_.size()) {
            return true;
        }
        auto& exhausted = memo_[depth];
        if (exhausted.contains(pooled)) {
            ++memo_hits_;
            return false;
        }
        int panel = order_[depth];
        bool feasible = domains[depth].each([&](unsigned index) {
            check_time(placements_++);
            Support grown{};
            if (!combined(pooled, panels_[panel].choices[index].masks, grown)) {
                return false;
            }
            chosen_[panel] = index;
            if (depth < 3) {
                return search(depth + 1, grown, domains);
            }
            Domains narrowed = domains;
            return filter(depth + 1, grown, narrowed) && search(depth + 1, grown, narrowed);
        });
        if (!feasible && memo_size_ < 100000) {
            exhausted.insert(pooled);
            ++memo_size_;
        }
        return feasible;
    }

    std::vector<Panel> panels_;
    int period_;
    int cap_;
    bool reverse_;
    std::vector<int> order_;
    std::vector<unsigned> chosen_;
    std::vector<std::unordered_set<Support, Hash>> memo_;
    std::clock_t start_;
    std::clock_t deadline_;
    std::uint64_t nodes_ = 0;
    std::uint64_t placements_ = 0;
    std::uint64_t domain_trials_ = 0;
    std::uint64_t domain_failures_ = 0;
    std::uint64_t memo_hits_ = 0;
    std::uint64_t memo_size_ = 0;
};

}  // namespace

int main() {
    int period, cap, count, reverse;
    double seconds;
    if (!(std::cin >> period >> cap >> count >> reverse >> seconds) || period < 2 ||
        period > phases_limit || count < 2 || count > panels_limit || seconds <= 0) {
        return 2;
    }
    std::vector<Panel> panels(count);
    for (auto& panel : panels) {
        int length, seam_count;
        if (!(std::cin >> length >> seam_count) || length < 1 || seam_count < 0 ||
            seam_count >= length || period * (seam_count + 1) > 128) {
            return 2;
        }
        panel.body.resize(length);
        panel.seams.resize(seam_count);
        for (int& glyph : panel.body) {
            if (!(std::cin >> glyph) || glyph < 0 || glyph >= 128) {
                return 2;
            }
        }
        for (int& seam : panel.seams) {
            if (!(std::cin >> seam) || seam < 1 || seam >= length) {
                return 2;
            }
        }
    }
    FilteredSearch(std::move(panels), period, cap, reverse, seconds).run();
}
