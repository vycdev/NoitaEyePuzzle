// Use W131's independent projections on every admitted joint slope tuple.
#define main w131_original_main
#include "../W131/solve.cpp"
#undef main

template<int P> void joint(const Packet& packet, const std::string& id,
                           const std::vector<std::vector<int>>& explicit_slopes,
                           bool triangle, double deadline) {
    std::array<long long, 6> counts{};
    const size_t groups = packet.maps.size();
    size_t menu = 1;
    for (size_t i = 0; i < groups; ++i) menu *= P - 1;
    if (!explicit_slopes.empty()) menu = explicit_slopes.size();
    std::vector<int> slopes(groups);
    char status = 'X';
    Saved witness;
    for (size_t i = 0; i < menu; ++i) {
        if (static_cast<double>(std::clock()) / CLOCKS_PER_SEC >= deadline) {
            status = 'U';
            break;
        }
        if (explicit_slopes.empty()) {
            size_t code = i;
            for (size_t j = groups; j > 0; --j) {
                slopes[j - 1] = 1 + code % (P - 1);
                code /= P - 1;
            }
        } else {
            slopes = explicit_slopes[i];
        }
        if (triangle && slopes[0] * slopes[2] % P != slopes[1]) {
            ++counts[0];
            continue;
        }
        const auto first = differenced<P>(packet, slopes);
        const auto second = forest<P>(packet, slopes);
        require(first.consistent == second.consistent, "joint projection disagreed");
        if (!first.consistent) {
            ++counts[1];
            continue;
        }
        require(first.dimension == second.dimension, "joint dimension disagreed");
        const auto [x, y] = coincidence(first);
        const auto [u, v] = coincidence(second);
        require((x < 0) == (u < 0), "joint collision disagreed");
        if (x >= 0) {
            require(first.coordinates[u] == first.coordinates[v] &&
                    second.coordinates[x] == second.coordinates[y],
                    "joint forced pairs disagreed");
            ++counts[2];
            continue;
        }
        auto a = injective_chart<P>(first);
        auto b = injective_chart<P>(second);
        require(!(a.status == 'S' && b.status == 'X') &&
                !(b.status == 'S' && a.status == 'X'), "joint packing disagreed");
        if (a.status == 'S' || b.status == 'S') {
            require(a.status != 'S' || replay<P>(packet, slopes, a.chart), "joint witness A");
            require(b.status != 'S' || replay<P>(packet, slopes, b.chart), "joint witness B");
            witness = {slopes, a.status == 'S' ? std::move(a.chart) : std::move(b.chart),
                       a.status == 'S' ? 'P' : 'F'};
            status = 'S';
            ++counts[3];
            break;
        }
        if (a.status == 'X' && b.status == 'X') {
            ++counts[4];
        } else {
            ++counts[5];
            status = 'U';
        }
    }
    std::cout << "C " << id << ' ' << status << ' ' << menu;
    for (const auto count : counts) std::cout << ' ' << count;
    std::cout << '\n';
    print_witness(witness, packet, id, "AGL");
}

#ifndef W220_EMBEDDED
int main(int argc, char** argv) {
    try {
        require(argc == 2, "expected CPU limit");
        const double deadline = std::stod(argv[1]);
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::string id;
        int p, groups, tuples, triangle;
        while (std::cin >> id >> p >> groups >> tuples >> triangle) {
            require(groups == 4 && (p == 5 || p == 83), "bad joint packet");
            Maps maps(groups);
            for (auto& map : maps) {
                int count;
                std::cin >> count;
                require(count >= 0 && count <= p * 2, "bad arrow count");
                for (int j = 0; j < count; ++j) {
                    int x, y;
                    std::cin >> x >> y;
                    require(!std::cin.fail() && x >= 0 && x < p && y >= 0 && y < p,
                            "bad arrow");
                    map.emplace_back(x, y);
                }
            }
            std::vector<std::vector<int>> slopes(tuples, std::vector<int>(groups));
            for (auto& tuple : slopes) {
                for (int& a : tuple) {
                    std::cin >> a;
                    require(a > 0 && a < p, "bad slope");
                }
            }
            for (auto& map : maps) std::sort(map.begin(), map.end());
            const Packet packet(p, maps, maps);
            if (p == 5) joint<5>(packet, id, slopes, triangle, deadline);
            else joint<83>(packet, id, slopes, triangle, deadline);
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 2;
    }
}
#endif
