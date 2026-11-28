// Learn which space decisions make a Separator puzzle prefix impossible.
#include "bt2021_tree.inc"
#include <bitset>
#include <functional>

namespace {
using Reason = std::bitset<Cells>;

enum class Proof { phase, bank, resolve };
struct Conflict {
    std::vector<uint16_t> literals;
    Proof proof;
};

struct Counter {
    std::array<uint64_t, Cells + 1> sizes{}, spans{};
    uint64_t count = 0;

    void add(const Conflict& conflict) {
        const auto& literals = conflict.literals;
        ++count;
        ++sizes[literals.size()];
        ++spans[literals.empty() ? 0 : 1 + literals.back() / 2 - literals.front() / 2];
    }
};

class Backjump {
    Tree& tree;
    std::vector<int> cell_depth;
    std::vector<int> previous;
    std::array<Reason, Cards> rejected{};
    std::vector<int> dead_sites;
    std::vector<Conflict> learned;
    std::vector<std::vector<size_t>> watchers;
    Reason prefix;
    const Timer& timer;
    std::function<void(const std::string&)> emit;
    size_t horizon_root;
    bool audit_only;

    uint64_t entered = 0, probes = 0, site_probes = 0, anchor_failures = 0, full_reasons = 0;
    uint64_t leaves = 0, cache_hits = 0, skipped_siblings = 0, jump_frames = 0;
    std::array<Counter, 3> proof_counts{};
    std::vector<std::array<uint64_t, 5>> profile;
    std::vector<std::string> frontier;
    std::string deepest;
    std::string live_path;
    unsigned deepest_count = 0;
    size_t deepest_check = 0;
    bool capped = false, root_viable = false;

    void push(int value) {
        prefix.set(tree.bits.size());
        tree.push(value);
    }

    void pop() {
        tree.pop();
        prefix.reset(tree.bits.size());
    }

    std::optional<Reason> phase_failure() const {
        for (const Clause& clause : tree.clauses) {
            if (clause.depth > int(tree.bits.size())) break;
            Reason reason;
            bool supported = false;
            for (const Term term : clause.terms) {
                if (term.right < 0 ? tree.bits[term.left] : tree.bits[term.left] != tree.bits[term.right]) {
                    supported = true;
                    break;
                }
                reason.set(term.left);
                if (term.right >= 0) reason.set(term.right);
            }
            if (!supported) return reason;
        }
        return std::nullopt;
    }

    // Invert the chart only along the specified reader's physical path.
    // Each omitted earlier bit acts at a fixed position of the supplied move,
    // so either value takes the same backward step. The observed space itself
    // is required, as that is what forces this glyph into the computed slot.
    std::pair<int, Reason> anchor(int cell, int space) const {
        Reason reason;
        reason.set(cell_depth[cell]);
        int slot = space;
        for (cell = previous[cell]; cell >= 0; cell = previous[cell]) {
            if (tree.move->pull[slot] != slot) {
                reason.set(cell_depth[cell]);
                if (tree.input.flags[cell]) slot = tree.move->pull[slot];
            }
            slot = wrap(slot + 1);
        }
        return {slot, reason};
    }

    Reason site_reason(const Paths& paths, int space) {
        if (space == tree.move->forbidden(space)) return {};
        Deck owner, seen;
        owner.fill(-1);
        seen.fill(-1);
        for (int cell : paths.spaces) {
            const auto [slot, reason] = anchor(cell, space);
            const int glyph = tree.input.glyphs[cell];
            if (seen[glyph] >= 0 && inverse(paths.charts[seen[glyph]])[space] != slot) {
                ++anchor_failures;
                return reason | anchor(seen[glyph], space).second;
            }
            if (owner[slot] >= 0 && tree.input.glyphs[owner[slot]] != glyph) {
                ++anchor_failures;
                return reason | anchor(owner[slot], space).second;
            }
            seen[glyph] = owner[slot] = cell;
        }
        // The remaining bank checks can depend on any observation in the
        // current prefix. Keeping that whole prefix makes their proof sound.
        ++full_reasons;
        return prefix;
    }

    Mask bank(Mask sites) {
        if (tree.bits.empty()) return sites;
        ++probes;
        const Paths paths(tree.input, *tree.move);
        for (int space = 0; space < Cards; ++space) {
            if (!(sites & bit(space))) continue;
            ++site_probes;
            if (prefix_possible(tree.input, paths, *tree.move, space)) continue;
            sites ^= bit(space);
            dead_sites.push_back(space);
            rejected[space] = site_reason(paths, space);
        }
        return sites;
    }

    void undo(size_t checkpoint) {
        while (dead_sites.size() > checkpoint) {
            rejected[dead_sites.back()].reset();
            dead_sites.pop_back();
        }
    }

    Reason bank_failure() const {
        if (dead_sites.size() != Cards) throw std::logic_error("missing reader conflict");
        Reason result;
        for (const Reason& why : rejected) result |= why;
        return result;
    }

    Reason learn(const Reason& reason, Proof proof) {
        Conflict row{{}, proof};
        row.literals.reserve(reason.count());
        for (size_t d = 0; d < tree.bits.size(); ++d)
            if (reason[d]) row.literals.push_back(uint16_t(2 * d + tree.bits[d]));
        if (row.literals.size() != reason.count()) throw std::logic_error("unassigned proof bit");
        proof_counts[static_cast<int>(proof)].add(row);
        // A complete chronological prefix cannot recur in this search.
        // Such a proof still resolves with its sibling and is audited on toys.
        const bool reusable = !row.literals.empty() && row.literals.size() < tree.bits.size();
        if (reusable) watchers[row.literals.back()].push_back(learned.size());
        if (reusable || audit_only) learned.push_back(std::move(row));
        return reason;
    }

    std::optional<Reason> cached(size_t depth, int value) {
        auto& touched = watchers[2 * depth + value];
        for (size_t index = 0; index < touched.size();) {
            const auto& literals = learned[touched[index]].literals;
            const auto spare = std::find_if(literals.rbegin(), literals.rend(), [this](uint16_t literal) {
                const size_t d = literal / 2;
                return d >= tree.bits.size() || tree.bits[d] != literal % 2;
            });
            if (spare == literals.rend()) {
                ++cache_hits;
                Reason reason;
                for (uint16_t literal : literals) reason.set(literal / 2);
                return reason;
            }
            // Keep one literal that does not currently match. Unassigning
            // variables cannot turn a mismatch into a match.
            watchers[*spare].push_back(touched[index]);
            touched[index] = touched.back();
            touched.pop_back();
        }
        return std::nullopt;
    }

    std::vector<int> advance(size_t depth, int value) {
        std::vector<int> saved;
        for (int cell : tree.nodes[depth]) {
            int& age = tree.age[tree.body_for_cell[cell]];
            saved.push_back(age);
            age = value ? 0 : std::max(1, age + 1);
        }
        return saved;
    }

    void restore(size_t depth, const std::vector<int>& saved) {
        for (size_t i = 0; i < saved.size(); ++i) tree.age[tree.body_for_cell[tree.nodes[depth][i]]] = saved[i];
    }

    void visit() {
        const size_t depth = tree.bits.size();
        ++entered;
        ++profile[depth][0];
        if (depth > deepest.size()) {
            deepest = tree.label();
            deepest_count = 0;
        }
        if (depth == deepest.size()) ++deepest_count;
    }

    // A returned reason rules out the entire subtree for all assignments
    // agreeing on just those literals. An empty optional represents a
    // survivor or a cap, distinguished by the capped flag.
    std::optional<Reason> descend(Mask sites) {
        visit();
        const size_t depth = tree.bits.size();
        if (depth == tree.nodes.size()) {
            ++leaves;
            emit(tree.label());
            return std::nullopt;
        }
        const int age = tree.age[tree.body_for_cell[tree.nodes[depth][0]]];
        const int first = tree.hazard[std::min(int(tree.hazard.size()) - 1, age + 1)] > .5;
        std::array<std::optional<Reason>, 2> why;
        for (int flag : {first, 1 - first}) {
            if (timer.over()) {
                if (!capped) live_path = tree.label();
                capped = true;
                frontier.push_back(tree.label() + char('0' + flag));
                if (flag == first) frontier.push_back(tree.label() + char('0' + 1 - first));
                return std::nullopt;
            }
            ++profile[depth + 1][1];
            const size_t checkpoint = dead_sites.size();
            push(flag);
            if (auto banned = cached(depth, flag)) {
                why[flag] = banned;
                ++profile[depth + 1][4];
            } else if (auto phase = phase_failure()) {
                deepest_check = std::max(deepest_check, depth + 1);
                why[flag] = learn(*phase, Proof::phase);
                ++profile[depth + 1][2];
            } else if (const Mask remaining = bank(sites)) {
                deepest_check = std::max(deepest_check, depth + 1);
                const auto saved = advance(depth, flag);
                why[flag] = descend(remaining);
                restore(depth, saved);
            } else {
                deepest_check = std::max(deepest_check, depth + 1);
                why[flag] = learn(bank_failure(), Proof::bank);
                ++profile[depth + 1][3];
            }
            undo(checkpoint);
            pop();
            if (capped) {
                if (flag == first) frontier.push_back(tree.label() + char('0' + 1 - flag));
                return std::nullopt;
            }
            if (why[flag] && !(*why[flag])[depth]) {
                ++jump_frames;
                if (flag == first) ++skipped_siblings;
                return why[flag];
            }
        }
        if (why[0] && why[1]) {
            Reason resolved = *why[0] | *why[1];
            resolved.reset(depth);
            return learn(resolved, Proof::resolve);
        }
        return std::nullopt;
    }

public:
    Backjump(Tree& input, const Timer& clock, std::function<void(const std::string&)> save,
             const std::string& root, bool audit = false)
        : tree(input), cell_depth(tree.input.glyphs.size(), -1), previous(cell_depth),
          watchers(2 * tree.nodes.size()), timer(clock), emit(std::move(save)),
          horizon_root(root.size()), audit_only(audit), profile(tree.nodes.size() + 1),
          deepest_check(root.size()) {
        if (!tree.bits.empty()) throw std::logic_error("search started with a prefix");
        for (size_t d = 0; d < tree.nodes.size(); ++d)
            for (int cell : tree.nodes[d]) cell_depth[cell] = int(d);
        for (const auto& body : tree.input.bodies)
            for (size_t t = 1; t < body.size(); ++t) previous[body[t]] = body[t - 1];

        for (char ch : root) {
            if ((ch != '0' && ch != '1') || tree.bits.size() >= tree.nodes.size())
                throw std::runtime_error("bad root");
            const size_t depth = tree.bits.size();
            push(ch - '0');
            advance(depth, ch - '0');
        }
        if (auto phase = phase_failure()) learn(*phase, Proof::phase);
        else if (const Mask sites = bank(All)) {
            root_viable = true;
            descend(sites);
        } else learn(bank_failure(), Proof::bank);
        while (!tree.bits.empty()) pop();
        std::fill(tree.age.begin(), tree.age.end(), -1);
    }

    void check_nogoods(const std::set<std::string>& flat) const {
        for (const Conflict& row : learned) {
            for (const std::string& survivor : flat) {
                if (std::all_of(row.literals.begin(), row.literals.end(), [&survivor](uint16_t lit) {
                    return survivor[lit / 2] - '0' == lit % 2;
                })) throw std::logic_error("learned combination matches a flat survivor");
            }
        }
    }

    size_t learned_count() const { return learned.size(); }
    bool timed_out() const { return capped; }
    uint64_t audited_hits() const { return cache_hits; }
    uint64_t audited_jumps() const { return skipped_siblings; }

    void report() const {
        const auto label = [](const std::string& word) { return word.empty() ? "-" : word; };
        const size_t horizon_lower = root_viable ? 1 + deepest.size() - horizon_root : 0;
        std::cout << "result " << timer.used() << " " << capped << " " << timer.awake_over()
                  << " " << root_viable << " " << horizon_lower << " " << deepest_check - horizon_root
                  << " " << entered << " " << probes
                  << " " << site_probes << " " << anchor_failures << " " << full_reasons << " "
                  << leaves << " " << cache_hits << " " << jump_frames << " " << skipped_siblings
                  << " " << deepest_count << " " << label(deepest) << " " << label(live_path) << "\n";
        for (const auto& branch : frontier) std::cout << "frontier " << branch << "\n";
        for (int type = 0; type < int(proof_counts.size()); ++type) {
            const Counter& stats = proof_counts[type];
            std::cout << "proof " << type << " " << stats.count << "\n";
            for (size_t value = 0; value <= tree.nodes.size(); ++value)
                if (stats.sizes[value] || stats.spans[value])
                    std::cout << "hist " << type << " " << value << " "
                              << stats.sizes[value] << " " << stats.spans[value] << "\n";
        }
        for (size_t d = 0; d < profile.size(); ++d) {
            const auto& row = profile[d];
            if (std::any_of(row.begin(), row.end(), [](uint64_t n) { return n > 0; }))
                std::cout << "depth " << d << " " << row[0] << " " << row[1] << " "
                          << row[2] << " " << row[3] << " " << row[4] << "\n";
        }
        std::cout << "done" << std::endl;
    }
};

void audit(Tree& tree, const Timer& timer, const std::string& truth, int planted_site) {
    if (tree.nodes.size() > 14u) throw std::logic_error("toy exceeds exhaustive width");
    const size_t n = tree.nodes.size();
    std::set<std::string> flat, chronological, jumped;
    for (size_t d = 0; d <= n; ++d) {
        tree.set(truth.substr(0, d));
        const Check state = tree.inspect(All);
        if (!state.phase || !(state.sites & bit(planted_site))) throw std::logic_error("planted prefix lost");
    }
    for (unsigned word = 0; word < (1u << n); ++word) {
        std::string flags(n, '0');
        for (size_t d = 0; d < n; ++d) flags[d] += (word >> d) & 1u;
        tree.set(flags);
        const Check verdict = tree.inspect(All);
        if (verdict.phase && verdict.sites) flat.insert(flags);
        if (timer.over()) throw std::runtime_error("flat enumeration capped");
    }
    tree.set("-");
    const auto dfs = tree.search(timer, &chronological);
    std::erase_if(chronological, [n](const std::string& word) { return word.size() != n; });
    const Backjump search(tree, timer, [&jumped](const std::string& row) {
        if (!jumped.insert(row).second) throw std::logic_error("duplicate survivor");
    }, "", true);
    search.check_nogoods(flat);
    if (dfs.capped || search.timed_out() || !flat.contains(truth) || flat != chronological || flat != jumped)
        throw std::logic_error("toy survivor sets differ");
    std::set<std::string> physical;
    Deck deck = identity();
    // Enumerate every reset deck and space reader for this sheet and move.
    do {
        for (int site = 0; site < Cards; ++site) {
            const Readout reads = trace(tree.input, deck, *tree.move, site);
            if (!bank_exists(reads.occupied, tree.move->forbidden(site))) continue;
            std::string flags;
            for (const auto& group : tree.nodes) {
                const bool space = reads.sites[group[0]] == site;
                for (int cell : group)
                    if ((reads.sites[cell] == site) != space) throw std::logic_error("physical shared bit");
                flags += space ? '1' : '0';
            }
            physical.insert(std::move(flags));
        }
        if (timer.over()) throw std::runtime_error("physical enumeration capped");
    } while (std::next_permutation(deck.begin(), deck.end()));
    if (!physical.contains(truth) ||
        !std::includes(flat.begin(), flat.end(), physical.begin(), physical.end()))
        throw std::logic_error("physical survivor lost");
    std::cout << "toy " << (1u << n) << " " << flat.size() << " " << search.learned_count()
              << " " << n + 1 << " " << physical.size() << " " << search.audited_hits()
              << " " << search.audited_jumps() << " " << timer.used() << std::endl;
}
}  // namespace

int main() {
    try {
        pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::cout << std::setprecision(12);
        std::string mode;
        while (std::cin >> mode) {
            Timer timer;
            std::cin >> timer.cpu_cap >> timer.deadline;
            if (timer.awake_over()) break;
            Tree tree(true);
            std::string id, root;
            std::cin >> id >> root;
            if (!std::cin) throw std::runtime_error("missing job fields");
            if (mode == "jump") {
                std::cout << "job " << id << "\n";
                const Backjump search(tree, timer, [](const std::string& flags) {
                    std::cout << "leaf " << flags << "\n";
                }, root == "-" ? "" : root);
                search.report();
            } else if (mode == "audit") {
                int site;
                std::cin >> site;
                if (!std::cin || site < 0 || site >= Cards) throw std::runtime_error("toy reader");
                audit(tree, timer, root, site);
            } else throw std::runtime_error("unknown operation");
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << "\n";
        return 1;
    }
}
