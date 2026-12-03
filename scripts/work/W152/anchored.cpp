#include "packing.hpp"

int main(int argc, char** argv) {
    try {
        require(argc == 4, "usage: anchored primary|cover CPU_seconds cell_node_limit");
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        const std::string route = argv[1];
        require(route == "primary" || route == "cover", "bad route");
        const double deadline = std::stod(argv[2]);
        const long long cap = std::stoll(argv[3]);

        std::string name;
        int p, n;
        while (std::cin >> name >> p >> n) {
            require((p == 5 || p == MAX_FIELD) && n >= 0, "bad header");
            std::vector<int> alphabet(p);
            for (int& label : alphabet) std::cin >> label;
            Pair anchors{}, slopes{};
            std::cin >> anchors[0] >> anchors[1] >> slopes[0] >> slopes[1];
            require(anchors[1] < 0 || (anchors[0] >= 0 && anchors[0] != anchors[1]), "bad anchors");
            std::vector<int> active_anchors;
            for (int label : anchors) {
                if (label < 0) continue;
                require(std::binary_search(alphabet.begin(), alphabet.end(), label), "bad anchor label");
                active_anchors.push_back(label);
            }
            require(slopes[0] > 0 && slopes[0] < p && slopes[1] > 0 && slopes[1] < p,
                    "bad slopes");
            Arrows maps;
            for (auto& map : maps) {
                int count;
                std::cin >> count;
                require(std::cin.good() && count >= 0 && count <= p, "bad map size");
                for (int i = 0; i < count; ++i) {
                    Pair arrow{};
                    std::cin >> arrow[0] >> arrow[1];
                    map.push_back(arrow);
                }
            }
            std::vector<Pair> shifts;
            if (n == 0) {
                for (int b0 = 0; b0 < p; ++b0) {
                    for (int b1 = 0; b1 < p; ++b1) shifts.push_back({b0, b1});
                }
            } else {
                for (int i = 0; i < n; ++i) {
                    Pair pair{};
                    std::cin >> pair[0] >> pair[1];
                    require(pair[0] >= 0 && pair[0] < p && pair[1] >= 0 && pair[1] < p,
                            "bad intercept");
                    shifts.push_back(pair);
                }
            }
            require(!std::cin.fail(), "incomplete packet");
            const Packet packet(p, alphabet, maps, active_anchors);
            const auto rank = [&](int label) {
                if (label < 0) return -1;
                return static_cast<int>(
                    std::lower_bound(packet.labels.begin(), packet.labels.end(), label) - packet.labels.begin());
            };
            const int zero = rank(anchors[0]);
            const int one = rank(anchors[1]);
            const Gauge gauge{zero, one, -1, 0};
            const double begun = static_cast<double>(std::clock()) / CLOCKS_PER_SEC;
            const auto checked = route == "primary"
                ? fixed_primary(packet, slopes, gauge, shifts, deadline, cap)
                : fixed_cover(packet, slopes, gauge, shifts, deadline, cap);
            std::string trace;
            long long nodes = 0;
            for (size_t i = 0; i < checked.size(); ++i) {
                const auto& cell = checked[i];
                const auto& result = cell.result;
                nodes += cell.nodes;
                trace.push_back(result.status);
                if (result.status != 'S') continue;
                require((zero < 0 || result.chart[zero] == 0) &&
                        (one < 0 || result.chart[one] == 1) &&
                        packet.replay(slopes, shifts[i], result.chart), "anchored witness replay failed");
                std::cout << "W " << name << ' ' << i;
                for (size_t j = 0; j < packet.labels.size(); ++j) {
                    std::cout << ' ' << packet.labels[j] << ' ' << result.chart[j];
                }
                std::cout << '\n';
            }
            const double runtime = static_cast<double>(std::clock()) / CLOCKS_PER_SEC - begun;
            std::cout << "C " << name << ' ' << nodes << ' ' << runtime << ' ' << trace << '\n';
        }
        require(std::cin.eof(), "bad input");
    } catch (const std::exception& error) {
        std::cerr << "anchored affine packing failed: " << error.what() << '\n';
        return 2;
    }
}
