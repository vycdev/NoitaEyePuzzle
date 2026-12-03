// Join unchanged phase supports, then allow one physical slip in each named panel.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <ctime>
#include <iomanip>
#include <iostream>
#include <unordered_set>
#include <vector>

namespace {

constexpr int phases_limit = 16;
using Lane = std::array<std::uint64_t, 2>;
using Support = std::array<Lane, phases_limit>;

struct Hash {
    std::size_t operator()(const Support& lanes) const {
        std::uint64_t hash = 0xcbf29ce484222325ULL;
        for (const auto& lane : lanes) {
            hash = (hash ^ lane[0]) * 0x100000001b3ULL;
            hash = (hash ^ lane[1]) * 0x100000001b3ULL;
        }
        return hash;
    }
};

struct Clock {
    int seam = 0;
    int origin = 0;
};

struct Choice {
    Clock clock;
    Support masks{};
};

struct Panel {
    std::vector<int> glyphs;
    std::vector<int> seams;
    std::vector<Choice> choices;
    std::size_t inventory = 0;
};

int card(const Lane& lane) {
    return std::popcount(lane[0]) + std::popcount(lane[1]);
}

Choice encode(const Panel& panel, Clock clock, int period) {
    Choice choice{clock, {}};
    for (int t = 0; t < static_cast<int>(panel.glyphs.size()); ++t) {
        int time = t + clock.origin;
        if (clock.seam > 0 && t >= clock.seam) {
            --time;
        }
        const int glyph = panel.glyphs[t];
        choice.masks[time % period][glyph / 64] |= std::uint64_t{1} << (glyph % 64);
    }
    return choice;
}

struct Timeout {};

class Join {
public:
    Join(std::vector<Panel> panels, int period, int cap, bool reverse, double seconds)
        : panels_(std::move(panels)), period_(period), cap_(cap), reverse_(reverse),
          chosen_(panels_.size()), seen_(panels_.size()), started_(std::clock()),
          deadline_(started_ + static_cast<std::clock_t>(seconds * CLOCKS_PER_SEC)) {}

    void run() {
        const char* status = "absent";
        try {
            if (prepare() && visit(1, panels_[order_.front()].choices.front().masks)) {
                status = "feasible";
            }
        } catch (const Timeout&) {
            status = "unknown";
        }
        std::cout << status << ' ' << std::setprecision(9)
                  << double(std::clock() - started_) / CLOCKS_PER_SEC << ' '
                  << nodes_ << ' ' << attempts_ << ' ' << clean_states_ << ' '
                  << memo_hits_ << ' ' << memo_size_ << '\n';
        if (status[0] == 'f') {
            const int root = chosen_.front().origin;
            for (const Clock clock : chosen_) {
                std::cout << clock.seam << ' ' << (clock.origin - root + period_) % period_ << '\n';
            }
        }
    }

private:
    bool prepare() {
        std::vector<int> ordinary;
        std::vector<int> changed;
        for (int i = 0; i < static_cast<int>(panels_.size()); ++i) {
            Panel& panel = panels_[i];
            if (panel.seams.empty()) {
                ordinary.push_back(i);
                for (const auto& lane : encode(panel, {0, 0}, period_).masks) {
                    panel.inventory += card(lane);
                }
            } else {
                changed.push_back(i);
            }
        }
        if (reverse_) {
            std::reverse(ordinary.begin(), ordinary.end());
            std::reverse(changed.begin(), changed.end());
        } else {
            std::stable_sort(ordinary.begin() + 1, ordinary.end(), [this](int a, int b) {
                return panels_[a].inventory > panels_[b].inventory;
            });
        }
        clean_count_ = ordinary.size();
        order_ = ordinary;
        order_.insert(order_.end(), changed.begin(), changed.end());
        for (int i : order_) {
            Panel& panel = panels_[i];
            auto seams = panel.seams;
            if (seams.empty()) {
                seams.push_back(0);
            }
            if (reverse_) {
                std::reverse(seams.begin(), seams.end());
            }
            std::unordered_set<Support, Hash> distinct;
            const int offset_count = i == order_.front() ? 1 : period_;
            for (int seam : seams) {
                for (int index = 0; index < offset_count; ++index) {
                    const int origin = reverse_ ? offset_count - 1 - index : index;
                    auto choice = encode(panel, {seam, origin}, period_);
                    if (std::ranges::all_of(choice.masks, [this](const Lane& lane) {
                            return card(lane) <= cap_;
                        }) && distinct.insert(choice.masks).second) {
                        panel.choices.push_back(std::move(choice));
                    }
                }
            }
            if (panel.choices.empty()) {
                return false;
            }
        }
        return true;
    }

    bool visit(std::size_t depth, const Support& pooled) {
        if ((nodes_++ & 127) == 0 && std::clock() >= deadline_) {
            throw Timeout{};
        }
        if (depth == order_.size()) {
            return true;
        }
        auto& table = seen_[depth];
        if (table.contains(pooled)) {
            ++memo_hits_;
            return false;
        }
        if (depth == clean_count_) {
            ++clean_states_;
        }
        const int index = order_[depth];
        for (const Choice& choice : panels_[index].choices) {
            ++attempts_;
            Support next{};
            int phase = 0;
            for (; phase < period_; ++phase) {
                next[phase][0] = pooled[phase][0] | choice.masks[phase][0];
                next[phase][1] = pooled[phase][1] | choice.masks[phase][1];
                if (card(next[phase]) > cap_) {
                    break;
                }
            }
            if (phase == period_) {
                chosen_[index] = choice.clock;
                if (visit(depth + 1, next)) {
                    return true;
                }
            }
        }
        if (memo_size_ < 100000) {
            table.insert(pooled);
            ++memo_size_;
        }
        return false;
    }

    std::vector<Panel> panels_;
    int period_;
    int cap_;
    bool reverse_;
    std::vector<Clock> chosen_;
    std::vector<std::unordered_set<Support, Hash>> seen_;
    std::clock_t started_;
    std::clock_t deadline_;
    std::vector<int> order_;
    std::size_t clean_count_ = 0;
    std::uint64_t nodes_ = 0;
    std::uint64_t attempts_ = 0;
    std::uint64_t clean_states_ = 0;
    std::uint64_t memo_hits_ = 0;
    std::uint64_t memo_size_ = 0;
};

}  // namespace

int main() {
    int period, cap, count, reverse;
    double seconds;
    if (!(std::cin >> period >> cap >> count >> reverse >> seconds) ||
        period < 2 || period > phases_limit || count < 2 || seconds <= 0) {
        return 2;
    }
    bool unchanged = false;
    std::vector<Panel> panels(count);
    for (auto& panel : panels) {
        int length, seams;
        if (!(std::cin >> length >> seams) || length < 1 || seams < 0 || seams >= length) {
            return 2;
        }
        panel.glyphs.resize(length);
        panel.seams.resize(seams);
        unchanged |= seams == 0;
        for (int& glyph : panel.glyphs) {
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
    if (!unchanged) {
        return 2;
    }
    Join(std::move(panels), period, cap, reverse, seconds).run();
}
