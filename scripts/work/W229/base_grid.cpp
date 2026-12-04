// Exact three-body independent-base census for the frozen supplied menus.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <iomanip>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>

namespace {
constexpr int ring = 83;
constexpr int pair_count = ring * ring;
constexpr int triple_count = pair_count * ring;
constexpr int configurations = triple_count;
constexpr double epsilon = 1e-8;
constexpr std::array<int, 3> drifts{1, -1, 3};
using Ranks = std::vector<int>;
using Chart = std::array<int, ring>;
using Triple = std::array<int, 3>;
using Scores = std::array<double, 2>;
using ScoreOrbit = std::array<std::array<Scores, ring>, 3>;
using Margins = std::array<std::array<double, ring>, 3>;
using Counts = std::array<int, 4>;

int mod(int value) {
    return (value + 4 * ring) % ring;
}

int index3(int a, int b, int c) {
    return (a * ring + b) * ring + c;
}

Ranks read_ranks() {
    int width;
    if (!(std::cin >> width) || width < 4) {
        throw std::runtime_error("Bad width");
    }
    Ranks body(width);
    for (int& value : body) {
        if (!(std::cin >> value) || value < 0 || value >= ring) {
            throw std::runtime_error("Bad numerical rank");
        }
    }
    return body;
}

std::vector<Scores> train() {
    std::vector<int> joint3(pair_count), joint4(triple_count), prefix3(ring), prefix4(pair_count);
    int runes;
    if (!(std::cin >> runes) || runes != 25) {
        throw std::runtime_error("Bad training size");
    }
    for (int r = 0; r < runes; ++r) {
        const auto text = read_ranks();
        for (std::size_t t = 2; t < text.size(); ++t) {
            const int a = text[t - 2];
            const int x = mod(text[t - 1] - a);
            const int y = mod(text[t] - a);
            ++joint3[x * ring + y];
            ++prefix3[x];
            if (t >= 3) {
                const int start = text[t - 3];
                const int b = mod(a - start);
                const int c = mod(text[t - 1] - start);
                const int d = mod(text[t] - start);
                ++joint4[index3(b, c, d)];
                ++prefix4[b * ring + c];
            }
        }
    }
    std::vector<Scores> table(triple_count);
    for (int x = 0; x < ring; ++x) {
        for (int y = 0; y < ring; ++y) {
            for (int z = 0; z < ring; ++z) {
                const int gram = index3(x, y, z);
                const int a = mod(y - x);
                const int b = mod(z - x);
                const double p3 = (joint3[a * ring + b] + 1.0) / (prefix3[a] + ring);
                const double p4 = (joint4[gram] + 1.0) / (prefix4[x * ring + y] + ring);
                table[gram] = {std::log(p4), std::log((p3 + p4) * 0.5)};
            }
        }
    }
    return table;
}

class Case {
public:
    Case(const std::vector<Scores>& lookup, const Scores& thresholds) : scores(lookup), cutoff(thresholds) {
        int chart_count, audit_flag;
        if (!(std::cin >> chart_count >> truth >> generating >> rival >> audit_flag) || chart_count < 1) {
            throw std::runtime_error("Bad case header");
        }
        check_full = audit_flag != 0;
        charts.resize(chart_count);
        for (auto& chart : charts) {
            for (int& rank : chart) {
                if (!(std::cin >> rank) || rank < 0 || rank >= ring) {
                    throw std::runtime_error("Bad chart entry");
                }
            }
        }
        for (auto& body : source) {
            body = read_ranks();
        }
        for (auto& bases : sampled) {
            for (int& base : bases) {
                if (!(std::cin >> base) || base < 0 || base >= ring) {
                    throw std::runtime_error("Bad base");
                }
            }
        }
        for (int& label : pair) {
            if (!(std::cin >> label) || label < 0 || label >= ring) {
                throw std::runtime_error("Bad swap label");
            }
        }
        for (int label = 0; label < ring; ++label) {
            inverse[charts[truth][label]] = label;
        }
        for (int b = 0; b < 3; ++b) {
            encoded[b] = encoding_orbit(source[b]);
        }
        const int hypotheses = static_cast<int>(charts.size()) * 3;
        orbits.resize(hypotheses);
        for (int h = 0; h < hypotheses; ++h) {
            for (int b = 0; b < 3; ++b) {
                for (int phase = 0; phase < ring; ++phase) {
                    orbits[h][b][phase] = score(encoded[b][phase], charts[h / 3], drifts[h % 3]);
                }
            }
        }
    }

    void report() const {
        for (int arm = 0; arm < 2; ++arm) {
            const auto outcome = sweep(arm);
            if (check_full && outcome.first != by_runner_up(arm)) {
                throw std::runtime_error("Independent full cartesian census disagrees");
            }
            for (int count : outcome.first) {
                std::cout << count << ' ';
            }
            std::cout << outcome.second << '\n';
        }
        std::array<int, 3> invisible{};
        const int true_row = 3 * truth + generating;
        for (int b = 0; b < 3; ++b) {
            for (int phase = 0; phase < ring; ++phase) {
                const auto& text = encoded[b][phase];
                const bool missing = std::none_of(text.begin(), text.end(), [this](int label) {
                    return label == pair[0] || label == pair[1];
                });
                if (missing) {
                    ++invisible[b];
                    if (orbits[true_row][b][phase] != orbits[rival][b][phase]) {
                        throw std::runtime_error("Invisible swap changed score");
                    }
                }
            }
        }
        std::cout << invisible[0] << ' ' << invisible[1] << ' ' << invisible[2] << '\n';
        for (int i = 0; i < 2; ++i) {
            for (std::size_t row = 0; row < orbits.size(); ++row) {
                const auto parts = total(orbits[row], sampled[i]);
                std::cout << parts[0] << ' ' << parts[1] << '\n';
            }
        }
        for (std::size_t i = 2; i < sampled.size(); ++i) {
            for (int arm = 0; arm < 2; ++arm) {
                const auto runner = best_rival(sampled[i], arm);
                std::cout << runner.first << ' ' << runner.second << (arm == 0 ? ' ' : '\n');
            }
        }
    }

private:
    const std::vector<Scores>& scores;
    Scores cutoff;
    std::vector<Chart> charts;
    Chart inverse{};
    std::array<Ranks, 3> source;
    std::array<std::array<Ranks, ring>, 3> encoded;
    std::array<Triple, 66> sampled{};
    std::array<int, 2> pair{};
    std::vector<ScoreOrbit> orbits;
    int truth{}, generating{}, rival{};
    bool check_full{};

    std::array<Ranks, ring> encoding_orbit(const Ranks& plain) const {
        std::array<Ranks, ring> result;
        for (int base = 0; base < ring; ++base) {
            int shift = base;
            for (int letter : plain) {
                result[base].push_back(inverse[(letter + shift) % ring]);
                shift = mod(shift + drifts[generating]);
            }
        }
        return result;
    }

    Scores score(const Ranks& ciphertext, const Chart& chart, int drift) const {
        Scores total{};
        for (std::size_t t = 0; t + 3 < ciphertext.size(); ++t) {
            const int a = chart[ciphertext[t]];
            const int key = index3(mod(chart[ciphertext[t + 1]] - a - drift),
                                   mod(chart[ciphertext[t + 2]] - a - 2 * drift),
                                   mod(chart[ciphertext[t + 3]] - a - 3 * drift));
            total[0] += scores[key][0];
            total[1] += scores[key][1];
        }
        return total;
    }

    static Scores total(const ScoreOrbit& orbit, const Triple& bases) {
        Scores totals{};
        for (int b = 0; b < 3; ++b) {
            for (int arm = 0; arm < 2; ++arm) {
                totals[arm] += orbit[b][bases[b]][arm];
            }
        }
        return totals;
    }

    int grade(double margin, int arm) const {
        if (margin < -epsilon) {
            return 0;
        }
        if (margin <= epsilon) {
            return 1;
        }
        return margin + epsilon >= cutoff[arm] ? 3 : 2;
    }

    std::pair<Counts, int> sweep(int arm) const {
        const int true_row = 3 * truth + generating;
        std::vector<double> closest(configurations, std::numeric_limits<double>::infinity());
        int skipped = 0;
        for (std::size_t h = 0; h < orbits.size(); ++h) {
            if (static_cast<int>(h) == true_row) {
                continue;
            }
            Margins margin{};
            double guaranteed = 0.0;
            for (int b = 0; b < 3; ++b) {
                for (int phase = 0; phase < ring; ++phase) {
                    margin[b][phase] = orbits[true_row][b][phase][arm] - orbits[h][b][phase][arm];
                }
                guaranteed += *std::min_element(margin[b].begin(), margin[b].end());
            }
            if (guaranteed > cutoff[arm] + epsilon) {
                ++skipped;
                continue;
            }
            const double last_floor = *std::min_element(margin[2].begin(), margin[2].end());
            for (int base0 = 0; base0 < ring; ++base0) {
                for (int base1 = 0; base1 < ring; ++base1) {
                    const double partial = margin[0][base0] + margin[1][base1];
                    if (partial + last_floor > cutoff[arm] + epsilon) {
                        continue;
                    }
                    const int start = index3(base0, base1, 0);
                    for (int base2 = 0; base2 < ring; ++base2) {
                        double& best = closest[start + base2];
                        best = std::min(best, partial + margin[2][base2]);
                    }
                }
            }
        }
        Counts result{};
        for (double margin : closest) {
            ++result[grade(margin, arm)];
        }
        for (std::size_t k = 2; k < sampled.size(); ++k) {
            const auto& bases = sampled[k];
            const double filtered = closest[index3(bases[0], bases[1], bases[2])];
            if (grade(filtered, arm) != grade(best_rival(bases, arm).second, arm)) {
                throw std::runtime_error("Sampled cartesian result disagrees");
            }
        }
        return {result, skipped};
    }

    std::pair<int, double> best_rival(const Triple& bases, int arm) const {
        const int true_row = 3 * truth + generating;
        double best = -std::numeric_limits<double>::infinity();
        int chosen = -1;
        for (std::size_t h = 0; h < orbits.size(); ++h) {
            if (static_cast<int>(h) != true_row) {
                const double score = orbits[h][0][bases[0]][arm] + orbits[h][1][bases[1]][arm] + orbits[h][2][bases[2]][arm];
                if (score > best) {
                    best = score;
                    chosen = static_cast<int>(h);
                }
            }
        }
        const double truth_score = orbits[true_row][0][bases[0]][arm] + orbits[true_row][1][bases[1]][arm]
                                 + orbits[true_row][2][bases[2]][arm];
        return {chosen, truth_score - best};
    }

    Counts by_runner_up(int arm) const {
        Counts outcomes{};
        for (int a = 0; a < ring; ++a) {
            for (int b = 0; b < ring; ++b) {
                for (int c = 0; c < ring; ++c) {
                    ++outcomes[grade(best_rival({a, b, c}, arm).second, arm)];
                }
            }
        }
        return outcomes;
    }
};
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::cout << std::setprecision(17);
    const auto model = train();
    Scores thresholds{};
    int packets;
    if (!(std::cin >> thresholds[0] >> thresholds[1] >> packets) || packets < 1) {
        return 2;
    }
    for (int i = 0; i < packets; ++i) {
        const Case packet(model, thresholds);
        packet.report();
    }
}
