// Exact shared-chart inference for the synthetic W150 cribs.
#include <algorithm>
#include <array>
#include <bitset>
#include <csignal>
#include <ctime>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <sys/resource.h>
#include <vector>

#include "wire.hpp"

struct Arc {
    int stop;
    Domain values;
};

class Engine {
public:
    explicit Engine(const Input& input)
        : started_(std::clock()), seconds_(input.seconds),
          capacity_(input.omission ? input.capacity : std::vector<int>(input.units.size(), 1)) {
        std::map<std::string, int> index;
        for (int i = 0; i < static_cast<int>(input.units.size()); ++i) {
            index[input.units[i]] = i;
        }
        for (const auto& window : input.windows) {
            Graph graph;
            graph.glyphs = window.glyphs;
            graph.length = static_cast<int>(window.source.size());
            const int count = static_cast<int>(window.glyphs.size());
            graph.arc.resize(count, std::vector<std::vector<Arc>>(graph.length + 1));
            if (graph.length < count || graph.length > 3 * count
                || std::adjacent_find(window.glyphs.begin(), window.glyphs.end())
                    != window.glyphs.end()) {
                impossible_ = true;
            }
            for (int i = 0; i < count; ++i) {
                ++occurrences_[window.glyphs[i]];
                const int other = count - i - 1;
                for (int start = i; start <= std::min(graph.length, 3 * i); ++start) {
                    const int min_stop = std::max(start + 1, graph.length - 3 * other);
                    const int max_stop = std::min(start + 3, graph.length - other);
                    for (int stop = min_stop; stop <= max_stop; ++stop) {
                        Domain values;
                        if (input.omission) {
                            for (int position = start; position < stop; ++position) {
                                values.set(index.at(window.source.substr(position, 1)));
                            }
                        } else {
                            const auto found = index.find(window.source.substr(start, stop - start));
                            if (found != index.end()) values.set(found->second);
                        }
                        if (values.any()) graph.arc[i][start].push_back({stop, values});
                    }
                }
            }
            graphs_.push_back(std::move(graph));
        }
    }

    bool first(Key& key, const std::pair<int, int>& forbid = {-1, -1}) {
        if (impossible_) return false;
        Domains domains;
        Domain values;
        for (int i = 0; i < static_cast<int>(capacity_.size()); ++i) values.set(i);
        for (int g = 0; g < chart_size; ++g) {
            if (occurrences_[g]) domains[g] = values;
        }
        if (forbid.first >= 0) domains[forbid.first].reset(forbid.second);
        return search(domains, key);
    }

    double elapsed() const {
        return static_cast<double>(std::clock() - started_) / CLOCKS_PER_SEC;
    }

    unsigned long long nodes() const { return nodes_; }

private:
    struct Graph {
        std::vector<int> glyphs;
        int length;
        std::vector<std::vector<std::vector<Arc>>> arc;
    };

    bool prune_window(const Graph& graph, Domains& domains, bool& changed) const {
        const int count = static_cast<int>(graph.glyphs.size());
        const int length = graph.length;
        std::array<std::bitset<64>, 21> prefix;
        prefix[0].set(0);
        for (int i = 0; i < count; ++i) {
            const Domain& current = domains[graph.glyphs[i]];
            for (int start = i; start <= std::min(length, 3 * i); ++start) {
                if (!prefix[i].test(start)) continue;
                for (const auto& arc : graph.arc[i][start]) {
                    if ((arc.values & current).any()) prefix[i + 1].set(arc.stop);
                }
            }
            if (prefix[i + 1].none()) return false;
        }
        if (!prefix[count].test(length)) return false;

        std::bitset<64> suffix;
        suffix.set(length);
        for (int i = count - 1; i >= 0; --i) {
            auto& current = domains[graph.glyphs[i]];
            Domain support;
            std::bitset<64> starts;
            for (int start = i; start <= std::min(length, 3 * i); ++start) {
                if (!prefix[i].test(start)) continue;
                for (const auto& arc : graph.arc[i][start]) {
                    if (!suffix.test(arc.stop)) continue;
                    const Domain allowed = arc.values & current;
                    if (allowed.any()) {
                        support |= allowed;
                        starts.set(start);
                    }
                }
            }
            if (support.none()) return false;
            if (current != support) {
                current = support;
                changed = true;
            }
            suffix = starts;
        }
        return true;
    }

    bool propagate(Domains& domains) const {
        bool changed;
        do {
            changed = false;
            Domain exhausted;
            std::array<int, chart_size> bound{};
            for (int glyph = 0; glyph < chart_size; ++glyph) {
                if (!occurrences_[glyph]) continue;
                const auto& domain = domains[glyph];
                if (domain.none()) return false;
                if (domain.count() != 1) continue;
                int value = 0;
                while (!domain.test(value)) ++value;
                if (++bound[value] > capacity_[value]) return false;
                if (bound[value] == capacity_[value]) exhausted.set(value);
            }
            for (auto& domain : domains) {
                if (domain.count() < 2) continue;
                const Domain available = domain & ~exhausted;
                if (available.none()) return false;
                if (available != domain) {
                    domain = available;
                    changed = true;
                }
            }
            for (const auto& graph : graphs_) {
                if (!prune_window(graph, domains, changed)) return false;
            }
        } while (changed);
        return true;
    }

    bool search(Domains domains, Key& key) {
        ++nodes_;
        if ((nodes_ & 63) == 1 && elapsed() >= seconds_) throw Timeout{};
        if (!propagate(domains)) return false;
        int branch = -1;
        size_t best = chart_size + 1;
        for (int glyph = 0; glyph < chart_size; ++glyph) {
            const size_t count = domains[glyph].count();
            if (count < 2) continue;
            if (count < best || (count == best && occurrences_[glyph] > occurrences_[branch])) {
                branch = glyph;
                best = count;
            }
        }
        if (branch < 0) {
            key.fill(-1);
            for (int glyph = 0; glyph < chart_size; ++glyph) {
                if (domains[glyph].none()) continue;
                int value = 0;
                while (!domains[glyph].test(value)) ++value;
                key[glyph] = value;
            }
            return true;
        }

        const Domain choices = domains[branch];
        for (int value = 0; value < static_cast<int>(capacity_.size()); ++value) {
            if (!choices.test(value)) continue;
            domains[branch].reset();
            domains[branch].set(value);
            if (search(domains, key)) return true;
        }
        return false;
    }

    const std::clock_t started_;
    const double seconds_;
    const std::vector<int> capacity_;
    std::array<int, chart_size> occurrences_{};
    std::vector<Graph> graphs_;
    bool impossible_ = false;
    unsigned long long nodes_ = 0;
};

void print_fit(Engine& engine, const std::pair<int, int>& forbid) {
    Key key;
    try {
        if (engine.first(key, forbid)) {
            std::cout << "{\"status\":\"SAT\",\"key\":";
            print_key(key);
            std::cout << '}';
        } else {
            std::cout << "{\"status\":\"UNSAT\"}";
        }
    } catch (const Timeout&) {
        std::cout << "{\"status\":\"CAP\"}";
    }
}

void predict(Engine& engine) {
    Key key;
    try {
        if (!engine.first(key)) {
            std::cout << "{\"status\":\"UNSAT\"}";
            return;
        }
    } catch (const Timeout&) {
        std::cout << "{\"status\":\"CAP\"}";
        return;
    }
    std::cout << "{\"status\":\"SAT\",\"key\":";
    print_key(key);
    std::cout << ",\"alternatives\":[";
    std::array<bool, chart_size> variable{};
    bool comma = false;
    for (int glyph = 0; glyph < chart_size; ++glyph) {
        if (key[glyph] < 0 || variable[glyph]) continue;
        if (comma) std::cout << ',';
        comma = true;
        std::cout << "{\"glyph\":" << glyph << ",\"result\":";
        Key other;
        try {
            if (engine.first(other, {glyph, key[glyph]})) {
                std::cout << "{\"status\":\"SAT\",\"key\":";
                print_key(other);
                std::cout << "}}";
                for (int index = 0; index < chart_size; ++index) {
                    variable[index] |= other[index] != key[index];
                }
            } else {
                std::cout << "{\"status\":\"UNSAT\"}}";
            }
        } catch (const Timeout&) {
            std::cout << "{\"status\":\"CAP\"}}";
            break;
        }
    }
    std::cout << "]}";
}

int main() {
    std::ios::sync_with_stdio(false);
    const Input input = read_input();
    Engine engine(input);
    std::cout << "{\"results\":[";
    if (input.mode == "project") {
        predict(engine);
    } else {
        for (size_t i = 0; i < input.forbidden.size(); ++i) {
            if (i) std::cout << ',';
            print_fit(engine, input.forbidden[i]);
        }
    }
    std::cout << "],\"nodes\":" << engine.nodes()
              << ",\"cpu\":" << engine.elapsed() << "}\n";
}
