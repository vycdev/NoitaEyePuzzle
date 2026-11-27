    // All row supports are supplied. Each origin mask over-approximates the
    // starting slots that can reach this deck position. Different appearances
    // of one row may take different arcs in these masks. The search, in
    // contrast, commits each arc once and the physical replay uses one key.
    using Labels = uint32_t;
    using Origins = std::array<Mask, MaxCards>;
    static Labels label(int x) { return Labels{1} << x; }
    static int first_label(Labels xs) { return std::countr_zero(xs); }
    static bool single(Mask xs) { return xs && !(xs & (xs - 1)); }

    std::vector<int> group, chosen;
    std::vector<Labels> hard, domains;
    std::vector<Origins> origins;
    Origins glyph_slots{};
    Mask observed_glyphs = 0;
    Points site_letter{};
    std::array<Labels, MaxCards> active_at{};
    std::vector<Origins> current_pull;
    uint64_t sweeps = 0, global_states = 0, domain_rejects = 0;
    uint64_t reach_177_at_arc = std::numeric_limits<uint64_t>::max();
    int tie_groups = 0;
    int key_limit;

    void setup_global(std::istream& in) {
        int pairs;
        in >> pairs;
        assert(in && pairs >= 0 && a < 32);
        for (const Row& row : rows) assert(row.policy >= 0);
        group.resize(reads.size());
        std::iota(group.begin(), group.end(), 0);
        const auto root = [&](int id) {
            while (group[id] != id) id = group[id];
            return id;
        };
        for (int k = 0; k < pairs; ++k) {
            int b, t, c, u;
            in >> b >> t >> c >> u;
            assert(in);
            const int left = root(lines.at(b).at(t)), right = root(lines.at(c).at(u));
            if (left != right) {
                group[std::max(left, right)] = std::min(left, right);
                ++tie_groups;
            }
        }
        hard.assign(reads.size(), label(a) - 1);
        for (int id = 0; id < int(reads.size()); ++id) {
            group[id] = root(id);
            observed_glyphs |= bit(reads[id].glyph);
            if (reads[id].known >= 0) hard[group[id]] &= label(reads[id].known);
        }
        for (int id = 0; id < int(reads.size()); ++id) {
            const Labels xs = hard[group[id]];
            if (!xs) invalid = true;
            if (std::has_single_bit(xs)) reads[id].known = first_label(xs);
        }
        chosen.assign(reads.size(), -1);
        origins.resize(decks.size());
        current_pull.resize(a);
        site_letter.fill(-1);
        for (int x = 0; x < a; ++x) {
            site_letter[sites[x]] = x;
            const Row& row = rows[x];
            for (int p = 0; p < n; ++p)
                if (row.policy == 0 ? std::binary_search(row.active.begin(), row.active.end(), p)
                                    : row.pull[p] != p)
                    active_at[p] |= label(x);
        }
    }

    Reasons every_decision() const {
        Reasons reasons;
        for (int level = 1; level <= depth; ++level) reasons.set(level);
        return reasons;
    }

    // Build one layer of the relaxed origin map, with all fixed row arcs and
    // the union of the remaining legal arcs at every moved destination.
    void transfer(const Origins& parent, Origins& next, Labels xs) {
        std::copy_n(parent.begin() + 1, n - 1, next.begin());
        next[n - 1] = parent[0];
        for (int p = 0; p < n; ++p) {
            Labels active = xs & active_at[p];
            if (!active) continue;
            Mask arrival = xs == active ? 0 : next[p];
            if (arrival == all) continue;
            Mask sources = 0;
            do {
                const int x = first_label(active);
                active &= active - 1;
                sources |= current_pull[x][p];
            } while (active);
            while (sources && arrival != all) {
                arrival |= parent[forward(first(sources))];
                sources &= sources - 1;
            }
            next[p] = arrival;
        }
    }

    bool intersect_sweep(bool& changed) {
        ++sweeps;
        for (int p = 0; p < n; ++p) origins[0][p] = bit(p);
        // Child IDs are allocated after their parents. Check all sibling
        // emissions against the same pre-update deck before advancing it.
        for (int d = 0; d < int(decks.size()); ++d) {
            const auto& outgoing = decks[d].outgoing;
            if (outgoing.empty()) continue;
            Origins& deck = origins[d];
            for (int id : outgoing) {
                const int g = reads[id].glyph, r = group[id];
                const Mask root_domain = glyph_slots[g];
                Mask seen = 0;
                Labels remaining = 0;
                for (Labels xs = domains[r]; xs; xs &= xs - 1) {
                    const int x = first_label(xs);
                    const Mask candidate = deck[sites[x]] & root_domain;
                    if (!candidate) continue;
                    remaining |= label(x);
                    seen |= candidate;
                }
                if (!remaining) return false;
                changed |= remaining != domains[r] || seen != root_domain;
                domains[r] = remaining;
                glyph_slots[g] = seen;
            }
            // Condition this deck for subsequent emissions. A glyph's root
            // must be at its selected reader site and nowhere else if known.
            for (int id : outgoing) {
                const int g = reads[id].glyph;
                const Labels xs = domains[group[id]];
                const Mask candidates = glyph_slots[g];
                if (std::has_single_bit(xs)) deck[sites[first_label(xs)]] &= candidates;
                if (!single(candidates)) continue;
                for (int p = 0; p < n; ++p) {
                    const int x = site_letter[p];
                    if (x < 0 || !(xs & label(x))) deck[p] &= ~candidates;
                }
            }
            for (int p = 0; p < n; ++p)
                if (!deck[p]) return false;
            for (int id : outgoing) {
                const int child = reads[id].child;
                if (!decks[child].outgoing.empty()) transfer(deck, origins[child], domains[group[id]]);
            }
        }
        Mask used = 0;
        for (int g = 0; g < n; ++g) {
            if (!single(glyph_slots[g])) continue;
            if (used & glyph_slots[g]) return false;
            used |= glyph_slots[g];
        }
        for (int g = 0; g < n; ++g) {
            Mask& slots = glyph_slots[g];
            if (single(slots)) continue;
            const Mask reduced = slots & ~used;
            if (!reduced) return false;
            changed |= reduced != slots;
            slots = reduced;
        }
        return true;
    }

    bool check_domains(bool bind) {
        if (stop_now()) return false;
        domains = hard;
        for (int r = 0; r < int(chosen.size()); ++r)
            if (chosen[r] >= 0) domains[r] &= label(chosen[r]);
        for (int x = 0; x < a; ++x) {
            const Row& row = rows[x];
            for (int p = 0; p < n; ++p)
                current_pull[x][p] = row.pull[p] >= 0 ? bit(row.pull[p]) : row.domain(p);
        }
        Mask unbound = all;
        for (int p = 0; p < n; ++p)
            if (reset[p] >= 0) unbound &= ~bit(p);
        for (int g = 0; g < n; ++g)
            glyph_slots[g] = read_root[g] >= 0 ? bit(read_root[g]) : unbound;
        bool changed;
        do {
            changed = false;
            if (!intersect_sweep(changed)) {
                ++domain_rejects;
                return false;
            }
        } while (bind && changed && !stop_now());
        if (!bind || capped) return !stop_now();
        for (int g = 0; g < n; ++g) {
            if (!(observed_glyphs & bit(g)) || read_root[g] >= 0 || !single(glyph_slots[g])) continue;
            Reasons proof;
            if (!bind_reset(first(glyph_slots[g]), g, proof)) return false;
        }
        return true;
    }

    // Count only events with a fixed reader letter and an exact physical
    // path through the current row domains. The relaxed masks clipped by the
    // cell's own ciphertext never give it credit as a read.
    int exact_root(int id, int letter) const {
        int p = sites[letter];
        for (int d = reads[id].parent; d; ) {
            const int edge = decks[d].incoming;
            const Labels xs = domains[group[edge]], active = xs & active_at[p];
            if (active) {
                Mask pulls = xs == active ? 0 : bit(p);
                for (Labels rest = active; rest; rest &= rest - 1) {
                    pulls |= current_pull[first_label(rest)][p];
                    if (!single(pulls)) return -1;
                }
                if (!single(pulls)) return -1;
                p = first(pulls);
            }
            p = forward(p);
            d = reads[edge].parent;
        }
        return p;
    }

    void branch_letters(int r, Labels options) {
        while (options && !stop_now()) {
            chosen[r] = first_label(options);
            options &= options - 1;
            ++letter_trials;
            global_search();
        }
        chosen[r] = -1;
    }

    void branch_arcs(int x, int p, Mask options, int reached) {
        Row& row = rows[x];
        const Mask moved = row.moved;
        const auto remaining = row.remaining;
        while (options && !stop_now()) {
            const int source = options & bit(p) ? p : first(options);
            options &= ~bit(source);
            ++nodes;
            ++by_read[reached];
            ++(source == p ? identity_nodes[x] : active_nodes[x]);
            const size_t resets = reset_trail.size(), watches = watch_trail.size();
            row.put(p, source, ++depth);
            max_depth = std::max(max_depth, depth);
            Reasons conflict;
            if (update_watches(x*n + p, conflict)) global_search();
            else ++watched_conflicts;
            rollback_watches(watches);
            rollback_reset(resets);
            row.undo(p, source, moved, remaining);
            --depth;
        }
    }

    void resolve_read(int id, int letter, int reached) {
        const Mask root_domain = glyph_slots[reads[id].glyph];
        int p = sites[letter];
        for (int d = reads[id].parent; d; ) {
            const int edge = decks[d].incoming, r = group[edge];
            const Origins& prior = origins[reads[edge].parent];
            const Labels xs = domains[r];
            if (!(xs & active_at[p])) {
                p = forward(p);
                d = reads[edge].parent;
                continue;
            }
            Mask merged = 0;
            Labels feasible = 0;
            for (Labels rest = xs; rest; rest &= rest - 1) {
                const int x = first_label(rest);
                for (Mask moves = current_pull[x][p]; moves; moves &= moves - 1) {
                    const int source = first(moves);
                    if (!(prior[forward(source)] & root_domain)) continue;
                    merged |= bit(source);
                    feasible |= label(x);
                }
            }
            if (!merged) return;
            if (!std::has_single_bit(xs)) {
                // If every allowed row and arc takes this same step, it
                // needs no assignment. Otherwise follow the target's viable
                // predecessor letters, then bind its arc on the next pass.
                bool forced = true;
                for (Labels rest = xs; rest; rest &= rest - 1)
                    forced &= current_pull[first_label(rest)][p] == merged && single(merged);
                if (!forced) {
                    branch_letters(r, feasible);
                    return;
                }
            } else {
                const int x = first_label(xs);
                if (merged != current_pull[x][p] || !single(merged)) {
                    assert(rows[x].pull[p] < 0);
                    branch_arcs(x, p, merged, reached);
                    return;
                }
            }
            p = forward(first(merged));
            d = reads[edge].parent;
        }
        // All surviving predecessor rows took the same physical path.
        // The exact-read pass uses the same rule for such common arcs.
        assert(false && "unresolved event had a fixed physical path");
    }

    void global_search() {
        ++global_states;
        if (stop_now()) return;
        const size_t mark = reset_trail.size();
        if (check_domains(true)) {
            int reached = 0;
            int target = -1;
            std::tuple<int, int, int, int, int> best{a + 1, 0, n + 1, 0, 0};
            for (int id = 0; id < int(reads.size()); ++id) {
                const Read& read = reads[id];
                const Labels xs = domains[group[id]];
                const int x = first_label(xs);
                const int slot = std::has_single_bit(xs) ? exact_root(id, x) : -1;
                if (slot >= 0 && read_root[read.glyph] == slot) {
                    letters[id] = x;
                    consulted |= bit(slot);
                    ++reached;
                    max_clock = std::max(max_clock, read.clock);
                    continue;
                }
                if (slot >= 0 && !(glyph_slots[read.glyph] & bit(slot))) {
                    ++domain_rejects;
                    rollback_reset(mark);
                    return;
                }
                const auto score = std::tuple(std::popcount(xs), -(read_root[read.glyph] < 0),
                                              count(glyph_slots[read.glyph]), read.clock, read.body);
                if (score < best) {
                    best = score;
                    target = id;
                }
            }
            max_reads = std::max(max_reads, reached);
            if (reached >= 177) reach_177_at_arc = std::min(reach_177_at_arc, nodes);
            if (target < 0) {
                if (all_keys) enumerate(0);
                else finish_one();
            } else {
                const int r = group[target];
                const Labels xs = domains[r];
                if (std::has_single_bit(xs)) resolve_read(target, first_label(xs), reached);
                else branch_letters(r, xs);
            }
        }
        rollback_reset(mark);
    }
