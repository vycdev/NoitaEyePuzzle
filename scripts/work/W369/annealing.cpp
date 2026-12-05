#include "class_counts.hpp"

#define main prior_euler_screen_main
#include "../../near_class_cycle_screen_20261026.cpp"
#undef main

namespace {

constexpr int uniform_count = 4096;
constexpr int annealed_count = 128;
constexpr int temperatures = 16;
constexpr int moves_per_temperature = 2;

double weight(const topic::Panel& path, int component) {
    double left = 0.5, right = 0.5;
    const double change = topic::rates[component];
    const double keep = 1 - change;
    int previous = topic::group(path[0]);
    for (std::size_t i = 1; i < path.size(); ++i) {
        const int group = topic::group(path[i]);
        const double next_left = class_counts::class_emission(0, group, previous)
            * (keep * left + change * right);
        right = class_counts::class_emission(1, group, previous) * (keep * right + change * left);
        left = next_left;
        previous = group;
    }
    return left + right;
}

struct Moments {
    double total = 0;
    double squares = 0;
    void add(double w) {
        total += w;
        squares += w * w;
    }
};

struct Trace {
    std::ostream& out;
    int arm, packet, panel, component, chain;
    bool enabled;

    void row(int stage, int step, double uniform, bool accept, double log_weight, const topic::Panel& path) const {
        if (!enabled) return;
        out << arm << '\t' << packet << '\t' << panel << '\t' << component << '\t' << chain << '\t' << stage
            << '\t' << step << '\t' << uniform << '\t' << accept << '\t' << log_weight << '\t';
        constexpr char hex[] = "0123456789abcdef";
        for (const int g : path) out << hex[g / 16] << hex[g % 16];
        out << '\n';
    }
};

double trajectory(Euler& sampler, int component, std::mt19937_64& rng, const Trace& trace) {
    auto state = sampler.draw(rng);
    double logp = std::log(weight(state, component));
    double log_mass = 0;
    trace.row(0, 0, 0, true, logp, state);
    for (int s = 1; s <= temperatures; ++s) {
        log_mass += logp / temperatures;
        for (int t = 0; t < moves_per_temperature; ++t) {
            auto proposed = sampler.draw(rng);
            const double next = std::log(weight(proposed, component));
            const double u = static_cast<double>(rng() >> 11) * 0x1.0p-53;
            const bool accept = std::log(u) < (static_cast<double>(s) / temperatures) * (next - logp);
            trace.row(s, t, u, accept, next, proposed);
            if (accept) {
                logp = next;
                if (trace.enabled) state = std::move(proposed);
            }
        }
    }
    trace.row(temperatures + 1, 0, 0, true, log_mass, state);
    return std::exp(log_mass);
}

struct Accumulator {
    topic::Rates total{};
    std::array<topic::Rates, 2> half{};
    double min_ess;
    explicit Accumulator(int n) : min_ess(n) {}

    void record(int k, const std::array<Moments, 2>& sampled, int n) {
        const double sum = sampled[0].total + sampled[1].total;
        const double square = sampled[0].squares + sampled[1].squares;
        total[k] += std::log(sum / n);
        min_ess = std::min(min_ess, sum * sum / square);
        for (int h = 0; h < 2; ++h) half[h][k] += std::log(sampled[h].total / (n / 2));
    }

    void write(std::ostream& out) const {
        const auto ratio = [](const topic::Rates& l) { return topic::log_mean(l[0], l[1]) - l[2]; };
        out << '\t' << ratio(total) << '\t' << ratio(half[0]) << '\t' << ratio(half[1]) << '\t' << min_ess;
    }
};

void panel(const topic::Panel& observed, int arm, int index, int position,
           Accumulator& uniform, Accumulator& annealed, std::ostream& traces) {
    Euler sampler(topic::Panel(observed.begin() + topic::prefix - 1, observed.end()), topic::palette);
    auto rng = topic::stream(369120592, arm, position, index);
    std::array<std::array<Moments, 2>, 3> baseline;
    for (int i = 0; i < uniform_count; ++i) {
        const auto proposed = sampler.draw(rng);
        for (int k = 0; k < 3; ++k) {
            baseline[k][i / (uniform_count / 2)].add(weight(proposed, k));
        }
    }
    for (int k = 0; k < 3; ++k) {
        uniform.record(k, baseline[k], uniform_count);
        auto stream = topic::stream(369120593, arm, position * 3 + k, index);
        std::array<Moments, 2> moments;
        for (int i = 0; i < annealed_count; ++i) {
            const Trace trace{traces, arm, index, position, k, i, index < 2 && position == 0 && (i == 0 || i == 64)};
            moments[i / (annealed_count / 2)].add(trajectory(sampler, k, stream, trace));
        }
        annealed.record(k, moments, annealed_count);
    }
}

}  // namespace

int main(int argc, char** argv) {
    try {
        if (argc != 3) throw std::runtime_error("Usage: annealing SCORES TRACES");
        std::ofstream out(argv[1]);
        std::ofstream audit(argv[2]);
        out << std::setprecision(17);
        audit << std::setprecision(17);
        out << "arm\tindex\tuniform_graph\tuniform_half0\tuniform_half1\tuniform_ess"
            << "\tannealed_graph\tannealed_half0\tannealed_half1\tannealed_ess\n";
        audit << "arm\tpacket\tpanel\trate\tchain\tstage\tstep\tu\taccept\tlog_value\ttrail\n";
        for (int arm = topic::mixture; arm <= topic::fixed; ++arm) {
            for (int index = 0; index < 48; ++index) {
                auto source = topic::stream(369120591, arm, 0, index);
                const auto drawn = topic::generate(static_cast<topic::Arm>(arm), topic::shared, source);
                Accumulator uniform(uniform_count), annealed(annealed_count);
                for (std::size_t j = 0; j < drawn.packet.size(); ++j) {
                    panel(drawn.packet[j], arm, index, j, uniform, annealed, audit);
                }
                out << arm << '\t' << index;
                uniform.write(out);
                annealed.write(out);
                out << '\n';
                out.flush();
            }
        }
        audit.close();
        out.close();
        if (!audit || !out) throw std::runtime_error("Annealing results did not close");
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
