#include "class_counts.hpp"

#define main prior_euler_screen_main
#include "../../near_class_cycle_screen_20261026.cpp"
#undef main

namespace {

constexpr int sweeps = 16;
constexpr int branches = 199;
constexpr double fixed_rate = 0.055;
using Paths = std::array<topic::Panel, 9>;

struct MoveCounts {
    int local_trials = 0;
    int local_accepted = 0;
    int global_trials = 0;
    int global_accepted = 0;
    int empty_local = 0;
};

double class_prob(const topic::Panel& path, double q) {
    double first = 0.5, second = 0.5;
    int previous = topic::group(path[0]);
    for (std::size_t i = 1; i < path.size(); ++i) {
        const int group = topic::group(path[i]);
        const double next_first = ((1 - q) * first + q * second)
            * class_counts::class_emission(0, group, previous);
        second = ((1 - q) * second + q * first) * class_counts::class_emission(1, group, previous);
        first = next_first;
        previous = group;
    }
    return first + second;
}

double full_score(const Paths& paths) {
    topic::Rates panel_sum{};
    for (const auto& path : paths) {
        for (std::size_t k = 0; k < topic::rates.size(); ++k) {
            panel_sum[k] += std::log(class_prob(path, topic::rates[k]));
        }
    }
    return topic::log_mean(panel_sum[0], panel_sum[1]) - panel_sum[2];
}

class Kernel {
public:
    explicit Kernel(const topic::Panel& path) : graph_(path, topic::palette) {
        std::array<int, topic::palette> visits{};
        for (const int v : path) ++visits[v];
        for (int v = 0; v < topic::palette; ++v) {
            if (visits[v] >= 3) eligible_.push_back(v);
        }
    }

    void step(topic::Panel& state, double& probability, std::mt19937_64& rng, MoveCounts& counts) {
        const bool global = topic::choose(rng, 8) == 0;
        topic::Panel proposal;
        if (global) {
            ++counts.global_trials;
            proposal = graph_.draw(rng);
        } else {
            ++counts.local_trials;
            if (eligible_.empty()) {
                ++counts.empty_local;
                return;
            }
            proposal = swap_returns(state, rng);
        }

        const double next = class_prob(proposal, fixed_rate);
        const double uniform = static_cast<double>(rng() >> 11) * 0x1.0p-53;
        if (uniform * probability < next) {
            state = std::move(proposal);
            probability = next;
            if (global) ++counts.global_accepted;
            else ++counts.local_accepted;
        }
    }

private:
    Euler graph_;
    std::vector<int> eligible_;

    topic::Panel swap_returns(const topic::Panel& current, std::mt19937_64& rng) const {
        const int vertex = eligible_[topic::choose(rng, eligible_.size())];
        std::array<int, 113> visits{};
        int n = 0;
        for (std::size_t i = 0; i < current.size(); ++i) {
            if (current[i] == vertex) visits[n++] = i;
        }
        int first = topic::choose(rng, n - 1);
        int second = topic::choose(rng, n - 2);
        if (second >= first) ++second;
        if (first > second) std::swap(first, second);

        const auto begin = current.begin();
        topic::Panel alternate;
        alternate.reserve(current.size());
        const auto append = [&](int start, int end) {
            alternate.insert(alternate.end(), begin + start, begin + end);
        };
        append(0, visits[first] + 1);
        append(visits[second] + 1, visits[second + 1] + 1);
        append(visits[first + 1] + 1, visits[second] + 1);
        append(visits[first] + 1, visits[first + 1] + 1);
        append(visits[second + 1] + 1, current.size());
        return alternate;
    }
};

Paths anchor_paths(const topic::Packet& packet) {
    Paths paths;
    for (std::size_t j = 0; j < paths.size(); ++j) {
        paths[j] = topic::Panel(packet[j].begin() + topic::prefix - 1, packet[j].end());
    }
    return paths;
}

void store_paths(std::ostream& out, topic::Packet framed, const Paths& suffix_paths) {
    for (std::size_t j = 0; j < framed.size(); ++j) {
        std::copy(suffix_paths[j].begin(), suffix_paths[j].end(), framed[j].begin() + topic::prefix - 1);
    }
    topic::write_packet(out, framed);
}

int distance(const Paths& left, const Paths& right) {
    int total = 0;
    for (std::size_t j = 0; j < left.size(); ++j) {
        total += std::inner_product(left[j].begin(), left[j].end(), right[j].begin(), 0,
                                    std::plus<int>{}, std::not_equal_to<int>{});
    }
    return total;
}

Paths walk(Paths paths, std::vector<Kernel>& kernels, std::mt19937_64& rng, MoveCounts& totals) {
    for (std::size_t j = 0; j < paths.size(); ++j) {
        auto probability = class_prob(paths[j], fixed_rate);
        for (int m = 0; m < sweeps; ++m) kernels[j].step(paths[j], probability, rng, totals);
    }
    return paths;
}

void run(int arm, int phase, int n, std::ostream& out, std::ostream& saved) {
    for (int index = 0; index < n; ++index) {
        auto source = topic::stream(369120571, arm, phase, index);
        auto tie = topic::stream(369120573, arm, phase, index);
        auto outer = topic::stream(369120574, arm, phase, index);
        const auto draw = topic::generate(static_cast<topic::Arm>(arm), topic::shared, source);
        const auto parent = anchor_paths(draw.packet);
        const double score = full_score(parent);
        int greater = 0, equal = 0, ordinal = -1, root_moved = 0, branch_moved = 0;
        MoveCounts moved;
        if (phase == 1) {
            std::vector<Kernel> kernels;
            for (const auto& path : parent) kernels.emplace_back(path);
            auto stem_rng = topic::stream(369120572, arm, 0, index);
            const auto root = walk(parent, kernels, stem_rng, moved);
            root_moved = distance(root, parent);
            const auto rounded = std::llround(score * 1e9);
            if (index < 4) {
                topic::write_packet(saved, draw.packet);
                store_paths(saved, draw.packet, root);
            }
            for (int b = 0; b < branches; ++b) {
                auto branch_rng = topic::stream(369120572, arm, b + 1, index);
                const auto sample = walk(root, kernels, branch_rng, moved);
                if (index < 4) store_paths(saved, draw.packet, sample);
                branch_moved += distance(sample, parent);
                const auto candidate = std::llround(full_score(sample) * 1e9);
                greater += candidate > rounded;
                equal += candidate == rounded;
            }
            ordinal = 1 + greater + topic::choose(tie, 1 + equal);
        }
        out << arm << '\t' << phase << '\t' << index << '\t' << draw.assignment.front() << '\t'
            << draw.attempts << '\t' << score << '\t' << greater << '\t' << equal << '\t' << ordinal << '\t'
            << root_moved << '\t' << branch_moved << '\t' << moved.local_trials << '\t' << moved.local_accepted
            << '\t' << moved.global_trials << '\t' << moved.global_accepted << '\t' << moved.empty_local << '\t'
            << outer() << '\n';
    }
}

}  // namespace

int main(int argc, char** argv) {
    try {
        if (argc != 3) throw std::runtime_error("Usage: conditional_mcmc TABLE SAVED");
        std::ofstream out(argv[1]);
        std::ofstream saved(argv[2], std::ios::binary);
        out << std::setprecision(17);
        out << "arm\tphase\tindex\tcomponent\tattempts\tfull\tgreater\tequal\tordinal\troot_moved\tbranch_moved\t"
            << "local_trials\tlocal_accepted\tglobal_trials\tglobal_accepted\tempty_local\ttie_full\n";
        run(topic::fixed, 0, 1024, out, saved);
        run(topic::mixture, 1, 256, out, saved);
        run(topic::fixed, 1, 256, out, saved);
        out.close();
        saved.close();
        if (!out || !saved) throw std::runtime_error("Markov outputs did not close");
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
