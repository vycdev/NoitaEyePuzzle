// Verify W150 infeasibility with an independently constructed backward block table.
#include "wire.hpp"

#include <algorithm>
#include <cstdint>
#include <ctime>

using Offsets = uint64_t;

Offsets bit(int offset) { return Offsets{1} << offset; }

struct Block {
    int preceding;
    Domain accepts;
};

struct Table {
    std::vector<int> labels;
    int ends_at;
    std::vector<std::vector<std::vector<Block>>> blocks;
};

class Auditor {
public:
    explicit Auditor(const Input& input)
        : max_cpu_(input.seconds), since_(std::clock()),
          quota_(input.omission ? input.capacity : std::vector<int>(input.units.size(), 1)) {
        for (auto window = input.windows.rbegin(); window != input.windows.rend(); ++window) {
            const int size = static_cast<int>(window->source.size());
            const int count = static_cast<int>(window->glyphs.size());
            if (size > 3 * count || size < count) invalid_ = true;
            Table table{window->glyphs, size, {}};
            table.blocks.resize(count, std::vector<std::vector<Block>>(size + 1));
            for (int i = 0; i < count; ++i) {
                ++degree_[window->glyphs[i]];
                if (i && window->glyphs[i] == window->glyphs[i - 1]) invalid_ = true;
                for (int end = i + 1; end <= std::min(size, 3 * (i + 1)); ++end) {
                    const int min_start = std::max(i, end - 3);
                    const int max_start = std::min(3 * i, end - 1);
                    for (int start = min_start; start <= max_start; ++start) {
                        Domain accepts;
                        std::string spelling = window->source.substr(start, end - start);
                        for (int value = 0; value < static_cast<int>(quota_.size()); ++value) {
                            const bool fit = input.omission
                                ? spelling.find(input.units[value]) != std::string::npos
                                : spelling == input.units[value];
                            if (fit) accepts.set(value);
                        }
                        if (accepts.any()) table.blocks[i][end].push_back({start, accepts});
                    }
                }
            }
            tables_.push_back(std::move(table));
        }
    }

    bool feasible(Key& witness, std::pair<int, int> except) {
        if (invalid_) return false;
        Domains options;
        Domain complete;
        for (size_t value = 0; value < quota_.size(); ++value) complete.set(value);
        for (int glyph = 0; glyph < chart_size; ++glyph) {
            if (degree_[glyph]) options[glyph] = complete;
        }
        if (except.first >= 0) options[except.first].reset(except.second);
        return partition(options, witness);
    }

    double cpu() const {
        return static_cast<double>(std::clock() - since_) / CLOCKS_PER_SEC;
    }

    unsigned long long cells() const { return cells_; }

private:
    bool agreement(const Table& table, Domains& options) const {
        const int count = static_cast<int>(table.labels.size());
        std::array<Offsets, 21> suffix{};
        suffix[count] = bit(table.ends_at);
        for (int i = count - 1; i >= 0; --i) {
            for (Offsets ends = suffix[i + 1]; ends; ends &= ends - 1) {
                const auto end = __builtin_ctzll(ends);
                for (const auto& block : table.blocks[i][end]) {
                    if ((block.accepts & options[table.labels[i]]).any()) {
                        suffix[i] |= bit(block.preceding);
                    }
                }
            }
            if (!suffix[i]) return false;
        }
        if (!(suffix[0] & 1)) return false;

        Offsets reached = 1;
        Domains narrowed = options;
        for (int i = 0; i < count; ++i) {
            const int glyph = table.labels[i];
            Domain values;
            Offsets next = 0;
            for (Offsets ends = suffix[i + 1]; ends; ends &= ends - 1) {
                const auto end = __builtin_ctzll(ends);
                for (const auto& block : table.blocks[i][end]) {
                    if (!(reached & bit(block.preceding))) continue;
                    const Domain shared = block.accepts & options[glyph];
                    if (shared.any()) {
                        values |= shared;
                        next |= bit(end);
                    }
                }
            }
            narrowed[glyph] &= values;
            if (narrowed[glyph].none()) return false;
            reached = next;
        }
        options = narrowed;
        return true;
    }

    bool narrow(Domains& options) const {
        Domains prior;
        do {
            prior = options;
            for (const auto& table : tables_) {
                if (!agreement(table, options)) return false;
            }
            for (size_t value = 0; value < quota_.size(); ++value) {
                int occupied = 0;
                for (const auto& choices : options) {
                    occupied += choices.count() == 1 && choices.test(value);
                }
                if (occupied > quota_[value]) return false;
                if (occupied < quota_[value]) continue;
                for (auto& choices : options) {
                    if (choices.count() > 1) choices.reset(value);
                }
            }
        } while (options != prior);
        return true;
    }

    bool partition(Domains options, Key& witness) {
        ++cells_;
        if ((cells_ & 31) == 1 && cpu() >= max_cpu_) throw Timeout{};
        if (!narrow(options)) return false;
        int split = -1;
        int fewest = chart_size + 1;
        for (int glyph = chart_size - 1; glyph >= 0; --glyph) {
            if (!degree_[glyph]) continue;
            const int alternatives = static_cast<int>(options[glyph].count());
            if (alternatives == 0) return false;
            if (alternatives < 2) continue;
            if (alternatives < fewest
                || (alternatives == fewest && degree_[glyph] > degree_[split])) {
                fewest = alternatives;
                split = glyph;
            }
        }
        if (split < 0) {
            witness.fill(-1);
            for (int glyph = 0; glyph < chart_size; ++glyph) {
                if (!degree_[glyph]) continue;
                for (size_t v = 0; v < quota_.size(); ++v) {
                    if (options[glyph].test(v)) witness[glyph] = static_cast<int>(v);
                }
            }
            return true;
        }

        const Domain menu = options[split];
        for (int value = static_cast<int>(quota_.size()) - 1; value >= 0; --value) {
            if (!menu.test(value)) continue;
            options[split] = Domain{}.set(value);
            if (partition(options, witness)) return true;
        }
        return false;
    }

    double max_cpu_;
    std::clock_t since_;
    std::vector<int> quota_;
    std::array<int, chart_size> degree_{};
    std::vector<Table> tables_;
    unsigned long long cells_ = 0;
    bool invalid_ = false;
};

int main() {
    std::ios::sync_with_stdio(false);
    const Input input = read_input();
    Auditor auditor(input);
    std::cout << "{\"results\":[";
    bool comma = false;
    for (const auto& exception : input.forbidden) {
        if (comma) std::cout << ',';
        comma = true;
        Key witness;
        try {
            if (auditor.feasible(witness, exception)) {
                std::cout << "{\"status\":\"SAT\",\"key\":";
                print_key(witness);
                std::cout << '}';
            } else {
                std::cout << "{\"status\":\"UNSAT\"}";
            }
        } catch (const Timeout&) {
            std::cout << "{\"status\":\"CAP\"}";
            break;
        }
    }
    std::cout << "],\"nodes\":" << auditor.cells()
              << ",\"cpu\":" << auditor.cpu() << "}\n";
}
