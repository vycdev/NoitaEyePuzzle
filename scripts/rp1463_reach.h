// Necessary reachability of a known glyph at its supplied reader.
#pragma once

#include "wm1439_fast.h"
struct ReaderReach {
    static constexpr int window = 12;
    static constexpr int work_limit = 384;

    struct Segment {
        int glyph, end_reader;
        std::vector<int> states;   // Deck permutation IDs at both endpoints.
        std::vector<int> letters;  // Known actions between endpoints.
        uint32_t repeats;
    };
    struct Edge {
        int letter, old_site, new_site;
    };

    int n = 0;
    bool mutant = false;
    std::vector<Segment> segments;
    std::vector<std::vector<uint32_t>> moved_edge_rows;
    uint64_t checks = 0, cuts = 0, segment_checks = 0, work_fallbacks = 0;
    double seconds = 0;

    int cell(int permutation, int value, bool inverse = false) const {
        return 2 * n * permutation + (inverse ? n : 0) + value;
    }

    size_t edge_index(const Edge& edge) const {
        return (edge.letter * n + edge.old_site) * n + edge.new_site;
    }

    void index_moves(const std::vector<std::vector<SparseRow>>& catalogue) {
        moved_edge_rows.resize(catalogue.size() * n * n);
        for (int letter = 0; letter < int(catalogue.size()); ++letter) {
            for (uint32_t id = 0; id < catalogue[letter].size(); ++id) {
                const auto& row = catalogue[letter][id];
                for (int i = 0; i < row.changes; ++i) {
                    moved_edge_rows[edge_index({letter, row.targets[i], row.cells[i]})].push_back(id);
                }
            }
        }
    }

    struct Scan {
        const ReaderReach& reach;
        const Segment& segment;
        const std::vector<RowMask>& domains;
        const std::vector<std::vector<SparseRow>>& catalogue;
        const RowMask* baseline;
        std::array<RowMask, window + 1> viable{};
        std::array<Edge, window> choices{};
        int steps, used = 0, fuel = work_limit;
        bool fell_back = false;

        bool spend() {
            if (fuel) {
                --fuel;
                return true;
            }
            fell_back = true;
            return false;
        }

        RowMask move(int letter, int old_site) const {
            const RowMask possibilities = domains[reach.cell(letter, old_site, true)];
            if (!reach.mutant || __builtin_popcountll(possibilities) == 1) return possibilities;
            // Negative control only: falsely assume each unresolved entry is baseline.
            return possibilities & (RowMask(1) << ((old_site + reach.n - 1) % reach.n));
        }

        bool consistent(const Edge& edge) const {
            for (int i = 0; i < used; ++i) {
                const Edge& previous = choices[i];
                if (previous.letter == edge.letter &&
                    ((previous.old_site == edge.old_site) != (previous.new_site == edge.new_site))) {
                    return false;
                }
            }
            return true;
        }

        bool supports(const Edge& anchor, RowMask required, const RowMask* row_domains) {
            for (uint32_t id : reach.moved_edge_rows[reach.edge_index(anchor)]) {
                if (!spend()) return true;
                const auto& row = catalogue[anchor.letter][id];
                if (!row.fits(required, row_domains)) continue;
                int j = 0;
                for (; j < used; ++j) {
                    const Edge& other = choices[j];
                    if (other.letter == anchor.letter &&
                        row.target(other.new_site, reach.n) != other.old_site) break;
                }
                if (j == used) return true;
            }
            return false;
        }

        bool shapes_fit() {
            uint32_t checked = 0;
            for (int i = 0; i < used; ++i) {
                const int letter = choices[i].letter;
                const uint32_t letter_bit = uint32_t(1) << letter;
                if (checked & letter_bit) continue;
                checked |= letter_bit;
                int count = 0;
                const Edge* moved = nullptr;
                for (int j = i; j < used; ++j) {
                    const Edge& edge = choices[j];
                    if (edge.letter != letter) continue;
                    ++count;
                    if (baseline[edge.new_site] != (RowMask(1) << edge.old_site)) moved = &edge;
                }
                // A single ambiguous edge already has individual support. For
                // multiple edges, look for one catalogue row that realizes all.
                if (count < 2) continue;
                const RowMask* row_domains = domains.data() + reach.cell(letter, 0);
                const RowMask required = required_cells(row_domains, baseline, reach.n);
                if (moved) {
                    if (!supports(*moved, required, row_domains)) return false;
                } else if (required) {
                    // An all-baseline path may coexist with forced moves away
                    // from the tracked glyph. Try every target of one such cell.
                    const int site = __builtin_ctzll(required);
                    RowMask options = row_domains[site];
                    bool found = false;
                    for (; options && !found; options &= options - 1) {
                        found = supports({letter, __builtin_ctzll(options), site},
                                         required, row_domains);
                    }
                    if (!found) return false;
                }
            }
            return true;
        }

        bool walk(int t, int site) {
            if (t == steps) return shapes_fit();
            const int letter = segment.letters[t];
            const RowMask moves = move(letter, site);
            const bool ambiguous_repeat = ((segment.repeats >> letter) & 1) &&
                                          __builtin_popcountll(moves) > 1;
            for (RowMask options = moves & viable[t + 1]; options; options &= options - 1) {
                if (!spend()) return true;
                const int destination = __builtin_ctzll(options);
                if (!ambiguous_repeat) {
                    if (walk(t + 1, destination)) return true;
                    continue;
                }
                const Edge edge{letter, site, destination};
                if (!consistent(edge)) continue;
                choices[used++] = edge;
                const bool possible = walk(t + 1, destination);
                --used;
                if (possible) return true;
            }
            return false;
        }

        bool possible() {
            // Backward sets admit every position with a per-step route to the
            // reader. Without the repeated-row constraints this is a relaxation.
            viable[steps] = RowMask(1) << segment.end_reader;
            for (int t = steps - 1; t >= 0; --t) {
                const int letter = segment.letters[t];
                const RowMask at_time = domains[reach.cell(segment.states[t], segment.glyph, true)];
                if (!reach.mutant) {
                    const RowMask* pull = domains.data() + reach.cell(letter, 0);
                    viable[t] = at_time & domain_union(pull, viable[t + 1], ~RowMask(0));
                } else {
                    for (RowMask positions = at_time; positions; positions &= positions - 1) {
                        const int old_site = __builtin_ctzll(positions);
                        if (move(letter, old_site) & viable[t + 1]) viable[t] |= RowMask(1) << old_site;
                    }
                }
                if (!viable[t]) return false;
            }
            if (!segment.repeats || reach.mutant) return true;
            for (RowMask options = viable[0]; options; options &= options - 1) {
                if (walk(0, __builtin_ctzll(options))) return true;
            }
            return false;
        }
    };

    bool allows(const std::vector<RowMask>& domains,
                const std::vector<std::vector<SparseRow>>& catalogue,
                const RowMask* baseline) {
        ++checks;
        for (const auto& segment : segments) {
            ++segment_checks;
            Scan scan{*this, segment, domains, catalogue, baseline};
            scan.steps = int(segment.letters.size());
            const bool possible = scan.possible();
            work_fallbacks += scan.fell_back;
            if (!possible) {
                ++cuts;
                return false;
            }
        }
        return true;
    }
};
