#include "likelihood.hpp"

#include <iomanip>
#include <iostream>
#include <map>

namespace {

using namespace pupils;
constexpr auto source_seed = 405120501;
constexpr auto chart_seed = 405120502;
constexpr std::array names{"first", "middle", "last"};

struct Menu {
    std::array<Chart, 3> chart;
    std::array<Probabilities, 3> normalizer;
};

struct SavedCoverage {
    std::map<std::array<int, 4>, Probabilities> table;

    Menu create(const Labels& mapping, const Packet& head, const Support& protected_support) {
        Menu menu{charts(mapping), {}};
        for (int i = 0; i < 3; ++i) {
            const auto& chart = menu.chart[i];
            const CoverageSetup setup(chart, head, protected_support);
            int anchors = 0;
            for (int bit : setup.anchors) anchors = (anchors << 1) | bit;
            const std::array key{chart.sizes[0], setup.present[0], setup.present[1], anchors};
            auto [entry, added] = table.try_emplace(key);
            if (added) entry->second = coverage(chart, setup);
            menu.normalizer[i] = entry->second;
        }
        return menu;
    }
};

void write_header(std::ostream& out) {
    out << std::setprecision(17)
        << "arm\tphase\tindex\tgenerated\tassignment\tattempts\tmenu\tchart\t"
        << "raw_slow\traw_fast\traw_fixed\traw_independent\t"
        << "coverage_slow\tcoverage_fast\tcoverage_fixed\tcoverage_independent\t"
        << "adv_fixed\tadv_independent\tstatistic\n";
}

void score(std::ostream& out, const Menu& menu, const Packet& packet,
           const std::string& cohort, const std::string& which) {
    for (int i = 0; i < 3; ++i) {
        const auto raw = log_probabilities(packet, menu.chart[i]);
        const auto s = contrast(raw, menu.normalizer[i]);
        out << cohort << '\t' << which << '\t' << names[i];
        for (double v : raw) out << '\t' << v;
        for (double v : menu.normalizer[i]) out << '\t' << v;
        out << '\t' << s.over_fixed << '\t' << s.over_independent << '\t' << s.minimum() << '\n';
    }
}

void primary(const std::string& work, const Packet& head, const Support& support,
             SavedCoverage& cache, const Menu& named) {
    std::ofstream packets(work + "/primary_packets.bin", std::ios::binary);
    std::ofstream permutations(work + "/primary_permutations.bin", std::ios::binary);
    std::ofstream out(work + "/primary.tsv");
    write_header(out);
    for (int phase = 0; phase <= 1; ++phase) {
        for (Law arm : {fixed, independent, shared}) {
            if (phase == 0 && arm == shared) continue;
            const int count = phase == 0 ? 512 : 128;
            for (int i = 0; i < count; ++i) {
                auto rng = topic::stream(source_seed, arm, phase, i);
                const int index = arm == shared ? i % 3 : topic::choose(rng, 3);
                const auto draw = generate(head, support, named.chart[index], arm, rng);
                topic::write_packet(packets, draw.packet);
                std::string assignments;
                for (int a : draw.assignments) assignments.push_back('0' + a);
                const std::string cohort = std::to_string(arm) + '\t' + std::to_string(phase)
                    + '\t' + std::to_string(i) + '\t' + std::to_string(index) + '\t' + assignments
                    + '\t' + std::to_string(draw.attempts);
                score(out, named, draw.packet, cohort, "named");
                if (arm == shared) {
                    auto control_rng = topic::stream(chart_seed, arm, phase, i);
                    const auto permutation = permute(control_rng);
                    for (int glyph : permutation) permutations.put(static_cast<char>(glyph));
                    const Menu control = cache.create(permutation, head, support);
                    score(out, control, draw.packet, cohort, "scrambled");
                }
            }
        }
    }
    packets.close();
    permutations.close();
    out.close();
    if (!packets || !permutations || !out) throw std::runtime_error("Failed to save primary run");
}

void eye(const std::string& work, const Packet& head, const Menu& named) {
    const auto packet = load_one(work + "/eye.bin", false);
    if (!body_support(packet).all()) throw std::runtime_error("Eye support mismatch");
    for (std::size_t j = 0; j < head.size(); ++j) {
        if (!std::equal(head[j].begin(), head[j].end(), packet[j].begin())) {
            throw std::runtime_error("Eye prefix mismatch");
        }
    }
    std::ofstream out(work + "/eye.tsv");
    write_header(out);
    score(out, named, packet, "eye\t-\t0\t-\t-\t-", "named");
    out.close();
    if (!out) throw std::runtime_error("Failed to save Eye run");
}

}  // namespace

int main(int argc, char** argv) {
    try {
        if (argc != 3) throw std::runtime_error("Usage: screen primary|eye DIR");
        const std::string mode = argv[1], work = argv[2];
        if (mode != "primary" && mode != "eye") throw std::runtime_error("Unknown stage");
        const auto head = pupils::load_one(work + "/head.bin", true);
        const auto support = pupils::body_support(head);
        SavedCoverage cache;
        const auto named = cache.create(pupils::identity(), head, support);
        if (mode == "primary") primary(work, head, support, cache, named);
        if (mode == "eye") eye(work, head, named);
        std::cout << "Coverage profiles computed: " << cache.table.size() << '\n';
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
