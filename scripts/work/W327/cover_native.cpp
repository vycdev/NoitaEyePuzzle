#include <algorithm>
#include <array>
#include <bit>
#include <bitset>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

using Mask = __uint128_t;
using Cost = std::int64_t;
constexpr int N = 83;
constexpr int Pairs = N * (N - 1) / 2;
constexpr std::size_t StateCap = 1'000'000;
constexpr Mask MaxCount = ~Mask(0);

int popcount(Mask bits) {
    return std::popcount(std::uint64_t(bits)) + std::popcount(std::uint64_t(bits >> 64));
}

int first(Mask bits) {
    auto lo = std::uint64_t(bits);
    return lo ? std::countr_zero(lo) : 64 + std::countr_zero(std::uint64_t(bits >> 64));
}

int last(Mask bits) {
    auto hi = std::uint64_t(bits >> 64);
    return hi ? 127 - std::countl_zero(hi) : 63 - std::countl_zero(std::uint64_t(bits));
}

Mask parse_count(const std::string& text) {
    Mask result = 0;
    for (char c : text) {
        if (c < '0' || c > '9') {
            throw std::invalid_argument("count input");
        }
        unsigned digit = c - '0';
        if (result > (MaxCount - digit) / 10) {
            throw std::overflow_error("count input exceeds 128 bits");
        }
        result = 10 * result + digit;
    }
    return result;
}

std::string decimal(Mask count) {
    std::string out;
    do {
        out += char('0' + count % 10);
        count /= 10;
    } while (count);
    std::reverse(out.begin(), out.end());
    return out;
}

struct Column {
    Mask members = 0;
    int width = 0;
    int missing = 0;
    std::array<Cost, 2> score{};
    std::bitset<Pairs> pairs{};
};

struct Node {
    Mask count = 0;
    std::array<Cost, 2> score{};
    std::array<int, 2> first_column{-1, -1};
    std::bitset<Pairs> forced{};
};

struct MaskHash {
    std::size_t operator()(Mask h) const {
        auto v = std::uint64_t(h) ^ (std::uint64_t(h >> 64) * 11400714819323198485ull);
        v ^= v >> 30;
        v *= 13787848793156543929ull;
        v ^= v >> 27;
        v *= 10723151780598845931ull;
        return v ^ (v >> 31);
    }
};

struct Search {
    bool reverse = false;
    int unseen = 0;
    double seconds = 0;
    std::clock_t started = std::clock();
    std::uint64_t visited = 0;
    std::array<Cost, 2> three{};
    std::array<Cost, 2> four{};
    std::array<std::array<Mask, 3>, 26> terminal{};
    std::vector<Column> columns;
    std::array<std::vector<int>, N> incidence;
    std::unordered_map<Mask, Node, MaskHash> memo;

    double cpu() const {
        return (std::clock() - started) / double(CLOCKS_PER_SEC);
    }

    static Mask key(Mask mask, int triples, int quads) {
        return mask | (Mask(triples) << 84) | (Mask(quads) << 91);
    }

    static unsigned choices(int n, int k) {
        switch (k) {
            case 0: return 1;
            case 1: return n;
            case 2: return n * (n - 1) / 2;
            case 3: return n * (n - 1) * (n - 2) / 6;
            default: throw std::logic_error("unseen slots");
        }
    }

    const Node& evaluate(Mask mask, int triples, int quads) {
        auto state = key(mask, triples, quads);
        if (auto found = memo.find(state); found != memo.end()) {
            return found->second;
        }
        ++visited;
        if ((visited & 63) == 1 && cpu() >= seconds) {
            throw std::runtime_error("cpu_cap");
        }
        if (visited >= StateCap) {
            throw std::runtime_error("state_cap");
        }
        int blank = 3 * triples + 4 * quads - popcount(mask);
        Node result;
        if (blank < 0 || blank > unseen) {
            return memo.emplace(state, result).first->second;
        }
        if (!mask) {
            result.count = terminal[triples][quads];
            for (int j = 0; j < 2; ++j) {
                result.score[j] = triples * three[j] + quads * four[j];
            }
            return memo.emplace(state, result).first->second;
        }

        std::vector<int> best;
        bool found_pivot = false;
        for (Mask active = mask; active;) {
            int label = reverse ? last(active) : first(active);
            active ^= Mask(1) << label;
            std::vector<int> available;
            for (int j : incidence[label]) {
                const auto& group = columns[j];
                if ((group.width == 3 ? triples : quads) == 0
                    || (group.members & mask) != group.members || group.missing > blank) {
                    continue;
                }
                available.push_back(j);
                if (found_pivot && available.size() >= best.size()) {
                    break;
                }
            }
            if (available.empty()) {
                return memo.emplace(state, result).first->second;
            }
            if (!found_pivot || available.size() < best.size()) {
                best = std::move(available);
                found_pivot = true;
            }
        }
        for (int j : best) {
            const auto& column = columns[j];
            const auto& child = evaluate(mask ^ column.members, triples - (column.width == 3),
                                         quads - (column.width == 4));
            if (!child.count) {
                continue;
            }
            const auto copies = choices(blank, column.missing);
            if (child.count > (MaxCount - result.count) / copies) {
                throw std::runtime_error("count_overflow");
            }
            auto edges = child.forced | column.pairs;
            result.forced = result.count ? (result.forced & edges) : edges;
            for (int obj = 0; obj < 2; ++obj) {
                auto total = child.score[obj] + column.score[obj];
                if (!result.count || total > result.score[obj]) {
                    result.score[obj] = total;
                    result.first_column[obj] = j;
                }
            }
            result.count += child.count * copies;
        }
        return memo.emplace(state, result).first->second;
    }
};

int main(int argc, char** argv) {
    if (argc != 3) {
        return 2;
    }
    Search search;
    search.seconds = std::stod(argv[1]);
    search.reverse = std::string(argv[2]) == "reverse";
    int n = 0, triples = 0, quads = 0, observed = 0, columns = 0;
    if (!(std::cin >> n >> triples >> quads >> observed >> columns)
        || triples < 0 || triples > 25 || quads < 0 || quads > 2
        || n != 3 * triples + 4 * quads || n > N || observed < 0 || observed > n || columns < 0) {
        return 2;
    }
    search.unseen = n - observed;
    Mask mask = 0;
    for (int i = 0; i < observed; ++i) {
        int symbol;
        std::cin >> symbol;
        if (symbol < 0 || symbol >= n) {
            return 2;
        }
        mask |= Mask(1) << symbol;
    }
    std::cin >> search.three[0] >> search.three[1] >> search.four[0] >> search.four[1];
    try {
        for (int t = 0; t <= triples; ++t) {
            for (int q = 0; q <= quads; ++q) {
                std::string value;
                std::cin >> value;
                search.terminal[t][q] = parse_count(value);
            }
        }
    } catch (const std::overflow_error&) {
        std::cout << "count_overflow 0 0\n";
        return 0;
    }
    for (int j = 0; j < columns; ++j) {
        Column row;
        int active, edge_count;
        std::cin >> row.width >> row.missing >> row.score[0] >> row.score[1] >> active;
        for (int i = 0; i < active; ++i) {
            int symbol;
            std::cin >> symbol;
            if (symbol < 0 || symbol >= n) {
                return 2;
            }
            row.members |= Mask(1) << symbol;
            search.incidence[symbol].push_back(j);
        }
        std::cin >> edge_count;
        for (int i = 0; i < edge_count; ++i) {
            int edge;
            std::cin >> edge;
            row.pairs.set(edge);
        }
        search.columns.push_back(row);
    }
    if (!std::cin) {
        return 2;
    }
    try {
        const auto& result = search.evaluate(mask, triples, quads);
        std::cout << "complete " << search.visited << ' ' << search.cpu() << ' ' << decimal(result.count) << '\n';
        if (!result.count) {
            return 0;
        }
        std::cout << result.score[0] << ' ' << result.score[1] << '\n';
        for (int j = 0; j < Pairs; ++j) {
            if (result.forced[j]) {
                std::cout << j << ' ';
            }
        }
        std::cout << '\n';
        for (int obj = 0; obj < 2; ++obj) {
            auto current = mask;
            int t = triples;
            int q = quads;
            while (current) {
                const auto& node = search.memo.at(Search::key(current, t, q));
                int j = node.first_column[obj];
                const auto& column = search.columns.at(j);
                std::cout << j << ' ';
                current ^= column.members;
                t -= column.width == 3;
                q -= column.width == 4;
            }
            std::cout << '\n';
        }
    } catch (const std::runtime_error& error) {
        std::cout << error.what() << ' ' << search.visited << ' ' << search.cpu() << '\n';
    }
}
