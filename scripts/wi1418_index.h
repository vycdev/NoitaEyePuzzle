// Exact bitset support queries for the W4 practice decoder.
#pragma once

#include "nc1393_fast.h"
#include <utility>

class W4RowIndex {
    using Word = uint64_t;
    using Domains = std::array<RowMask, 32>;

    struct Result {
        Domains support{};
        int count = 0;
        int first = -1;
    };

    struct Entry {
        Domains input{};
        Result result;
        bool valid = false;
    };

    struct Constraint {
        RowMask values;
        int site;
        int remaining;
        bool exclude;
    };

    int n;
    int words;
    std::size_t row_count;
    Domains possible{};
    std::vector<Word> pairs;
    std::vector<std::vector<int>> occupied;
    std::vector<int> counts;

    // Reused scratch, separate from both the search queue and the result cache.
    std::vector<Word> survivors;
    std::vector<int> live;
    std::vector<Entry> cache;

    const Word* mask(int site, int destination) const {
        return pairs.data() + (site * n + destination) * words;
    }

    std::size_t bucket(const Domains& key) const {
        uint64_t hash = 0x243f6a8885a308d3ULL;
        for (int site = 0; site < n; ++site) {
            hash = (hash ^ key[site]) * 0x9e3779b185ebca87ULL;
            hash ^= hash >> 32;
        }
        return hash & (cache.size() - 1);
    }

    void select(const Domains& key) {
        live.clear();
        std::array<Constraint, 32> constraints;
        int size = 0;
        for (int site = 0; site < n; ++site) {
            RowMask allowed = key[site];
            if (!allowed) return;
            RowMask forbidden = possible[site] & ~allowed;
            if (!forbidden) continue;

            // A site has one destination per row. Either the accepted
            // destinations or the complement of the rejected ones suffices.
            bool exclude = __builtin_popcount(forbidden) < __builtin_popcount(allowed);
            RowMask values = exclude ? forbidden : allowed;
            int total = 0;
            for (RowMask v = values; v; v &= v - 1) {
                total += counts[site * n + __builtin_ctz(v)];
            }
            int remaining = exclude ? int(row_count) - total : total;
            constraints[size++] = {values, site, remaining, exclude};
        }
        std::sort(constraints.begin(), constraints.begin() + size,
                  [](const Constraint& a, const Constraint& b) { return a.remaining < b.remaining; });

        // Seed the live block list directly from the first positive pair.
        // Fixed-point masks use the same source/destination address as moves.
        int next = 0;
        if (size && !constraints[0].exclude && __builtin_popcount(constraints[0].values) == 1) {
            int pair = constraints[0].site * n + __builtin_ctz(constraints[0].values);
            const Word* bits = pairs.data() + pair * words;
            std::fill(survivors.begin(), survivors.end(), Word(0));
            for (int block : occupied[pair]) {
                live.push_back(block);
                survivors[block] = bits[block];
            }
            next = 1;
        } else {
            for (int block = 0; block < words; ++block) {
                live.push_back(block);
                survivors[block] = ~Word(0);
            }
            if (row_count % 64) survivors.back() = (Word(1) << (row_count % 64)) - 1;
        }

        for (; next < size && !live.empty(); ++next) {
            const auto& constraint = constraints[next];
            std::array<const Word*, 32> bitsets;
            int used = 0;
            for (RowMask v = constraint.values; v; v &= v - 1) {
                bitsets[used++] = mask(constraint.site, __builtin_ctz(v));
            }
            std::size_t retained = 0;
            for (int block : live) {
                Word restricted = bitsets[0][block];
                for (int j = 1; j < used; ++j) restricted |= bitsets[j][block];
                Word keep = survivors[block] & (constraint.exclude ? ~restricted : restricted);
                survivors[block] = keep;
                if (keep) live[retained++] = block;
            }
            live.resize(retained);
        }
    }

    bool has_support(int pair) const {
        const Word* bits = pairs.data() + pair * words;
        const auto& blocks = occupied[pair].size() < live.size() ? occupied[pair] : live;
        for (int block : blocks) {
            if (survivors[block] & bits[block]) return true;
        }
        return false;
    }

    Result project(const Domains& key, const std::vector<SparseRow>& rows,
                   const RowMask* baseline) {
        select(key);
        Result answer;
        if (live.empty()) return answer;
        answer.first = live.front() * 64 + __builtin_ctzll(survivors[live.front()]);
        for (int block : live) answer.count += __builtin_popcountll(survivors[block]);

        if (answer.count <= 256) {
            // When very few bits survive, gather their supports directly.
            // The catalogue rows have already been filtered by intersections.
            RowMask always_moved = ~RowMask(0);
            for (int block : live) {
                for (Word set = survivors[block]; set; set &= set - 1) {
                    const auto& row = rows[block * 64 + __builtin_ctzll(set)];
                    always_moved &= row.moved;
                    for (int j = 0; j < row.changes; ++j) {
                        answer.support[row.cells[j]] |= row.targets[j];
                    }
                }
            }
            for (int site = 0; site < n; ++site) {
                if (!(always_moved & (RowMask(1) << site))) answer.support[site] |= baseline[site];
            }
        } else {
            for (int site = 0; site < n; ++site) {
                RowMask allowed = key[site];
                if (!(allowed & (allowed - 1))) {
                    answer.support[site] = allowed;
                    continue;
                }
                for (RowMask v = allowed; v; v &= v - 1) {
                    int destination = __builtin_ctz(v);
                    if (has_support(site * n + destination)) {
                        answer.support[site] |= RowMask(1) << destination;
                    }
                }
            }
        }
        return answer;
    }

    Domains normalize(const RowMask* domains) const {
        Domains key{};
        for (int site = 0; site < n; ++site) key[site] = domains[site] & possible[site];
        return key;
    }

public:
    uint64_t queries = 0;
    uint64_t hits = 0;

    W4RowIndex(int n, const std::vector<SparseRow>& rows)
        : n(n), words((rows.size() + 63) / 64), row_count(rows.size()),
          pairs(n * n * words), occupied(n * n), counts(n * n), survivors(words), cache(1024) {
        live.reserve(words);
        if (!row_count) return;
        // Start with all rows fixed at each site, then redirect the at most
        // four moved sites. Padded bits stay clear.
        for (int site = 0; site < n; ++site) {
            Word* fixed = pairs.data() + (site * n + (site + 1) % n) * words;
            std::fill_n(fixed, words, ~Word(0));
            if (row_count % 64) fixed[words - 1] = (Word(1) << (row_count % 64)) - 1;
        }
        for (std::size_t j = 0; j < rows.size(); ++j) {
            const auto& row = rows[j];
            Word bit = Word(1) << (j % 64);
            for (int k = 0; k < row.changes; ++k) {
                int site = row.cells[k];
                int destination = __builtin_ctz(row.targets[k]);
                pairs[(site * n + (site + 1) % n) * words + j / 64] &= ~bit;
                pairs[(site * n + destination) * words + j / 64] |= bit;
            }
        }
        for (int pair = 0; pair < n * n; ++pair) {
            for (int block = 0; block < words; ++block) {
                Word bits = pairs[pair * words + block];
                if (!bits) continue;
                occupied[pair].push_back(block);
                counts[pair] += __builtin_popcountll(bits);
            }
            if (counts[pair]) possible[pair / n] |= RowMask(1) << (pair % n);
        }
    }

    const Result& lookup(const RowMask* domains, const std::vector<SparseRow>& rows,
                         const RowMask* baseline) {
        ++queries;
        Domains key = normalize(domains);
        std::size_t slot = bucket(key);
        Entry& entry = cache[slot];
        if (entry.valid && entry.input == key) {
            ++hits;
            return entry.result;
        }
        Result answer = project(key, rows, baseline);
        if (answer.count && answer.support != key) {
            // Replacing each domain by its projected support cannot change
            // the surviving rows. Reuse the result at the projected input.
            std::size_t projected = bucket(answer.support);
            if (projected != slot) cache[projected] = {answer.support, answer, true};
        }
        entry = {key, answer, true};
        return entry.result;
    }

    std::vector<int> matching_rows(const RowMask* domains) {
        select(normalize(domains));
        std::vector<int> result;
        for (int block : live) {
            for (Word set = survivors[block]; set; set &= set - 1) {
                result.push_back(block * 64 + __builtin_ctzll(set));
            }
        }
        return result;
    }
};
