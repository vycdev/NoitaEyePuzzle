// Probe small raw-row cores covering every single extra deletion.
#define W233_SHARED_LIBRARY
#include "shared.cpp"

constexpr int P = 83;
constexpr int MENU = 82 * 82 * 82;

std::vector<int> profile_at(int ordinal) {
    int a = 1 + ordinal / (82 * 82);
    int c = 1 + ordinal / 82 % 82;
    int d = 1 + ordinal % 82;
    return {a, a * c % P, c, d};
}

int main(int argc, char** argv) {
    try {
        require(argc == 2, "expected CPU cap");
        const double deadline = std::stod(argv[1]);
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        int n, count, removed, composed;
        require(static_cast<bool>(std::cin >> n >> count >> removed >> composed) && n > 0 && n < EDGE_CAP
                && count >= 0 && count <= MENU && (count == 1 || removed == -2)
                && (composed == 0 || (composed == 1 && removed == -2)), "invalid core request");
        std::vector<OriginalArrow> edges(n);
        for (auto& edge : edges) {
            std::cin >> edge.from >> edge.to >> edge.map >> edge.identifier;
            require(edge.from >= 0 && edge.from < P && edge.to >= 0 && edge.to < P &&
                    edge.map >= 0 && edge.map < 4, "bad original arrow");
        }
        std::vector<int> indices(count ? count : MENU);
        if (count) {
            for (int& ordinal : indices) {
                std::cin >> ordinal;
                require(ordinal >= 0 && ordinal < MENU, "bad ordinal");
            }
        } else {
            std::iota(indices.begin(), indices.end(), 0);
        }
        require(!std::cin.fail(), "incomplete core request");
        const ArrowForest graph(P, std::move(edges));
        if (removed >= -1) {
            // Cross-check a failed rank-only test on the branch that failed,
            // using both projections on exactly that remaining packet.
            const auto where = std::find_if(graph.edges.begin(), graph.edges.end(), [&](const auto& e) {
                return e.identifier == removed;
            });
            require(removed == -1 || where != graph.edges.end(), "cut absent from inspected core");
            int omitted = removed == -1 ? -1 : static_cast<int>(where - graph.edges.begin());
            const Maps maps = Choice::maps_for(graph, omitted);
            const Packet packet(P, maps, maps);
            const auto slopes = profile_at(indices.front());
            const auto left = forest<P>(packet, slopes);
            const auto right = differenced<P>(packet, slopes);
            require(left.consistent && right.consistent && left.dimension == right.dimension &&
                    coincidence(left).first < 0 && coincidence(right).first < 0,
                    "independent check found a forced collision in failed core");
            std::cout << "I " << left.dimension + 2 << '\n';
            return 0;
        }
        long long sums = 0, zero = 0, directions = 0;
        int processed = 0;
        for (const int ordinal : indices) {
            if (static_cast<double>(std::clock()) / CLOCKS_PER_SEC >= deadline) {
                std::cout << "U " << processed << '\n';
                return 0;
            }
            const auto slopes = profile_at(ordinal);
            Shared<P> shared(graph, slopes, composed != 0);
            Support pending;
            for (int i = 0; i < n; ++i) pending.set(i);
            if (!shared.disprove(pending)) {
                std::cout << "X " << ordinal << " -1 " << processed << '\n';
                return 0;
            }
            if (pending.any()) {
                int least = -1;
                for (int j = 0; j < n; ++j) {
                    const int id = graph.edges[j].identifier;
                    if (pending[j] && (least < 0 || id < least)) least = id;
                }
                std::cout << "X " << ordinal << ' ' << least << ' ' << processed << '\n';
                return 0;
            }
            sums += shared.sums;
            zero += shared.zero_rows;
            directions += shared.directions;
            ++processed;
        }
        std::cout << "P " << processed << ' ' << sums << ' ' << zero << ' ' << directions << '\n';
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 2;
    }
}
