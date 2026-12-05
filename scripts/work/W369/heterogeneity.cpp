#include "class_counts.hpp"

#include <fstream>
#include <iomanip>
#include <iostream>

namespace {

constexpr int intervals = 32;
constexpr int endpoint_count = intervals + 1;
constexpr int transitions = 802;
constexpr int bundle_count = 1024;
constexpr int largest_dose = 16;
constexpr std::array<int, 5> fixed_numerators{2, 5, 11, 15, 20};

using Curve = std::array<double, endpoint_count>;
using Mass = std::array<std::array<double, 2>, 2>;

double inverse_logit(double t) { return 1.0 / (1.0 + std::exp(-t)); }

double avoid_rank(double rate, int forbidden_class) {
    double overall = 1;
    for (const int len : topic::body_lengths) {
        Mass current{{{0, 0}, {0.5, 0.5}}};
        for (int i = topic::head_length; i < len; ++i) {
            Mass next{};
            for (int prev_group = 0; prev_group < 2; ++prev_group) {
                for (int group = 0; group < 2; ++group) {
                    const int legal = 41 + group - (group == prev_group) - (group == forbidden_class);
                    for (int state = 0; state < 2; ++state) {
                        next[group][state] += ((1 - rate) * current[prev_group][state]
                                               + rate * current[prev_group][1 - state])
                            * (legal * class_counts::rank_emission(state, group, prev_group));
                    }
                }
            }
            current = next;
        }
        overall *= current[0][0] + current[0][1] + current[1][0] + current[1][1];
    }
    return overall;
}

struct Background {
    Curve rates{};
    std::array<double, intervals> log_padding{};
    std::array<double, intervals> coverage_lower{};
    double z_mixture;
    double z_iid;
    double z_independent;

    explicit Background(std::istream& coverage) {
        if (!(coverage >> z_mixture >> z_iid >> z_independent)) throw std::runtime_error("Coverage values malformed");
        const double left_logit = std::log(0.01 / 0.99);
        const double right_logit = std::log(0.10 / 0.90);
        const double width = (right_logit - left_logit) / intervals;
        Curve avoid_lower{}, avoid_upper{};
        for (int j = 0; j < endpoint_count; ++j) {
            rates[j] = inverse_logit(left_logit + j * width);
            if (j == 0) rates[j] = 0.01;
            if (j == intervals) rates[j] = 0.10;
            avoid_lower[j] = avoid_rank(rates[j], 0);
            avoid_upper[j] = avoid_rank(rates[j], 1);
        }
        for (int j = 0; j < intervals; ++j) {
            const double b = rates[j + 1];
            const double padding = transitions * b * (1 - b) * width * width / 8;
            const double missing = (29 * std::max(avoid_lower[j], avoid_lower[j + 1])
                                    + 30 * std::max(avoid_upper[j], avoid_upper[j + 1]))
                * std::exp(padding);
            if (missing >= 1) throw std::runtime_error("No nontrivial coverage lower bound");
            coverage_lower[j] = 1 - missing;
            log_padding[j] = padding - std::log1p(-missing) + 1e-8;
        }
    }

    double upper_log_likelihood(const Curve& summed, int packets) const {
        double upper = -std::numeric_limits<double>::infinity();
        for (int j = 0; j < intervals; ++j) {
            upper = std::max(upper, std::max(summed[j], summed[j + 1]) + packets * log_padding[j]);
        }
        return upper;
    }
};

struct Totals {
    Curve curve{};
    double shared_logp = 0;
    double independent_logp = 0;
    double iid_logp = 0;
    int slow = 0;
    int proposals = 0;

    void add(const topic::Draw& draw, const Background& model, bool shared_mixture_arm) {
        Curve one_packet{};
        double independent = 0;
        double iid = 0;
        for (const auto& panel : draw.packet) {
            Curve first{}, second{};
            const int first_group = topic::group(panel[topic::prefix]);
            first.fill(0.5 * class_counts::class_emission(0, first_group, 1));
            second.fill(0.5 * class_counts::class_emission(1, first_group, 1));
            iid += std::log(class_counts::class_emission(0, first_group, 1, true));
            int before = first_group;
            for (std::size_t i = topic::prefix + 1; i < panel.size(); ++i) {
                const int group = topic::group(panel[i]);
                const double factor0 = class_counts::class_emission(0, group, before);
                const double factor1 = class_counts::class_emission(1, group, before);
                for (int k = 0; k < endpoint_count; ++k) {
                    const double rate = model.rates[k];
                    const double stay = 1 - rate;
                    const double next_first = (stay * first[k] + rate * second[k]) * factor0;
                    second[k] = (stay * second[k] + rate * first[k]) * factor1;
                    first[k] = next_first;
                }
                iid += std::log(class_counts::class_emission(0, group, before, true));
                before = group;
            }
            Curve ended{};
            for (int k = 0; k < endpoint_count; ++k) {
                ended[k] = std::log(first[k] + second[k]);
                one_packet[k] += ended[k];
            }
            independent += topic::log_mean(ended.front(), ended.back());
        }
        for (int k = 0; k < endpoint_count; ++k) curve[k] += one_packet[k];
        shared_logp += topic::log_mean(one_packet.front(), one_packet.back()) - std::log(model.z_mixture);
        iid_logp += iid - std::log(model.z_iid);
        independent_logp += independent - std::log(model.z_independent);
        slow += shared_mixture_arm && draw.assignment.front() == 0;
        proposals += draw.attempts;
    }
};

topic::Draw generate(int arm, std::mt19937_64& rng) {
    if (arm == 0) return topic::generate(topic::mixture, topic::shared, rng);
    if (arm <= 5) return topic::generate(topic::fixed, topic::shared, rng, fixed_numerators[arm - 1]);
    if (arm == 6) return topic::generate(topic::iid, topic::shared, rng);
    return topic::generate(topic::mixture, topic::per_panel, rng);
}

}  // namespace

int main(int argc, char** argv) {
    try {
        if (argc != 5) throw std::runtime_error("Usage: heterogeneity NORMALIZERS SCORES SELECTED BOUNDS");
        std::ifstream coverage(argv[1]);
        std::ofstream out(argv[2]);
        std::ofstream selected(argv[3], std::ios::binary);
        std::ofstream bounds(argv[4]);
        const Background background(coverage);
        out << std::setprecision(17);
        bounds << std::setprecision(17);
        bounds << "left\tright\tlog_padding\tcoverage_lower\n";
        for (int i = 0; i < intervals; ++i) {
            bounds << background.rates[i] << '\t' << background.rates[i + 1] << '\t'
                   << background.log_padding[i] << '\t' << background.coverage_lower[i] << '\n';
        }
        out << "arm\tbundle\tdose\tslow\tproposals\tlog_e\tcontinuous_penalty\tbackground\n";
        for (int arm = 0; arm < 8; ++arm) {
            for (int bundle = 0; bundle < bundle_count; ++bundle) {
                Totals totals;
                for (int j = 0; j < largest_dose; ++j) {
                    auto source = topic::stream(369120551, arm, 0, bundle * largest_dose + j);
                    const auto drawn = generate(arm, source);
                    if (bundle < 2) topic::write_packet(selected, drawn.packet);
                    totals.add(drawn, background, arm == 0);
                    const int dose = j + 1;
                    if ((dose & (dose - 1)) != 0) continue;
                    const double continuous = background.upper_log_likelihood(totals.curve, dose);
                    const double upper = std::max({continuous, totals.iid_logp, totals.independent_logp});
                    const double score = totals.shared_logp - upper;
                    const double end_max = *std::max_element(totals.curve.begin(), totals.curve.end());
                    const int winner = upper == continuous ? 0 : (upper == totals.iid_logp ? 1 : 2);
                    if (dose == 1 && score > 1e-10) throw std::runtime_error("Single-packet convex-mixture bound failed");
                    out << arm << '\t' << bundle << '\t' << dose << '\t' << totals.slow
                        << '\t' << totals.proposals << '\t' << score << '\t' << continuous - end_max << '\t'
                        << winner << '\n';
                }
            }
        }
        out.close();
        selected.close();
        bounds.close();
        if (!out || !selected || !bounds) throw std::runtime_error("Bundle outputs did not close");
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
