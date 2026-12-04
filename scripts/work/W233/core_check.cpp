// Independent full replay of the compact proof with intercepts eliminated by
// literal within-passage differences. No row dependence is shared across cuts.
#define W220_EMBEDDED
#include "../W220/full.cpp"

constexpr int FIELD = 83;
constexpr int RADIX = FIELD - 1;
constexpr int MENU = RADIX * RADIX * RADIX;

enum Count { INCONSISTENT, COINCIDENT, EXHAUSTED, UNRESOLVED, WITNESS };

// Express each intercept from a single retained row after the within-map
// differences have eliminated all intercept variables.
Projection restrict_intercepts(Projection projection, const Packet& packet,
                              const std::vector<int>& slopes) {
    Row relation{};
    for (int i = 0; i < 3; ++i) {
        require(!packet.maps[i].empty(), "intercept restriction needs a retained arrow");
        const auto [x, y] = packet.maps[i].front();
        const int weight = i == 0 ? -slopes[2] : i == 1 ? 1 : -1;
        add_scaled<FIELD>(relation, projection.coordinates[y], weight, projection.dimension + 1);
        add_scaled<FIELD>(relation, projection.coordinates[x], -weight * slopes[i], projection.dimension + 1);
    }
    int pivot = projection.dimension;
    while (pivot && !relation[pivot]) --pivot;
    if (!pivot) {
        if (relation[0]) return {false, 0, {}};
        return projection;
    }
    const int inverse = INVERSE<FIELD>[relation[pivot]];
    for (auto& row : projection.coordinates) {
        const int scale = mod<FIELD>(-row[pivot] * inverse);
        add_scaled<FIELD>(row, relation, scale, projection.dimension + 1);
        for (int j = pivot; j < projection.dimension; ++j) row[j] = row[j + 1];
        row[projection.dimension] = 0;
    }
    --projection.dimension;
    return projection;
}

bool composed_chart(const Packet& packet, const std::vector<int>& slopes,
                    const std::vector<int>& chart) {
    std::array<int, 3> intercepts{};
    for (int i = 0; i < 3; ++i) {
        const auto [x, y] = packet.maps[i].front();
        intercepts[i] = mod<FIELD>(chart[y] - slopes[i] * chart[x]);
    }
    return intercepts[1] == (slopes[2] * intercepts[0] + intercepts[2]) % FIELD;
}

int main(int argc, char** argv) {
    try {
        require(argc == 2 || (argc == 3 && std::string(argv[2]) == "full"), "expected CPU limit");
        const bool full = argc == 3;
        const double deadline = std::stod(argv[1]);
        int start, end;
        require(static_cast<bool>(std::cin >> start >> end) && 0 <= start && start <= end && end <= MENU,
                "invalid direct interval");
        Maps maps(4);
        for (auto& map : maps) {
            int n;
            require(static_cast<bool>(std::cin >> n) && 0 <= n && n <= FIELD, "invalid map width");
            for (int j = 0; j < n; ++j) {
                int x, y;
                require(static_cast<bool>(std::cin >> x >> y) && x >= 0 && x < FIELD && y >= 0 && y < FIELD,
                        "bad direct map row");
                map.emplace_back(x, y);
            }
        }
        const Packet packet(FIELD, maps, maps);
        long long counts[5]{};
        Saved witness;
        std::vector<int> caps;
        std::vector<int> slopes(4);
        int profile = start;
        for (; profile < end; ++profile) {
            if (static_cast<double>(std::clock()) / CLOCKS_PER_SEC >= deadline) break;
            slopes[0] = 1 + profile / (RADIX * RADIX);
            slopes[2] = 1 + profile / RADIX % RADIX;
            slopes[3] = 1 + profile % RADIX;
            slopes[1] = slopes[0] * slopes[2] % FIELD;
            auto eq = differenced<FIELD>(packet, slopes);
            if (!eq.consistent) {
                ++counts[INCONSISTENT];
                continue;
            }
            if (coincidence(eq).first >= 0) {
                ++counts[COINCIDENT];
                continue;
            }
            if (full) {
                eq = restrict_intercepts(std::move(eq), packet, slopes);
                if (!eq.consistent) {
                    ++counts[INCONSISTENT];
                    continue;
                }
                if (coincidence(eq).first >= 0) {
                    ++counts[COINCIDENT];
                    continue;
                }
            }
            auto explicit_shifts = forest<FIELD>(packet, slopes);
            if (full && explicit_shifts.consistent) {
                explicit_shifts = restrict_intercepts(std::move(explicit_shifts), packet, slopes);
            }
            require(explicit_shifts.consistent && explicit_shifts.dimension == eq.dimension &&
                    coincidence(explicit_shifts).first < 0, "direct core projections disagreed");
            const auto a = injective_chart<FIELD>(eq);
            const auto b = injective_chart<FIELD>(explicit_shifts);
            if (a.status == 'S' || b.status == 'S') {
                require(a.status != 'X' && b.status != 'X', "direct core injection disagreed");
                const auto& chart = a.status == 'S' ? a.chart : b.chart;
                require(replay<FIELD>(packet, slopes, chart) && (!full || composed_chart(packet, slopes, chart)),
                        "direct core chart failed literal replay");
                witness = {slopes, chart, a.status == 'S' ? 'P' : 'F'};
                ++counts[WITNESS];
                ++profile;
                break;
            }
            if (a.status == 'X' && b.status == 'X') {
                ++counts[EXHAUSTED];
            } else {
                ++counts[UNRESOLVED];
                caps.push_back(profile);
            }
        }
        std::cout << "C " << profile;
        for (long long value : counts) std::cout << ' ' << value;
        for (int cap : caps) std::cout << ' ' << cap;
        std::cout << '\n';
        print_witness(witness, packet, "core", "AGL");
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 2;
    }
}
