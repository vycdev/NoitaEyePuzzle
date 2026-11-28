// Clock-ordered space schedules for the Separator16 puzzle.
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wunused-function"
#include "ds2017_probe.inc"
#pragma clang diagnostic pop
#include <optional>
#include <set>

namespace {
enum class Verdict { viable, phase, bank };

struct Check {
    Mask sites;
    bool phase;
};

struct Term {
    int left;
    int right;  // Negative for a single space bit.
};

struct Clause {
    int depth;
    std::vector<Term> terms;
};

struct Tree {
    Packet input;
    std::optional<Move> move;
    std::vector<std::vector<int>> nodes;
    std::vector<int> bits;
    std::vector<Clause> clauses;
    std::vector<double> hazard;
    std::vector<int> age;
    std::vector<int> body_for_cell;

    explicit Tree(bool use_move) {
        input.read();
        if (use_move) {
            Deck row;
            for (int& slot : row) std::cin >> slot;
            if (!permutation(row)) throw std::runtime_error("invalid move");
            move.emplace(row);
            if (Cards == 83 && move->arcs.size() != 16) throw std::runtime_error("move width");
        }

        const int cells = int(input.glyphs.size());
        std::vector<int> node_for_cell(cells, -1);
        std::vector<int> opening(cells, -1);  // Full ciphertext prefix identity, even beyond the cut.
        body_for_cell.resize(cells);
        age.assign(input.bodies.size(), -1);
        int last_class = 0;
        for (int b = 0; b < int(input.bodies.size()); ++b) {
            const auto& body = input.bodies[b];
            for (int t = 0; t < int(body.size()); ++t) {
                const int cell = body[t];
                body_for_cell[cell] = b;
                for (int q = 0; q < b && opening[cell] < 0; ++q) {
                    const auto& other = input.bodies[q];
                    if (t < int(other.size()) && input.glyphs[cell] == input.glyphs[other[t]] &&
                        (t == 0 || opening[body[t - 1]] == opening[other[t - 1]]))
                        opening[cell] = opening[other[t]];
                }
                if (opening[cell] < 0) opening[cell] = last_class++;
            }
        }

        int depth, ages;
        std::cin >> depth >> ages;
        if (depth < 0 || depth > cells || ages < 2) throw std::runtime_error("tree dimensions");
        nodes.resize(depth);
        hazard.resize(ages);
        for (double& probability : hazard) {
            std::cin >> probability;
            if (!(probability > 0 && probability < 1)) throw std::runtime_error("prior support");
        }
        for (int d = 0; d < depth; ++d) {
            int size;
            std::cin >> size;
            if (size < 1 || size > int(input.bodies.size())) throw std::runtime_error("opening group");
            nodes[d].resize(size);
            for (int& cell : nodes[d]) {
                std::cin >> cell;
                if (cell < 0 || cell >= cells || node_for_cell[cell] >= 0)
                    throw std::runtime_error("opening cell");
                node_for_cell[cell] = d;
            }
        }

        // The 2016 clause is a disjunction of a later space or a differing
        // earlier space. A shared-prefix XOR vanishes. Leave a clause open
        // if any remaining term refers to a decision beyond the search cut.
        for (int i = 0; i < int(input.bodies.size()); ++i) {
            const auto& first = input.bodies[i];
            for (int j = 0; j < int(input.bodies.size()); ++j) {
                const auto& second = input.bodies[j];
                for (int a = 0; a < int(first.size()); ++a) {
                    for (int b = a + 1; b < int(second.size()); ++b) {
                        const int offset = (b - a) % Cards;
                        if ((offset != 1 && offset != Cards - 1) ||
                            input.glyphs[first[a]] != input.glyphs[second[b]]) continue;
                        Clause clause{0, {}};
                        bool open = false;
                        for (int t = 0; i != j && t < a; ++t) {
                            if (opening[first[t]] == opening[second[t]]) continue;
                            const int left = node_for_cell[first[t]], right = node_for_cell[second[t]];
                            if (left < 0 || right < 0) { open = true; break; }
                            clause.terms.push_back({left, right});
                            clause.depth = std::max(clause.depth, 1 + std::max(left, right));
                        }
                        for (int t = a; !open && t < b; ++t) {
                            const int cell = node_for_cell[second[t]];
                            if (cell < 0) { open = true; break; }
                            clause.terms.push_back({cell, -1});
                            clause.depth = std::max(clause.depth, cell + 1);
                        }
                        if (!open) clauses.push_back(std::move(clause));
                    }
                }
            }
        }
        std::stable_sort(clauses.begin(), clauses.end(),
                         [](const Clause& a, const Clause& b) { return a.depth < b.depth; });
    }

    void push(int flag) {
        for (int cell : nodes[bits.size()]) input.flags[cell] = flag;
        bits.push_back(flag);
    }

    void pop() {
        bits.pop_back();
        for (int cell : nodes[bits.size()]) input.flags[cell] = -1;
    }

    void set(const std::string& flags) {
        while (!bits.empty()) pop();
        if (flags == "-") return;
        if (flags.size() > nodes.size()) throw std::runtime_error("prefix length");
        for (char flag : flags) {
            if (flag != '0' && flag != '1') throw std::runtime_error("prefix bit");
            push(flag - '0');
        }
    }

    bool phase_ok() const {
        for (const auto& clause : clauses) {
            if (clause.depth > int(bits.size())) break;
            if (std::none_of(clause.terms.begin(), clause.terms.end(), [this](Term term) {
                return term.right < 0 ? bits[term.left] : bits[term.left] != bits[term.right];
            })) return false;
        }
        return true;
    }

    Mask bank(Mask candidates) const {
        if (!candidates || bits.empty() || !move) return candidates;
        const Paths paths(input, *move);
        Mask kept = 0;
        for (int space = 0; space < Cards; ++space)
            if ((candidates & bit(space)) && prefix_possible(input, paths, *move, space))
                kept |= bit(space);
        return kept;
    }

    Check inspect(Mask candidates) const { return {bank(candidates), phase_ok()}; }

    std::string label() const {
        std::string result;
        for (int flag : bits) result += char('0' + flag);
        return result;
    }

    void curve() {
        int windows;
        std::cin >> windows;
        for (int index = 0; index < windows; ++index) {
            std::string base;
            int queries;
            std::cin >> base >> queries;
            const Timer parent_timer;
            set(base);
            const Check parent = inspect(All);
            std::cout << "base " << count(parent.sites) << " " << parent.phase << " "
                      << parent_timer.used() << "\n";
            for (int q = 0; q < queries; ++q) {
                std::string extension;
                std::cin >> extension;
                const Timer timer;
                set((base == "-" ? "" : base) + (extension == "-" ? "" : extension));
                const Check result = inspect(parent.sites);
                std::cout << "probe " << count(result.sites) << " " << result.phase << " "
                          << timer.used() << " " << uint64_t(result.sites) << " "
                          << uint64_t(result.sites >> 64) << "\n";
            }
        }
    }

    struct Branch { int flag; Mask space_sites; };
    struct Search {
        std::vector<uint64_t> entered, viable, phase_rejected, bank_rejected, frontier;
        std::set<std::string>* survivors = nullptr;
        std::vector<std::string> first_leaves;
        std::string deepest;
        uint64_t leaves = 0;
        bool capped = false;
    };

    void dfs(Mask candidate_sites, const Timer& timer, Search& result) {
        const size_t depth = bits.size();
        if (depth > result.deepest.size()) result.deepest = label();
        ++result.entered[depth];
        if (result.survivors) result.survivors->insert(label());
        if (depth == nodes.size()) {
            ++result.leaves;
            if (result.first_leaves.size() < 16) result.first_leaves.push_back(label());
            return;
        }

        const int a = age[body_for_cell[nodes[depth][0]]];
        const int preferred = hazard[std::min(int(hazard.size()) - 1, a + 1)] > .5;
        std::array<Branch, 2> next{};
        int width = 0;
        for (int flag : {preferred, 1 - preferred}) {
            if (timer.over()) {
                result.capped = true;
                return;
            }
            push(flag);
            const bool phase = phase_ok();
            const Mask slots = phase ? bank(candidate_sites) : 0;
            pop();
            const Verdict verdict = !phase ? Verdict::phase : slots ? Verdict::viable : Verdict::bank;
            if (verdict == Verdict::phase) ++result.phase_rejected[depth + 1];
            else if (verdict == Verdict::bank) ++result.bank_rejected[depth + 1];
            else {
                next[width++] = {flag, slots};
                ++result.viable[depth + 1];
                ++result.frontier[depth + 1];
            }
        }
        for (int i = 0; i < width; ++i) {
            if (timer.over()) {
                result.capped = true;
                return;
            }
            const auto [flag, slots] = next[i];
            --result.frontier[depth + 1];
            push(flag);
            std::vector<int> saved_age;
            for (int cell : nodes[depth]) {
                int& current = age[body_for_cell[cell]];
                saved_age.push_back(current);
                current = flag ? 0 : std::max(1, current + 1);
            }
            dfs(slots, timer, result);
            for (size_t j = 0; j < nodes[depth].size(); ++j)
                age[body_for_cell[nodes[depth][j]]] = saved_age[j];
            pop();
            if (result.capped) return;
        }
    }

    Search search(const Timer& timer, std::set<std::string>* survivors = nullptr) {
        Search result;
        for (auto* row : {&result.entered, &result.viable, &result.phase_rejected,
                          &result.bank_rejected, &result.frontier})
            row->resize(nodes.size() + 1);
        result.survivors = survivors;
        if (phase_ok()) dfs(All, timer, result);
        return result;
    }

    void audit(const Timer& timer) {
        if (nodes.size() > 14u) throw std::runtime_error("exhaustive toy size");
        std::set<std::string> visited, flat;
        const Search result = search(timer, &visited);
        if (result.capped) throw std::runtime_error("toy search capped");
        for (size_t n = 0; n <= nodes.size(); ++n) {
            for (unsigned mask = 0; mask < (1u << n); ++mask) {
                std::string prefix(n, '0');
                for (size_t j = 0; j < n; ++j)
                    if ((mask >> j) & 1u) prefix[j] = '1';
                set(prefix);
                const Check test = inspect(All);
                if (test.phase && test.sites) flat.insert(prefix);
                if (timer.over()) throw std::runtime_error("toy enumeration capped");
            }
        }
        if (flat != visited) throw std::runtime_error("tree differs from brute-force prefixes");
        std::cout << "audit " << visited.size() << " " << result.leaves << "\n";
    }

    void report(const Timer& timer) {
        const Search result = search(timer);
        std::cout << "dfs " << timer.used() << " " << result.capped << " "
                  << result.deepest.size() << " " << result.leaves << " "
                  << clauses.size() << " " << (result.deepest.empty() ? "-" : result.deepest) << "\n";
        for (size_t d = 0; d < result.entered.size(); ++d)
            std::cout << "depth " << d << " " << result.entered[d] << " " << result.viable[d]
                      << " " << result.phase_rejected[d] << " " << result.bank_rejected[d]
                      << " " << result.frontier[d] << "\n";
        for (const auto& label : result.first_leaves) std::cout << "leaf " << label << "\n";
    }
};

}  // namespace

int main() {
    try {
        pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::cout << std::setprecision(12);
        std::string operation;
        while (std::cin >> operation) {
            Timer timer;
            std::cin >> timer.cpu_cap >> timer.deadline;
            Tree tree(operation != "phase");
            if (operation == "curve" || operation == "phase") {
                tree.curve();
                std::cout << "curve_cpu " << timer.used() << "\n";
            }
            else if (operation == "dfs") tree.report(timer);
            else if (operation == "audit") tree.audit(timer);
            else throw std::runtime_error("tree operation");
        }
        if (!std::cin.eof()) throw std::runtime_error("tree input");
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
