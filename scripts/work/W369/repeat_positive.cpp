#include "model.hpp"

#define main prior_euler_screen_main
#include "../../near_class_cycle_screen_20261026.cpp"
#undef main

namespace {

constexpr int panel_index = 4;
constexpr std::array<int, 2> copies{0, 24};
constexpr std::array<int, 2> scatter{40, 64};

struct Pair {
    std::array<topic::Packet, 2> packets;
    std::array<int, 8> motif;
    int attempts;
};

bool admissible(const topic::Packet& packet) {
    std::array<bool, topic::palette> coverage{};
    for (const auto& panel : packet) {
        for (std::size_t i = 1; i < panel.size(); ++i) {
            if (panel[i] == panel[i - 1]) return false;
            coverage[panel[i]] = true;
        }
    }
    return std::all_of(coverage.begin(), coverage.end(), [](bool found) { return found; });
}

Pair plant(int index) {
    auto parents = topic::stream(369120561, 0, 0, index);
    auto motifs = topic::stream(369120562, 0, 0, index);
    auto fills = topic::stream(369120563, 0, 0, index);
    for (int attempt = 1; attempt <= topic::coverage_cap; ++attempt) {
        auto source = topic::generate(topic::fixed, topic::shared, parents);
        Pair paired{{source.packet, source.packet}, {}, attempt};
        std::vector<int> ranks;
        for (int j = 0; j < topic::palette; ++j) {
            if (j != topic::anchor) ranks.push_back(j);
        }
        for (int i = 0; i < 24; ++i) {
            const int from = i + topic::choose(motifs, ranks.size() - i);
            std::swap(ranks[i], ranks[from]);
        }
        std::copy_n(ranks.begin(), paired.motif.size(), paired.motif.begin());
        std::array<bool, topic::palette> forbidden{};
        for (const int v : paired.motif) forbidden[v] = true;
        auto& branch = paired.packets[0][panel_index];
        auto& forced = paired.packets[1][panel_index];
        for (const int start : copies) {
            std::copy(paired.motif.begin(), paired.motif.end(), branch.begin() + topic::prefix + start);
            std::copy(paired.motif.begin(), paired.motif.end(), forced.begin() + topic::prefix + start);
        }
        for (std::size_t k = 0; k < scatter.size(); ++k) {
            for (std::size_t j = 0; j < paired.motif.size(); ++j) {
                branch[topic::prefix + scatter[k] + 2 * j] = paired.motif[j];
                branch[topic::prefix + scatter[k] + 2 * j + 1] = ranks[8 + 8 * k + j];
            }
        }
        for (int i = 0; i < static_cast<int>(forced.size()) - topic::prefix; ++i) {
            if (i < 8 || (24 <= i && i < 32)) continue;
            const int pos = topic::prefix + i;
            int rank;
            do rank = topic::choose(fills, topic::palette);
            while (rank == forced[pos - 1] || forbidden[rank]);
            forced[pos] = rank;
        }
        if (admissible(paired.packets[0]) && admissible(paired.packets[1])) return paired;
    }
    throw std::runtime_error("Paired motif proposal cap");
}

int longest(const topic::Packet& packet) {
    int width = 0;
    for (const auto& panel : packet) {
        for (int j = topic::prefix; j < static_cast<int>(panel.size()); ++j) {
            for (int i = topic::prefix; i < j; ++i) {
                const int limit = std::min(j - i, static_cast<int>(panel.size()) - j);
                if (limit <= width || panel[i] != panel[j]) continue;
                int matched = 1;
                while (matched < limit && panel[i + matched] == panel[j + matched]) ++matched;
                width = std::max(width, matched);
            }
        }
    }
    return width;
}

void trial(const topic::Packet& parent, int kind, int index, int attempts,
           std::ostream& out, std::ostream& parents, std::ostream& selected) {
    auto rng = topic::stream(369120564 + kind, 0, 0, index);
    topic::write_packet(parents, parent);
    std::vector<Euler> graphs;
    for (const auto& panel : parent) {
        graphs.emplace_back(topic::Panel(panel.begin() + topic::prefix - 1, panel.end()), topic::palette);
    }
    const auto sample = [&]() {
        auto shuffled = parent;
        for (std::size_t j = 0; j < shuffled.size(); ++j) {
            const auto sur = graphs[j].draw(rng);
            std::copy(sur.begin(), sur.end(), shuffled[j].begin() + topic::prefix - 1);
        }
        if (index < 4) topic::write_packet(selected, shuffled);
        return longest(shuffled);
    };
    const int observed = longest(parent);
    const int pseudo = sample();
    int ge = 0, ge_pseudo = 0, at_least_eight = 0;
    for (int b = 0; b < 199; ++b) {
        const int surrogate = sample();
        ge += surrogate >= observed;
        ge_pseudo += surrogate >= pseudo;
        at_least_eight += surrogate >= 8;
    }
    if (kind == 1 && at_least_eight != 199) throw std::runtime_error("Forced repeats left the fiber");
    out << index << '\t' << kind << '\t' << attempts << '\t' << observed << '\t' << pseudo << '\t'
        << ge << '\t' << ge_pseudo << '\t' << at_least_eight << '\n';
}

}  // namespace

int main(int argc, char** argv) {
    try {
        if (argc != 4) throw std::runtime_error("Usage: repeat_positive TABLE PARENTS SELECTED");
        std::ofstream out(argv[1]);
        std::ofstream parents(argv[2], std::ios::binary);
        std::ofstream selected(argv[3], std::ios::binary);
        out << "index\tkind\tattempts\tparent_width\tpseudo_width\tparent_ge\tpseudo_ge\treferences_width8\n";
        for (int i = 0; i < 64; ++i) {
            const auto source = plant(i);
            for (int kind = 0; kind < 2; ++kind) {
                trial(source.packets[kind], kind, i, source.attempts, out, parents, selected);
            }
        }
        out.close();
        parents.close();
        selected.close();
        if (!out || !parents || !selected) throw std::runtime_error("Repeat-positive close failed");
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
