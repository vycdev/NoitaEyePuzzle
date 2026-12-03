#include "packing.hpp"

namespace {

void print_witness(const std::string& id, size_t index, const Packet& packet, const Result& result) {
    std::cout << "W " << id << ' ' << index << ' ' << result.shifts[0] << ' '
              << result.shifts[1];
    for (size_t i = 0; i < packet.labels.size(); ++i) {
        std::cout << ' ' << packet.labels[i] << ' ' << result.chart[i];
    }
    std::cout << '\n';
}

void run(const std::string& id, const Packet& packet, const std::vector<Pair>& menu,
         const std::string& mode, bool independent, double deadline, long long cap) {
    std::string trace;
    trace.reserve(menu.size());
    bool witnessed_any = false;
    bool witnessed_square = false;
    long long nodes = 0, intercepts = 0, packable = 0;
    const double begun = static_cast<double>(std::clock()) / CLOCKS_PER_SEC;
    for (size_t i = 0; i < menu.size(); ++i) {
        const Pair slopes = menu[i];
        const bool square = packet.square[slopes[0]] && packet.square[slopes[1]];
        if (mode == "exist" && (witnessed_square || (witnessed_any && !square))) {
            trace.push_back('K');
            continue;
        }
        Budget budget{deadline, cap};
        if (!budget.time_left()) {
            trace.push_back('N');
            continue;
        }
        const Result result = independent
            ? solve_cover(packet, slopes, budget) : solve_primary(packet, slopes, budget);
        nodes += budget.nodes;
        intercepts += result.intercepts;
        packable += result.packable_intercepts;
        trace.push_back(result.status);
        if (result.status != 'S') continue;
        require(packet.replay(slopes, result.shifts, result.chart), "native witness replay failed");
        print_witness(id, i, packet, result);
        witnessed_any = true;
        witnessed_square |= square;
    }
    const double runtime = static_cast<double>(std::clock()) / CLOCKS_PER_SEC - begun;
    std::cout << "C " << id << ' ' << nodes << ' ' << intercepts << ' ' << packable
              << ' ' << runtime << ' ' << trace << '\n';
    std::cout.flush();
}

}  // namespace

int main(int argc, char** argv) {
    try {
        require(argc == 4, "usage: packing primary|cover CPU_seconds cell_node_limit");
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        const std::string route = argv[1];
        require(route == "primary" || route == "cover", "bad route");
        const double deadline = std::stod(argv[2]);
        const long long cap = std::stoll(argv[3]);

        std::string id;
        std::string mode;
        int p, n;
        while (std::cin >> id >> p >> mode >> n) {
            require((p == 5 || p == MAX_FIELD) && n >= 0, "bad problem size");
            require(mode == "exist" || mode == "all", "bad mode");
            std::vector<int> alphabet(p);
            for (int& label : alphabet) std::cin >> label;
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
            std::vector<Pair> menu;
            if (n == 0) {
                for (int a = 1; a < p; ++a) {
                    for (int b = 1; b < p; ++b) menu.push_back({a, b});
                }
            } else {
                for (int i = 0; i < n; ++i) {
                    Pair slopes{};
                    std::cin >> slopes[0] >> slopes[1];
                    require(slopes[0] > 0 && slopes[0] < p && slopes[1] > 0 && slopes[1] < p,
                            "bad multiplier");
                    menu.push_back(slopes);
                }
            }
            require(!std::cin.fail(), "incomplete packet");
            const Packet packet(p, alphabet, maps);
            run(id, packet, menu, mode, route == "cover", deadline, cap);
        }
        require(std::cin.eof(), "bad packet header");
    } catch (const std::exception& error) {
        std::cerr << "affine packing failed: " << error.what() << '\n';
        return 2;
    }
}
