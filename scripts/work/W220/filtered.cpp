// Enumerate the composition-consistent multipliers with independently
// checked path restrictions, then pass the admitted cells to full.cpp.
#include <set>
#define W220_EMBEDDED
#include "full.cpp"

template<int P> struct SlopeRule {
    std::array<int, 4> coefficient{};
    std::array<bool, P> exponent{};
    std::array<bool, P> residue{};
    std::array<std::array<int, P>, 4> power{};
};

template<int P> void filtered(const std::string& id, const Packet& packet,
                              int nrules, bool triangle, double deadline, bool menu_only) {
    std::vector<int> powers;
    for (int base = 2; base < P; ++base) {
        powers.assign(P - 1, 1);
        for (int i = 1; i < P - 1; ++i) powers[i] = powers[i - 1] * base % P;
        if (std::set<int>(powers.begin(), powers.end()).size() == P - 1) break;
    }
    std::vector<SlopeRule<P>> rules(nrules);
    for (auto& rule : rules) {
        for (int& component : rule.coefficient) {
            std::cin >> component;
            require(component >= 0 && component < P - 1, "invalid multiplier exponents");
        }
        int count;
        std::cin >> count;
        require(count >= 0 && count <= P - 1, "invalid rule");
        for (int i = 0; i < count; ++i) {
            int e;
            std::cin >> e;
            require(e >= 0 && e < P - 1, "invalid allowed exponent");
            rule.exponent[e] = true;
            rule.residue[powers[e]] = true;
        }
        for (int i = 0; i < 4; ++i) {
            for (int a = 1; a < P; ++a) {
                int value = 1;
                for (int n = 0; n < rule.coefficient[i]; ++n) value = value * a % P;
                rule.power[i][a] = value;
            }
        }
    }
    std::vector<std::vector<int>> profiles;
    size_t base_count = 0;
    for (int e = 0; e < P - 1; ++e) {
        for (int f = 0; f < P - 1; ++f) {
            for (int g = 0; g < P - 1; ++g) {
                const int start = triangle ? (e + f) % (P - 1) : 0;
                const int end = triangle ? start + 1 : P - 1;
                for (int h = start; h < end; ++h) {
                    ++base_count;
                    const std::array<int, 4> logs{e, h, f, g};
                    const std::array<int, 4> slopes{powers[e], powers[h], powers[f], powers[g]};
                    if (triangle) require(slopes[0] * slopes[2] % P == slopes[1], "triangle failed");
                    bool admitted = true;
                    for (const auto& rule : rules) {
                        int exponent = 0, residue = 1;
                        for (int i = 0; i < 4; ++i) {
                            exponent += rule.coefficient[i] * logs[i];
                            residue = residue * rule.power[i][slopes[i]] % P;
                        }
                        const bool valid = rule.exponent[exponent % (P - 1)];
                        require(valid == rule.residue[residue], "independent slope rule disagreement");
                        if (!valid) {
                            admitted = false;
                            break;
                        }
                    }
                    if (admitted) profiles.emplace_back(slopes.begin(), slopes.end());
                }
            }
        }
    }
    std::cout << "F " << id << ' ' << base_count << ' ' << profiles.size() << '\n';
    if (menu_only) return;
    if (profiles.empty()) {
        std::cout << "C " << id << " X 0 0 0 0 0 0 0\n";
    } else {
        std::sort(profiles.begin(), profiles.end());
        joint<P>(packet, id, profiles, false, deadline);
    }
}

int main(int argc, char** argv) {
    try {
        require(argc == 2 || argc == 3, "expected CPU limit and optional menu-only");
        const double deadline = std::stod(argv[1]);
        const bool menu_only = argc == 3 && std::string(argv[2]) == "menu-only";
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::string id;
        int order, nrules, triangle;
        while (std::cin >> id >> order >> nrules >> triangle) {
            Maps maps(4);
            for (auto& map : maps) {
                int count;
                std::cin >> count;
                require(count >= 0 && count <= order * 2, "bad arrow count");
                for (int j = 0; j < count; ++j) {
                    int x, y;
                    std::cin >> x >> y;
                    require(!std::cin.fail() && x >= 0 && x < order && y >= 0 && y < order,
                            "bad arrow");
                    map.emplace_back(x, y);
                }
            }
            const Packet packet(order, maps, maps);
            if (order == 5) filtered<5>(id, packet, nrules, triangle, deadline, menu_only);
            else {
                require(order == 83 && triangle, "full F83 menu requires composition");
                filtered<83>(id, packet, nrules, triangle, deadline, menu_only);
            }
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 2;
    }
}
