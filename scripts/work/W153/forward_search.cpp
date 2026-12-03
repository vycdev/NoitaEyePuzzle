// Enumerate gauge-fixed left decks, then traverse right action strings by
// exact forward position-map composition and incremental chart binding.
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
constexpr int max_field = 83;
constexpr int action_count = 4;
using Book = std::array<int, action_count>;

int mod(int value, int q) {
    const int residue = value % q;
    return residue < 0 ? residue + q : residue;
}

int inverse(int a, int q) {
    for (int candidate = 1; candidate < q; ++candidate) {
        if (a * candidate % q == 1) return candidate;
    }
    throw std::logic_error("noninvertible slope");
}

struct Window {
    std::vector<int> actions;
    std::vector<int> seen;

    void read() {
        int action_length, seen_length;
        std::cin >> action_length >> seen_length;
        actions.resize(action_length);
        seen.resize(seen_length);
        for (auto& action : actions) std::cin >> action;
        for (auto& glyph : seen) std::cin >> glyph;
    }
};

struct Chart {
    std::array<int, max_field> coords;
    std::array<int, max_field> glyphs;

    Chart() {
        coords.fill(-1);
        glyphs.fill(-1);
    }

    // A positive return value means the caller owns an insertion to undo.
    int bind(int glyph, int coord) {
        if (coords[glyph] == coord) return 0;
        if (coords[glyph] >= 0 || glyphs[coord] >= 0) return -1;
        coords[glyph] = coord;
        glyphs[coord] = glyph;
        return 1;
    }

    void undo(int glyph, int coord) {
        coords[glyph] = -1;
        glyphs[coord] = -1;
    }
};

struct PositionMap {
    int inverse_slope;
    int intercept;

    PositionMap advance(int slope, int inverse, int selector, int q) const {
        return {inverse_slope * inverse % q, mod(slope * (intercept - selector), q)};
    }

    int top(int q) const {
        return mod(-intercept * inverse_slope, q);
    }
};

struct Fit {
    std::vector<std::uint64_t> counts;
    std::vector<int> floor_forecast;
    std::vector<int> target_forecast;
    Book selectors{};
    int reset = -1;
    int deepest = -1;

    explicit Fit(int cutoff_count) : counts(cutoff_count) {}

    static void include(std::vector<int>& consensus, const std::vector<int>& positions,
                        const Chart& chart, int start) {
        if (consensus.empty()) {
            for (std::size_t t = start; t < positions.size(); ++t) {
                consensus.push_back(chart.glyphs[positions[t]]);
            }
            return;
        }
        for (std::size_t t = start; t < positions.size(); ++t) {
            if (consensus[t - start] != chart.glyphs[positions[t]]) {
                consensus[t - start] = -1;
            }
        }
    }
};

struct Search {
    int q;
    int width;
    int radius;
    Window left, right;
    Book slopes{}, inverses{}, selectors{};
    std::map<std::string, Fit> fits;
    std::string candidate;
    std::uint64_t left_models = 0;
    std::array<int, max_field> residue_inverses{};
    std::vector<int> prefix_coords;
    int first_shared = -1;

    Search(int field, int editable, int max_edits, bool anchor)
        : q(field), width(editable), radius(max_edits), candidate(editable, '0'),
          prefix_coords(editable) {
        for (int j = 0; j < action_count; ++j) {
            std::cin >> slopes[j];
            inverses[j] = inverse(slopes[j], q);
        }
        left.read();
        right.read();
        if (left.seen.size() < 2 || static_cast<int>(right.seen.size()) < width || width < 2) {
            throw std::logic_error("unexpected disclosed lengths");
        }
        if (anchor) {
            std::array<bool, max_field> left_seen{};
            for (const int glyph : left.seen) left_seen[glyph] = true;
            for (int t = 0; t < width; ++t) {
                if (!left_seen[right.seen[t]]) continue;
                first_shared = t;
                break;
            }
            for (int x = 1; x < q; ++x) residue_inverses[x] = inverse(x, q);
        }
    }

    PositionMap advance(PositionMap position, int action) const {
        return position.advance(slopes[action], inverses[action], selectors[action], q);
    }

    void fixed_suffix(PositionMap position, Chart& chart, int reset) {
        const int right_seen = static_cast<int>(right.seen.size());
        const int target = q == 83 ? 26 : 7;
        std::vector<int> positions(right.actions.size());
        for (std::size_t t = width; t < positions.size(); ++t) {
            position = advance(position, right.actions[t]);
            positions[t] = position.top(q);
        }
        auto& fit = fits.try_emplace(candidate, right_seen - width + 1).first->second;
        Fit::include(fit.floor_forecast, positions, chart, target);
        std::vector<int> inserted;
        for (int cutoff = width; ; ++cutoff) {
            ++fit.counts[cutoff - width];
            if (cutoff == target) Fit::include(fit.target_forecast, positions, chart, target);
            if (cutoff > fit.deepest) {
                fit.deepest = cutoff;
                fit.selectors = selectors;
                fit.reset = reset;
            }
            if (cutoff == right_seen) break;
            const int binding = chart.bind(right.seen[cutoff], positions[cutoff]);
            if (binding < 0) break;
            if (binding > 0) inserted.push_back(cutoff);
        }
        for (const int t : inserted) chart.undo(right.seen[t], positions[t]);
    }

    void visit_right(int t, int edits, PositionMap position, Chart& chart, int reset) {
        if (t == width) {
            fixed_suffix(position, chart, reset);
            return;
        }
        const int glyph = right.seen[t];
        for (int action = 0; action < action_count; ++action) {
            const int cost = action != right.actions[t];
            if (cost > edits) continue;
            const auto next = advance(position, action);
            const int coord = next.top(q);
            const int binding = chart.bind(glyph, coord);
            if (binding < 0) continue;
            candidate[t] = static_cast<char>('0' + action);
            visit_right(t + 1, edits - cost, next, chart, reset);
            if (binding > 0) chart.undo(glyph, coord);
        }
    }

    void continue_at_anchor(int t, int edits, PositionMap relative, Chart& chart) {
        const int reset = mod(chart.coords[right.seen[t]] - prefix_coords[t], q);
        std::array<int, max_field> inserted;
        int insertion_count = 0;
        int i = 0;
        for (; i <= t; ++i) {
            const int coord = (prefix_coords[i] + reset) % q;
            const int binding = chart.bind(right.seen[i], coord);
            if (binding < 0) break;
            if (binding > 0) inserted[insertion_count++] = i;
        }
        if (i > t) {
            const int slope = residue_inverses[relative.inverse_slope];
            PositionMap shifted{relative.inverse_slope, mod(relative.intercept - slope * reset, q)};
            visit_right(t + 1, edits, shifted, chart, reset);
        }
        for (int j = 0; j < insertion_count; ++j) {
            const int at = inserted[j];
            chart.undo(right.seen[at], (prefix_coords[at] + reset) % q);
        }
    }

    void visit_unshifted(int t, int edits, PositionMap position, Chart& local, Chart& joint) {
        const int glyph = right.seen[t];
        for (int action = 0; action < action_count; ++action) {
            const int cost = action != right.actions[t];
            if (cost > edits) continue;
            const auto next = advance(position, action);
            const int coord = next.top(q);
            const int binding = local.bind(glyph, coord);
            if (binding < 0) continue;
            prefix_coords[t] = coord;
            candidate[t] = static_cast<char>('0' + action);
            if (t == first_shared) {
                continue_at_anchor(t, edits - cost, next, joint);
            } else {
                visit_unshifted(t + 1, edits - cost, next, local, joint);
            }
            if (binding > 0) local.undo(glyph, coord);
        }
    }

    void check_left() {
        Chart chart;
        // The left first emission is at coordinate zero. Its displacement
        // from the reset is the action's selector.
        PositionMap position{1, selectors[left.actions.front()]};
        for (std::size_t t = 0; t < left.seen.size(); ++t) {
            position = advance(position, left.actions[t]);
            if (chart.bind(left.seen[t], position.top(q)) < 0) return;
        }
        ++left_models;
        if (first_shared >= 0) {
            Chart local;
            visit_unshifted(0, radius, {1, 0}, local, chart);
            return;
        }
        for (int reset = 0; reset < q; ++reset) {
            visit_right(0, radius, {1, mod(-reset, q)}, chart, reset);
        }
    }

    void choose_book(int j, std::array<bool, max_field>& used, int fixed) {
        if (j == action_count) {
            check_left();
            return;
        }
        if (j == fixed) {
            choose_book(j + 1, used, fixed);
            return;
        }
        for (int r = 1; r < q; ++r) {
            if (used[r]) continue;
            selectors[j] = r;
            used[r] = true;
            choose_book(j + 1, used, fixed);
            used[r] = false;
        }
    }

    void run() {
        // From the first name at zero to the second at one, the increment
        // is the second selector divided by the first slope.
        if (left.seen[0] == left.seen[1]) throw std::logic_error("invalid left gauge");
        const int fixed = left.actions[1];
        selectors[fixed] = slopes[left.actions[0]];
        std::array<bool, max_field> used{};
        used[selectors[fixed]] = true;
        choose_book(0, used, fixed);

        const int target = q == 83 ? 26 : 7;
        const int horizon = static_cast<int>(right.actions.size()) - target;
        std::cout << fits.size() << ' ' << left_models << '\n';
        for (const auto& [actions, fit] : fits) {
            std::cout << actions;
            for (const auto count : fit.counts) std::cout << ' ' << count;
            for (const int glyph : fit.floor_forecast) std::cout << ' ' << glyph;
            for (int t = 0; t < horizon; ++t) {
                std::cout << ' ' << (fit.target_forecast.empty() ? -1 : fit.target_forecast[t]);
            }
            for (const int selector : fit.selectors) std::cout << ' ' << selector;
            std::cout << ' ' << fit.reset << '\n';
        }
    }
};
}  // namespace

int main(int argc, char** argv) {
    const bool anchor = argc == 2 && std::string{argv[1]} == "--anchor";
    if (argc != 1 && !anchor) throw std::logic_error("expected --anchor or no option");
    int q, width, radius;
    while (std::cin >> width >> radius >> q) {
        if (q != 5 && q != 83) throw std::logic_error("unexpected field");
        Search search(q, width, radius, anchor);
        search.run();
    }
}
