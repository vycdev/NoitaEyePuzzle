// Score the same complete Separator16 moves with exact search and two opening relaxations.
// The included command is unused. Its implicit main return does not apply after renaming.
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wreturn-type"
#define main cc1976_cli
#include "cc1976_v1.cpp"
#undef main
#pragma clang diagnostic pop
#include <sstream>

namespace {
struct Cell {
    int parent;
    int clock;
    int glyph;
    int clue;
};

struct Geometry {
    Slots origin_by_site{};
    Slots site_by_origin{};
};

struct ReturnPair {
    int earlier;
    int later;
    Mask same_origin;
    bool distinct_glyphs_at_space;
};

class Packet {
public:
    explicit Packet(std::istream& input) {
        std::string header, sites, reset, withheld;
        if (!std::getline(input, header) || !std::getline(input, sites) ||
            !std::getline(input, reset) || !std::getline(input, withheld))
            throw std::runtime_error("incomplete scoring packet");
        int messages;
        std::istringstream dimensions(header);
        if (!(dimensions >> n >> a >> width >> messages) || n < 3 || n > Cards ||
            a < 2 || a > Letters || width < 0 || width > n || messages < 1)
            throw std::runtime_error("invalid scoring packet");
        prefix = header + '\n' + sites + '\n' + reset + '\n';
        std::ostringstream remaining;
        remaining << input.rdbuf();
        suffix = remaining.str();
        std::istringstream bodies(suffix);
        std::map<std::pair<int, int>, int> ids;
        std::vector<Cell> all_cells;
        for (int m = 0; m < messages; ++m) {
            int length;
            if (!(bodies >> length) || length < 1)
                throw std::runtime_error("invalid message length");
            int parent = -1;
            for (int t = 0; t < length; ++t) {
                int clue, glyph;
                if (!(bodies >> clue >> glyph) || clue < Ordinary || clue >= a ||
                    glyph < 0 || glyph >= n)
                    throw std::runtime_error("invalid opening clue");
                auto [where, fresh] = ids.try_emplace({parent, glyph}, static_cast<int>(all_cells.size()));
                if (fresh) {
                    all_cells.push_back({parent, t, glyph, clue});
                } else {
                    int& prior = all_cells[where->second].clue;
                    if (prior == Unknown || (prior == Ordinary && clue >= 0 && clue < a - 1))
                        prior = clue;
                    else if (clue != Unknown && clue != prior &&
                             !(clue == Ordinary && prior >= 0 && prior < a - 1))
                        inconsistent = true;
                }
                parent = where->second;
            }
        }
        std::vector<int> opening_ids(all_cells.size(), -1);
        for (int i = 0; i < static_cast<int>(all_cells.size()); ++i) {
            const Cell& event = all_cells[i];
            if (event.clue == Unknown || (event.parent >= 0 && opening_ids[event.parent] < 0))
                continue;
            opening_ids[i] = static_cast<int>(opening.size());
            opening.push_back({event.parent < 0 ? -1 : opening_ids[event.parent],
                               event.clock, event.glyph, event.clue});
        }
        order.resize(opening.size());
        std::iota(order.begin(), order.end(), 0);
        std::stable_sort(order.begin(), order.end(),
                         [&](int x, int y) { return opening[x].clock < opening[y].clock; });
    }

    std::string wire(const Slots& pull) const {
        std::ostringstream stream;
        stream << prefix;
        for (int p = 0; p < n; ++p)
            stream << pull[p] << ' ';
        stream << '\n' << suffix;
        return stream.str();
    }

    void verify_move(const Slots& pull) const {
        Mask seen = 0;
        int support = 0;
        for (int p = 0; p < n; ++p) {
            if (pull[p] < 0 || pull[p] >= n || (seen & bit(pull[p])))
                throw std::runtime_error("candidate must be a full permutation");
            seen |= bit(pull[p]);
            support += pull[p] != p;
        }
        if (support != width)
            throw std::runtime_error("candidate has the wrong move width");
    }

    void score(const Slots& pull, double cap, double deadline, std::ostream& output) const {
        const double started = cpu();
        verify_move(pull);
        std::istringstream exact_input(wire(pull));
        std::ostringstream witness, log;
        Solver solver(exact_input, witness, cap, deadline, 1, log);
        solver.run();
        std::ostringstream receipt;
        solver.receipt(receipt);
        std::string exact = receipt.str();
        exact.pop_back();
        std::string key = witness.str();
        if (!key.empty())
            key.pop_back();

        const auto geometry = opening_geometry(pull);
        const auto pairs = make_pairs(geometry);
        const auto [prefix_cells, returns] = relaxed(geometry, pairs);
        output << std::setprecision(12)
               << "{\"prefix\":" << prefix_cells << ",\"prefix_max\":" << opening.size()
               << ",\"returns\":" << returns << ",\"returns_max\":" << pairs.size()
               << ",\"exact\":" << exact << ",\"witness\":" << (key.empty() ? "null" : key)
               << ",\"eval_cpu\":" << cpu() - started << "}\n" << std::flush;
    }

    int cards() const { return n; }

private:
    int n = 0, a = 0, width = 0;
    bool inconsistent = false;
    std::string prefix, suffix;
    std::vector<Cell> opening;
    std::vector<int> order;

    std::vector<Geometry> opening_geometry(const Slots& pull) const {
        std::vector<Geometry> geometry(opening.size());
        for (size_t i = 0; i < opening.size(); ++i) {
            const int parent = opening[i].parent;
            for (int p = 0; p < n; ++p) {
                int origin = p;
                if (parent >= 0) {
                    const int advance_site = opening[parent].clue == a - 1 ? pull[p] : p;
                    origin = geometry[parent].origin_by_site[(advance_site + 1) % n];
                }
                geometry[i].origin_by_site[p] = origin;
                geometry[i].site_by_origin[origin] = p;
            }
        }
        return geometry;
    }

    std::vector<ReturnPair> make_pairs(const std::vector<Geometry>& geometry) const {
        std::vector<ReturnPair> pairs;
        for (size_t later = 0; later < order.size(); ++later) {
            const int v = order[later], label = opening[v].clue;
            for (size_t earlier = 0; earlier < later; ++earlier) {
                const int u = order[earlier], prior_label = opening[u].clue;
                if (opening[v].glyph != opening[u].glyph) {
                    if (label == a - 1 && prior_label == a - 1)
                        pairs.push_back({u, v, 0, true});
                    continue;
                }
                Mask possible = 0;
                for (int g = 0; g < n; ++g) {
                    const int p = geometry[v].site_by_origin[g], q = geometry[u].site_by_origin[g];
                    const int gap = std::abs(p - q);
                    const bool named = label >= 0 && prior_label >= 0;
                    if (gap != 1 && gap != n - 1 &&
                        (!named || (label == prior_label) == (p == q)))
                        possible |= bit(g);
                }
                pairs.push_back({u, v, possible, false});
            }
        }
        return pairs;
    }

    std::pair<int, int> relaxed(const std::vector<Geometry>& geometry,
                                const std::vector<ReturnPair>& pairs) const {
        if (inconsistent)
            return {0, 0};
        int best_prefix = 0, best_returns = 0;
        const Mask full = bit(n) - 1;
        std::vector<Mask> allowed(opening.size());
        for (int space = 0; space < n; ++space) {
            const int left_site = (space + n - 1) % n, right_site = (space + 1) % n;
            for (size_t i = 0; i < opening.size(); ++i) {
                const Slots& at = geometry[i].origin_by_site;
                const Mask space_origin = bit(at[space]);
                allowed[i] = opening[i].clue == a - 1 ? space_origin :
                    full & ~(space_origin | bit(at[left_site]) | bit(at[right_site]));
            }
            int supported = 0;
            for (const auto& pair : pairs) {
                const Mask earlier = allowed[pair.earlier], later = allowed[pair.later];
                supported += pair.distinct_glyphs_at_space ? earlier != later :
                    (earlier & later & pair.same_origin) != 0;
            }
            best_returns = std::max(best_returns, supported);

            if (best_prefix == static_cast<int>(opening.size()))
                continue;
            Domains origins;
            origins.fill(full);
            size_t next_pair = 0;
            for (size_t i = 0; i < order.size(); ++i) {
                const int v = order[i], g = opening[v].glyph;
                origins[g] &= allowed[v];
                while (next_pair < pairs.size() && pairs[next_pair].later == v) {
                    const auto& pair = pairs[next_pair++];
                    if (!pair.distinct_glyphs_at_space)
                        origins[g] &= pair.same_origin;
                }
                if (!origins[g])
                    break;
                if (i + 1 < order.size() && opening[order[i + 1]].clock == opening[v].clock)
                    continue;
                if (!matching(origins, n, n, false))
                    break;
                best_prefix = std::max(best_prefix, static_cast<int>(i + 1));
            }
        }
        return {best_prefix, best_returns};
    }
};
}

int main(int argc, char** argv) {
#ifdef __APPLE__
    pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
#endif
    if (argc != 4) {
        std::cerr << "ma1979-v1 packet CPU-cap awake-deadline < complete-pull-rows\n";
        return 2;
    }
    try {
        std::ifstream input(argv[1]);
        const Packet packet(input);
        const double cap = std::stod(argv[2]), deadline = std::stod(argv[3]);
        while (awake() < deadline && std::cin >> std::ws && std::cin.peek() != EOF) {
            Slots pull{};
            for (int p = 0; p < packet.cards(); ++p)
                if (!(std::cin >> pull[p]))
                    throw std::runtime_error("incomplete candidate move");
            packet.score(pull, cap, deadline, std::cout);
        }
        if (awake() >= deadline && std::cin >> std::ws && std::cin.peek() != EOF)
            throw std::runtime_error("deadline reached before scoring all candidates");
    } catch (const std::exception& error) {
        std::cerr << "ma1979-v1: " << error.what() << '\n';
        return 1;
    }
    return 0;
}
