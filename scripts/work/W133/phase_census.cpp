// Direct audit for unknown relative reset phase. Obtain every coefficient
// by physically moving a deck for a selector-basis vector. Enumerate the legal
// selector vectors, then solve the affine registration of the two local charts.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <map>
#include <stdexcept>
#include <vector>

namespace {
constexpr int q = 83;
constexpr int actions = 4;
using Coefficients = std::array<int, actions>;
using Labels = std::array<int, q>;

int mod(int value) {
    const int residue = value % q;
    return residue < 0 ? residue + q : residue;
}

int evaluate(const Coefficients& form, const Coefficients& r) {
    int total = 0;
    for (int j = 0; j < actions; ++j) total += form[j] * r[j];
    return mod(total);
}

Coefficients difference(const Coefficients& a, const Coefficients& b) {
    Coefficients result{};
    for (int j = 0; j < actions; ++j) result[j] = mod(a[j] - b[j]);
    return result;
}

struct Window {
    std::vector<Coefficients> emission_basis;
    std::vector<int> prefix;
    std::vector<std::pair<int, int>> first_seen;
    std::vector<Coefficients> equalities;

    void read(const Coefficients& slopes) {
        int length, disclosed;
        std::cin >> length >> disclosed;
        if (disclosed < 2 || disclosed > length || length > 32) throw std::logic_error("length");
        std::vector<int> sequence(length);
        prefix.resize(disclosed);
        for (auto& action : sequence) std::cin >> action;
        for (auto& label : prefix) std::cin >> label;
        emission_basis.resize(length);
        for (int basis = 0; basis < actions; ++basis) {
            Labels deck{}, next{};
            for (int position = 0; position < q; ++position) deck[position] = position;
            for (int t = 0; t < length; ++t) {
                const int action = sequence[t];
                for (int current = 0; current < q; ++current) {
                    const int moved = mod(slopes.at(action) * (current - (action == basis)));
                    next[moved] = deck[current];
                }
                deck.swap(next);
                emission_basis[t][basis] = deck[0];
            }
        }
        Labels first_index;
        first_index.fill(-1);
        for (int t = 0; t < disclosed; ++t) {
            const int label = prefix[t];
            if (first_index.at(label) < 0) {
                first_index[label] = t;
                first_seen.emplace_back(label, t);
            } else {
                equalities.push_back(difference(emission_basis[t], emission_basis[first_index[label]]));
            }
        }
    }

    bool chart(const Coefficients& r, Labels& coords) const {
        for (const auto& equality : equalities) {
            if (evaluate(equality, r) != 0) return false;
        }
        coords.fill(-1);
        std::array<bool, q> used{};
        for (const auto& [label, t] : first_seen) {
            const int position = evaluate(emission_basis[t], r);
            if (used[position]) return false;
            used[position] = true;
            coords[label] = position;
        }
        return true;
    }
};

struct Summary {
    bool cap = false;
    std::uint64_t models = 0;
    std::map<int, std::uint64_t> phases;
    std::vector<int> consensus;

    void accept(int phase, const std::vector<int>& forecasts) {
        ++phases[phase];
        if (models++ == 0) {
            consensus = forecasts;
        } else {
            for (std::size_t t = 0; t < forecasts.size(); ++t) {
                if (forecasts[t] != consensus[t]) consensus[t] = -1;
            }
        }
    }
};

Summary verify(const Window& left, const Window& right) {
    const std::clock_t start = std::clock();
    Labels inverse{};
    for (int a = 1; a < q; ++a) {
        for (int x = 1; x < q; ++x) {
            if (a * x % q == 1) {
                inverse[a] = x;
                break;
            }
        }
    }
    const auto anchor = difference(left.emission_basis[1], left.emission_basis[0]);
    Coefficients r{};
    std::vector<int> free;
    for (int j = 0; j < actions; ++j) {
        if (anchor[j]) r[j] = inverse[anchor[j]];
        else free.push_back(j);
    }
    if (free.size() != actions - 1) throw std::logic_error("gauge has several selectors");
    const int fixed = *std::max_element(r.begin(), r.end());
    std::vector<int> shared;
    for (const auto& [label, t] : right.first_seen) {
        if (std::find(left.prefix.begin(), left.prefix.end(), label) != left.prefix.end()) {
            shared.push_back(label);
        }
    }

    Summary summary;
    for (int a = 1; a < q; ++a) {
        if (std::clock() - start >= 60 * CLOCKS_PER_SEC) {
            summary.cap = true;
            return summary;
        }
        if (a == fixed) continue;
        r[free[0]] = a;
        for (int b = 1; b < q; ++b) {
            if (b == fixed || b == a) continue;
            r[free[1]] = b;
            for (int c = 1; c < q; ++c) {
                if (c == fixed || c == a || c == b) continue;
                r[free[2]] = c;
                Labels left_chart, right_chart;
                if (!left.chart(r, left_chart) || !right.chart(r, right_chart)) continue;
                const int left_shift = mod(-left_chart[left.prefix[0]]);
                Labels left_names;
                left_names.fill(-1);
                for (const auto& [label, t] : left.first_seen) {
                    left_chart[label] = mod(left_chart[label] + left_shift);
                    left_names[left_chart[label]] = label;
                }

                int first_phase = 1, last_phase = q - 1;
                if (shared.size() >= 2) {
                    const int g = shared[0], h = shared[1];
                    const int numerator = mod(left_chart[h] - left_chart[g]);
                    const int denominator = mod(right_chart[h] - right_chart[g]);
                    first_phase = last_phase = numerator * inverse[denominator] % q;
                }
                for (int phase = first_phase; phase <= last_phase; ++phase) {
                    int first_shift = 0, last_shift = q - 1;
                    if (!shared.empty()) {
                        const int label = shared[0];
                        first_shift = last_shift = mod(left_chart[label] - phase * right_chart[label]);
                    }
                    for (int shift = first_shift; shift <= last_shift; ++shift) {
                        Labels names = left_names;
                        bool valid = true;
                        for (const auto& [label, t] : right.first_seen) {
                            const int position = mod(phase * right_chart[label] + shift);
                            if ((left_chart[label] >= 0 && left_chart[label] != position) ||
                                (names[position] >= 0 && names[position] != label)) {
                                valid = false;
                                break;
                            }
                            names[position] = label;
                        }
                        if (!valid) continue;
                        std::vector<int> predictions;
                        for (std::size_t t = left.prefix.size(); t < left.emission_basis.size(); ++t) {
                            predictions.push_back(names[mod(evaluate(left.emission_basis[t], r) + left_shift)]);
                        }
                        for (std::size_t t = right.prefix.size(); t < right.emission_basis.size(); ++t) {
                            predictions.push_back(names[mod(phase * evaluate(right.emission_basis[t], r) + shift)]);
                        }
                        summary.accept(phase, predictions);
                    }
                }
            }
        }
    }
    return summary;
}
}  // namespace

int main() {
    int field;
    while (std::cin >> field) {
        if (field != q) throw std::logic_error("field");
        Coefficients slopes{};
        for (auto& a : slopes) std::cin >> a;
        Window left, right;
        left.read(slopes);
        right.read(slopes);
        const Summary result = verify(left, right);
        if (result.cap) {
            std::cout << "CAP\n";
            continue;
        }
        std::cout << result.models << ' ' << result.phases.size();
        for (const auto& [phase, count] : result.phases) std::cout << ' ' << phase << ' ' << count;
        for (const int name : result.consensus) std::cout << ' ' << name;
        std::cout << '\n';
    }
}
