// Exhaust the gauge-fixed selector books and right resets by forward deck maps.
#include <array>
#include <iostream>
#include <string>
#include <vector>

namespace {
constexpr int field_limit = 83;
constexpr int action_count = 4;
using Book = std::array<int, action_count>;

int mod(int value, int field) {
    const int residue = value % field;
    return residue < 0 ? residue + field : residue;
}

struct Window {
    std::vector<int> actions;
    std::vector<int> glyphs;

    void read() {
        int length, seen;
        std::cin >> length >> seen;
        actions.resize(length);
        glyphs.resize(seen);
        for (auto& action : actions) std::cin >> action;
        for (auto& glyph : glyphs) std::cin >> glyph;
    }
};

struct Bindings {
    std::array<int, field_limit> position;
    std::array<int, field_limit> name;

    Bindings() {
        position.fill(-1);
        name.fill(-1);
    }

    int bind(int glyph, int coordinate) {
        if (position[glyph] == coordinate) return 0;
        if (position[glyph] >= 0 || name[coordinate] >= 0) return -1;
        position[glyph] = coordinate;
        name[coordinate] = glyph;
        return 1;
    }

    void undo(int glyph, int coordinate) {
        position[glyph] = -1;
        name[coordinate] = -1;
    }
};

// Current slot as a function of the initial chart coordinate. Keep its
// multiplier inverse so that the chart coordinate at slot zero is immediate.
struct Map {
    int inverse;
    int intercept;
};

class Search {
    int field;
    int width;
    int radius;
    int minimum_right;
    Book slopes{}, inverses{}, selectors{};
    Window left, right;
    std::string prefix;
    std::array<bool, field_limit> occupied{};
    int fixed_action;

    Map advance(Map map, int action) const {
        return {map.inverse * inverses[action] % field,
                mod(slopes[action] * (map.intercept - selectors[action]), field)};
    }

    int top(Map map) const {
        return mod(-map.intercept * map.inverse, field);
    }

    void fixed_tail(Map map, Bindings& chart, int reset) const {
        const int right_seen = static_cast<int>(right.glyphs.size());
        std::array<int, field_limit> inserted_at{}, inserted_coord{};
        int count = 0;
        int t = width;
        for (; t < right_seen; ++t) {
            map = advance(map, right.actions[t]);
            const int coordinate = top(map);
            const int status = chart.bind(right.glyphs[t], coordinate);
            if (status < 0) break;
            if (status > 0) {
                inserted_at[count] = t;
                inserted_coord[count++] = coordinate;
            }
        }
        if (t >= minimum_right) {
            std::cout << prefix << ' ' << t << ' ' << reset;
            for (const int selector : selectors) std::cout << ' ' << selector;
            std::cout << '\n';
        }
        for (int i = 0; i < count; ++i) {
            chart.undo(right.glyphs[inserted_at[i]], inserted_coord[i]);
        }
    }

    void branch(int t, int edits, Map map, Bindings& chart, int reset) {
        if (t == width) {
            fixed_tail(map, chart, reset);
            return;
        }
        for (int action = 0; action < action_count; ++action) {
            const int cost = action != right.actions[t];
            if (cost > edits) continue;
            const Map next = advance(map, action);
            const int coordinate = top(next);
            const int status = chart.bind(right.glyphs[t], coordinate);
            if (status < 0) continue;
            prefix[t] = static_cast<char>('0' + action);
            branch(t + 1, edits - cost, next, chart, reset);
            if (status > 0) chart.undo(right.glyphs[t], coordinate);
        }
    }

    void check_left() {
        Bindings chart;
        Map map{1, selectors[left.actions[0]]};
        for (std::size_t t = 0; t < left.glyphs.size(); ++t) {
            map = advance(map, left.actions[t]);
            if (chart.bind(left.glyphs[t], top(map)) < 0) return;
        }
        for (int reset = 0; reset < field; ++reset) {
            branch(0, radius, {1, mod(-reset, field)}, chart, reset);
        }
    }

    void choose_book(int action) {
        if (action == action_count) {
            check_left();
            return;
        }
        if (action == fixed_action) {
            choose_book(action + 1);
            return;
        }
        for (int selector = 1; selector < field; ++selector) {
            if (occupied[selector]) continue;
            selectors[action] = selector;
            occupied[selector] = true;
            choose_book(action + 1);
            occupied[selector] = false;
        }
    }

public:
    Search(int q, int editable, int max_edits, int minimum)
        : field(q), width(editable), radius(max_edits), minimum_right(minimum),
          prefix(editable, '0') {
        for (int action = 0; action < action_count; ++action) {
            std::cin >> slopes[action];
            for (int candidate = 1; candidate < q; ++candidate) {
                if (candidate * slopes[action] % q == 1) {
                    inverses[action] = candidate;
                    break;
                }
            }
        }
        left.read();
        right.read();
        // Left glyph coordinates 0 and 1 fix the left reset and the second
        // selector. All other nonzero distinct selectors remain admissible.
        fixed_action = left.actions.at(1);
        selectors[fixed_action] = slopes[left.actions.at(0)];
        occupied[selectors[fixed_action]] = true;
    }

    void run() {
        choose_book(0);
        std::cout << ".\n";
    }
};
}

int main() {
    int q, width, radius, minimum;
    while (std::cin >> q >> width >> radius >> minimum) {
        if (q < 5 || q > field_limit) return 2;
        Search(q, width, radius, minimum).run();
    }
}
