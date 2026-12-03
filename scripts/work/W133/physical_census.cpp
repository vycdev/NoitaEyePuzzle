// Independent census: enumerate actual selector values, invert the composed
// forward position map at the top, then bind glyphs by direct chart lookup.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <stdexcept>
#include <vector>

namespace {
constexpr int max_field = 83;
constexpr int max_window = 32;
constexpr int selector_count = 4;
using Selectors = std::array<int, selector_count>;
using Trace = std::array<int, max_window>;

int mod(int value, int q) {
    const int residue = value % q;
    return residue < 0 ? residue + q : residue;
}

int inverse(int a, int q) {
    for (int x = 1; x < q; ++x) {
        if (a * x % q == 1) return x;
    }
    throw std::logic_error("noninvertible forward slope");
}

struct Window {
    std::vector<int> actions;
    std::vector<int> prefix;
    std::vector<int> inverse_slopes;

    void read(const Selectors& slopes, int q) {
        int length, disclosed;
        std::cin >> length >> disclosed;
        if (disclosed < 2 || disclosed > length || length > max_window) {
            throw std::logic_error("invalid window lengths");
        }
        actions.resize(length);
        prefix.resize(disclosed);
        for (auto& action : actions) std::cin >> action;
        for (auto& name : prefix) std::cin >> name;
        int multiplier = 1;
        for (const int action : actions) {
            multiplier = multiplier * slopes.at(action) % q;
            inverse_slopes.push_back(inverse(multiplier, q));
        }
    }

    Trace coordinates(const Selectors& slopes, const Selectors& r, int q) const {
        Trace output{};
        int intercept = 0;
        for (std::size_t t = 0; t < actions.size(); ++t) {
            const int action = actions[t];
            intercept = mod(slopes[action] * (intercept - r[action]), q);
            output[t] = mod(-intercept * inverse_slopes[t], q);
        }
        return output;
    }
};

struct Chart {
    std::array<int, max_field> coordinates;
    std::array<int, max_field> glyphs;

    Chart() {
        coordinates.fill(-1);
        glyphs.fill(-1);
    }

    bool bind(const Window& window, const Trace& emissions, int offset, int q) {
        for (std::size_t t = 0; t < window.prefix.size(); ++t) {
            const int name = window.prefix[t];
            const int position = (emissions[t] + offset) % q;
            if (coordinates[name] == position) continue;
            if (coordinates[name] >= 0 || glyphs[position] >= 0) return false;
            coordinates[name] = position;
            glyphs[position] = name;
        }
        return true;
    }
};

struct Summary {
    std::uint64_t count = 0;
    bool capped = false;
    std::vector<int> forecasts;

    void include(const Window& first, const Trace& left, int lreset, const Window* second,
                 const Trace& right, int rreset, const Chart& chart, int q) {
        std::vector<int> names;
        for (std::size_t t = first.prefix.size(); t < first.actions.size(); ++t) {
            names.push_back(chart.glyphs[(left[t] + lreset) % q]);
        }
        if (second != nullptr) {
            for (std::size_t t = second->prefix.size(); t < second->actions.size(); ++t) {
                names.push_back(chart.glyphs[(right[t] + rreset) % q]);
            }
        }
        if (count == 0) {
            forecasts = std::move(names);
        } else {
            for (std::size_t t = 0; t < forecasts.size(); ++t) {
                if (forecasts[t] != names[t]) forecasts[t] = -1;
            }
        }
        ++count;
    }

    void write() const {
        if (capped) {
            std::cout << "CAP\n";
            return;
        }
        std::cout << count;
        for (const int name : forecasts) std::cout << ' ' << name;
        std::cout << '\n';
    }
};

Summary census(const Window& first, const Window* second, const Selectors& slopes, int q,
               std::clock_t packet_start) {
    Summary summary;
    const int fixed = first.actions.at(1);
    Selectors r{};
    r[fixed] = slopes[first.actions.at(0)];
    std::array<int, selector_count - 1> free{};
    std::size_t index = 0;
    for (int j = 0; j < selector_count; ++j) {
        if (j != fixed) free[index++] = j;
    }
    int shared_index = -1;
    if (second != nullptr) {
        for (std::size_t t = 0; t < second->prefix.size(); ++t) {
            if (std::find(first.prefix.begin(), first.prefix.end(), second->prefix[t]) != first.prefix.end()) {
                shared_index = static_cast<int>(t);
                break;
            }
        }
    }
    for (int a = 1; a < q; ++a) {
        if ((std::clock() - packet_start) >= 60 * CLOCKS_PER_SEC) {
            summary.capped = true;
            return summary;
        }
        if (a == r[fixed]) continue;
        r[free[0]] = a;
        for (int b = 1; b < q; ++b) {
            if (b == r[fixed] || b == a) continue;
            r[free[1]] = b;
            for (int c = 1; c < q; ++c) {
                if (c == r[fixed] || c == a || c == b) continue;
                r[free[2]] = c;
                const Trace left = first.coordinates(slopes, r, q);
                const int lreset = q - left[0];
                Chart chart;
                if (!chart.bind(first, left, lreset, q)) continue;
                if (second == nullptr) {
                    summary.include(first, left, lreset, nullptr, Trace{}, 0, chart, q);
                    continue;
                }

                const Trace right = second->coordinates(slopes, r, q);
                int begin = 0, end = q;
                if (shared_index >= 0) {
                    const int name = second->prefix[shared_index];
                    begin = mod(chart.coordinates[name] - right[shared_index], q);
                    end = begin + 1;
                }
                for (int shift = begin; shift < end; ++shift) {
                    Chart joined = chart;
                    if (joined.bind(*second, right, shift, q)) {
                        summary.include(first, left, lreset, second, right, shift, joined, q);
                    }
                }
            }
        }
    }
    return summary;
}
}  // namespace

int main() {
    int q;
    while (std::cin >> q) {
        const auto start = std::clock();
        if (q != 5 && q != 83) throw std::logic_error("unexpected field");
        Selectors slopes{};
        for (auto& a : slopes) std::cin >> a;
        Window left, right;
        left.read(slopes, q);
        right.read(slopes, q);
        census(left, nullptr, slopes, q, start).write();
        census(right, nullptr, slopes, q, start).write();
        census(left, &right, slopes, q, start).write();
    }
}
